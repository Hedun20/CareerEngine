import unittest
from unittest.mock import Mock
from browser_executor import prepare_form

class BrowserTests(unittest.TestCase):
    def setUp(self):
        self.page=Mock()
        self.page.url="https://example.com/apply"
        self.page.locator.return_value.count.return_value=1
    def test_prepare(self):
        result=prepare_form(self.page,self.page.url,["https://example.com"],{"#name":"Test"})
        self.assertFalse(result["submitted"])
        self.page.locator.return_value.fill.assert_called_once_with("Test")
    def test_unapproved(self):
        with self.assertRaises(PermissionError):
            prepare_form(self.page,"https://other.example",["https://example.com"],{})
        self.page.goto.assert_not_called()
    def test_redirect(self):
        self.page.url="https://other.example"
        with self.assertRaises(PermissionError):
            prepare_form(self.page,"https://example.com",["https://example.com"],{"#name":"Test"})
        self.page.locator.assert_not_called()
    def test_ambiguous(self):
        self.page.locator.return_value.count.return_value=2
        with self.assertRaises(ValueError):
            prepare_form(self.page,self.page.url,["https://example.com"],{"#name":"Test"})
        self.page.locator.return_value.fill.assert_not_called()
