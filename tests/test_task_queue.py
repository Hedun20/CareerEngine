import unittest
from task_queue import TaskQueue

class QueueTests(unittest.TestCase):
    def setUp(self):
        self.q=TaskQueue(":memory:")
        self.addCleanup(self.q.close)
        self.id=self.q.enqueue("job1",{"action":"submit"})
    def test_gate(self):
        self.assertFalse(self.q.claim(self.id))
        self.assertTrue(self.q.approve(self.id))
        self.assertFalse(self.q.approve(self.id))
        self.assertTrue(self.q.claim(self.id))
        self.assertFalse(self.q.claim(self.id))
    def test_dedup(self):
        self.assertEqual(self.id,self.q.enqueue("job1",{}))
    def test_evidence(self):
        self.q.approve(self.id)
        self.q.claim(self.id)
        with self.assertRaises(ValueError):
            self.q.complete(self.id,"")
        self.assertTrue(self.q.complete(self.id,"confirmation reference"))
        self.assertFalse(self.q.complete(self.id,"duplicate"))
    def test_uncertain(self):
        self.q.approve(self.id)
        self.q.claim(self.id)
        self.assertTrue(self.q.uncertain(self.id))
        self.assertFalse(self.q.claim(self.id))
