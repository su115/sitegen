from unittest import TestCase
from unittest.mock import patch, Mock
from pathlib import Path
from sitegen.seo.rules.rule_meta_hreflang import RuleMetaHreflang as R 
from bs4 import BeautifulSoup
from parameterized import parameterized


PATH = 'sitegen.seo.rules.rule_meta_hreflang'


TEST_CASES = [
    # HREFLANG-01: Missing hreflang alternate elements
    ('missing_hreflang_elements', 'HREFLANG-01',
     '<html><head></head></html>'),


    ('rel_is_not_alternate', 'HREFLANG-01',
     '''
     <html><head>
         <link rel="alternat" hreflang="en" href="http://test.me/en/">
         <link rel="alternat" hreflang="en" href="http://test.me/en/page.html">
     </head></html>
     '''),

('link_without_rel', 'HREFLANG-01',
 '''
 <html><head>
     <link hreflang="en" href="http://test.me/en/">
 </head></html>
 '''),

    # HREFLANG-02: Multiple hreflang elements for the same language
    ('duplicate_language', 'HREFLANG-02',
     '''
     <html><head>
         <link rel="alternate" hreflang="en" href="http://test.me/en/">
         <link rel="alternate" hreflang="en" href="http://test.me/en/page.html">
     </head></html>
     '''),

    ('duplicate_language_case_insensitive', 'HREFLANG-02',
     '''
     <html><head>
         <link rel="alternate" hreflang="en" href="http://test.me/en/">
         <link rel="alternate" hreflang="EN" href="http://test.me/en/page.html">
     </head></html>
     '''),

    # HREFLANG-03: Missing x-default
    ('missing_x_default', 'HREFLANG-03',
     '''
     <html><head>
         <link rel="alternate" hreflang="en"
               href="http://test.me/sites/f.html">
         <link rel="alternate" hreflang="fr"
               href="http://test.me/fr/">
     </head></html>
     '''),

    # HREFLANG-04: Missing self-reference
    ('missing_self_reference', 'HREFLANG-04',
     '''
     <html><head>
         <link rel="alternate" hreflang="x-default"
               href="http://test.me/other.html">
         <link rel="alternate" hreflang="en"
               href="http://test.me/en/">
     </head></html>
     '''),

    # HREFLANG-05: Missing or empty hreflang
    ('empty_hreflang', 'HREFLANG-05',
     '''
     <html><head>
         <link rel="alternate" hreflang="x-default"
               href="http://test.me/sites/f.html">
         <link rel="alternate" hreflang=""
               href="http://test.me/fr/">
     </head></html>
     '''),

    # HREFLANG-06: Invalid hreflang language tag
    ('invalid_hreflang', 'HREFLANG-06',
     '''
     <html><head>
         <link rel="alternate" hreflang="x-default"
               href="http://test.me/sites/f.html">
         <link rel="alternate" hreflang="invalid_tag"
               href="http://test.me/fr/">
     </head></html>
     '''),

    ('invalid_hreflang_underscore', 'HREFLANG-06',
     '''
     <html><head>
         <link rel="alternate" hreflang="not_alanguagetag_123"
               href="http://test.me/sites/f.html">
         <link rel="alternate" hreflang="x-default"
               href="http://test.me/sites/f.html">
     </head></html>
     '''),

    # HREFLANG-07: Missing or empty href
    ('empty_href', 'HREFLANG-07',
     '''
     <html><head>
         <link rel="alternate" hreflang="x-default"
               href="http://test.me/sites/f.html">
         <link rel="alternate" hreflang="fr" href="">
     </head></html>
     '''),

    ('whitespace_href', 'HREFLANG-07',
     '''
     <html><head>
         <link rel="alternate" hreflang="x-default"
               href="http://test.me/sites/f.html">
         <link rel="alternate" hreflang="fr" href="   ">
     </head></html>
     '''),

    # HREFLANG-08: Invalid hreflang URL
    ('invalid_url', 'HREFLANG-08',
     '''
     <html><head>
         <link rel="alternate" hreflang="x-default"
               href="http://test.me/sites/f.html">
         <link rel="alternate" hreflang="fr"
               href="not-a-valid-url">
     </head></html>
     '''),

    ('invalid_url_javascript', 'HREFLANG-08',
     '''
     <html><head>
         <link rel="alternate" hreflang="x-default"
               href="http://test.me/sites/f.html">
         <link rel="alternate" hreflang="fr"
               href="javascript:alert(1)">
     </head></html>
     '''),

    # HREFLANG-09: External domain
    ('external_domain', 'HREFLANG-09',
     '''
     <html><head>
         <link rel="alternate" hreflang="x-default"
               href="http://test.me/sites/f.html">
         <link rel="alternate" hreflang="fr"
               href="https://example.com/fr/">
     </head></html>
     '''),

    # HREFLANG-10: Invalid local file path
    ('invalid_local_path', 'HREFLANG-10',
     '''
     <html><head>
         <link rel="alternate" hreflang="x-default"
               href="http://test.me/sites/f.html">
         <link rel="alternate" hreflang="fr"
               href="http://test.me/../../etc/passwd">
     </head></html>
     '''),

    # HREFLANG-11: Referenced HTML file does not exist
    ('missing_local_file', 'HREFLANG-11',
     '''
     <html><head>
         <link rel="alternate" hreflang="x-default"
               href="http://test.me/sites/f.html">
         <link rel="alternate" hreflang="fr"
               href="http://test.me/missing.html">
     </head></html>
     '''),

    # Successful cases
    ('valid_hreflang', 'OK',
     '''
     <html><head>
         <link rel="alternate" hreflang="x-default"
               href="http://test.me/sites/f.html">
         <link rel="alternate" hreflang="en"
               href="http://test.me/en/">
         <link rel="alternate" hreflang="fr"
               href="http://test.me/fr/">
     </head></html>
     '''),

    ('valid_language_region', 'OK',
     '''
     <html><head>
         <link rel="alternate" hreflang="x-default"
               href="http://test.me/sites/f.html">
         <link rel="alternate" hreflang="en-US"
               href="http://test.me/en-us/">
         <link rel="alternate" hreflang="uk-UA"
               href="http://test.me/uk-ua/">
     </head></html>
     '''),

    ('valid_x_default_case_insensitive', 'OK',
     '''
     <html><head>
         <link rel="alternate" hreflang="X-DEFAULT"
               href="http://test.me/sites/f.html">
     </head></html>
     '''),

    ('valid_rel_with_multiple_values', 'OK',
     '''
     <html><head>
         <link rel="canonical" href="http://test.me/">
         <link rel="alternate stylesheet" hreflang="x-default"
               href="http://test.me/sites/f.html">
         <link rel="alternate" hreflang="en"
               href="http://test.me/en/">
     </head></html>
     '''),

    ('valid_root_index', 'OK',
     '''
     <html><head>
         <link rel="alternate" hreflang="x-default"
               href="http://test.me/sites/f.html">
         <link rel="alternate" hreflang="en"
               href="http://test.me/">
     </head></html>
     '''),

    ('empty_html', 'HREFLANG-01', ''),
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
        pcon.seo_scanner_urls = []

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

