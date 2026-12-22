"""Telegram callback adapter; transport and webhook authentication are separate."""
import re

def handle_callback(queue, callback, owner_id):
    sender = callback.get("from", {}).get("id")
    if type(owner_id) is not int or type(sender) is not int or sender != owner_id:
        return {"ok":False,"reason":"unauthorized"}
    data = callback.get("data")
    match = re.fullmatch(r"(approve|reject):([0-9a-f]{32})", data) if isinstance(data,str) else None
    if not match:
        return {"ok":False,"reason":"invalid_action"}
    action, task_id = match.groups()
    changed = queue.approve(task_id) if action == "approve" else queue.reject(task_id)
    return {"ok":changed,"task_id":task_id,"reason":"recorded" if changed else "stale_or_missing"}

def approval_keyboard(task_id):
    if not re.fullmatch(r"[0-9a-f]{32}",task_id):
        raise ValueError("Invalid task ID")
    return {"inline_keyboard":[[
        {"text":"Отправить","callback_data":"approve:"+task_id},
        {"text":"Пропустить","callback_data":"reject:"+task_id}
    ]]}
