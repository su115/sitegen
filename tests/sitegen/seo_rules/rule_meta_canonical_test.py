from unittest import TestCase
from unittest.mock import patch, Mock
from pathlib import Path
from sitegen.seo.rules.rule_meta_canonical import RuleMetaCanonical as R 
from bs4 import BeautifulSoup
from parameterized import parameterized


PATH = 'sitegen.seo.rules.rule_meta_canonical'

TEST_CASES = [
    # CANONICAL-01: Missing canonical element
    ("missing_canonical", "CANONICAL-01", """
        <html>
            <head>
                <title>Test</title>
            </head>
            <body></body>
        </html>
    """),
    ("missing_canonical_rel", "CANONICAL-01", """
        <html>
            <head>
                <title>Test</title>
                <link rul="canonical" href="http://test.me/sites/other.html">
            </head>
            <body></body>
        </html>
    """),
    # CANONICAL-02: Multiple canonical elements
    ("multiple_canonical", "CANONICAL-02", """
        <html>
            <head>
                <link rel="canonical" href="http://test.me/sites/f.html">
                <link rel="canonical" href="http://test.me/sites/other.html">
            </head>
            <body></body>
        </html>
    """),

    # CANONICAL-03: Missing href attribute
    ("missing_href", "CANONICAL-03", """
        <html>
            <head>
                <link rel="canonical">
            </head>
            <body></body>
        </html>
    """),

    # CANONICAL-03: Empty href
    ("empty_href", "CANONICAL-03", """
        <html>
            <head>
                <link rel="canonical" href="">
            </head>
            <body></body>
        </html>
    """),

    # CANONICAL-03: Whitespace-only href
    ("whitespace_href", "CANONICAL-03", """
        <html>
            <head>
                <link rel="canonical" href="   ">
            </head>
            <body></body>
        </html>
    """),

    # CANONICAL-04: Incorrect canonical URL
    ("incorrect_canonical_url", "CANONICAL-04", """
        <html>
            <head>
                <link rel="canonical" href="http://test.me/sites/other.html">
            </head>
            <body></body>
        </html>
    """),

    # CANONICAL-04: Different domain
    ("different_domain", "CANONICAL-04", """
        <html>
            <head>
                <link rel="canonical" href="http://example.com/sites/f.html">
            </head>
            <body></body>
        </html>
    """),

    # CANONICAL-04: Different protocol
    ("different_protocol", "CANONICAL-04", """
        <html>
            <head>
                <link rel="canonical" href="https://test.me/sites/f.html">
            </head>
            <body></body>
        </html>
    """),

    # CANONICAL-04: Trailing slash
    ("trailing_slash", "CANONICAL-04", """
        <html>
            <head>
                <link rel="canonical" href="http://test.me/sites/f.html/">
            </head>
            <body></body>
        </html>
    """),

    # CANONICAL-04: Relative URL instead of absolute URL
    ("relative_url", "CANONICAL-04", """
        <html>
            <head>
                <link rel="canonical" href="/sites/f.html">
            </head>
            <body></body>
        </html>
    """),

    # OK: Correct canonical URL
    ("valid_canonical", "OK", """
        <html>
            <head>
                <link rel="canonical" href="http://test.me/sites/f.html">
            </head>
            <body></body>
        </html>
    """),

    # OK: Canonical rel uppercase
    ("uppercase_rel", "OK", """
        <html>
            <head>
                <link rel="CANONICAL" href="http://test.me/sites/f.html">
            </head>
            <body></body>
        </html>
    """),

    # OK: Canonical rel mixed case
    ("mixed_case_rel", "OK", """
        <html>
            <head>
                <link rel="Canonical" href="http://test.me/sites/f.html">
            </head>
            <body></body>
        </html>
    """),

    # OK: Multiple rel values containing canonical
    ("multiple_rel_values", "OK", """
        <html>
            <head>
                <link rel="stylesheet canonical" href="http://test.me/sites/f.html">
            </head>
            <body></body>
        </html>
    """),

    # OK: Whitespace around href
    ("href_with_whitespace", "OK", """
        <html>
            <head>
                <link rel="canonical" href="  http://test.me/sites/f.html  ">
            </head>
            <body></body>
        </html>
    """),

    # OK: Another link rel is ignored
    ("other_link_rel", "CANONICAL-01", """
        <html>
            <head>
                <link rel="stylesheet" href="style.css">
                <link rel="alternate" href="http://test.me/sites/f.html">
            </head>
            <body></body>
        </html>
    """),

    # OK: Other link elements do not affect canonical
    ("other_links_with_canonical", "OK", """
        <html>
            <head>
                <link rel="stylesheet" href="style.css">
                <link rel="icon" href="favicon.ico">
                <link rel="canonical" href="http://test.me/sites/f.html">
            </head>
            <body></body>
        </html>
    """),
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

