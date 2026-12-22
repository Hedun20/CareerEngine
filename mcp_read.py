"""Read-only, bounded access to CareerEngine's private working data."""
import json
from pathlib import Path
import sqlite3
from contextlib import contextmanager


def page(offset, limit):
    if not 0 <= offset or not 1 <= limit <= 50:
        raise ValueError("offset must be nonnegative and limit must be 1–50")
    return offset, limit


@contextmanager
def database(path):
    path = Path(path).resolve()
    if not path.is_file():
        yield None
        return
    connection = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True, timeout=5)
    try:
        connection.execute("PRAGMA query_only=ON")
        yield connection
    finally:
        connection.close()


def has_table(db, name):
    return db is not None and db.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (name,)
    ).fetchone() is not None


def read_json(path):
    if not path.is_file():
        return None
    return json.loads(path.read_text(encoding="utf-8-sig"))


class CareerReader:
    def __init__(self, private, db_path=None):
        self.private = Path(private)
        self.db_path = Path(db_path) if db_path else self.private / "career.db"

    def status(self):
        with database(self.db_path) as db:
            tasks = dict(db.execute("SELECT state, COUNT(*) FROM tasks GROUP BY state")) if has_table(db, "tasks") else {}
            applications = db.execute("SELECT COUNT(*) FROM applications").fetchone()[0] if has_table(db, "applications") else 0
        return {
            "service": "CareerEngine", "connected": True, "mode": "read_only",
            "database_exists": self.db_path.is_file(), "task_states": tasks,
            "applications": applications,
            "public_jobs_available": (self.private / "public-jobs.json").is_file(),
            "drafts_available": (self.private / "application-drafts.json").is_file(),
            "profile_available": (self.private / "career_profile.json").is_file(),
            "policy_available": (self.private / "career_policy.json").is_file(),
            "history_available": (self.private / "application_history.json").is_file(),
        }

    def list_tasks(self, offset=0, limit=20):
        page(offset, limit)
        with database(self.db_path) as db:
            if not has_table(db, "tasks"):
                return []
            rows = db.execute("SELECT id,state,expires FROM tasks ORDER BY rowid DESC LIMIT ? OFFSET ?", (limit, offset))
            return [dict(id=i, state=s, expires=e) for i,s,e in rows]

    def task(self, task_id):
        with database(self.db_path) as db:
            row = db.execute("SELECT id,payload,state,expires,evidence FROM tasks WHERE id=?", (task_id,)).fetchone() if has_table(db, "tasks") else None
            if row is None:
                raise KeyError("Task not found")
            return dict(id=row[0], payload=json.loads(row[1]), state=row[2], expires=row[3], evidence=row[4])

    def list_applications(self, offset=0, limit=20):
        page(offset, limit)
        with database(self.db_path) as db:
            if not has_table(db, "applications"):
                return []
            rows = db.execute("SELECT id,snapshot FROM applications ORDER BY rowid DESC LIMIT ? OFFSET ?", (limit, offset))
            result = []
            for identifier, raw in rows:
                snapshot = json.loads(raw)
                result.append({"application_id": identifier, **{k: snapshot.get(k) for k in ("employer", "role", "jobUrl", "status")}})
            return result

    def dossier(self, application_id):
        with database(self.db_path) as db:
            row = db.execute("SELECT snapshot FROM applications WHERE id=?", (application_id,)).fetchone() if has_table(db, "applications") else None
            if row is None:
                raise KeyError("Application not found")
            messages = db.execute("SELECT provider,message_id,direction,timestamp,payload FROM messages WHERE application_id=? ORDER BY timestamp,rowid", (application_id,)).fetchall() if has_table(db, "messages") else []
            return {"application_id":application_id, "snapshot":json.loads(row[0]),
                    "messages":[dict(provider=p,message_id=m,direction=d,timestamp=t,payload=json.loads(v)) for p,m,d,t,v in messages]}

    def list_jobs(self, offset=0, limit=20):
        page(offset, limit)
        data = read_json(self.private / "public-jobs.json")
        if data is None:
            return {"available":False, "jobs":[], "total":0}
        jobs = data["jobs"]
        keys = ("id", "employer", "role", "jobUrl", "location", "source", "mentioned_skills")
        return {"available":True, "total":len(jobs), "source_errors":len(data.get("errors", [])),
                "jobs":[{k:job.get(k) for k in keys} for job in jobs[offset:offset+limit]]}

    def job(self, job_id):
        data = read_json(self.private / "public-jobs.json")
        for job in (data or {}).get("jobs", []):
            if job["id"] == job_id:
                return job
        raise KeyError("Job not found")

    def list_drafts(self, offset=0, limit=20):
        page(offset, limit)
        data = read_json(self.private / "application-drafts.json")
        if data is None:
            return {"available":False, "total":0, "drafts":[]}
        drafts = data["packets"]
        keys = ("id", "jobUrl", "eligibility", "match_ratio", "mention_match_ratio", "status", "requires_review")
        return {"available":True,"total":len(drafts),
                "drafts":[{k:d.get(k) for k in keys} for d in drafts[offset:offset+limit]]}

    def draft(self, draft_id):
        data = read_json(self.private / "application-drafts.json")
        for draft in (data or {}).get("packets", []):
            if draft["id"] == draft_id:
                return draft
        raise KeyError("Draft not found")
