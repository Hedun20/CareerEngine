import json
from response_monitor import alert

def ingest(memory, message, application_id=None, provider="gmail"):
    db = memory.db
    db.execute("""CREATE TABLE IF NOT EXISTS inbox (
        provider TEXT NOT NULL, message_id TEXT NOT NULL,
        payload TEXT NOT NULL, application_id TEXT,
        priority TEXT NOT NULL, status TEXT NOT NULL,
        PRIMARY KEY(provider,message_id))""")
    existing = db.execute("SELECT 1 FROM inbox WHERE provider=? AND message_id=?",
                          (provider,message["id"])).fetchone()
    if existing:
        return False
    result = alert(memory,message,application_id)
    with db:
        cursor = db.execute("INSERT INTO inbox VALUES (?,?,?,?,?,?) ON CONFLICT DO NOTHING",
            (provider,message["id"],json.dumps(message,ensure_ascii=False),application_id,
             result["priority"],result["status"]))
        if cursor.rowcount and application_id is not None:
            db.execute("INSERT INTO messages VALUES (?,?,?,?,?,?) ON CONFLICT DO NOTHING",
                (provider,message["id"],application_id,"incoming",message["timestamp"],
                 json.dumps(message,ensure_ascii=False)))
    return cursor.rowcount == 1

def pending_review(memory):
    return [dict(provider=p,message_id=m,application_id=a,priority=r,status=s)
            for p,m,a,r,s in memory.db.execute(
                "SELECT provider,message_id,application_id,priority,status FROM inbox WHERE priority != 'archive'")]
