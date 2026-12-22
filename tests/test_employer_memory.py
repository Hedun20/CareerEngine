import unittest
from employer_memory import EmployerMemory

class MemoryTests(unittest.TestCase):
    def setUp(self):
        self.memory = EmployerMemory(":memory:")
        self.addCleanup(self.memory.close)
        self.memory.record_application("a", {"role":"Engineer","submitted_cv":"exact CV"})
    def test_briefing(self):
        self.memory.record_message("a","email","1","outgoing","2026-01-01",{"body":"Original letter"})
        self.memory.record_message("a","email","2","incoming","2026-01-02",{"body":"Interview?"})
        result = self.memory.briefing("a")
        self.assertEqual(result["snapshot"]["submitted_cv"],"exact CV")
        self.assertEqual([m["direction"] for m in result["messages"]],["outgoing","incoming"])
    def test_duplicate(self):
        args = ("a","email","1","incoming","2026-01-02",{"body":"Hello"})
        self.assertTrue(self.memory.record_message(*args))
        self.assertFalse(self.memory.record_message(*args))
        self.assertEqual(len(self.memory.briefing("a")["messages"]),1)
