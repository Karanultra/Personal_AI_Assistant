"""User-run Windows check for #51. No real credentials, network or provider SDK."""

from __future__ import annotations

from contextlib import redirect_stderr, redirect_stdout
from hashlib import sha256
from hmac import compare_digest
import io
import json
import logging
from pathlib import Path
import secrets
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
if __name__ == "__main__":
    sys.path.insert(0, str(ROOT))

from config import ProviderSettings
from storage.secrets import SecretVault, VaultError


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def inspect(root: Path, mode: str, digest: bytes):
    vault = SecretVault(root / "vault")
    profile = ProviderSettings.decode((root / "profile.json").read_bytes())
    if mode == "present":
        resolved = profile.resolve(vault)
        require(resolved.credential_available and not resolved.cloud_enabled, "Unsafe resolution")
        with vault.load(profile.route, profile.handle) as key:
            require(compare_digest(sha256(key).digest(), digest), "Restart readback mismatch")
        require(not any(key), "Borrowed key buffer not cleared")
        print(repr(resolved))
        return

    expected = {"other-route": "unprotect", "damaged": "unprotect", "missing": "load"}
    if mode == "other-route":
        profile = ProviderSettings("openai-rtc", profile.handle)
    try:
        profile.resolve(vault)
    except VaultError as exc:
        require(exc.stage == expected[mode], "Unexpected rejection stage")
        if mode == "missing":
            require(exc.code == "missing", "Missing credential was not identified")
        print(json.dumps(exc.report()))
        print(repr(exc))
    else:
        raise RuntimeError("Unavailable credential resolved")
    offline = ProviderSettings(profile.route).resolve(vault)
    require(not offline.credential_available and not offline.cloud_enabled, "Unsafe offline state")


def restart(root, mode, key):
    proc = subprocess.Popen(
        [sys.executable, "-I", "-B", str(Path(__file__).resolve()), "--inspect", mode],
        cwd=root, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )
    try:
        out, err = proc.communicate(sha256(key).digest(), timeout=5)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.communicate(timeout=1)
        raise
    require(key not in out and key not in err, "Credential appeared in child diagnostics")
    if proc.returncode or err:
        raise RuntimeError(f"{mode} child exited {proc.returncode}\n{err.decode(errors='replace')}")
    require(bool(out.strip()), "No child verification report")


def check():
    key = secrets.token_hex(32).encode("ascii")
    with tempfile.TemporaryDirectory(prefix="agent-vault-check-") as work:
        root = Path(work)
        vault = SecretVault(root / "vault")
        route = "gemini-rtc"
        captured = io.StringIO()
        handler = logging.StreamHandler(captured)
        logger = logging.getLogger()
        logger.addHandler(handler)
        try:
            with redirect_stdout(captured), redirect_stderr(captured):
                handle = vault.store(route, key)
                profile = ProviderSettings(route, handle)
                (root / "profile.json").write_bytes(profile.encode())
                resolved = profile.resolve(vault)
                print(repr(profile), repr(resolved))
        finally:
            logger.removeHandler(handler)
            handler.close()
        require(key not in captured.getvalue().encode(), "Credential appeared in logs or profile")
        record = root / "vault" / (handle + ".key")
        files = {p for p in root.rglob("*") if p.is_file()}
        require(files == {record, root / "profile.json"}, "Unexpected persisted file")
        require(all(key not in p.read_bytes() for p in files), "Plaintext credential on disk")
        require(json.loads(profile.encode()) == {"route": route, "handle": handle},
                "Unexpected profile fields")
        restart(root, "present", key)
        print("Restart: protected readback matched, borrowed buffer cleared, cloud disabled.")
        restart(root, "other-route", key)
        record.write_bytes(record.read_bytes()[:16])
        restart(root, "damaged", key)
        record.unlink()
        restart(root, "missing", key)
        print("Wrong route, damaged and missing records rejected. No key in inspected diagnostics.")
    require(not root.exists(), "Temporary vault cleanup failed")
    print("PASS #51: disposable Windows vault and offline restart checks passed. Cleanup complete.")


if __name__ == "__main__":
    if len(sys.argv) == 1:
        check()
    elif (len(sys.argv) == 3 and sys.argv[1] == "--inspect"
          and sys.argv[2] in {"present", "other-route", "damaged", "missing"}):
        digest = sys.stdin.buffer.read(33)
        require(len(digest) == 32, "Missing verification digest")
        inspect(Path.cwd(), sys.argv[2], digest)
    else:
        raise SystemExit("Run without arguments.")
