import unittest
from application_pipeline import prepare

class PipelineTests(unittest.TestCase):
    def test_pipeline(self):
        profile=dict(name="Example",headline="Engineer",skills=["React"],experience=[])
        policy=dict(employment=dict(duration_months=12,compensation_eur=60000))
        job=dict(id="1",role="Engineer",employer="Example",kind="employment",permanent=True,compensation_eur=70000,compensation_basis="annual_gross",eligible_location=True,work_authorization=True,language_compatible=True,work_mode_compatible=True,required_skills=["React","Go"])
        result=prepare([job,job],profile,policy,[])
        self.assertEqual(len(result),1)
        self.assertEqual(result[0]["match_ratio"],0.5)
        self.assertEqual(result[0]["unconfirmed_skills"],["Go"])
        self.assertTrue(result[0]["requires_review"])
        self.assertEqual(prepare([job],profile,policy,[{"id":"1"}]),[])
        self.assertEqual(prepare([dict(job,eligible_location=False)],profile,policy,[]),[])
