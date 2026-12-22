"""Import normalized application records and calculate observed outcomes."""
import json
import sys
from collections import Counter

def merge(records):
    result = {}
    for record in records:
        key = record["id"]
        if key not in result:
            result[key] = dict(record, events=[])
        current = result[key]
        if (current["employer"], current["role"]) != (record["employer"], record["role"]):
            raise ValueError("Conflicting application identity: " + key)
        for event in record["events"]:
            if event not in current["events"]:
                current["events"].append(event)
        current["events"].sort(key=lambda e: e["date"])
        if current["events"]:
            latest = current["events"][-1]
            current["status"] = latest["type"]
    return list(result.values())

def report(records):
    statuses = Counter(r["status"] for r in records)
    submitted = [r for r in records if any(e["type"] == "submitted" for e in r["events"])]
    interviews = [r for r in submitted if any(e["type"] in ("human_interview_invited", "human_interview_completed") for e in r["events"])]
    reasons = Counter((r.get("rejectionReason") or {}).get("category", "unknown") for r in records if r["status"] == "rejected")
    return {"applications": len(records), "statuses": dict(statuses), "confirmed_submissions": len(submitted), "human_interviews": len(interviews), "interview_conversion": len(interviews)/len(submitted) if submitted else None, "rejection_categories": dict(reasons)}

if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        print(json.dumps(report(merge(json.load(f))), indent=2))
