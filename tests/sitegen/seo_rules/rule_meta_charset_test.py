from unittest import TestCase
from unittest.mock import patch, Mock
from pathlib import Path
from sitegen.seo.rules.rule_meta_charset import RuleMetaCharset as R 
from bs4 import BeautifulSoup
from parameterized import parameterized


PATH = 'sitegen.seo.rules.rule_meta_charset'

TEST_CASES = [
    # CHARSET-01: Missing meta charset element
    ("missing_charset", "CHARSET-01", """
        <html>
            <head>
                <title>Test</title>
            </head>
            <body></body>
        </html>
    """),

    # CHARSET-02: Multiple meta charset elements
    ("multiple_charset", "CHARSET-02", """
        <html>
            <head>
                <meta charset="utf-8">
                <meta charset="utf-8">
            </head>
            <body></body>
        </html>
    """),

    # CHARSET-03: Missing or empty charset attribute
    ("empty_charset", "CHARSET-03", """
        <html>
            <head>
                <meta charset="">
            </head>
            <body></body>
        </html>
    """),

    # CHARSET-04: Invalid charset value
    ("invalid_charset", "CHARSET-04", """
        <html>
            <head>
                <meta charset="invalid-charset-123">
            </head>
            <body></body>
        </html>
    """),

    # CHARSET-05: Charset is not UTF-8
    ("non_utf8_charset", "CHARSET-05", """
        <html>
            <head>
                <meta charset="windows-1251">
            </head>
            <body></body>
        </html>
    """),

    # OK: Correct UTF-8 charset
    ("valid_utf8_charset", "OK", """
        <html>
            <head>
                <meta charset="utf-8">
            </head>
            <body></body>
        </html>
    """),

    # OK: UTF-8 is case-insensitive
    ("valid_utf8_uppercase", "OK", """
        <html>
            <head>
                <meta charset="UTF-8">
            </head>
            <body></body>
        </html>
    """),

    # OK: UTF-8 with surrounding whitespace
    ("valid_utf8_whitespace", "OK", """
        <html>
            <head>
                <meta charset=" utf-8 ">
            </head>
            <body></body>
        </html>
    """),

    # OK: Valid charset attribute
    ("valid_ascii_charset", "CHARSET-05", """
        <html>
            <head>
                <meta charset="ascii">
            </head>
            <body></body>
        </html>
    """),

    # CHARSET-03: Whitespace-only charset
    ("whitespace_charset", "CHARSET-03", """
        <html>
            <head>
                <meta charset="   ">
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
            self.assertEqual(rule_code, result[0].rule_code,test_name)

