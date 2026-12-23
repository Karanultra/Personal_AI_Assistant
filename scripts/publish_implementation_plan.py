"""Publish the reviewed implementation backlog using standard-library GitHub APIs.

Default mode validates local specifications only. --publish requires explicit
authorization to manage the repository's issues, milestones and project.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "docs/implementation"
MANIFEST = PLAN / "BACKLOG.json"
RECEIPT = PLAN / "GITHUB_SYNC.json"
BRANCH = "docs/implementation-issue-plan"
PREFIX = "project3-implementation-plan"


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def validate(plan):
    items = plan["items"]
    by_id = {item["id"]: item for item in items}
    assert len(items) == len(by_id) == 147, "Expected 147 unique entries"
    tasks = [i for i in items if i["kind"] == "task"]
    assert len(tasks) == 90, "Preserve 90 original tasks"
    assert sum(i["baseline_hours"] for i in tasks) == 659, "Baseline estimate changed"
    visiting, visited = set(), set()

    def visit(key):
        assert key not in visiting, "Dependency cycle at " + key
        if key in visited:
            return
        visiting.add(key)
        for dep in by_id[key]["dependencies"]:
            assert dep in by_id, "Unknown dependency " + dep
            visit(dep)
        visiting.remove(key)
        visited.add(key)

    for item in items:
        visit(item["id"])
        assert item["domain"] in plan["domains"]
        assert not item["parent"] or item["parent"] in by_id
        for source in item["sources"]:
            assert (ROOT / source["path"]).is_file(), source["path"]
    assert {i["id"] for i in items if i["kind"] == "gate"} == {
        "G%02d" % i for i in range(1, 8)
    }
    assert {i["id"] for i in items if i["kind"] == "experiment"} == {
        "X%d" % i for i in range(1, 9)
    }
    print("Validated 147 entries, 90 tasks, 659 baseline hours and dependency graph.", flush=True)
    return by_id


class GitHub:
    def __init__(self, repository):
        self.repository = repository
        git = Path(os.environ["LOCALAPPDATA"]) / "Programs/Git/cmd/git.exe"
        response = subprocess.run(
            [str(git), "credential", "fill"],
            input="protocol=https\nhost=github.com\n\n",
            text=True, capture_output=True, timeout=30, check=True,
        )
        fields = dict(line.split("=", 1) for line in response.stdout.splitlines() if "=" in line)
        self.token = fields["password"]

    def request(self, method, path, data=None, graphql=False):
        url = "https://api.github.com" + (
            "/graphql" if graphql else "/repos/" + self.repository + path
        )
        request = urllib.request.Request(
            url, method=method,
            data=json.dumps(data).encode() if data is not None else None,
            headers={
                "Authorization": "Bearer " + self.token,
                "Accept": "application/vnd.github+json",
                "X-GitHub-Api-Version": "2022-11-28",
                "Content-Type": "application/json",
                "User-Agent": "Project3-implementation-planning",
            },
        )
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                content = response.read()
                result = json.loads(content) if content else None
        except urllib.error.HTTPError as error:
            detail = error.read().decode("utf-8", errors="replace")
            print("GitHub API error", method, path, error.code, detail[:1600], flush=True)
            raise
        if method != "GET":
            time.sleep(1.05)
        return result

    def pages(self, path):
        result = []
        for page in range(1, 50):
            chunk = self.request("GET", path + ("&" if "?" in path else "?")
                                 + "per_page=100&page=" + str(page))
            result.extend(chunk)
            if len(chunk) < 100:
                return result
        raise RuntimeError("Pagination exceeded review bound")

    def graphql(self, query, variables=None):
        return self.request("POST", "", {"query": query, "variables": variables or {}}, graphql=True)


def save(receipt):
    RECEIPT.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")


def reference(key, plan, receipt):
    item = receipt["issues"].get(key)
    if item:
        return "[" + key + "](" + item["url"] + ")"
    return ("[" + key + "](https://github.com/" + plan["repository"] + "/blob/"
            + BRANCH + "/docs/implementation/ISSUES.md#" + key.lower() + ")")


def render(item, plan, receipt):
    ref = lambda key: reference(key, plan, receipt)
    marker = "<!-- " + PREFIX + ":" + item["id"] + " -->"
    sections = [
        marker,
        "**Backlog ID** " + item["id"] + ". **Domain** " + item["domain"] + ".",
        "**Initial evidence state** " + item.get("status", item.get("source_status", "PLANNED")) + ".",
        "### Work\n\n" + item["description"],
    ]
    if item.get("files_and_symbols"):
        sections.append("**Files and symbols** " + item["files_and_symbols"].replace("<br>", " · "))
    if item.get("source_prerequisites"):
        sections.append("**Original prerequisites** " + item["source_prerequisites"])
    sections.append("**Dependencies** " + (
        ", ".join(ref(k) for k in item["dependencies"]) if item["dependencies"]
        else "No additional task prerequisites. Existing authority and owner phase review still apply."
    ))
    if item["decision_ids"]:
        sections.append("**Owner decisions** " + ", ".join(ref(k) for k in item["decision_ids"]))
    if item.get("affected_tasks"):
        sections.append("**Affected work** " + ", ".join(ref(k) for k in item["affected_tasks"]))
    if item["parent"]:
        sections.append("**Parent** " + ref(item["parent"]))
    if item.get("baseline_hours") is not None:
        sections.append("**Baseline estimate** " + str(item["baseline_hours"]) + " hours. New release obligations are not re-estimated.")
    if item.get("windows_cases"):
        sections.append(item["windows_cases"])
    sections.extend([
        "### Acceptance\n\n" + item["acceptance"],
        "### Coordination and evidence\n\nClaim the issue and reserve shared files before editing. Resolve dependencies and owner decisions before implementation. Record source, build, runtime evidence, raw errors and pending checks separately. Follow AGENTS.md for user-run live verification. A planning issue creates no desktop, paid-service or release authority.",
        "### Sources\n\n" + "\n".join(
            "- [" + s["path"].split("/")[-1] + "](https://github.com/"
            + plan["repository"] + "/blob/" + plan["baseline_commit"] + "/"
            + s["path"] + ("#" + s["anchor"] if s.get("anchor") else "") + ")"
            for s in item["sources"]
        ),
        "[Full plan](https://github.com/" + plan["repository"] + "/blob/"
        + BRANCH + "/docs/implementation/README.md)",
    ])
    children = [child for child in plan["items"] if child["parent"] == item["id"]]
    if children:
        sections.append("### Sub-issues\n\n" + "\n".join(
            "- [ ] " + ref(child["id"]) + " — " + child["title"] for child in children
        ))
    return "\n\n".join(sections) + "\n"


def milestone_key(item):
    return item["id"][:3] if item["id"].startswith("P") and item["id"] != "PLAN" else "CROSS"


def publish(plan, receipt):
    github = GitHub(plan["repository"])
    labels = {label["name"] for label in github.pages("/labels")}
    wanted = {"plan:full-release": "Full researched scope before first release"}
    for domain, details in plan["domains"].items():
        wanted["area:" + domain] = details["name"]
    for kind in sorted({i["kind"] for i in plan["items"]}):
        wanted["kind:" + kind] = "Implementation plan " + kind
    for state in ("planned", "needs-owner-decision", "awaiting-user-validation"):
        wanted["status:" + state] = state.replace("-", " ")
    for name, description in wanted.items():
        if name not in labels:
            github.request("POST", "/labels", {
                "name": name, "color": "5319E7" if name.startswith("area:") else "1D76DB",
                "description": description[:100],
            })
    print("Domain, kind and status labels ready.", flush=True)
    milestones = {m["title"]: m for m in github.pages("/milestones?state=all")}
    phase_specs = plan["phases"] + [{"id": "CROSS", "title": "Owner decisions and release evidence"}]
    for phase in phase_specs:
        title = phase["id"] + " — " + phase["title"]
        milestone = milestones.get(title)
        if not milestone:
            milestone = github.request("POST", "/milestones", {
                "title": title,
                "description": "Full-feature release scope. Owner review and real acceptance evidence required. No committed due date.",
            })
        receipt["milestones"][phase["id"]] = {
            "number": milestone["number"], "url": milestone["html_url"], "title": title
        }
        save(receipt)
    remote = {i["number"]: i for i in github.pages("/issues?state=all") if "pull_request" not in i}
    for item in plan["items"]:
        key = item["id"]
        marker = "<!-- " + PREFIX + ":" + key + " -->"
        existing = remote.get(item.get("existing_issue"))
        if not existing:
            existing = next((i for i in remote.values() if marker in (i.get("body") or "")), None)
        if not existing and key in receipt["issues"]:
            raise RuntimeError("Recorded issue no longer available for " + key)
        if not existing:
            body = render(item, plan, receipt)
            state = "needs-owner-decision" if item["kind"] == "decision" else (
                "awaiting-user-validation" if item["kind"] in ("gate", "experiment") or item.get("source_status") else "planned"
            )
            existing = github.request("POST", "/issues", {
                "title": "[" + key + "] " + item["title"],
                "body": body,
                "labels": ["plan:full-release", "kind:" + item["kind"], "area:" + item["domain"], "status:" + state],
                "milestone": receipt["milestones"][milestone_key(item)]["number"],
            })
            remote[existing["number"]] = existing
            receipt["issues"][key] = {
                "number": existing["number"], "id": existing["id"], "node_id": existing["node_id"],
                "url": existing["html_url"], "managed_digest": digest(body), "reused": False,
            }
        else:
            prior = receipt["issues"].get(key, {})
            receipt["issues"][key] = {
                **prior, "number": existing["number"], "id": existing["id"],
                "node_id": existing["node_id"], "url": existing["html_url"],
                "reused": bool(item.get("existing_issue")),
            }
        save(receipt)
        print("Issue ready", key, existing["number"], flush=True)
    for item in plan["items"]:
        key = item["id"]
        record = receipt["issues"][key]
        body = render(item, plan, receipt)
        number = record["number"]
        if record["reused"]:
            marker = "<!-- " + PREFIX + ":" + key + " -->"
            comments = github.pages("/issues/" + str(number) + "/comments")
            prior = next((c for c in comments if marker in c["body"]), None)
            if not prior:
                github.request("POST", "/issues/" + str(number) + "/comments", {"body": body})
            labels_to_add = ["plan:full-release", "kind:" + item["kind"], "area:" + item["domain"]]
            github.request("POST", "/issues/" + str(number) + "/labels", {"labels": labels_to_add})
            github.request("PATCH", "/issues/" + str(number), {
                "milestone": receipt["milestones"][milestone_key(item)]["number"]
            })
        elif record.get("managed_digest") != digest(body):
            current = github.request("GET", "/issues/" + str(number))
            if record.get("managed_digest") and digest(current["body"] or "") != record["managed_digest"]:
                raise RuntimeError("Issue edited since publication; preserve teammate changes at " + key)
            github.request("PATCH", "/issues/" + str(number), {"body": body})
            record["managed_digest"] = digest(body)
        save(receipt)
    for parent in plan["items"]:
        children = [i for i in plan["items"] if i["parent"] == parent["id"]]
        if not children:
            continue
        parent_number = receipt["issues"][parent["id"]]["number"]
        existing = {i["id"] for i in github.pages("/issues/" + str(parent_number) + "/sub_issues")}
        for child in children:
            record = receipt["issues"][child["id"]]
            if record["id"] not in existing:
                github.request("POST", "/issues/" + str(parent_number) + "/sub_issues", {
                    "sub_issue_id": record["id"]
                })
            receipt["hierarchy"][child["id"]] = parent["id"]
            save(receipt)
        print("Sub-issues ready", parent["id"], len(children), flush=True)
    receipt["publication"] = "issues and hierarchy published"
    save(receipt)
    print("Published", len(receipt["issues"]), "backlog entries and", len(receipt["hierarchy"]), "parent links.", flush=True)


def write_status(plan, receipt):
    lines = [
        "# GitHub implementation plan publication", "",
        "This file records actual API results. All issues remain open pending their own evidence.",
        "", "## Phase milestones", "", "| Phase | Milestone |", "|---|---|",
    ]
    for key, milestone in receipt["milestones"].items():
        lines.append("| " + key + " | [" + milestone["title"] + "](" + milestone["url"] + ") |")
    lines.extend(["", "## Issues", "", "| ID | GitHub issue | Domain |", "|---|---|---|"])
    for item in plan["items"]:
        record = receipt["issues"].get(item["id"])
        label = ("[#" + str(record["number"]) + "](" + record["url"] + ")") if record else "Not published"
        lines.append("| " + item["id"] + " | " + label + " | " + item["domain"] + " |")
    project = receipt.get("project", {})
    lines.extend(["", "## Projects board", "", project.get("url", project.get("state", "Pending access")), "",
                  "Dependency links in issue bodies preserve all baseline prerequisites. Native sub-issues provide phase hierarchy. No runtime acceptance is inferred from publication.", ""])
    verification = receipt.get("remote_verification")
    if verification:
        lines.extend([
            "## Verified publication", "",
            str(verification["issue_entries"]) + " open, unassigned backlog entries, including "
            + str(verification["new_issues"]) + " newly created issues and "
            + str(verification["reused_issues"]) + " reused issues.",
            str(verification["milestones"]) + " milestones and "
            + str(verification["native_parent_links"]) + " native parent links were checked against GitHub.",
            "Domain labels and managed issue bodies were verified. Closing an issue still requires its own acceptance evidence.", "",
        ])
    if project.get("observed_item_count"):
        lines.extend([
            str(project["observed_item_count"]) + " project items were observed in "
            + project["observed_status"] + " through the signed-in browser.",
            "Views observed — " + ", ".join(project.get("views", [])) + ".", "",
            project.get("api_access", ""),
            project.get("view_configuration_limit", ""), "",
        ])
    if receipt.get("errors"):
        lines.extend(["## Publication errors", ""])
        lines.extend("- " + entry for entry in receipt["errors"])
    (PLAN / "GITHUB_STATUS.md").write_text("\n".join(lines), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--publish", action="store_true", help="Create missing GitHub planning objects using existing Git credentials")
    args = parser.parse_args()
    plan = load_json(MANIFEST)
    validate(plan)
    if not args.publish:
        return 0
    receipt = load_json(RECEIPT)
    try:
        publish(plan, receipt)
    except Exception as error:
        message = type(error).__name__ + " " + str(error)
        receipt["errors"].append(message)
        save(receipt)
        write_status(plan, receipt)
        print("Publication stopped", message, flush=True)
        return 1
    write_status(plan, receipt)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
