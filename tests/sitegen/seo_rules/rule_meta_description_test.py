from unittest import TestCase
from unittest.mock import patch, Mock
from pathlib import Path
from sitegen.seo.rules.rule_meta_description import RuleMetaDescription as R 
from bs4 import BeautifulSoup
from parameterized import parameterized


PATH = 'sitegen.seo.rules.rule_meta_description'


TEST_CASES = [
    # META-DESC-01: Missing meta description
    (
        'missing_meta_description',
        'META-DESC-01',
        '<html><head><title>Test</title></head><body></body></html>',
    ),
    (
        'meta_description_without_name',
        'META-DESC-01',
        '''
        <html><head>
            <meta nume="description" content="First description that is long enough to pass validation checks.">
        </head><body></body></html>
        ''',
    ),
    (
        'meta_wit_another_name',
        'META-DESC-01',
        '''
        <html><head>
            <meta name="desc" content="First description that is long enough to pass validation checks.">
        </head><body></body></html>
        ''',
    ),



    # META-DESC-02: Multiple meta descriptions
    (
        'multiple_meta_descriptions',
        'META-DESC-02',
        '''
        <html><head>
            <meta name="description" content="First description that is long enough to pass validation checks.">
            <meta name="description" content="Second description that is also long enough to pass validation checks.">
        </head><body></body></html>
        ''',
    ),

    # META-DESC-03: Empty description
    (
        'empty_description',
        'META-DESC-03',
        '<html><head><meta name="description" content=""></head><body></body></html>',
    ),
    (
        'missing_content_attribute',
        'META-DESC-03',
        '<html><head><meta name="description"></head><body></body></html>',
    ),
    (
        'whitespace_only_description',
        'META-DESC-03',
        '<html><head><meta name="description" content="     "></head><body></body></html>',
    ),

    # META-DESC-04: Suspicious characters
    (
        'suspicious_replacement_character',
        'META-DESC-04',
        '<html><head><meta name="description" content="This is a test\ufffd description with suspicious character."></head><body></body></html>',
    ),
    (
        'suspicious_null_character',
        'META-DESC-04',
        '<html><head><meta name="description" content="This is a test\x00 description with suspicious character."></head><body></body></html>',
    ),
    (
        'suspicious_zero_width_space',
        'META-DESC-04',
        '<html><head><meta name="description" content="This is a test\u200b description with suspicious character."></head><body></body></html>',
    ),
    (
        'suspicious_newline',
        'META-DESC-04',
        '<html><head><meta name="description" content="This is a test\n description with suspicious character."></head><body></body></html>',
    ),
    (
        'suspicious_non_breaking_space',
        'META-DESC-04',
        '<html><head><meta name="description" content="This is a test\xa0description with suspicious character."></head><body></body></html>',
    ),

    # META-DESC-05: Leading or trailing whitespace
    (
        'leading_whitespace',
        'META-DESC-05',
        '<html><head><meta name="description" content=" This description is long enough to pass the minimum length validation."></head><body></body></html>',
    ),
    (
        'trailing_whitespace',
        'META-DESC-05',
        '<html><head><meta name="description" content="This description is long enough to pass the minimum length validation. "></head><body></body></html>',
    ),

    # META-DESC-06: Multiple consecutive whitespaces
    (
        'multiple_consecutive_spaces',
        'META-DESC-06',
        '<html><head><meta name="description" content="This description  contains consecutive spaces and is long enough."></head><body></body></html>',
    ),
    (
        'multiple_consecutive_tabs',
        'META-DESC-06',
        '<html><head><meta name="description" content="This description\t\tcontains consecutive tabs and is long enough."></head><body></body></html>',
    ),

    # META-DESC-07: Description too short
    (
        'description_too_short',
        'META-DESC-07',
        '<html><head><meta name="description" content="This description is too short."></head><body></body></html>',
    ),
    (
        'description_length_69',
        'META-DESC-07',
        f'<html><head><meta name="description" content="{"a" * 69}"></head><body></body></html>',
    ),

    # META-DESC-08: Description too long
    (
        'description_too_long',
        'META-DESC-08',
        f'<html><head><meta name="description" content="{"a" * 161}"></head><body></body></html>',
    ),
    (
        'description_length_161',
        'META-DESC-08',
        f'<html><head><meta name="description" content="{"a" * 161}"></head><body></body></html>',
    ),

    # OK: Valid descriptions
    (
        'valid_description_min_length',
        'OK',
        f'<html><head><meta name="description" content="{"a" * 70}"></head><body></body></html>',
    ),
    (
        'valid_description_max_length',
        'OK',
        f'<html><head><meta name="description" content="{"a" * 160}"></head><body></body></html>',
    ),
    (
        'valid_description',
        'OK',
        '<html><head><meta name="description" content="This is a valid meta description with enough characters for search engine optimization."></head><body></body></html>',
    ),
    (
        'valid_description_case_insensitive',
        'OK',
        '<html><head><meta name="DESCRIPTION" content="This is a valid meta description with enough characters for search engine optimization."></head><body></body></html>',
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
            self.assertEqual(rule_code, result[-1].rule_code,test_name)

