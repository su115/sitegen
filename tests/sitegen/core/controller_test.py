from pathlib import Path
from pathlib import Path as RealPath
from unittest import TestCase
from unittest.mock import MagicMock, Mock, call, patch

from sitegen.core.controller import Controller

PATH = "sitegen.core.controller"


class ControllerLoadConfigTest(TestCase):
    @patch(PATH + ".Path")
    def test_config_not_found(self, mock_path):
        c = Controller()
        mock_path.return_value.exists.return_value = False

        with self.assertRaises(ValueError):
            c.load_config()

        mock_path.assert_called_once_with("sitegen.yaml")

    @patch(PATH + ".yaml.safe_load")
    @patch(PATH + ".SchemaValidator")
    @patch(PATH + ".Path")
    def test_load_config(self, mock_path, mock_SV, mock_ysl):
        def side_effect(arg):
            if arg == "sitegen.yaml":
                mock_config_file = Mock()
                mock_config_file.read_text.return_value = "some yaml data"
                mock_config_file.exists.return_value = True
                return mock_config_file
            return RealPath(arg)

        mock_path.side_effect = side_effect
        c = Controller()
        expected_templates = [{"template_name": "example", "lang": "en"}]
        expected_data_config = [{"template_name": "example", "lang": "en", "data_path": "data/d.json", "version": "xxxx"}]
        mock_ysl.return_value = {
            "template_directory": "./templates/",
            "sites_directory": "./generation_artifacts",
            "js_asset_path": "/assets/js/",
            "css_asset_path": "/assets/css/",
            "source_dir": './source_dir',
            "json_schema_disable": True,
            "minify": True,
            "auto_comments": True,
            "templates": expected_templates,
            "data_config": expected_data_config,
        }

        result = c.load_config()

        mock_ysl.assert_called_once_with("some yaml data")
        mock_SV.assert_called_once_with(5)

        self.assertIs(c, result)

        self.assertEqual("templates", str(c.template_directory))

        self.assertEqual("generation_artifacts", str(c.sites_directory))
        self.assertEqual("/assets/js", str(c.js_asset_path))
        self.assertEqual("/assets/css", str(c.css_asset_path))
        self.assertEqual("source_dir", str(c.source_dir))
        self.assertEqual(True, c.json_schema_disable)
        self.assertEqual(True, c.minify)
        self.assertEqual(True, c.auto_comments)
        self.assertEqual(expected_templates, c.templates)
        self.assertEqual(expected_data_config, c.data_config)
    

class ControllerInitializeSkelTest(TestCase):
    @patch(PATH + ".Path")
    @patch(PATH + ".shutil")
    @patch(PATH + ".Controller.load_config")
    def test_config_exists(self, mock_load, mock_sh, mock_path):
        def side_effect(arg):
            if arg == "sitegen.yaml":
                mock_config_file = Mock()
                mock_config_file.is_file.return_value = True
                return mock_config_file
            return RealPath(arg)

        mock_path.side_effect = side_effect
        c = Controller()
        c.template_directory = Mock()
        c.sites_directory = MagicMock()
        c.source_dir = Mock()
        c.template_directory.exists.return_value = False
        c.sites_directory.exists.return_value = False
        new_path = c.sites_directory.__truediv__.return_value

        c.initialize_skeleton()

        mock_load.assert_called_once()
        c.template_directory.mkdir.assert_called_once_with(exist_ok=True, parents=True)
        c.sites_directory.mkdir.assert_called_once_with(exist_ok=True, parents=True)
        c.source_dir.mkdir.assert_called_once_with(exist_ok=True, parents=True)
        new_path.symlink_to.assert_called_once_with(c.source_dir.resolve.return_value, target_is_directory=True)
        mock_sh.copytree.assert_called()

    @patch(PATH + ".Path")
    @patch(PATH + ".shutil")
    @patch(PATH + ".Controller.load_config")
    def test_config_not_exists(self, mock_load, mock_sh, mock_path):
        def side_effect(arg):
            if arg == "sitegen.yaml":
                mock_config_file = Mock()
                mock_config_file.is_file.return_value = False
                return mock_config_file
            return RealPath(arg)

        mock_path.side_effect = side_effect
        c = Controller()
        c.template_directory = Mock()
        c.sites_directory = MagicMock()
        c.source_dir = Mock()
        c.template_directory.exists.return_value = False
        c.sites_directory.exists.return_value = False
        new_path = c.sites_directory.__truediv__.return_value

        c.initialize_skeleton()

        mock_load.assert_called_once()
        c.template_directory.mkdir.assert_called_once_with(exist_ok=True, parents=True)
        c.sites_directory.mkdir.assert_called_once_with(exist_ok=True, parents=True)
        c.source_dir.mkdir.assert_called_once_with(exist_ok=True, parents=True)
        new_path.symlink_to.assert_called_once_with(c.source_dir.resolve.return_value, target_is_directory=True)

        mock_sh.copytree.assert_called()
        mock_sh.copy.assert_called()

    @patch(PATH + ".Path")
    @patch(PATH + ".shutil")
    @patch(PATH + ".Controller.load_config")
    def test_environment_not_clean(self, mock_load, mock_sh, mock_path):
        def side_effect(arg):
            if arg == "sitegen.yaml":
                mock_config_file = Mock()
                mock_config_file.is_file.return_value = True
                return mock_config_file
            return RealPath(arg)

        mock_path.side_effect = side_effect
        c = Controller()
        c.template_directory = Mock()
        c.sites_directory = Mock()
        c.template_directory.exists.return_value = False
        c.sites_directory.exists.return_value = True

        with self.assertRaises(ValueError):
            c.initialize_skeleton()

        mock_load.assert_called_once()


