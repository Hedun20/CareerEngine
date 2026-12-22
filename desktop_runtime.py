"""Small, dependency-free helpers for CareerEngine's local desktop launcher."""
import contextlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile


class WorkerBusy(RuntimeError):
    """A local worker already owns this database."""


@contextlib.contextmanager
def worker_lock(db_path):
    """OS-backed lock; automatically released even after a process crash."""
    path = Path(str(Path(db_path).resolve()) + ".telegram.lock")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a+b") as handle:
        if handle.tell() == 0:
            handle.write(b"0")
            handle.flush()
        handle.seek(0)
        if os.name == "nt":
            import msvcrt
            try:
                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            except OSError:
                raise WorkerBusy("Telegram worker already running for this database") from None
        else:
            import fcntl
            try:
                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                raise WorkerBusy("Telegram worker already running for this database") from None
        try:
            yield
        finally:
            handle.seek(0)
            if os.name == "nt":
                msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(handle, fcntl.LOCK_UN)


def validate_credentials(token, owner):
    token = token.strip()
    owner = str(owner).strip()
    if not re.fullmatch(r"[0-9]+:[A-Za-z0-9_-]+", token):
        raise ValueError("Invalid Telegram bot token")
    if not owner.isascii() or not owner.isdecimal() or int(owner) <= 0:
        raise ValueError("Invalid Telegram owner ID")
    return token, str(int(owner))


def atomic_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=".career-", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as output:
            json.dump(data, output, ensure_ascii=False, indent=2)
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def _windows_dpapi(value, decrypt=False):
    """Current-user DPAPI; plaintext is passed on stdin, not command line."""
    if os.name != "nt":
        raise RuntimeError("Credential storage is available only on Windows")
    script = (
        "$ErrorActionPreference='Stop'; Add-Type -AssemblyName System.Security;"
        "$s=[Console]::In.ReadToEnd();"
    )
    if decrypt:
        script += (
            "$b=[System.Security.Cryptography.ProtectedData]::Unprotect("
            "[Convert]::FromBase64String($s),$null,'CurrentUser');"
            "[Console]::Write([Text.Encoding]::UTF8.GetString($b))"
        )
    else:
        script += (
            "$b=[System.Security.Cryptography.ProtectedData]::Protect("
            "[Text.Encoding]::UTF8.GetBytes($s),$null,'CurrentUser');"
            "[Console]::Write([Convert]::ToBase64String($b))"
        )
    try:
        result = subprocess.run(
            ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", script],
            input=value, encoding="utf-8", capture_output=True, timeout=15,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0), check=True,
        )
        return result.stdout.strip()
    except (OSError, subprocess.SubprocessError, UnicodeError):
        raise RuntimeError("Windows credential storage unavailable") from None


def load_credentials(private, env=None):
    """Prefer current environment, otherwise read Windows-user encrypted config."""
    env = os.environ if env is None else env
    token, owner = env.get("CAREERENGINE_TELEGRAM_TOKEN"), env.get("CAREERENGINE_TELEGRAM_OWNER")
    if token and owner:
        return validate_credentials(token, owner)
    path = Path(private) / "telegram.credentials.json"
    if not path.exists():
        return None
    data = json.loads(path.read_text(encoding="utf-8"))
    return validate_credentials(_windows_dpapi(data["encrypted_token"], decrypt=True), data["owner"])


def save_credentials(private, token, owner):
    token, owner = validate_credentials(token, owner)
    atomic_json(Path(private) / "telegram.credentials.json", {
        "encrypted_token": _windows_dpapi(token), "owner": owner,
    })


def run_search(root, private_mode=False):
    """Fetch only public boards; optionally prepare private review-only drafts."""
    root = Path(root)
    private = root / "private"
    def read(path):
        return json.loads(path.read_text(encoding="utf-8-sig"))
    boards = read(root / "config" / "boards.json")
    if private_mode:
        from run_pipeline import run
        inputs = {name: private / filename for name, filename in (
            ("profile", "career_profile.json"), ("policy", "career_policy.json"),
            ("history", "application_history.json"),
        )}
        missing = [path.name for path in inputs.values() if not path.is_file()]
        if missing:
            raise FileNotFoundError(", ".join(missing))
        result = run(boards, **{name: read(path) for name, path in inputs.items()})
        count = result["discovered_count"]
        output = private / "application-drafts.json"
    else:
        from job_discovery import discover
        result = discover(boards)
        count = len(result["jobs"])
        output = private / "public-jobs.json"
    atomic_json(output, result)
    return count, len(result["errors"]), output
