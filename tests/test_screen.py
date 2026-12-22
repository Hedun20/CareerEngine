import unittest
from career_engine import screen

class ScreeningTests(unittest.TestCase):
    def setUp(self):
        self.policy = {"employment": {"duration_months": 12, "compensation_eur": 55000}, "contract": {"duration_months": 6, "compensation_eur": 45}}
        self.job = dict(kind="employment", permanent=True, compensation_eur=70000, compensation_basis="annual_gross", eligible_location=True, work_authorization=True, language_compatible=True, work_mode_compatible=True)
    def test_eligible(self):
        self.assertEqual(screen(self.job, self.policy)["status"], "eligible")
    def test_location(self):
        self.assertEqual(screen(dict(self.job, eligible_location=False), self.policy)["status"], "reject")
    def test_unknown(self):
        self.assertEqual(screen(dict(self.job, compensation_eur=None), self.policy)["status"], "review")
    def test_salary(self):
        self.assertEqual(screen(dict(self.job, compensation_eur=40000), self.policy)["status"], "reject")
    def test_wrong_basis(self):
        self.assertEqual(screen(dict(self.job, compensation_eur=4000, compensation_basis="monthly"), self.policy)["status"], "review")
    def test_short_contract(self):
        job = dict(self.job, kind="contract", permanent=False, duration_months=3, compensation_eur=70, compensation_basis="hourly")
        self.assertEqual(screen(job, self.policy)["status"], "reject")

if __name__ == "__main__":
    unittest.main()
