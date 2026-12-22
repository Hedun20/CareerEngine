import unittest
from employer_memory import EmployerMemory
from response_monitor import alert

class ResponseMonitorTests(unittest.TestCase):
    def setUp(self):
        self.memory = EmployerMemory(":memory:")
        self.addCleanup(self.memory.close)
        self.memory.record_application("a", {"role":"Engineer","submitted_cv":"original"})
    def test_interview(self):
        result = alert(self.memory, {"id":"1","body":"We would like to schedule an interview."}, "a")
        self.assertEqual(result["status"],"possible_human_interview")
        self.assertEqual(result["dossier"]["snapshot"]["submitted_cv"],"original")
        self.assertEqual(result["delivery_status"],"not_delivered")
    def test_screening(self):
        result = alert(self.memory, {"id":"2","body":"Complete your video interview."})
        self.assertEqual(result["status"],"screening_invited")
        self.assertTrue(result["requires_match_review"])
    def test_offer(self):
        result = alert(self.memory, {"id":"3","body":"We are pleased to offer you the role."})
        self.assertEqual(result["priority"],"urgent")
    def test_rejection(self):
        result = alert(self.memory, {"id":"4","body":"We regret to inform you that we cannot schedule an interview."})
        self.assertEqual(result["status"],"rejected")
