from unittest import TestCase
from unittest.mock import patch, Mock
from pathlib import Path
from sitegen.seo.rules.rule_meta_lang import RuleMetaLang as R 
from bs4 import BeautifulSoup
from parameterized import parameterized


PATH = 'sitegen.seo.rules.rule_meta_lang'


TEST_CASES = [
    # META-LANG-01: Missing HTML lang attribute
    (
        'missing_lang_attribute',
        'META-LANG-01',
        '<html><head><title>Test</title></head><body></body></html>',
    ),
    (
        'missing_html_tag',
        'META-LANG-01',
        '<head><title>Test</title></head><body></body>',
    ),

    # META-LANG-02: Empty lang attribute
    (
        'empty_lang',
        'META-LANG-02',
        '<html lang=""><head></head><body></body></html>',
    ),
    (
        'whitespace_lang',
        'META-LANG-02',
        '<html lang="   "><head></head><body></body></html>',
    ),

    # META-LANG-03: Invalid language tag
    (
        'invalid_lang',
        'META-LANG-03',
        '<html lang="invalid_language"><head></head><body></body></html>',
    ),
    (
        'invalid_lang_number',
        'META-LANG-03',
        '<html lang="12345"><head></head><body></body></html>',
    ),

    # META-LANG-04: Undetermined language tag
    (
        'undetermined_lang',
        'META-LANG-04',
        '<html lang="und"><head></head><body></body></html>',
    ),
    (
        'undetermined_lang_uppercase',
        'META-LANG-04',
        '<html lang="UND"><head></head><body></body></html>',
    ),

    # OK: Valid language tags
    (
        'valid_lang_en',
        'OK',
        '<html lang="en"><head></head><body></body></html>',
    ),
    (
        'valid_lang_uk',
        'OK',
        '<html lang="uk"><head></head><body></body></html>',
    ),
    (
        'valid_lang_with_region',
        'OK',
        '<html lang="en-US"><head></head><body></body></html>',
    ),
    (
        'valid_lang_with_script',
        'OK',
        '<html lang="zh-Hans"><head></head><body></body></html>',
    ),
    (
        'valid_lang_mixed_case',
        'OK',
        '<html lang="EN-us"><head></head><body></body></html>',
    ),
    (
        'valid_lang_with_whitespace',
        'OK',
        '<html lang=" uk "><head></head><body></body></html>',
    ),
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

