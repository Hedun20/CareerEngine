import unittest
from unittest.mock import patch
from telegram_transport import TelegramTransport
from task_queue import TaskQueue

class TransportTests(unittest.TestCase):
    def test_notify(self):
        t=TelegramTransport("synthetic",42)
        with patch.object(t,"call",return_value={}) as call:
            t.notify("Review","a"*32)
            method,payload=call.call_args.args
            self.assertEqual(method,"sendMessage")
            self.assertEqual(payload["chat_id"],42)
            self.assertIn("reply_markup",payload)
    def test_poll(self):
        q=TaskQueue(":memory:")
        self.addCleanup(q.close)
        task=q.enqueue("job",{})
        t=TelegramTransport("synthetic",42)
        update={"update_id":7,"callback_query":{"id":"cb","from":{"id":42},"data":"approve:"+task}}
        with patch.object(t,"call",side_effect=[[update],True]):
            self.assertEqual(t.poll_once(q),8)
        self.assertEqual(q.status(task)["state"],"approved")
