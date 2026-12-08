from unittest import TestCase
from unittest.mock import Mock
from sitegen.helpers.helper import filesize

PATH = 'sitegen.helpers.helper'


def create_files(is_file, size):
    f = Mock()
    f.is_file.return_value = is_file
    f.stat.return_value.st_size = size
    return f 
class FuncTest(TestCase):
    def test_not_directory(self):
        directory = Mock()
        directory.is_dir.return_value = False
        with self.assertRaises(ValueError):
            filesize(directory)

    def test_total_size(self):
        directory = Mock()
        directory.is_dir.return_value = True
        directory.rglob.return_value = [
create_files(False, 4),
create_files(True, 600),
create_files(True, 470),
create_files(True, 30),
] 
        result = filesize(directory)
        
        self.assertEqual(1100,result)
