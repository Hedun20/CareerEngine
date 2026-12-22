import unittest
from job_requirements import extract

class RequirementsTests(unittest.TestCase):
    def test_html(self):
        self.assertEqual(extract("<p>React and TypeScript</p>"), ["React", "TypeScript"])
    def test_boundaries(self):
        self.assertNotIn("Java", extract("JavaScript"))
    def test_empty(self):
        self.assertEqual(extract(None), [])
    def test_go_not_verb(self):
        self.assertNotIn("Go", extract("Go to our website"))