def get_same(e):
    return e


def get_same2(c, e, m):
    return e


class ControllerBuildTest(TestCase):
    def setUp(self):
        self.c = Controller()
        self.c.json_directory = MagicMock()
        self.c.template_directory = MagicMock()
        self.c.sites_directory = MagicMock()
        self.c.json_schema_disable = False
        self.c.stun_version = False
        self.c.js_asset_path = MagicMock()
        self.c.css_asset_path = MagicMock()
        self.c.minify = True

    @patch(PATH + ".SchemaValidator", autospec=True)
    def test_validate_content(self, mock_v):
        content = MagicMock()

        self.c._validate_content(content, "schema_path")

        mock_v.assert_called_once_with(5)
        mock_v.return_value.verify_json_by_path.assert_called_once_with("schema_path", content.get_content_dict.return_value)

    def test__load_exists(self):
        content_path = Mock()
        content_path.exists.return_value = True
        content_path.read_text.return_value = b'{"key": "value"}'
        expected = {"key": "value"}

        result = self.c._load_content(content_path)

        self.assertEqual(expected, result.get_content_dict())

    def test__create_asset_file(self):
        asset_file = Mock()
        self.c.sites_directory.__truediv__.return_value = asset_file
        data = "/assets/css/"

        result = self.c._create_asset_file(data, "content")
        self.assertEqual(data, result)
        self.c.sites_directory.__truediv__.assert_called_once_with("assets/css/")
        asset_file.parent.mkdir.assert_called_once_with(parents=True, exist_ok=True)
        asset_file.write_text.assert_called_once_with("content", encoding="utf-8")
        self.assertEqual(1, len(self.c.build_artifacts))

    @patch(PATH + ".Controller._create_asset_file", autospec=True)
    def test__create_asset_links(self, mock_cr):
        mock_cr.side_effect = get_same2
        assets_dict = {"block_js": "JS", "block_css": "CSS"}
        self.c.js_asset_path.__truediv__.side_effect = get_same
        self.c.css_asset_path.__truediv__.side_effect = get_same
        expected = {
            "css_link": '<link rel="stylesheet" href="t_block_yyyy.css" />',
            "js_link": '<script src="t_block_yyyy.js" defer></script>',
        }

        result = self.c._create_asset_links(assets_dict, "t_block", "yyyy")

        self.assertEqual(expected, result)

    @patch(PATH + ".Controller._create_asset_file", autospec=True)
    def test__create_asset_links_no_stun(self, mock_cr):
        mock_cr.side_effect = get_same2
        self.c.stun_version = True
        assets_dict = {"block_js": "JS", "block_css": "CSS"}
        self.c.js_asset_path.__truediv__.side_effect = get_same
        self.c.css_asset_path.__truediv__.side_effect = get_same
        expected = {
            "css_link": '<link rel="stylesheet" href="t_block_xxxx.css" />',
            "js_link": '<script src="t_block_xxxx.js" defer></script>',
        }

        result = self.c._create_asset_links(assets_dict, "t_block", "")

        self.assertEqual(expected, result)

    @patch(PATH + ".Controller._get_template_dir", autospec=True)
    @patch(PATH + ".Collector.collect_blocks", autospec=True)
    def test__get_blocks(self, mock_collect, mock_gt):
        result = self.c._get_blocks("t_name")

        self.assertEqual(mock_collect.return_value, result)
        mock_collect.assert_called_once_with(mock_gt.return_value, "t_name")
        mock_gt.assert_called_once_with(self.c, "t_name")

    @patch(PATH + ".Controller._validate_content", autospec=True)
    @patch(PATH + ".Controller._load_content", autospec=True)
    @patch(PATH + ".Controller._get_template_dir", autospec=True)
    def test__get_contents(self, mock_gt, mock_load, mock_val):
        self.c.keys_schema_disable = False
        template_dir = MagicMock()
        template_dir.__truediv__.side_effect = get_same
        self.c.template_directory.__truediv__.side_effect = get_same
        mock_gt.return_value = template_dir
        mock_load.side_effect = [ "content_data"]
        expected =  "content_data"
        load_calls = [
call(self.c, content_path="content_data_path"),
]
        val_calls = [
            call(self.c, content="content_data", schema_path="content_data.schema"),
        ]
        result = self.c._get_contents("t_name", "ua", "content_data_path")

        self.assertEqual(expected, result)
        mock_load.assert_has_calls(load_calls)
        mock_val.assert_has_calls(val_calls)

    @patch(PATH + ".Jinja2Parser", autospec=True)
    @patch(PATH + ".Controller._create_asset_links", autospec=True)
    @patch(PATH + ".Collector.collect_assets", autospec=True)
    @patch(PATH + ".Controller._get_template_dir", autospec=True)
    def test__parse_template(self, mock_gt, mock_col, mock_cr_assets, mock_j2):
        def ret_dict(block, inline_blocks):
            return {block: "DATA"}

        blocks = ["block_1", "block_2"]
        mock_cr_assets.return_value = {"main": "MAIN"}
        parser = mock_j2.return_value
        parser.parse_block.side_effect = ret_dict

        result = self.c._parse_template(blocks, "t_name", "content_data", "version")

        self.assertEqual("MAIN", result)
        mock_gt.assert_called_once_with(self.c, "t_name")
        mock_col.assert_called_once_with(template_dir=mock_gt.return_value, blocks=blocks, minify=self.c.minify, add_comment=self.c.auto_comments)
        mock_cr_assets.assert_called_once_with(self.c, assets_dict=mock_col.return_value, template_name="t_name", version="version")
        mock_j2.assert_called_once_with(template_dir=mock_gt.return_value, content_data="content_data", add_html_comment=self.c.auto_comments)

    def test__write_template_content(self):
        site_file = Mock()
        self.c.sites_directory.__truediv__.return_value.__truediv__.return_value = site_file

        self.c._write_template_content("template_name", "lang", "file_content",prefix='/some')
        site_file.write_text.assert_called_once_with("file_content")
        self.c.sites_directory.__truediv__.assert_called_once_with("some")
        self.c.sites_directory.__truediv__.return_value.__truediv__.assert_called_once_with("template_name_lang.html")
        self.assertEqual(1, len(self.c.build_artifacts))

    @patch(PATH+'.minify_html.minify')
    def test__write_template_content_with_minify(self, mock_min):
        site_file = Mock()
        self.c.sites_directory.__truediv__.return_value.__truediv__.return_value = site_file

        self.c._write_template_content("template_name", "lang", "file_content",prefix='/some')
        site_file.write_text.assert_called_once_with(mock_min.return_value)
        mock_min.assert_called_once_with('file_content',minify_css=self.c.minify,minify_js=self.c.minify,remove_processing_instructions=True)
        self.c.sites_directory.__truediv__.assert_called_once_with("some")
        self.c.sites_directory.__truediv__.return_value.__truediv__.assert_called_once_with("template_name_lang.html")
        self.assertEqual(1, len(self.c.build_artifacts))
        


    def test__get_template_dir(self):
        result = self.c._get_template_dir("template_name")

        self.assertEqual(self.c.template_directory.__truediv__.return_value, result)
        self.c.template_directory.__truediv__.assert_called_once_with("template_name")

    def test_build_not_supported(self):
        self.c._templates = [{"template_name": "t_name", "lang": "ua"}]

        with self.assertRaises(ValueError):
            self.c.build("m_name", "ua", "content_data_path")

    @patch(PATH + ".Controller._write_template_content", autospec=True)
    @patch(PATH + ".Controller._parse_template", autospec=True)
    @patch(PATH + ".Controller._get_contents", autospec=True)
    @patch(PATH + ".Controller._get_blocks", autospec=True)
    def test_build(self, m_get_blocks, m_get_contents, m_parse_template, m_write):
        self.c._templates = [{"template_name": "t_name", "lang": "ua"}]
        m_get_blocks.return_value = "blocks"
        m_get_contents.return_value = ("content_data")
        m_parse_template.return_value = "file_content"

        self.c.build("t_name", "ua", "content_data_path", prefix='prefix')

        m_get_blocks.assert_called_once_with(self.c, template_name="t_name")
        m_get_contents.assert_called_once_with(self.c, template_name="t_name", lang="ua", content_data_path="content_data_path")
        m_parse_template.assert_called_once_with(
            self.c, blocks="blocks", template_name="t_name", content_data="content_data", version=""
        )
        m_write.assert_called_once_with(self.c, template_name="t_name", lang="ua", file_content="file_content", prefix='prefix')

    @patch(PATH + ".Controller.build", autospec=True)
    def test_regenerate(self, mock_build):
        self.c._data_config = [{"template_name": "t_name", "lang": "en", "data_path": "some_path", "version": "vvvv", 'prefix': '/some/'}]
        self.c.regenerate()

        mock_build.assert_called_once_with(self.c, template_name="t_name", lang="en", content_data_path=Path("some_path"), version="vvvv", prefix='/some/')

    def test_artifacts(self):
        self.c.build_artifacts = [1111, 2222, 3333, 1111]
        expected = ["1111", "2222", "3333"]
        self.assertEqual(expected, self.c.artifacts)
