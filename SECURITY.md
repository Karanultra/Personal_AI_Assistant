# Security Policy

## Scope

| Component | Status | Security Expectations |
| --- | --- | --- |
| P01–P02 preview (`main.py`, `desktop_ui/`, `runtime/`, `perception/`, `providers/`, `native/`) | Active development source (awaiting Windows user verification) | Read-only local screen preview only; no microphone, AI inference, remote sharing, recording, or desktop input control. |
| Quarantined legacy code (`legacy/`, `tools/`) | Legacy / excluded from P01–P02 | Not part of the active runtime. Do not run legacy scripts against sensitive desktops or assume they enforce the target security design. |

No formal release has been published yet.

## Reporting a Vulnerability

Please **do not** open a public issue with sensitive vulnerability details, credentials, private screenshots, or exploit steps.

To report a security issue privately:
1. Use GitHub's **Security → Report a vulnerability** (private advisory) feature on the repository if enabled, or
2. Contact the repository owner (`karanbainade9356-png`) directly through GitHub.

Include:
- Affected component or file path
- Windows version/build and Python/CMake versions (if applicable)
- Redacted reproduction steps and observed vs. expected behavior
- Exact raw error messages with any secrets removed

## Security & Privacy Defaults

Based on [docs/planning/09_SECURITY_AND_PRIVACY.md](docs/planning/09_SECURITY_AND_PRIVACY.md):
- **Explicit start & stop**: The P01–P02 app starts idle. Observation begins only after you explicitly pick a window or display. Prefer a single non-sensitive window.
- **No disk screenshots by default**: Normal operation keeps frames in bounded temporary memory slots rather than writing image files to disk.
- **No secrets in Git**: Never commit `settings.json`, `.env`, API keys, tokens, `*.db` / `*.sqlite*` databases, logs, or captured media. The `.githooks/pre-commit` hook blocks common secret patterns and runtime artifacts.
- **Least privilege**: Do not bypass UAC, lock screens, or UIPI restrictions, and do not run the preview elevated to work around inaccessible apps.
- **Untrusted content**: Screen text, documents, web content, and tool outputs carry no permission authority.

## Known Limits

- Live AI monitoring, credential vault integration, and security gate validations (`G01–G07`, `X1–X8`) are **not yet complete**.
- Automated secret scanning in `.githooks/pre-commit` is pattern-based and cannot catch every possible secret format. Always review `git diff --cached` before committing.
- See [docs/planning/09_SECURITY_AND_PRIVACY.md](docs/planning/09_SECURITY_AND_PRIVACY.md) for the full threat model and planned enforcement design.
