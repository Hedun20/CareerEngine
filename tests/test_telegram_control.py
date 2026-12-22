import unittest
from task_queue import TaskQueue
from telegram_control import handle_callback, approval_keyboard

class TelegramTests(unittest.TestCase):
    def setUp(self):
        self.q=TaskQueue(":memory:")
        self.addCleanup(self.q.close)
        self.id=self.q.enqueue("job",{"action":"submit"})
    def callback(self, action, sender=42):
        return handle_callback(self.q,{"from":{"id":sender},"data":action+":"+self.id},42)
    def test_owner(self):
        self.assertFalse(self.callback("approve",43)["ok"])
        self.assertEqual(self.q.status(self.id)["state"],"pending")
        self.assertTrue(self.callback("approve")["ok"])
        self.assertFalse(self.callback("approve")["ok"])
    def test_reject(self):
        self.assertTrue(self.callback("reject")["ok"])
        self.assertFalse(self.callback("approve")["ok"])
        self.assertFalse(self.q.claim(self.id))
    def test_keyboard(self):
        self.assertEqual(approval_keyboard(self.id)["inline_keyboard"][0][0]["callback_data"],"approve:"+self.id)
