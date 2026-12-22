import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from install_tunnel_client import install, select_asset, RELEASE_API, RELEASE_PREFIX


class InstallerTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w") as archive:
            archive.writestr("nested/tunnel-client.exe", b"MZsynthetic")
            archive.writestr("../../unwanted.txt", b"never extracted")
        self.archive = buffer.getvalue()
        self.asset = {
            "name":"tunnel-client-v1.2.3-windows-amd64.zip",
            "browser_download_url":RELEASE_PREFIX + "v1.2.3/tunnel-client-v1.2.3-windows-amd64.zip",
            "digest":"sha256:" + hashlib.sha256(self.archive).hexdigest(),
            "size":len(self.archive),
        }
        self.release = {"tag_name":"v1.2.3", "assets":[self.asset]}

    def request(self, url):
        if url == RELEASE_API:
            return io.BytesIO(json.dumps(self.release).encode())
        self.assertEqual(url, self.asset["browser_download_url"])
        return io.BytesIO(self.archive)

    def test_verified_install_and_reuse(self):
        with patch("install_tunnel_client.request", side_effect=self.request) as req:
            exe = install(self.root, "amd64")
            self.assertEqual(exe.read_bytes(), b"MZsynthetic")
            self.assertEqual(req.call_count, 2)
            install(self.root, "amd64")
            self.assertEqual(req.call_count, 2)
            self.assertFalse((self.root.parent / "unwanted.txt").exists())

    def test_wrong_digest_prevents_install(self):
        self.asset["digest"] = "sha256:" + "0" * 64
        with patch("install_tunnel_client.request", side_effect=self.request):
            with self.assertRaises(ValueError):
                install(self.root, "amd64")
        self.assertFalse((self.root / "tunnel-client.exe").exists())

    def test_tampered_cached_executable_is_reinstalled(self):
        with patch("install_tunnel_client.request", side_effect=self.request) as req:
            exe = install(self.root, "amd64")
            exe.write_bytes(b"tampered")
            self.assertEqual(install(self.root, "amd64").read_bytes(), b"MZsynthetic")
            self.assertEqual(req.call_count, 4)

    def test_unknown_origin_and_missing_digest_rejected(self):
        self.asset["browser_download_url"] = "https://example.com/tunnel.zip"
        with self.assertRaises(ValueError):
            select_asset(self.release, "amd64")
        self.asset["digest"] = None
        with self.assertRaises(ValueError):
            select_asset(self.release, "amd64")


if __name__ == "__main__":
    unittest.main()
