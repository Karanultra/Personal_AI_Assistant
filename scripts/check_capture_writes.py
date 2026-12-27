"""Review a private Process Monitor CSV locally. See docs/validation/P02_CAPTURE_WRITES.md.

Exit 0 indicates completed triage only. Exit 2 indicates incomplete evidence.
"""
import argparse
import csv
import io
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path


REQUIRED = {"Process Name", "PID", "Operation", "Path", "Result", "Detail"}
TIMES = ("Time of Day", "Date & Time", "Time of Day (UTC)")
PREVIEW = {"python.exe", "pythonw.exe"}
HELPER = "capture_host.exe"
STATUS_PIPE = re.compile(
    r"(?:\\Device\\NamedPipe|\\\\\.\\pipe)\\WindowsAgent-[a-f0-9]{32}", re.I
)
LIFECYCLE = {"Process Start", "Process Exit", "Process Create"}
NON_FILE = {"Thread Create", "Thread Exit", "Load Image", "Process Profiling"}
# Process Monitor can record kernel handle cleanup after Process Exit. Keep
# reviewing these rows. Any other late operation still invalidates coverage.
EXIT_CLEANUP = {
    "CloseFile", "IRP_MJ_CLOSE", "RegCloseKey", "RegOpenKey", "RegQueryValue", "RegSetValue",
}
READ_OPERATIONS = {
    "ReadFile", "CloseFile", "Cleanup", "QueryDirectory", "NotifyChangeDirectory",
    "QueryOpen", "QuerySecurityFile", "QueryVolumeInformation", "QueryEAFile",
    "LockFile", "UnlockFileSingle", "UnlockFileAll", "UnlockFileAllByKey",
}
READ_ACCESS = {
    "generic read", "read data/list directory", "read data", "read attributes",
    "read ea", "execute/traverse", "execute", "synchronize", "read control",
    "list directory", "traverse", "generic execute",
}


def expected_exit_record(operation, path, result):
    """Process Monitor may finish a pathless profiling sample after Process Exit."""
    if operation == "Process Profiling":
        return path == "" and result == "SUCCESS"
    return operation in EXIT_CLEANUP


def classify(operation, detail):
    """Return a review category. Only known reads and lifecycle events are omitted."""
    if operation in NON_FILE or operation in LIFECYCLE or operation in READ_OPERATIONS:
        return None
    if operation.startswith("Query") and operation.endswith("InformationFile"):
        return None
    if operation == "CreateFile":
        # Require explicit open-only disposition and exclusively read/execute access.
        fields = detail.casefold()
        access = re.search(r"(?:^|, )desired access: (.+?), disposition: open,", fields)
        if (access and set(access[1].split(", ")) <= READ_ACCESS
                and "delete on close" not in fields and "delete-on-close" not in fields
                and re.search(r"(?:^|, )openresult: opened(?:,|$)", fields)):
            return None
        return "open/create"
    if "Mapping" in operation or "Section" in operation:
        return "mapping"
    if "Rename" in operation or "LinkInformation" in operation:
        return "rename/link"
    if "Delete" in operation or "Disposition" in operation:
        return "deletion"
    if "Write" in operation or "Flush" in operation:
        return "write/flush"
    if operation.startswith("Set"):
        return "metadata/size"
    if operation in {"DeviceIoControl", "FileSystemControl"}:
        return "control"
    return "unclassified"


@dataclass
class Process:
    role: str
    starts: int = 0
    exits: int = 0
    files: int = 0
    counts: Counter = field(default_factory=Counter)
    samples: dict = field(default_factory=lambda: defaultdict(list))


