"""Generate reviewable alerts; no external delivery or automatic replies."""
import re
from mail_import import classify

def alert(memory, message, application_id=None):
    text = (message.get("subject") or "") + "\n" + (message.get("body") or "")
    status = classify(message)["candidate_status"]
    if status == "unknown":
        if re.search(r"pleased to offer you|formal job offer|employment offer|wir möchten ihnen ein angebot", text, re.I):
            status = "possible_offer"
        elif re.search(r"schedule (?:a|an|your) (?:call|interview)|invite you (?:to|for) (?:a|an) interview|available for a (?:call|chat)|zum vorstellungsgespräch einladen", text, re.I):
            status = "possible_human_interview"
        elif re.search(r"could you (?:please )?(?:confirm|send|provide)|please (?:send|provide)|technical assessment|take.home assignment", text, re.I):
            status = "possible_action_required"
    priority = {"possible_offer":"urgent","possible_human_interview":"high",
                "possible_action_required":"high","screening_invited":"normal",
                "unknown":"review"}.get(status,"archive")
    dossier = memory.briefing(application_id) if application_id is not None else None
    return {"message_id":message["id"],"status":status,"priority":priority,
            "original_message":message,"dossier":dossier,
            "requires_match_review":dossier is None,"requires_review":True,
            "delivery_status":"not_delivered"}
