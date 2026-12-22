import unittest
from application_history import merge, report

class HistoryTests(unittest.TestCase):
    def record(self, events):
        return dict(id="synthetic-1", employer="Example", role="Engineer", status="unknown", events=[dict(type=t,date=f"2026-01-{i+1:02d}T00:00:00Z",evidenceRef=str(i)) for i,t in enumerate(events)])
    def test_duplicates(self):
        r=self.record(["submitted","rejected"])
        self.assertEqual(len(merge([r,r])),1)
        self.assertEqual(len(merge([r,r])[0]["events"]),2)
    def test_screening_not_human(self):
        self.assertEqual(report(merge([self.record(["submitted","screening_invited"])]))["interview_conversion"],0)
    def test_human_interview(self):
        self.assertEqual(report(merge([self.record(["submitted","human_interview_invited","rejected"])]))["interview_conversion"],1)
    def test_unknown_denominator(self):
        self.assertIsNone(report(merge([self.record(["rejected"])]))["interview_conversion"])
