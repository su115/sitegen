from unittest import TestCase
from unittest.mock import patch, Mock
from pathlib import Path
from sitegen.seo.rules.rule_h1 import RuleH1 as R 
from bs4 import BeautifulSoup
from parameterized import parameterized


PATH = 'sitegen.seo.rules.rule_h1'


TEST_CASES = [
    # H1-01: Missing h1 element
    ('missing_h1', 'H1-01',
     '<html><head></head><body></body></html>'),

    # H1-02: Multiple h1 elements
    ('multiple_h1s', 'H1-02',
     '''
     <html>
         <head>
             <h1>First page h1 is valid</h1>
             <h1>Second page h1 is valid</h1>
         </head>
     </html>
     '''),

    # H1-03: Empty h1 element
    ('empty_h1', 'H1-03',
     '<h1></h1>'),

    ('whitespace_only_h1', 'H1-03',
     '<h1>     </h1>'),

    # H1-04: Suspicious characters
    ('replacement_character', 'H1-04',
     '<h1>Product \ufffd description</h1>'),

    ('null_character', 'H1-04',
     '<h1>Product \x00 description</h1>'),

    ('zero_width_space', 'H1-04',
     '<h1>Product \u200b description</h1>'),

    ('zero_width_non_joiner', 'H1-04',
     '<h1>Product \u200c description</h1>'),

    ('zero_width_joiner', 'H1-04',
     '<h1>Product \u200d description</h1>'),

    ('word_joiner', 'H1-04',
     '<h1>Product \u2060 description</h1>'),

    ('byte_order_mark', 'H1-04',
     '<h1>Product \ufeff description</h1>'),

    ('newline_character', 'H1-04',
     '<h1>Product\n description</h1>'),

    ('carriage_return_character', 'H1-04',
     '<h1>Product\r description</h1>'),

    ('non_breaking_space', 'H1-04',
     '<h1>Product\xa0 description</h1>'),

    # H1-05: Leading or trailing whitespace
    ('leading_whitespace', 'H1-05',
     '<h1> Product description for website</h1>'),

    ('trailing_whitespace', 'H1-05',
     '<h1>Product description for website </h1>'),

    ('leading_tab', 'H1-05',
     '<h1>\tProduct description for website</h1>'),

    ('trailing_tab', 'H1-05',
     '<h1>Product description for website\t</h1>'),

    # H1-06: Multiple consecutive whitespace characters
    ('multiple_spaces', 'H1-06',
     '<h1>Product  description for website</h1>'),

    ('multiple_tabs', 'H1-06',
     '<h1>Product\t\tdescription for website</h1>'),

    ('space_and_tab', 'H1-06',
     '<h1>Product \tdescription for website</h1>'),

    # H1-07: Title is too short
    ('short_h1', 'H1-07',
     '<h1>Short h1</h1>'),

    ('h1_14_chars', 'H1-07',
     '<h1>12345678901234</h1>'),

    # H1-08: Title is too long
    ('long_h1', 'H1-08',
     '<h1>Product description for website with additional information is here</h1>'),

    ('h1_61_chars', 'H1-08',
     '<h1>1234567890123456789012345678901234567890123456789012345678901</h1>'),

    # Successful cases
    ('valid_h1', 'OK',
     '<h1>Product description for website</h1>'),

    ('h1_15_chars', 'OK',
     '<h1>123456789012345</h1>'),

    ('h1_60_chars', 'OK',
     '<h1>123456789012345678901234567890123456789012345678901234567890</h1>'),

    ('valid_h1_with_inner_whitespace', 'OK',
     '<h1>Product description for website</h1>'),

    ('valid_h1_with_html_entities', 'OK',
     '<h1>Product &amp; Services - Example Website</h1>'),

    ('empty_html', 'H1-01', ''),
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

