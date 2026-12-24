# Reusable Agent Workflow: Issue to Pull Request

Follow this exact sequence for every contribution on `Karanultra/Personal_AI_Assistant`.

1. **Sync `main`:**
   ```powershell
   git fetch --prune origin
   git checkout main
   git pull --ff-only origin main
   ```
2. **Confirm issue, ownership & prerequisites:**
   Check the issue body, assignee (`docs/implementation/TWO_PERSON_WORKFLOW.md`), and shared-file boundaries. Do not overlap edits on another person's reserved files.
3. **Create a scoped branch:**
   Use `feat/`, `fix/`, `docs/`, `chore/`, `test/`, `ci/`, or `refactor/` prefix. Never push directly to `main`.
4. **Implement cleanly:**
   Follow `AGENTS.md` (zero hallucinations, exact raw errors, no synthetic mocks bypassing defects, non-blocking UI, isolated COM).
5. **Run pre-flight checks:**
   Follow [.agents/workflows/pr-check.md](pr-check.md).
6. **Commit & push:**
   Use a generalized 10–50 character commit subject with bullet points in the body. Never pass `--no-verify`.
7. **Open a focused PR:**
   Fill out `.github/pull_request_template.md`, reference `Closes #<id>` or `Refs #<id>`, attach real verification output, and request review from the teammate.
8. **Verify remote CI:**
   Confirm `Non-GUI Checks` and `Validate PR Title and Commits` (and Windows build CI once enabled) pass before merge.
