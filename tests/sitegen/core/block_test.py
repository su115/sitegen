from unittest import TestCase
from unittest.mock import patch, Mock
from sitegen.core.site import Block
from pathlib import Path
from parameterized import parameterized

PATH = 'sitegen.core.site'

class BlockSetupTest(TestCase):
    def test_setup(self):
        b = Block('test_template','test_block',['111'])
        self.assertEqual('test_template',b.template_name)
        self.assertEqual('test_block',b.block_name)
        self.assertEqual(['111'],b.inline_blocks)

        b.setup(Path('template_test_dir/test_block.j2'))
        self.assertEqual(Path('template_test_dir/test_block.j2'),b.template_j2_path) 
        self.assertEqual(Path('template_test_dir/test_block.css'),b.css_path) 
        self.assertEqual(Path('template_test_dir/test_block.js'),b.js_path) 
        self.assertEqual(Path('template_test_dir/test_block.example.json'),b.example_json_path) 
       

TEST_CASES = [
('j2_ok', 'content_j2', 'some data',False,True,False),
('j2_err', 'content_j2', 'some data',False,False,True),
('json_ok', 'content_example_json', 'some data',False,True,False),
('json_err', 'content_example_json', 'some data',False,False,True),

('js_f_exists', 'content_js', 'some data',False,True,False),
('js_f_not_exists', 'content_js', '',False,False,False),
('js_striped', 'content_js', '',True,False,False),


('css_f_exists', 'content_css', 'some data',False,True,False),
('css_f_not_exists', 'content_css', '',False,False,False),
('css_striped', 'content_css', '',True,False,False),
]

def name_func(testcase_func, param_num, params):
    return f"{testcase_func.__name__}_{params.args[0]}"

class ContentTest(TestCase):
    def setUp(self):
        self.m = Mock()
        self.b = Block('test_template','test_block',['111'])
        self.b.example_json_path = self.m
        self.b.template_j2_path = self.m
        self.b.css_path = self.m
        self.b.js_path = self.m
        
    @parameterized.expand(TEST_CASES, name_func=name_func)
    def test_content(self,test_name, name_func, expected, strip, file_exists, is_exception):
        self.m.is_file.return_value = file_exists
        self.b._strip_assets = strip
        self.m.read_text.return_value = expected
        func = getattr(self.b, name_func)
        if not is_exception:
            r = func()

            self.assertEqual(expected, r, f'{test_name}_{name_func}')
        else:
            with self.assertRaises(ValueError):
                func()



    def test_strip_assets(self):
        self.assertFalse(self.b._strip_assets)
        self.b.strip_assets()
        self.assertTrue(self.b._strip_assets)
