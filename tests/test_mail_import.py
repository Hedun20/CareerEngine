import unittest
from mail_import import classify, triage

class MailTests(unittest.TestCase):
    def test_rejection_over_acknowledgement(self):
        r=classify(dict(id="1",body="Thank you for applying. We regret to inform you that we cannot proceed."))
        self.assertEqual(r["candidate_status"],"rejected")
    def test_ai_not_human(self):
        self.assertEqual(classify(dict(id="2",subject="Complete your AI interview"))["candidate_status"],"screening_invited")
    def test_unknown(self):
        self.assertEqual(classify(dict(id="3",subject="Hello"))["candidate_status"],"unknown")
    def test_duplicate(self):
        self.assertEqual(len(triage([dict(id="1"),dict(id="1")])),1)
