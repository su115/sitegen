from unittest import TestCase
from unittest.mock import Mock, patch, MagicMock
from parameterized import parameterized
from pathlib import Path
from bs4 import BeautifulSoup
from sitegen.seo.seo_core import SiteConfig, SimpleResult, RichResult, PageContext

PATH = 'sitegen.seo.seo_core'

class SiteConfigTest(TestCase):
    def setUp(self):
        self.config_file = Mock()
        self.sc = SiteConfig('config_file')
        self.sc.config_file = self.config_file
        self.config_file.exists.return_value = True

    def test_setup_config_file_not_found(self):
        self.config_file.exists.return_value = False
        with self.assertRaises(ValueError):
            self.sc.setup_config()

    @patch(PATH+'.yaml.safe_load',autospec=True)
    def test_setup_config(self, mock_yaml):
        mock_yaml.return_value = m = {
            'site_url': 'https://test.me/',
            'sites_directory': './sites_directory',
            'source_dir': './source_dir',
        }

        r = self.sc.setup_config()

        self.assertIs(self.sc,r)
        mock_yaml.assert_called_once_with(self.config_file.read_text.return_value)
        
        self.assertEqual(m['site_url'],   self.sc.site_url)
        self.assertEqual(Path(m['sites_directory']),self.sc.root_dir)
        self.assertEqual(Path(m['source_dir']),self.sc.source_dir)



TAG = MagicMock(sourceline=400,sourcepos=100)
TAG.__str__.return_value = 'TAG'
TEST_CASES = [
(   
    'short_show_rich',
    RichResult(
        rule_code='T-1',
        severity='ERROR',
        msg='Some msg.', 
        v_msg='Special msg.',
        tag=TAG),
    'show_short',
    'file.html',
    'RuleTest',
    '''file.html:400:100                                            ERROR       T-1                Some msg.'''),
(
    'verbose_show_rich',
    RichResult(
        rule_code='T-1',
        severity='ERROR',
        msg='Some msg.', 
        v_msg='Special msg.',
        tag=TAG),
    'show_verbose',
    'file.html',
    'RuleTest',
    '''======================================================================
Rule:     RuleTest (T-1)
Severity: ERROR
File:     file.html
Line:     400:100
Message:  Some msg.
Special msg.
HTML:
TAG
======================================================================'''),

(   
    'short_show_simple',
    SimpleResult(
        rule_code='T-1',
        severity='ERROR',
        msg='Some msg.', 
        v_msg='Special msg.'),
    'show_short',
    'file.html',
    'RuleTest',
    '''file.html:                                                   ERROR       T-1                Some msg.'''),


(   
    'verbose_show_simple',
    SimpleResult(
        rule_code='T-1',
        severity='ERROR',
        msg='Some msg.', 
        v_msg='Special msg.'),
    'show_verbose',
    'file.html',
    'RuleTest',
    '''======================================================================
Rule:     RuleTest (T-1)
Severity: ERROR
File:     file.html
Message:  Some msg.
Special msg.
======================================================================'''),
]

def name_func(testcase_func, param_num, params):
    return f"{testcase_func.__name__}_{params.args[0]}"
class ResultTest(TestCase):
    @parameterized.expand(TEST_CASES, name_func=name_func)
    def test_show(self, t_name, r_obj, func_name,file,rule_name, e_out): 
        r_obj.setup(rule_name=rule_name,file_path=file)
        func = getattr(r_obj,func_name)

        result = func()
        print(result)
        self.assertEqual(e_out, result, t_name)


class PageContextTest(TestCase):
    def test_setup(self):
        site_config = Mock(site_url='site_url',root_dir='root_dir',source_dir='source_dir')
        file_path = Mock()
        file_path.read_text.return_value = 'HTML code.'
        p = PageContext()

        r = p.setup(site_config=site_config,file_path=file_path)

        self.assertIs(r,p)
        self.assertEqual('site_url',p.site_url)
        self.assertEqual('root_dir',p.root_dir)
        self.assertEqual('source_dir',p.source_dir)
        self.assertEqual(file_path,p.file_path)
        self.assertIsInstance(p.soup, BeautifulSoup)





