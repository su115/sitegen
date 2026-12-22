from unittest import TestCase
from unittest.mock import patch, Mock
from pathlib import Path
from sitegen.seo.rules.rule_meta_link import RuleMetaLink as R 
from bs4 import BeautifulSoup
from parameterized import parameterized


PATH = 'sitegen.seo.rules.rule_meta_link'

TEST_CASES = [
    # --------------------------------------------------
    # BASIC
    # --------------------------------------------------
    ("no_link_tags", "OK", """
        <html><head></head><body></body></html>
    """),

    ("valid_root_relative_path", "OK", """
        <link href="/sites/f.html">
    """),

    ("valid_absolute_https_external", "LINK-03", """
        <link href="https://external.com/page.html">
    """),

    ("valid_absolute_https_same_domain", "OK", """
        <link href="https://test.me/sites/f.html">
    """),

    # --------------------------------------------------
    # HREF ATTRIBUTE
    # --------------------------------------------------
    ("missing_href", "LINK-01", """
        <link rel="stylesheet">
    """),

    ("empty_href", "LINK-01", """
        <link rel="stylesheet" href="">
    """),

    ("whitespace_href", "LINK-01", """
        <link rel="stylesheet" href="   ">
    """),

    # --------------------------------------------------
    # INVALID URL
    # --------------------------------------------------
    ("relative_path", "LINK-02", """
        <link href="assets/style.css">
    """),

    ("parent_relative_path", "LINK-02", """
        <link href="../assets/style.css">
    """),

    ("dot_relative_path", "LINK-02", """
        <link href="./assets/style.css">
    """),

    ("invalid_absolute_url", "LINK-02", """
        <link href="https://">
    """),

    ("invalid_absolute_url_without_hostname", "LINK-02", """
        <link href="https:///page.html">
    """),

    ("url_with_spaces", "LINK-02", """
        <link href="https://example.com/some page.html">
    """),

    # --------------------------------------------------
    # EXTERNAL DOMAIN
    # --------------------------------------------------
    ("external_domain", "LINK-03", """
        <link href="https://google.com/">
    """),

    ("external_subdomain", "LINK-03", """
        <link href="https://cdn.test.me/style.css">
    """),
    # --------------------------------------------------
    # LOCAL FILE EXISTENCE
    # --------------------------------------------------
    ("missing_local_file", "LINK-04", """
        <link href="/assets/missing.css">
    """),

    # --------------------------------------------------
    # URL QUERY / FRAGMENT
    # --------------------------------------------------
    ("local_path_with_query", "OK", """
        <link href="/sites/f.html?lang=uk">
    """),

    ("local_path_with_fragment", "OK", """
        <link href="/sites/f.html#section">
    """),

    ("local_path_with_query_and_fragment", "OK", """
        <link href="/sites/f.html?lang=uk#section">
    """),

    # --------------------------------------------------
    # ROOT
    # --------------------------------------------------
    ("root_path", "OK", """
        <link href="/">
    """),

    # --------------------------------------------------
    # MANDATORY HREF
    # --------------------------------------------------
    ("missing_href_stylesheet", "LINK-01", """
        <link rel="stylesheet">
    """),

    ("missing_href_canonical", "LINK-01", """
        <link rel="canonical">
    """),

    ("missing_href_alternate", "LINK-01", """
        <link rel="alternate">
    """),

    ("missing_href_icon", "LINK-01", """
        <link rel="icon">
    """),

    ("missing_href_preload", "LINK-01", """
        <link rel="preload">
    """),

    ("missing_href_preconnect", "LINK-01", """
        <link rel="preconnect">
    """),

    ("missing_href_dns_prefetch", "LINK-01", """
        <link rel="dns-prefetch">
    """),

    ("missing_href_manifest", "LINK-01", """
        <link rel="manifest">
    """),

    # --------------------------------------------------
    # EMPTY HREF
    # --------------------------------------------------
    ("empty_href_stylesheet", "LINK-01", """
        <link rel="stylesheet" href="">
    """),

    ("whitespace_href_canonical", "LINK-01", """
        <link rel="canonical" href="   ">
    """),

    # --------------------------------------------------
    # REL CASE INSENSITIVITY
    # --------------------------------------------------
    ("missing_href_uppercase_rel", "LINK-01", """
        <link rel="STYLESHEET">
    """),

    ("missing_href_mixed_case_rel", "LINK-01", """
        <link rel="Canonical">
    """),

    # --------------------------------------------------
    # MULTIPLE REL VALUES
    # --------------------------------------------------
    ("missing_href_multiple_rel", "LINK-01", """
        <link rel="alternate stylesheet">
    """),

    ("missing_href_mixed_multiple_rel", "LINK-01", """
        <link rel="nofollow canonical">
    """),

    # --------------------------------------------------
    # NON-MANDATORY REL
    # --------------------------------------------------
    ("optional_rel_without_href", "OK", """
        <link rel="author">
    """),

    ("optional_rel_license_without_href", "OK", """
        <link rel="license">
    """),

    ("optional_rel_help_without_href", "OK", """
        <link rel="help">
    """),

    ("optional_rel_next_without_href", "OK", """
        <link rel="next">
    """),

    ("optional_rel_prev_without_href", "OK", """
        <link rel="prev">
    """),

    # --------------------------------------------------
    # VALID MANDATORY HREF
    # --------------------------------------------------
    ("valid_stylesheet_href", "OK", """
        <link rel="stylesheet" href="/assets/style.css">
    """),

    ("valid_canonical_href", "OK", """
        <link rel="canonical" href="https://test.me/sites/f.html">
    """),

    ("valid_icon_href", "OK", """
        <link rel="icon" href="/favicon.ico">
    """),

    ("valid_preconnect_href", "OK", """
        <link rel="preconnect" href="https://test.me">
    """),

    # scanner_url
    ("scaner_allowed_url", "OK", """
        <link rel="preconnect" href="https://another.domain/sites/f.html">
    """),
    ("scaner_not_allowed_url", "LINK-03", """
        <link rel="preconnect" href="https://another.com/sites/f.html">
    """),


]



def name_func(testcase_func, param_num, params):
    return f"{testcase_func.__name__}_{params.args[0]}"

class RTest(TestCase):
    def setUp(self):
        pcon = Mock()
        pcon.site_url = 'https://test.me/'
        pcon.root_dir = Path('./gen_art')
        pcon.source_dir = Path('./src')
        pcon.file_path = Path('./gen_art/sites/f.html')
        self.pcon = pcon

        self.r = R()
        self.r._file_exists = Mock(return_value=True)
        pcon.seo_scanner_urls = ["https://another.domain/"]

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

