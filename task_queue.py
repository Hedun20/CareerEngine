import sqlite3
import json
import time
import uuid

class TaskQueue:
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.execute("""CREATE TABLE IF NOT EXISTS tasks (
            id TEXT PRIMARY KEY, dedup TEXT UNIQUE NOT NULL, payload TEXT NOT NULL,
            state TEXT NOT NULL, expires REAL NOT NULL, evidence TEXT
        )""")
    def enqueue(self, dedup, payload, ttl=86400):
        if ttl <= 0:
            raise ValueError("Invalid expiration")
        with self.db:
            self.db.execute("INSERT INTO tasks VALUES (?,?,?,?,?,NULL) ON CONFLICT(dedup) DO NOTHING",
                            (uuid.uuid4().hex,dedup,json.dumps(payload),"pending",time.time()+ttl))
            return self.db.execute("SELECT id FROM tasks WHERE dedup=?",(dedup,)).fetchone()[0]
    def approve(self, task_id):
        return self._transition(task_id,"pending","approved",True)
    def claim(self, task_id):
        return self._transition(task_id,"approved","executing",True)
    def _transition(self, task_id, old, new, check_expiry):
        with self.db:
            cursor = self.db.execute("UPDATE tasks SET state=? WHERE id=? AND state=? AND (?=0 OR expires>?)",
                                     (new,task_id,old,int(check_expiry),time.time()))
            return cursor.rowcount == 1
    def complete(self, task_id, evidence):
        if not isinstance(evidence,str) or not evidence.strip():
            raise ValueError("Confirmation evidence required")
        with self.db:
            return self.db.execute("UPDATE tasks SET state='completed',evidence=? WHERE id=? AND state='executing'",
                                   (evidence,task_id)).rowcount == 1
    def uncertain(self, task_id):
        return self._transition(task_id,"executing","needs_reconciliation",False)
    def status(self, task_id):
        row = self.db.execute("SELECT id,payload,state,expires,evidence FROM tasks WHERE id=?", (task_id,)).fetchone()
        if row is None:
            raise KeyError(task_id)
        return dict(id=row[0],payload=json.loads(row[1]),state=row[2],expires=row[3],evidence=row[4])
    def reject(self, task_id):
        return self._transition(task_id,"pending","rejected",True)
    def close(self):
        self.db.close()
