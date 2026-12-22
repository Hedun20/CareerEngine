import unittest
from employer_memory import EmployerMemory
from inbox_ingest import ingest,pending_review

class InboxTests(unittest.TestCase):
    def setUp(self):
        self.memory=EmployerMemory(":memory:")
        self.addCleanup(self.memory.close)
        self.message={"id":"m1","subject":"Interview","body":"Please schedule a call","timestamp":"2026-12-22T12:00:00Z"}
    def test_unmatched_dedup(self):
        self.assertTrue(ingest(self.memory,self.message))
        self.assertFalse(ingest(self.memory,self.message))
        self.assertIsNone(pending_review(self.memory)[0]["application_id"])
    def test_matched(self):
        self.memory.record_application("a1",{"role":"Engineer"})
        self.assertTrue(ingest(self.memory,self.message,"a1"))
        self.assertEqual(self.memory.briefing("a1")["messages"][0]["message_id"],"m1")
