import unittest
from resume_generator import render

class ResumeTests(unittest.TestCase):
    def test_verified_only(self):
        p=dict(name="Example",headline="Engineer",experience=[dict(role="Engineer",company="Example",start="2020",achievements=[dict(text="Verified fact",verified=True),dict(text="Unsupported claim",verified=False)])])
        self.assertIn("Verified fact",render(p))
        self.assertNotIn("Unsupported claim",render(p))
    def test_focus_order(self):
        p=dict(name="Example",headline="Engineer",experience=[dict(role="Engineer",company="Example",start="2020",achievements=[dict(text="Frontend",verified=True,tags=["ui"]),dict(text="Backend",verified=True,tags=["api"])])])
        s=render(p,["api"])
        self.assertLess(s.index("Backend"),s.index("Frontend"))
