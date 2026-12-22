"""Conservative triage of exported email records; no network or private uploads."""
import json
import re
import sys

RULES = [
    ("screening_completed", r"video interview (?:has been )?received|completed your video interview"),
    ("screening_invited", r"ai interview|complete your (?:video )?interview"),
    ("rejected", r"not (?:to |be able to )?(?:move forward|progress|shortlist)|unable to progress|decided to move forward with other candidates|regret to inform|not been able to shortlist|leider absagen"),
    ("acknowledged", r"(?:we(?:'ve| have) received|thank you for applying|successfully received your application|vielen dank für deine bewerbung)"),
    ("submitted", r"your application was sent to"),
]

def classify(message):
    body = message.get("body") or message.get("snippet") or ""
    text = message.get("subject", "") + "\n" + body
    matches = [status for status, pattern in RULES if re.search(pattern, text, re.I)]
    status = matches[0] if matches else "unknown"
    reason = None
    if status == "rejected" and re.search(r"right to work|work authorization|work permit", body, re.I):
        reason = "possible_work_authorization"
    return {"message_id": message["id"], "candidate_status": status,
            "candidate_reason": reason, "needs_review": True}

def triage(messages):
    seen = set()
    result = []
    for message in messages:
        if message["id"] not in seen:
            result.append(classify(message))
            seen.add(message["id"])
    return result

if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        print(json.dumps(triage(json.load(f)), indent=2))
