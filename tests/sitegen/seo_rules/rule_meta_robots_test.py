from unittest import TestCase
from unittest.mock import patch, Mock
from pathlib import Path
from sitegen.seo.rules.rule_meta_robots import RuleMetaRobots as R 
from bs4 import BeautifulSoup
from parameterized import parameterized


PATH = 'sitegen.seo.rules.rule_meta_robots'


TEST_CASES = [
    # META-ROBOTS-01: Missing meta robots element
    ("missing_robots", "META-ROBOTS-01", """
        <html>
            <head>
                <title>Test</title>
                <meta nume="robots">
            </head>
            <body></body>
        </html>
    """),

    # META-ROBOTS-02: Multiple meta robots elements
    ("multiple_robots", "META-ROBOTS-02", """
        <html>
            <head>
                <meta name="robots" content="index, follow">
                <meta name="robots" content="index, follow">
            </head>
            <body></body>
        </html>
    """),

    # META-ROBOTS-03: Missing content attribute
    ("missing_content", "META-ROBOTS-03", """
        <html>
            <head>
                <meta name="robots">
            </head>
            <body></body>
        </html>
    """),

    # META-ROBOTS-03: Empty content attribute
    ("empty_content", "META-ROBOTS-03", """
        <html>
            <head>
                <meta name="robots" content="">
            </head>
            <body></body>
        </html>
    """),

    # META-ROBOTS-03: Whitespace-only content
    ("whitespace_content", "META-ROBOTS-03", """
        <html>
            <head>
                <meta name="robots" content="   ">
            </head>
            <body></body>
        </html>
    """),

    # META-ROBOTS-04: Invalid directive
    ("invalid_directive", "META-ROBOTS-04", """
        <html>
            <head>
                <meta name="robots" content="index, invalid-directive">
            </head>
            <body></body>
        </html>
    """),

    # META-ROBOTS-04: Multiple invalid directives
    ("multiple_invalid_directives", "META-ROBOTS-04", """
        <html>
            <head>
                <meta name="robots" content="index, invalid-one, invalid-two">
            </head>
            <body></body>
        </html>
    """),

    # META-ROBOTS-04: Only invalid directive
    ("only_invalid_directive", "META-ROBOTS-04", """
        <html>
            <head>
                <meta name="robots" content="unknown">
            </head>
            <body></body>
        </html>
    """),

    # META-ROBOTS-05: noindex directive
    ("noindex", "META-ROBOTS-05", """
        <html>
            <head>
                <meta name="robots" content="noindex">
            </head>
            <body></body>
        </html>
    """),

    # META-ROBOTS-05: noindex with other valid directives
    ("noindex_with_follow", "META-ROBOTS-05", """
        <html>
            <head>
                <meta name="robots" content="noindex, follow">
            </head>
            <body></body>
        </html>
    """),

    # META-ROBOTS-06: nofollow directive
    ("nofollow", "META-ROBOTS-06", """
        <html>
            <head>
                <meta name="robots" content="nofollow">
            </head>
            <body></body>
        </html>
    """),

    # META-ROBOTS-06: nofollow with other valid directives
    ("nofollow_with_index", "META-ROBOTS-06", """
        <html>
            <head>
                <meta name="robots" content="index, nofollow">
            </head>
            <body></body>
        </html>
    """),

    # OK: index, follow
    ("valid_index_follow", "OK", """
        <html>
            <head>
                <meta name="robots" content="index, follow">
            </head>
            <body></body>
        </html>
    """),

    # OK: all
    ("valid_all", "OK", """
        <html>
            <head>
                <meta name="robots" content="all">
            </head>
            <body></body>
        </html>
    """),

    # META-ROBOTS-07: none is recognized as valid directive
    ("invalid_none", "META-ROBOTS-07", """
        <html>
            <head>
                <meta name="robots" content="none">
            </head>
            <body></body>
        </html>
    """),

    # OK: noarchive
    ("valid_noarchive", "OK", """
        <html>
            <head>
                <meta name="robots" content="noarchive">
            </head>
            <body></body>
        </html>
    """),

    # OK: nosnippet
    ("valid_nosnippet", "OK", """
        <html>
            <head>
                <meta name="robots" content="nosnippet">
            </head>
            <body></body>
        </html>
    """),

    # OK: noimageindex
    ("valid_noimageindex", "OK", """
        <html>
            <head>
                <meta name="robots" content="noimageindex">
            </head>
            <body></body>
        </html>
    """),
    # Unknown directive with parameter -> else branch
    ("unknown_directive_with_value", "META-ROBOTS-04", """
        <html>
            <head>
                <meta name="robots" content="unknown-directive:value">
            </head>
            <body></body>
        </html>
    """),
    # NOK: max-snippet and max-image-preview
    ("invalid_max_directives", "META-ROBOTS-04", """
        <html>
            <head>
                <meta name="robots" content="max-snippet:asd, max-image-preview:large, max-video-preview:abc">
            </head>
            <body></body>
        </html>
    """),
    # OK: max-snippet and max-image-preview
    ("valid_max_directives", "OK", """
        <html>
            <head>
                <meta name="robots" content="max-snippet:160, max-image-preview:large, max-video-preview:10">
            </head>
            <body></body>
        </html>
    """),

    # OK: case-insensitive name attribute
    ("valid_uppercase_name", "OK", """
        <html>
            <head>
                <meta name="ROBOTS" content="index, follow">
            </head>
            <body></body>
        </html>
    """),

    # OK: case-insensitive directives
    ("valid_uppercase_directives", "OK", """
        <html>
            <head>
                <meta name="robots" content="INDEX, FOLLOW">
            </head>
            <body></body>
        </html>
    """),

    # OK: whitespace around directives
    ("valid_whitespace", "OK", """
        <html>
            <head>
                <meta name="robots" content=" index , follow ">
            </head>
            <body></body>
        </html>
    """),

    # OK: duplicate valid directives
    ("valid_duplicate_directives", "OK", """
        <html>
            <head>
                <meta name="robots" content="index, index, follow">
            </head>
            <body></body>
        </html>
    """),

    # OK: extra commas are ignored
    ("valid_empty_directives", "OK", """
        <html>
            <head>
                <meta name="robots" content="index,,follow,">
            </head>
            <body></body>
        </html>
    """),

    # META-ROBOTS-01: meta with another name is ignored
    ("other_meta_name", "META-ROBOTS-01", """
        <html>
            <head>
                <meta name="description" content="index, follow">
            </head>
            <body></body>
        </html>
    """),

    # OK: robots as one of multiple name values
    ("robots_multiple_name_values", "OK", """
        <html>
            <head>
                <meta name="googlebot robots" content="index, follow">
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

