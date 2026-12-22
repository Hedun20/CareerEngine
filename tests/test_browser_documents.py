import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock
from browser_executor import prepare_documents, prepare_selects

class DocumentTests(unittest.TestCase):
    def setUp(self):
        self.page=Mock()
        self.page.url="https://example.com/apply"
        self.page.locator.return_value.count.return_value=1
        self.allowed=["https://example.com"]
    def test_upload(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"cv.pdf"
            p.write_bytes(b"synthetic")
            result=prepare_documents(self.page,self.allowed,{"#cv":p},d)
            self.assertFalse(result["submitted"])
            self.page.locator.return_value.set_input_files.assert_called_once_with(str(p.resolve()))
    def test_outside(self):
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as other:
            p=Path(other)/"cv.pdf"
            p.touch()
            with self.assertRaises(PermissionError):
                prepare_documents(self.page,self.allowed,{"#cv":p},d)
            self.page.locator.assert_not_called()
    def test_select(self):
        prepare_selects(self.page,self.allowed,{"#country":"DE"})
        self.page.locator.return_value.select_option.assert_called_once_with(value="DE")
