import unittest
from unittest.mock import patch
from job_discovery import normalize, discover

class DiscoveryTests(unittest.TestCase):
    def test_greenhouse(self):
        rows=normalize("greenhouse","Example",{"jobs":[{"id":1,"title":"Engineer","absolute_url":"https://example.invalid/job/1","location":{"name":"Germany"}}]})
        self.assertEqual(rows[0]["role"],"Engineer")
        self.assertIsNone(rows[0]["compensation_eur"])
    def test_lever(self):
        rows=normalize("lever","Example",[{"id":"a","text":"Engineer","hostedUrl":"https://example.invalid/job/a","categories":{"location":"Remote"}}])
        self.assertEqual(rows[0]["location"],"Remote")
    @patch("job_discovery.fetch")
    def test_deduplicate(self, fetch):
        fetch.return_value={"jobs":[{"id":1,"title":"Engineer","absolute_url":"https://example.invalid/job/1"}]}
        board=dict(provider="greenhouse",employer="Example",token="example")
        self.assertEqual(len(discover([board,board])["jobs"]),1)
    @patch("job_discovery.fetch",side_effect=TimeoutError("timeout"))
    def test_failure(self, fetch):
        result=discover([dict(provider="lever",employer="Example",token="example")])
        self.assertEqual(len(result["errors"]),1)
