from unittest import TestCase
from unittest.mock import patch, Mock
from pathlib import Path
from sitegen.seo.rules.rule_meta_viewport import RuleMetaViewport as R 
from bs4 import BeautifulSoup
from parameterized import parameterized


PATH = 'sitegen.seo.rules.rule_meta_viewport'


TEST_CASES = [
    # VIEWPORT-01: Missing meta viewport element
    ('missing_viewport', 'VIEWPORT-01',
     '<html><head></head></html>'),

    ('wrong_meta_name', 'VIEWPORT-01',
     '<meta name="description" content="Test page">'),

    # VIEWPORT-02: Multiple meta viewport elements
    ('multiple_viewports', 'VIEWPORT-02',
     '''
     <html><head>
         <meta name="viewport" content="width=device-width, initial-scale=1">
         <meta name="viewport" content="width=device-width, initial-scale=1">
     </head></html>
     '''),

    ('multiple_viewports_three', 'VIEWPORT-02',
     '''
     <html><head>
         <meta name="viewport" content="width=device-width, initial-scale=1">
         <meta name="viewport" content="width=device-width, initial-scale=1">
         <meta name="viewport" content="width=device-width, initial-scale=1">
     </head></html>
     '''),

    # VIEWPORT-03: Missing or empty content attribute
    ('missing_content', 'VIEWPORT-03',
     '<meta name="viewport">'),

    ('empty_content', 'VIEWPORT-03',
     '<meta name="viewport" content="">'),

    ('whitespace_content', 'VIEWPORT-03',
     '<meta name="viewport" content="   ">'),

    # VIEWPORT-04: Invalid content attribute
    ('invalid_directive', 'VIEWPORT-04',
     '<meta name="viewport" content="width=device-width, invalid=value, initial-scale=1">'),

    ('unknown_directive', 'VIEWPORT-04',
     '<meta name="viewport" content="width=device-width, initial-scale=1, zoom=2">'),

    ('multiple_invalid_directives', 'VIEWPORT-04',
     '<meta name="viewport" content="width=device-width, initial-scale=1, foo=1, bar=2">'),

    # VIEWPORT-05: Missing width=device-width directive
    ('missing_width', 'VIEWPORT-05',
     '<meta name="viewport" content="initial-scale=1">'),

    ('wrong_width_value', 'VIEWPORT-05',
     '<meta name="viewport" content="width=500, initial-scale=1">'),

    ('width_empty_value', 'VIEWPORT-05',
     '<meta name="viewport" content="width=, initial-scale=1">'),

    # VIEWPORT-06: Missing initial-scale=1 directive
    ('missing_initial_scale', 'VIEWPORT-06',
     '<meta name="viewport" content="width=device-width">'),

    ('wrong_initial_scale_value', 'VIEWPORT-06',
     '<meta name="viewport" content="width=device-width, initial-scale=2">'),

    ('initial_scale_empty_value', 'VIEWPORT-06',
     '<meta name="viewport" content="width=device-width, initial-scale=">'),

    # Successful cases
    ('valid_viewport', 'OK',
     '<meta name="viewport" content="width=device-width, initial-scale=1">'),

    ('valid_viewport_uppercase', 'OK',
     '<meta name="VIEWPORT" content="WIDTH=DEVICE-WIDTH, INITIAL-SCALE=1">'),

    ('valid_viewport_with_extra_directives', 'OK',
     '<meta name="viewport" content="width=device-width, initial-scale=1, minimum-scale=0.5, maximum-scale=3, user-scalable=yes">'),

    ('valid_viewport_with_spaces', 'OK',
     '<meta name="viewport" content=" width = device-width , initial-scale = 1 ">'),

    ('valid_viewport_with_height', 'OK',
     '<meta name="viewport" content="width=device-width, height=device-height, initial-scale=1">'),

    ('valid_viewport_with_viewport_fit', 'OK',
     '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">'),

    ('valid_viewport_directives_order', 'OK',
     '<meta name="viewport" content="initial-scale=1, width=device-width, user-scalable">'),

    ('empty_html', 'VIEWPORT-01', ''),

    ('without_name_viewport', 'VIEWPORT-01',
     '<meta name="viewpor" content="initial-scale=1, width=device-width">'),

    ('without_name_at_all', 'VIEWPORT-01',
     '<meta nume="viewport" content="initial-scale=1, width=device-width">'),
]
def name_func(testcase_func, param_num, params):
    return f"{testcase_func.__name__}_{params.args[0]}"

class RTest(TestCase):
    def setUp(self):
        pcon = Mock()
        pcon.site_url = 'http://test.me/'
        pcon.root_dir = Path('./gen_art')
        pcon.source_dir = Path('./src')
        pcon.file_path = Path('./gen_art/sites/f.html')
        self.pcon = pcon

        self.r = R()
        self.r._file_exists = Mock(return_value=True)

    @parameterized.expand(TEST_CASES, name_func=name_func)
    def test_behaviour(self, test_name, rule_code, html):
        soup = BeautifulSoup(html, "html.parser")
        self.pcon.soup = soup
        if 'missing_local_file' in test_name:
            self.r._file_exists.return_value = False

        result = self.r.verify(self.pcon)

        if result:
            rr = result[0]
            print(rr.show_verbose())
        if rule_code == 'OK':
           self.assertFalse(result, test_name)
        else:
            self.assertTrue(result,test_name)
            self.assertEqual(rule_code, result[0].rule_code,test_name)

