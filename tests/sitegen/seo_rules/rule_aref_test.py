from unittest import TestCase
from unittest.mock import patch, Mock
from pathlib import Path
from sitegen.seo.rules.rule_aref import RuleAref as R 
from bs4 import BeautifulSoup
from parameterized import parameterized


PATH = 'sitegen.seo.rules.rule_aref'

TEST_CASES = [
    # AREF-01: Missing href
    ('missing_href', 'AREF-01',
     '<a>Click me</a>'),

    # AREF-02: Empty href
    ('empty_href', 'AREF-02',
     '<a href="">Click me</a>'),

    ('whitespace_href', 'AREF-02',
     '<a href="   ">Click me</a>'),

    # AREF-03: Invalid or forbidden URL
    ('javascript_href', 'AREF-03',
     '<a href="javascript:alert(1)">Click me</a>'),

    ('protocol_relative_url', 'AREF-03',
     '<a href="//example.com/page">Click me</a>'),

    # AREF-04: Missing anchor text and title
    ('missing_anchor_text', 'AREF-04',
     '<a href="/page.html"></a>'),

    ('empty_anchor_text_and_title', 'AREF-04',
     '<a href="/page.html" title="  "></a>'),

    # AREF-06: Local linked file does not exist
    ('missing_local_file', 'AREF-06',
     '<a href="/missing.html">Missing page</a>'),

    # AREF-07: Invalid rel
    ('invalid_rel', 'AREF-07',
     '<a href="/page.html" rel="invalid">Page</a>'),

    ('invalid_rel_mixed', 'AREF-07',
     '<a href="/page.html" rel="nofollow invalid">Page</a>'),

    # AREF-08: Duplicate rel
    ('duplicate_rel', 'AREF-08',
     '<a href="/page.html" rel="nofollow nofollow">Page</a>'),

    # AREF-09: External link without target="_blank"
    ('external_without_target', 'AREF-09',
     '<a href="https://example.com">External</a>'),

    ('external_wrong_target', 'AREF-09',
     '<a href="https://example.com" target="_self">External</a>'),

    # AREF-10: External link without noopener noreferrer
    ('external_without_rel', 'AREF-10',
     '<a href="https://example.com" target="_blank">External</a>'),

    ('external_missing_noopener', 'AREF-10',
     '<a href="https://example.com" target="_blank" rel="noreferrer">External</a>'),

    ('external_missing_noreferrer', 'AREF-10',
     '<a href="https://example.com" target="_blank" rel="noopener">External</a>'),

    # AREF-11: More than one img inside a link
    ('multiple_images', 'AREF-11',
     '<a href="/page.html"><img src="a.png"><img src="b.png"></a>'),

    # Successful cases
    ('allowed_url', 'OK',
     '<a href="https://another.site.com/" >Not External</a>'),

    ('missed_last_slash_in_url', 'OK',
     '<a href="https://another.site.com" >Not External</a>'),

    ('valid_local_link', 'OK',
     '<a href="/page.html">Local page</a>'),

    ('valid_external_link', 'OK',
     '<a href="https://example.com" target="_blank" '
     'rel="noopener noreferrer">External</a>'),

    ('valid_anchor_link', 'OK',
     '<a href="#section">Section</a>'),

    ('valid_mailto_link', 'OK',
     '<a href="mailto:test@example.com">Email</a>'),

    ('valid_tel_link', 'OK',
     '<a href="tel:+380123456789">Phone</a>'),

    ('valid_image_link', 'OK',
     '<a href="/page.html"><img src="image.png"></a>'),

    ('valid_title_without_text', 'OK',
     '<a href="/page.html" title="Page title"></a>'),

    ('empty_html', 'OK', ''),


    # Local index.html
    ('root_slash_index', 'OK',
     '<a href="/">Home</a>'),
    
    ('root_index_html', 'OK',
     '<a href="/index.html">Home</a>'),
    
    ('relative_index_html', 'AREF-03',
     '<a href="index.html">Home</a>'),
    
    ('catalog_index', 'OK',
     '<a href="/catalog/">Catalog</a>'),
    
    ('catalog_index_html', 'OK',
     '<a href="/catalog/index.html">Catalog</a>'),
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
        pcon.seo_scanner_urls = ["https://another.site.com"]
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

