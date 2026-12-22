import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from desktop_runtime import (WorkerBusy, worker_lock, validate_credentials, atomic_json,
                             load_credentials, save_credentials, run_search)


class RuntimeTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def test_worker_lock_releases_and_prevents_second_worker(self):
        db = self.root / "private" / "career.db"
        with worker_lock(db):
            with self.assertRaises(WorkerBusy):
                with worker_lock(db):
                    self.fail("Duplicate lock acquired")
        with worker_lock(db):
            pass

    def test_environment_credentials(self):
        self.assertIsNone(load_credentials(self.root, {}))
        self.assertEqual(load_credentials(self.root, {
            "CAREERENGINE_TELEGRAM_TOKEN": "123:synthetic",
            "CAREERENGINE_TELEGRAM_OWNER": "42",
        }), ("123:synthetic", "42"))

    def test_invalid_credentials(self):
        for token, owner in [("", "42"), ("123:synthetic", "-1"), ("123:synthetic", "abc")]:
            with self.assertRaises(ValueError):
                validate_credentials(token, owner)

    def test_saved_credentials_never_contain_plain_token(self):
        with patch("desktop_runtime._windows_dpapi", return_value="encrypted"):
            save_credentials(self.root, "123:synthetic", "42")
        contents = (self.root / "telegram.credentials.json").read_text()
        self.assertNotIn("123:synthetic", contents)
        with patch("desktop_runtime._windows_dpapi", return_value="123:synthetic"):
            self.assertEqual(load_credentials(self.root, {}), ("123:synthetic", "42"))

    @unittest.skipUnless(os.name == "nt", "Windows DPAPI integration")
    def test_real_windows_credentials_roundtrip(self):
        save_credentials(self.root, "123:synthetic", "42")
        self.assertNotIn("123:synthetic", (self.root / "telegram.credentials.json").read_text())
        self.assertEqual(load_credentials(self.root, {}), ("123:synthetic", "42"))

    def test_atomic_json(self):
        dest = self.root / "private" / "result.json"
        atomic_json(dest, {"version": 1})
        atomic_json(dest, {"version": 2})
        self.assertEqual(json.loads(dest.read_text()), {"version": 2})
        self.assertEqual([dest], list(dest.parent.iterdir()))

    def test_public_search_stores_private_result(self):
        atomic_json(self.root / "config" / "boards.json", [])
        with patch("job_discovery.discover", return_value={"jobs": [{"id": "test"}], "errors": []}):
            count, errors, path = run_search(self.root)
        self.assertEqual((count, errors), (1, 0))
        self.assertEqual(path, self.root / "private" / "public-jobs.json")
        self.assertEqual(json.loads(path.read_text())["jobs"][0]["id"], "test")

    def test_private_drafts_stay_private(self):
        atomic_json(self.root / "config" / "boards.json", [])
        for filename, payload in (("career_profile.json", {}), ("career_policy.json", {}),
                                  ("application_history.json", [])):
            atomic_json(self.root / "private" / filename, payload)
        with patch("run_pipeline.run", return_value={"discovered_count": 2, "errors": [],
                    "packets": [{"status": "draft"}]}):
            count, errors, path = run_search(self.root, True)
        self.assertEqual((count, errors), (2, 0))
        self.assertEqual(path, self.root / "private" / "application-drafts.json")
        self.assertEqual(json.loads(path.read_text())["packets"][0]["status"], "draft")

    def test_drafts_fail_closed_without_private_inputs(self):
        atomic_json(self.root / "config" / "boards.json", [])
        with self.assertRaises(FileNotFoundError):
            run_search(self.root, True)
        self.assertFalse((self.root / "private" / "application-drafts.json").exists())


if __name__ == "__main__":
    unittest.main()
