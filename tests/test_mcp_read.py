import json
from contextlib import closing
import sqlite3
import tempfile
import unittest
from pathlib import Path
from mcp_read import CareerReader, database


class ReaderTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.reader = CareerReader(self.root)

    def test_missing_database_no_creation(self):
        self.assertFalse(self.reader.status()["database_exists"])
        self.assertEqual(self.reader.list_tasks(), [])
        self.assertFalse((self.root / "career.db").exists())

    def test_reads_existing_tasks_and_cannot_write(self):
        path = self.root / "career.db"
        with closing(sqlite3.connect(path)) as db, db:
            db.execute("CREATE TABLE tasks(id,payload,state,expires,evidence)")
            db.execute("INSERT INTO tasks VALUES ('id','{}','pending',123,NULL)")
        self.assertEqual(self.reader.status()["task_states"], {"pending":1})
        self.assertEqual(self.reader.list_tasks()[0]["id"], "id")
        self.assertEqual(self.reader.task("id")["state"], "pending")
        with database(path) as db:
            with self.assertRaises(sqlite3.OperationalError):
                db.execute("DELETE FROM tasks")
        self.assertEqual(self.reader.task("id")["state"], "pending")

    def test_public_job_page_and_exact_lookup(self):
        jobs = [{"id":"a","role":"Engineer","description":"Example"}, {"id":"b"}]
        (self.root / "public-jobs.json").write_text(json.dumps({"jobs":jobs,"errors":[]}))
        self.assertEqual(self.reader.list_jobs(1,1)["jobs"][0]["id"], "b")
        self.assertEqual(self.reader.job("a")["description"], "Example")
        with self.assertRaises(ValueError):
            self.reader.list_jobs(0,51)
        with self.assertRaises(KeyError):
            self.reader.job("../telegram.credentials.json")

    def test_dossier(self):
        with closing(sqlite3.connect(self.root / "career.db")) as db, db:
            db.execute("CREATE TABLE applications(id,snapshot)")
            db.execute("CREATE TABLE messages(provider,message_id,direction,timestamp,payload,application_id)")
            db.execute("INSERT INTO applications VALUES ('a','{}')")
            db.execute("INSERT INTO messages VALUES ('gmail','m','incoming','2026','{}','a')")
        self.assertEqual(self.reader.list_applications()[0]["application_id"], "a")
        self.assertEqual(self.reader.dossier("a")["messages"][0]["message_id"], "m")
