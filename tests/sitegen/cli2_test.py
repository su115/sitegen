from unittest import TestCase
from unittest.mock import patch, Mock, call , ANY
import argparse 
from pathlib import Path
from sitegen.cli2 import _cmd_build, _cmd_init, _cmd_regenerate, _cmd_size, _cmd_seo_scan, build_parser, _cmd_site_names,_cmd_completion ,main

PATH = 'sitegen.cli2'

class FuncTest(TestCase):
    

    @patch(PATH+'.Controller',autospec=True)
    def test__cmd_build(self, mock_C):
        
        _cmd_build(Mock(site='/sites/some_site.html',data='data/some_data.json',version='yyyy'))

        mock_C.return_value.load_config.return_value.build.assert_called_once_with(site_name='some_site.html',content_data_path=Path('data/some_data.json'), version='yyyy',prefix='/sites')

    @patch(PATH+'.Controller',autospec=True)
    def test__cmd_init(self, mock_C):
        
        _cmd_init(None)

        mock_C.return_value.initialize_skeleton.assert_called_once()


    @patch(PATH+'.Controller',autospec=True)
    def test__cmd_regenerate(self, mock_C):
        
        _cmd_regenerate(None)

        mock_C.return_value.load_config.return_value.regenerate.assert_called_once()


    @patch(PATH+'.filesize', autospec=True)
    @patch(PATH+'.config.load_config',autospec=True)
    def test__cmd_size(self, mock_C, mock_f):
        sites_dir = mock_C.return_value.sites_directory
        
        _cmd_size(None)

        mock_f.assert_called_once_with(sites_dir)

    @patch(PATH + '.make_scan',autospec=True)
    def test__cmd_seo_scan(self, mock_s):

        _cmd_seo_scan(Mock(verbose='verbose'))

        mock_s.assert_called_once_with('verbose')


class BuildParserTest(TestCase):
    @patch(PATH+'.argparse.ArgumentParser',autospec=True)
    def test_build_parser(self, mock_a):
        p_names = Mock()
        p_build = Mock()
        p_build_calls = [
call("--site", required=True, help=ANY),
call("--data", required=True, help=ANY),
call("--version", default="", help=ANY),
]
        p_init = Mock()
        p_regen = Mock()         
        p_size = Mock()
        p_seo = Mock()
        p_completion = Mock()
        parser = mock_a.return_value
        subparsers_calls = [
call("site-names", help=ANY),
call("build", help=ANY),
call("init", help=ANY),
call("regenerate", help=ANY),
call("size", help=ANY),
call("seo-scan", help=ANY),
call("completion", help=ANY),
]
        subparsers = parser.add_subparsers.return_value
        subparsers.add_parser.side_effect =   [p_names,p_build,p_init,p_regen,p_size,p_seo, p_completion]

        r = build_parser()

        self.assertEqual(parser,r)
        p_names.set_defaults.assert_called_once_with(func=_cmd_site_names)
        p_build.add_argument.assert_has_calls(p_build_calls)
        p_build.set_defaults.assert_called_once_with(func=_cmd_build)
        p_init.set_defaults.assert_called_once_with(func=_cmd_init)
        p_regen.set_defaults.assert_called_once_with(func=_cmd_regenerate)
        p_size.set_defaults.assert_called_once_with(func=_cmd_size)
        p_seo.set_defaults.assert_called_once_with(func=_cmd_seo_scan)
        p_completion.set_defaults.assert_called_once_with(func=_cmd_completion)
        subparsers.add_parser.assert_has_calls(subparsers_calls)

    @patch(PATH+'.build_parser',autospec=True)
    def test_main(self, mock_b):
        args = mock_b.return_value.parse_args.return_value

        main('argv')

        mock_b.return_value.parse_args.assert_called_once_with('argv')
        args.func.assert_called_once_with(args)
