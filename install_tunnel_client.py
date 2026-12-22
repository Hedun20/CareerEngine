"""Install only the official Windows tunnel-client, verifying GitHub's SHA-256."""
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import platform
import re
import shutil
import tempfile
from urllib.request import Request, urlopen
import zipfile

from desktop_runtime import atomic_json

RELEASE_API = "https://api.github.com/repos/openai/tunnel-client/releases/latest"
RELEASE_PREFIX = "https://github.com/openai/tunnel-client/releases/download/"
MAX_ARCHIVE = 128 * 1024 * 1024
MAX_EXECUTABLE = 128 * 1024 * 1024


def digest(path):
    sha = hashlib.sha256()
    with path.open("rb") as stream:
        while chunk := stream.read(1024 * 1024):
            sha.update(chunk)
    return sha.hexdigest()


def select_asset(release, arch):
    if arch not in {"amd64", "arm64"}:
        raise ValueError("Unsupported Windows architecture")
    tag = release.get("tag_name", "")
    if not re.fullmatch(r"v\d+\.\d+\.\d+(?:[-.][A-Za-z0-9.-]+)?", tag):
        raise ValueError("Unexpected release tag")
    name = f"tunnel-client-{tag}-windows-{arch}.zip"
    matches = [a for a in release.get("assets", []) if a.get("name") == name]
    if len(matches) != 1:
        raise ValueError("Official Windows release asset not found")
    asset = matches[0]
    sha = asset.get("digest") or ""
    if not re.fullmatch(r"sha256:[0-9a-fA-F]{64}", sha):
        raise ValueError("Official release has no usable SHA-256 digest")
    if asset.get("browser_download_url") != RELEASE_PREFIX + tag + "/" + name:
        raise ValueError("Unexpected release download URL")
    size = asset.get("size")
    if type(size) is not int or not 1 <= size <= MAX_ARCHIVE:
        raise ValueError("Unexpected release archive size")
    return asset


def request(url):
    return urlopen(Request(url, headers={"User-Agent":"CareerEngine-Installer",
                                        "Accept":"application/vnd.github+json"}), timeout=60)


def download(asset, path):
    with request(asset["browser_download_url"]) as response, path.open("wb") as target:
        total = 0
        while chunk := response.read(1024 * 1024):
            total += len(chunk)
            if total > asset["size"] or total > MAX_ARCHIVE:
                raise ValueError("Release download exceeds declared size")
            target.write(chunk)
    if total != asset["size"] or digest(path) != asset["digest"][7:].lower():
        raise ValueError("Release download SHA-256 or size mismatch")


def extract_executable(archive, target):
    with zipfile.ZipFile(archive) as source:
        matches = [entry for entry in source.infolist()
                   if not entry.is_dir() and PurePosixPath(entry.filename).name == "tunnel-client.exe"]
        if len(matches) != 1 or not 1 <= matches[0].file_size <= MAX_EXECUTABLE:
            raise ValueError("Unexpected executable in archive")
        with source.open(matches[0]) as incoming, target.open("wb") as outgoing:
            if incoming.read(2) != b"MZ":
                raise ValueError("Not a Windows executable")
            outgoing.write(b"MZ")
            shutil.copyfileobj(incoming, outgoing, 1024 * 1024)


def installed_valid(exe, metadata, arch):
    try:
        info = json.loads(metadata.read_text(encoding="utf-8"))
        return (exe.is_file() and info["architecture"] == arch
                and digest(exe) == info["executable_sha256"])
    except (OSError, ValueError, KeyError, TypeError):
        return False


def install(target, arch):
    target = Path(target)
    target.mkdir(parents=True, exist_ok=True)
    exe = target / "tunnel-client.exe"
    metadata = target / "release.json"
    if installed_valid(exe, metadata, arch):
        return exe
    with request(RELEASE_API) as response:
        payload = response.read(8 * 1024 * 1024 + 1)
    if len(payload) > 8 * 1024 * 1024:
        raise ValueError("Unexpected release metadata size")
    release = json.loads(payload)
    asset = select_asset(release, arch)
    with tempfile.TemporaryDirectory(prefix="tunnel-install-", dir=target) as work:
        archive = Path(work) / "release.zip"
        candidate = Path(work) / exe.name
        download(asset, archive)
        extract_executable(archive, candidate)
        info = {"architecture":arch, "tag":release["tag_name"],
                "archive_sha256":asset["digest"][7:].lower(),
                "executable_sha256":digest(candidate)}
        os.replace(candidate, exe)
        atomic_json(metadata, info)
    return exe


def main():
    if os.name != "nt":
        raise SystemExit("Windows installer only")
    machine = platform.machine().lower()
    arch = {"amd64":"amd64", "x86_64":"amd64", "arm64":"arm64", "aarch64":"arm64"}.get(machine)
    if not arch:
        raise SystemExit("Unsupported Windows architecture")
    try:
        install(Path(__file__).resolve().parent / "private" / "mcp-tools", arch)
    except Exception as exc:
        # No credentials are involved in this operation.
        raise SystemExit("Official tunnel-client installation failed: " + str(exc)) from None
    print("Verified tunnel-client available.")


if __name__ == "__main__":
    main()
