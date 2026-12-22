"""Private application dossier ledger. Store database outside public artifacts."""
import sqlite3
import json

class EmployerMemory:
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.execute("PRAGMA foreign_keys=ON")
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS applications (
          id TEXT PRIMARY KEY, snapshot TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS messages (
          provider TEXT NOT NULL, message_id TEXT NOT NULL,
          application_id TEXT NOT NULL REFERENCES applications(id),
          direction TEXT NOT NULL CHECK(direction IN ('incoming','outgoing')),
          timestamp TEXT NOT NULL, payload TEXT NOT NULL,
          PRIMARY KEY(provider,message_id)
        );
        """)
    def record_application(self, application_id, snapshot):
        with self.db:
            self.db.execute("INSERT INTO applications VALUES (?,?)",
                            (application_id,json.dumps(snapshot,ensure_ascii=False)))
    def record_message(self, application_id, provider, message_id, direction, timestamp, payload):
        with self.db:
            cursor = self.db.execute(
                "INSERT INTO messages VALUES (?,?,?,?,?,?) ON CONFLICT(provider,message_id) DO NOTHING",
                (provider,message_id,application_id,direction,timestamp,json.dumps(payload,ensure_ascii=False)))
        return cursor.rowcount == 1
    def briefing(self, application_id):
        row = self.db.execute("SELECT snapshot FROM applications WHERE id=?", (application_id,)).fetchone()
        if row is None:
            raise KeyError(application_id)
        messages = self.db.execute(
            "SELECT provider,message_id,direction,timestamp,payload FROM messages WHERE application_id=? ORDER BY timestamp, rowid",
            (application_id,)).fetchall()
        return {"application_id":application_id,"snapshot":json.loads(row[0]),
                "messages":[dict(provider=p,message_id=m,direction=d,timestamp=t,payload=json.loads(v))
                            for p,m,d,t,v in messages]}
    def close(self):
        self.db.close()
