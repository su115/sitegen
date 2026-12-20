from unittest import TestCase
from unittest.mock import patch, Mock, PropertyMock , MagicMock
from sitegen.helpers.safe_path import SafePath

PATH = 'sitegen.helpers.safe_path'

class _FakeSafePath(SafePath):
    parent = None


class SafePathTest(TestCase):
    def setUp(self):
        self.p = _FakeSafePath('some_path/test.html')
        self.p.write_text = Mock()
        self.p.read_text = Mock()
        self.p.read_text.return_value = 'abcd1234'
        self.p.is_file = Mock()
        self.p.is_file.return_value = True

        self.p.parent = Mock()

    def test_not_changed(self):
        r = self.p.write_text_if_changed('abcd1234')

        self.assertFalse(r)
        self.p.write_text.assert_not_called()

    def test_changed(self):
        r = self.p.write_text_if_changed('abcd1235')
        
        self.assertTrue(r)
        self.p.write_text.assert_called_once_with('abcd1235',encoding='utf-8')

    def test_not_exists(self):
        self.p.is_file.return_value = False

        r = self.p.write_text_if_changed('abcd1234')
        
        self.assertTrue(r)
        self.p.write_text.assert_called_once_with('abcd1234',encoding='utf-8')




