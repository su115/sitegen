from pathlib import Path
from unittest import TestCase
from unittest.mock import Mock, patch

from sitegen.cli import build, init, regenerate, size, seo_scan, convert, complete_site_names

PATH = "sitegen.cli"


class CliTest(TestCase):
    @patch(PATH + ".Controller", autospec=True)
    def test_build(self, mock_build):
        build("/site_name", "data", version="version")

        mock_build.assert_called_once()
        mock_build.return_value.load_config.assert_called_once()
        mock_build.return_value.load_config.return_value.build.assert_called_once_with(
            site_name='site_name', content_data_path=Path("data"), version="version", prefix='/'
        )

    @patch(PATH + ".Controller", autospec=True)
    def test_regenerate(self, mock_reg):
        regenerate()

        mock_reg.assert_called_once()
        mock_reg.return_value.load_config.assert_called_once()
        mock_reg.return_value.load_config.return_value.regenerate.assert_called_once_with()

    @patch(PATH + ".Controller", autospec=True)
    def test_init(self, mock_init):
        init()

        mock_init.assert_called_once()
        mock_init.return_value.initialize_skeleton.assert_called_once()

    @patch(PATH + '.filesize',autospec=True)
    @patch(PATH + ".config", autospec=True)
    def test_size(self, mock_conf, mock_fsize):
        size()

        mock_fsize.assert_called_once_with(mock_conf.load_config.return_value.sites_directory)

    @patch(PATH+'.convert_directory',autospec=True)
    def test_convert(self, mock_cd):
        convert(Path('dir'), 90)
        
        mock_cd.assert_called_once_with(Path('dir'),90)

    @patch(PATH+'.make_scan',autospec=True)
    def test_seo_scan(self, mock_sc):
        seo_scan()

        mock_sc.assert_called_once()
        

class ComplectionTest(TestCase):
    @patch(PATH+'.config.load_config',autospec=True)
    def test_complete_site_names(self, mock_load):
        mock_load.return_value.site_names = ['/some','/other','whatever']
        r = complete_site_names('/')
        
        self.assertEqual(['/some','/other'],r)
