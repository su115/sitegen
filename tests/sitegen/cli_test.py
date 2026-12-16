from pathlib import Path
from unittest import TestCase
from unittest.mock import Mock, patch

from sitegen.cli import build, complete_lang, complete_template, get_templates, init, regenerate, size, seo_scan, convert

PATH = "sitegen.cli"


class CliTest(TestCase):
    @patch(PATH + ".Controller", autospec=True)
    def test_build(self, mock_build):
        build("template", "lang", "data", "version")

        mock_build.assert_called_once()
        mock_build.return_value.load_config.assert_called_once()
        mock_build.return_value.load_config.return_value.build.assert_called_once_with(
            template_name="template", lang="lang", content_data_path=Path("data"), version="version"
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
        

TEMPLATES = [
    {"template_name": "site_1", "lang": "ua"},
    {"template_name": "site_2", "lang": "pl"},
    {"template_name": "another_1", "lang": "en"},
    {"template_name": "this_1", "lang": "ru"},
]


class ComplectionTest(TestCase):
    @patch(PATH + ".config.load_config",autospec=True)
    def test_get_templates(self, mock_cnt):
        result = get_templates()

        mock_cnt.assert_called_once()
        mock_cnt.assert_called_once()
        self.assertEqual(mock_cnt.return_value.templates, result)

    @patch(PATH + ".get_templates", return_value=TEMPLATES, autospec=True)
    def test_complete_template_found(self, mock_gs):
        result = complete_template("s")

        self.assertEqual(["site_1", "site_2"], result)

    @patch(PATH + ".get_templates", return_value=TEMPLATES, autospec=True)
    def test_complete_template_not_found(self, mock_gs):
        result = complete_template("z")

        self.assertEqual([], result)

    @patch(PATH + ".get_templates", return_value=TEMPLATES, autospec=True)
    def test_complete_lang_found(self, mock_gs):
        ctx = Mock(params={"template": "site_2"})
        result = complete_lang(ctx, "p")

        self.assertEqual(["pl"], result)

    @patch(PATH + ".get_templates", return_value=TEMPLATES, autospec=True)
    def test_complete_lang_not_found(self, mock_gs):
        ctx = Mock(params={"site": "site_3"})
        result = complete_lang(ctx, "ua")

        self.assertEqual([], result)




