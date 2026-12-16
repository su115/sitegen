from unittest import TestCase
from unittest.mock import patch, Mock
from pathlib import Path
from sitegen.seo.rules.rule_title import RuleTitle as R 
from bs4 import BeautifulSoup
from parameterized import parameterized


PATH = 'sitegen.seo.rules.rule_title'


TEST_CASES = [
    # TITLE-01: Missing title element
    ('missing_title', 'TITLE-01',
     '<html><head></head><body></body></html>'),

    # TITLE-02: Multiple title elements
    ('multiple_titles', 'TITLE-02',
     '''
     <html>
         <head>
             <title>First page title is valid</title>
             <title>Second page title is valid</title>
         </head>
     </html>
     '''),

    # TITLE-03: Empty title element
    ('empty_title', 'TITLE-03',
     '<title></title>'),

    ('whitespace_only_title', 'TITLE-03',
     '<title>     </title>'),

    # TITLE-04: Suspicious characters
    ('replacement_character', 'TITLE-04',
     '<title>Product \ufffd description</title>'),

    ('null_character', 'TITLE-04',
     '<title>Product \x00 description</title>'),

    ('zero_width_space', 'TITLE-04',
     '<title>Product \u200b description</title>'),

    ('zero_width_non_joiner', 'TITLE-04',
     '<title>Product \u200c description</title>'),

    ('zero_width_joiner', 'TITLE-04',
     '<title>Product \u200d description</title>'),

    ('word_joiner', 'TITLE-04',
     '<title>Product \u2060 description</title>'),

    ('byte_order_mark', 'TITLE-04',
     '<title>Product \ufeff description</title>'),

    ('newline_character', 'TITLE-04',
     '<title>Product\n description</title>'),

    ('carriage_return_character', 'TITLE-04',
     '<title>Product\r description</title>'),

    ('non_breaking_space', 'TITLE-04',
     '<title>Product\xa0 description</title>'),

    # TITLE-05: Leading or trailing whitespace
    ('leading_whitespace', 'TITLE-05',
     '<title> Product description for website</title>'),

    ('trailing_whitespace', 'TITLE-05',
     '<title>Product description for website </title>'),

    ('leading_tab', 'TITLE-05',
     '<title>\tProduct description for website</title>'),

    ('trailing_tab', 'TITLE-05',
     '<title>Product description for website\t</title>'),

    # TITLE-06: Multiple consecutive whitespace characters
    ('multiple_spaces', 'TITLE-06',
     '<title>Product  description for website</title>'),

    ('multiple_tabs', 'TITLE-06',
     '<title>Product\t\tdescription for website</title>'),

    ('space_and_tab', 'TITLE-06',
     '<title>Product \tdescription for website</title>'),

    # TITLE-07: Title is too short
    ('short_title', 'TITLE-07',
     '<title>Short title</title>'),

    ('title_14_chars', 'TITLE-07',
     '<title>12345678901234</title>'),

    # TITLE-08: Title is too long
    ('long_title', 'TITLE-08',
     '<title>Product description for website with additional information is here</title>'),

    ('title_61_chars', 'TITLE-08',
     '<title>1234567890123456789012345678901234567890123456789012345678901</title>'),

    # Successful cases
    ('valid_title', 'OK',
     '<title>Product description for website</title>'),

    ('title_15_chars', 'OK',
     '<title>123456789012345</title>'),

    ('title_60_chars', 'OK',
     '<title>123456789012345678901234567890123456789012345678901234567890</title>'),

    ('valid_title_with_inner_whitespace', 'OK',
     '<title>Product description for website</title>'),

    ('valid_title_with_html_entities', 'OK',
     '<title>Product &amp; Services - Example Website</title>'),

    ('empty_html', 'TITLE-01', ''),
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

