import json
import urllib.request
from telegram_control import handle_callback, approval_keyboard

class TelegramTransport:
    def __init__(self, token, owner_id):
        if not token or type(owner_id) is not int or owner_id <= 0:
            raise ValueError("Telegram credentials required")
        self.token, self.owner_id = token, owner_id

    def call(self, method, payload):
        request = urllib.request.Request(
            "https://api.telegram.org/bot" + self.token + "/" + method,
            data=json.dumps(payload).encode(),
            headers={"Content-Type":"application/json"})
        try:
            with urllib.request.urlopen(request, timeout=40) as response:
                result = json.load(response)
        except Exception:
            raise RuntimeError("Telegram transport failed") from None
        if not result.get("ok"):
            raise RuntimeError("Telegram API rejected request")
        return result["result"]

    def notify(self, message, task_id=None):
        payload = {"chat_id":self.owner_id,"text":message}
        if task_id is not None:
            payload["reply_markup"] = approval_keyboard(task_id)
        return self.call("sendMessage",payload)

    def poll_once(self, queue, offset=None):
        payload = {"timeout":25,"allowed_updates":["callback_query"]}
        if offset is not None:
            payload["offset"] = offset
        for update in self.call("getUpdates",payload):
            callback = update.get("callback_query")
            if callback:
                result = handle_callback(queue,callback,self.owner_id)
                self.call("answerCallbackQuery",{"callback_query_id":callback["id"],
                    "text":"Решение сохранено" if result["ok"] else "Действие недоступно"})
            offset = update["update_id"] + 1
        return offset