@dataclass
class Report:
    processes: dict
    issues: Counter = field(default_factory=Counter)
    first: dict = field(default_factory=dict)

    def gap(self, reason, record):
        self.issues[reason] += 1
        self.first.setdefault(reason, record)

    def consume(self, row, record, all_rows):
        pid, name, op = int(row["PID"]), row["Process Name"].casefold(), row["Operation"]
        process = self.processes.get(pid)
        if not process:
            if name == HELPER:
                self.gap("unlisted capture helper", record)
            if op == "Process Start":
                parent = re.search(r"\bParent PID: ([0-9]{1,10})\b", row["Detail"])
                if parent and int(parent[1]) in self.processes:
                    self.gap("unlisted child of a selected process", record)
            return

        if name not in (PREVIEW if process.role == "preview" else {HELPER}):
            self.gap("unexpected executable name for PID", record)
            return
        if process.exits and not expected_exit_record(op, row["Path"], row["Result"]):
            self.gap("event after exit or PID reuse", record)
        if op == "Process Start":
            process.starts += 1
            if process.role == "helper":
                parent = re.search(r"\bParent PID: ([0-9]{1,10})\b", row["Detail"])
                owner = self.processes.get(int(parent[1])) if parent else None
                if not owner or owner.role != "preview" or owner.starts != 1 or owner.exits:
                    self.gap("helper parent is not a listed live preview", record)
        if process.starts != 1:
            self.gap("missing or repeated process start", record)
        if op == "Process Exit":
            process.exits += 1
        if op == "Process Create" and row["Result"] == "SUCCESS":
            child = re.search(r"(?:^|, )PID: ([0-9]{1,10})\b", row["Detail"])
            if not child or int(child[1]) not in self.processes:
                self.gap("unverified child process", record)
        if op in LIFECYCLE:
            if not row["Result"].strip() or (row["Result"] != "SUCCESS" and op != "Process Create"):
                self.gap("unverified lifecycle event", record)
            return
        if op in NON_FILE:
            return
        if op in READ_OPERATIONS or op in {"CreateFile", "WriteFile", "CreateFileMapping"}:
            process.files += 1
            if not row["Path"].strip():
                self.gap("missing file event path", record)
        category = classify(op, row["Detail"])
        if not category:
            return
        if STATUS_PIPE.fullmatch(row["Path"]):
            category = "status pipe / " + category
        result = "success" if row["Result"] == "SUCCESS" else "other result"
        if not row["Result"].strip():
            result = "no result"
        key = (category, result)
        process.counts[key] += 1
        if len(process.samples[key]) < 5:
            process.samples[key].append(record)
        if all_rows:
            print(f"record {record} PID {pid} {category} {result}")

    def summary(self):
        incomplete = bool(self.issues)
        candidates = 0
        for pid, p in self.processes.items():
            print(f"{p.role} PID {pid} starts={p.starts} exits={p.exits} file events={p.files}")
            if p.starts != 1 or p.exits != 1 or not p.files:
                incomplete = True
                print("  INCOMPLETE - need one lifetime and recognizable file activity")
            for key, count in sorted(p.counts.items()):
                candidates += count
                print(f"  {key[0]} ({key[1]}) {count}, first records {p.samples[key]}")
        for reason, count in self.issues.items():
            print(f"INCOMPLETE - {reason} ({count}), first record {self.first[reason]}")
        print(f"{candidates} records flagged. Manual review of scope, paths and contents required.")
        if incomplete:
            return 2
        if not candidates:
            print("INCOMPLETE - no reviewable operations. Check filters and run coverage.")
            return 2
        print("Triage complete. G06 remains pending until the operator reviews the trace.")
        return 0


def review(stream, preview, helper, all_rows=False):
    pids = preview + helper
    if (not preview or not helper or len(set(pids)) != len(pids)
            or any(not 0 < pid <= 0xFFFFFFFF for pid in pids)):
        raise ValueError("Provide distinct positive Windows PIDs for both roles")
    report = Report({pid: Process("preview" if pid in preview else "helper") for pid in pids})
    reader = csv.DictReader(stream, strict=True)
    header = reader.fieldnames or []
    time_column = next((name for name in TIMES if name in header), None)
    if len(set(header)) != len(header) or not REQUIRED.issubset(header) or not time_column:
        raise ValueError("Expected unique English Process Monitor columns including time and Detail")
    for record, row in enumerate(reader, 2):
        if (None in row or None in row.values() or not row[time_column].strip()
                or not row["PID"].isascii()
                or not row["PID"].isdecimal() or len(row["PID"]) > 10
                or int(row["PID"]) > 0xFFFFFFFF or not row["Process Name"].strip()
                or not row["Operation"].strip()
                or any("\0" in value for value in row.values())):
            raise ValueError(f"Malformed CSV record {record}")
        report.consume(row, record, all_rows)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path, help="Local English Process Monitor export")
    for role in ("preview", "helper"):
        parser.add_argument(f"--{role}-pid", type=int, required=True, action="append",
                            help="Repeat for every process of this role in this run")
    parser.add_argument("--all-rows", action="store_true", help="List every flagged record number")
    args = parser.parse_args()
    try:
        with args.csv.open("rb") as raw:
            encoding = "utf-16" if raw.peek(2)[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig"
            with io.TextIOWrapper(raw, encoding=encoding, newline="") as stream:
                result = review(stream, args.preview_pid, args.helper_pid, args.all_rows)
        return result.summary()
    except (OSError, csv.Error, UnicodeError) as exc:
        print(f"INCOMPLETE - {type(exc).__name__} reading CSV. Check access, encoding and quoting.",
              file=sys.stderr)
    except ValueError as exc:
        print(f"INCOMPLETE - {exc}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
