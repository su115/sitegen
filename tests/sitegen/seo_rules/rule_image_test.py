from unittest import TestCase
from unittest.mock import patch, Mock
from pathlib import Path
from sitegen.seo.rules.rule_image import RuleImage as R 
from bs4 import BeautifulSoup
from parameterized import parameterized


PATH = 'sitegen.seo.rules.image'


TEST_CASES = [
    # IMAGE-01: Missing alt attribute
    ('missing_alt', 'IMAGE-01',
     '<img src="/images/test.webp" width="100" height="100">'),

    # IMAGE-02: Empty alt attribute
    ('empty_alt', 'IMAGE-02',
     '<img src="/images/test.webp" alt="" width="100" height="100">'),

    ('whitespace_alt', 'IMAGE-02',
     '<img src="/images/test.webp" alt="   " width="100" height="100">'),

    # IMAGE-03: Missing width attribute
    ('missing_width', 'IMAGE-03',
     '<img src="/images/test.webp" alt="Test image" height="100">'),

    # IMAGE-04: Invalid width attribute
    ('invalid_width_text', 'IMAGE-04',
     '<img src="/images/test.webp" alt="Test image" width="abc" height="100">'),

    ('invalid_width_zero', 'IMAGE-04',
     '<img src="/images/test.webp" alt="Test image" width="0" height="100">'),

    ('invalid_width_negative', 'IMAGE-04',
     '<img src="/images/test.webp" alt="Test image" width="-100" height="100">'),

    # IMAGE-05: Missing height attribute
    ('missing_height', 'IMAGE-05',
     '<img src="/images/test.webp" alt="Test image" width="100">'),

    # IMAGE-06: Invalid height attribute
    ('invalid_height_text', 'IMAGE-06',
     '<img src="/images/test.webp" alt="Test image" width="100" height="abc">'),

    ('invalid_height_zero', 'IMAGE-06',
     '<img src="/images/test.webp" alt="Test image" width="100" height="0">'),

    ('invalid_height_negative', 'IMAGE-06',
     '<img src="/images/test.webp" alt="Test image" width="100" height="-100">'),

    # IMAGE-07: Missing or empty src
    ('missing_src', 'IMAGE-07',
     '<img alt="Test image" width="100" height="100">'),

    ('empty_src', 'IMAGE-07',
     '<img src="" alt="Test image" width="100" height="100">'),

    ('whitespace_src', 'IMAGE-07',
     '<img src="   " alt="Test image" width="100" height="100">'),

    # IMAGE-08: Invalid image URL
    ('invalid_javascript_url', 'IMAGE-08',
     '<img src="javascript:alert(1)" alt="Test image" width="100" height="100">'),

    ('protocol_relative_url', 'IMAGE-08',
     '<img src="//example.com/image.webp" alt="Test image" width="100" height="100">'),

    # IMAGE-09: Invalid image path
    ('path_traversal', 'IMAGE-09',
     '<img src="/../../etc/passwd" alt="Test image" width="100" height="100">'),

    ('relative_path_with_parent', 'IMAGE-09',
     '<img src="../images/test.webp" alt="Test image" width="100" height="100">'),

    ('root_src', 'IMAGE-09',
     '<img src="/" alt="Test image" width="100" height="100">'),

    # IMAGE-10: Relative path instead of root-relative
    ('relative_image_path', 'IMAGE-10',
     '<img src="images/test.webp" alt="Test image" width="100" height="100">'),

    # IMAGE-11: Image file does not exist
    ('missing_local_file', 'IMAGE-11',
     '<img src="/images/missing.webp" alt="Test image" width="100" height="100">'),

    # IMAGE-12: Image format is not recommended
    ('png_format', 'IMAGE-12',
     '<img src="/images/test.png" alt="Test image" width="100" height="100">'),

    ('jpg_format', 'IMAGE-12',
     '<img src="/images/test.jpg" alt="Test image" width="100" height="100">'),

    ('jpeg_format', 'IMAGE-12',
     '<img src="/images/test.jpeg" alt="Test image" width="100" height="100">'),

    # IMAGE-13: External image domain
    ('external_image', 'IMAGE-13',
     '<img src="https://example.com/images/test.webp" alt="Test image" width="100" height="100">'),

    # IMAGE-14: Duplicate alt for different images
    ('duplicate_alt_different_images', 'IMAGE-14',
     '''
     <img src="/images/first.webp" alt="Product image" width="100" height="100">
     <img src="/images/second.webp" alt="Product image" width="100" height="100">
     '''),

    ('duplicate_alt_case_insensitive', 'IMAGE-14',
     '''
     <img src="/images/first.webp" alt="Product image" width="100" height="100">
     <img src="/images/second.webp" alt="product image" width="100" height="100">
     '''),

    # Successful cases
    ('valid_webp_image', 'OK',
     '<img src="/images/test.webp" alt="Test image" width="100" height="100">'),

    ('valid_svg_image', 'OK',
     '<img src="/images/test.svg" alt="Test image" width="100" height="100">'),

    ('valid_image_with_query', 'OK',
     '<img src="/images/test.webp?v=1" alt="Test image" width="100" height="100">'),



    ('allowed_domain_url', 'OK',
     '<img src="https://another.site.com/test.webp" alt="Test image" width="100" height="100">'),



    ('valid_image_in_source_dir', 'OK',
     '<img src="/test.webp" alt="Test image" width="100" height="100">'),

    ('same_alt_same_image', 'OK',
     '''
     <img src="/images/test.webp" alt="Product image" width="100" height="100">
     <img src="/images/test.webp" alt="Product image" width="200" height="200">
     '''),

    ('different_alt_same_image', 'OK',
     '''
     <img src="/images/test.webp" alt="First image" width="100" height="100">
     <img src="/images/test.webp" alt="Second image" width="100" height="100">
     '''),

    ('empty_html', 'OK', ''),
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

