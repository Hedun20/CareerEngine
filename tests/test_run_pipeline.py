import unittest
from unittest.mock import patch
from run_pipeline import run

class PipelineRunTests(unittest.TestCase):
    @patch("run_pipeline.prepare")
    @patch("run_pipeline.discover")
    def test_run(self, discover, prepare):
        discover.return_value = {"jobs": [{"id": "a"}], "errors": [{"error": "offline"}]}
        prepare.return_value = [
            {"eligibility": {"status": "review"}, "match_ratio": 1},
            {"eligibility": {"status": "eligible"}, "match_ratio": 0.5},
        ]
        result = run([], {}, {}, [])
        self.assertEqual(result["discovered_count"], 1)
        self.assertEqual(result["eligible_count"], 1)
        self.assertEqual(result["review_count"], 1)
        self.assertEqual(result["packets"][0]["eligibility"]["status"], "eligible")
        self.assertEqual(len(result["errors"]), 1)
        prepare.assert_called_once_with([{"id": "a"}], {}, {}, [])
