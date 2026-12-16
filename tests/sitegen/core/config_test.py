from unittest import TestCase
from unittest.mock import patch, Mock, call, MagicMock
from pathlib import Path
from sitegen.core.config import Config, CONFIG_SCHEMA_PATH, BASE_PATH

PATH = 'sitegen.core.config'

class ConfigTest(TestCase):

    @patch(PATH+'.Config._setup_fields',autospec=True)
    @patch(PATH+'.Config._validate_schema',autospec=True)
    @patch(PATH+'.yaml.safe_load',autospec=True)
    def test_load_config_not_found(self, mock_y, mock_v, mock_s):
        c = Config()
        c.config_path = Mock()
        c.config_path.exists.return_value = False

        with self.assertRaises(ValueError):
            c.load_config()

     
        mock_y.assert_not_called()
        mock_v.assert_not_called()
        mock_s.assert_not_called()




    @patch(PATH+'.Config._setup_fields',autospec=True)
    @patch(PATH+'.Config._validate_schema',autospec=True)
    @patch(PATH+'.yaml.safe_load',autospec=True)
    def test_load_config(self, mock_y, mock_v, mock_s):
        c = Config()
        c.config_path = Mock()
        c.config_path.exists.return_value = True

        r = c.load_config()

        self.assertIs(c,r)
        mock_y.assert_called_once_with(c.config_path.read_text.return_value)
        mock_v.assert_called_once_with(c,config_yaml=mock_y.return_value)
        mock_s.assert_called_once_with(c,config_yaml=mock_y.return_value)

    @patch(PATH+'.SchemaValidator',autospec=True)
    def test_validate(self, mock_v):
        c = Config()

        c._validate_schema('some data')

        mock_v.assert_called_once_with(5)
        mock_v.return_value.verify_json_by_path.assert_called_once_with(CONFIG_SCHEMA_PATH, 'some data')

    
    def test_setup_fields(self):
        expected = {
            "template_directory": Path("./templates/"),
            "sites_directory": Path("./generation_artifacts"),
            "js_asset_path": Path("/assets/js/"),
            "css_asset_path": Path("/assets/css/"),
            "source_dir": Path('./source_dir'),
            "json_schema_disable": True,
            "minify": True,
            "auto_comments": True,
            "site_url": 'http://test.me/',
            "templates": 'expected_templates',
            "data_config": 'expected_data_config',
        }
        c = Config()

        c._setup_fields(expected)

        for k,v in expected.items():
            self.assertEqual(v, getattr(c,k))

    @patch(PATH+'.Config._create_directories',autospec=True)
    @patch(PATH+'.Config.load_config',autospec=True)
    @patch(PATH+'.shutil.copy',autospec=True)
    def test_init_not_found(self, mock_c, mock_l, mock_d):
        c = Config()
        c.config_path = Mock()
        c.config_path.is_file.return_value = False

        c.init()

        mock_c.assert_called_once_with(BASE_PATH / "skel/sitegen.yaml",c.config_file)

        mock_l.assert_called_once()
        mock_d.assert_called_once()
    

    @patch(PATH+'.Config._create_directories',autospec=True)
    @patch(PATH+'.Config.load_config',autospec=True)
    @patch(PATH+'.shutil.copy',autospec=True)
    def test_init_found(self, mock_c, mock_l, mock_d):
        c = Config()
        c.config_path = Mock()
        c.config_path.is_file.return_value = True

        c.init()

        mock_c.assert_not_called()
        mock_l.assert_called_once()
        mock_d.assert_called_once()
    

    def test__create_directories_not_clean(self):
        c = Config()
        c.template_directory = Mock()
        c.template_directory.exists.return_value = True
        c.sites_directory = Mock()
        c.sites_directory.exists.return_value = True

        with self.assertRaises(ValueError):
            c._create_directories()


    @patch(PATH+'.shutil.copytree',autospec=True)
    @patch(PATH+'.Config._create_sym_link',autospec=True)
    def test__create_directories(self, mock_c, mock_s):
        c = Config()
        c.template_directory = Mock()
        c.template_directory.exists.return_value = False
        c.sites_directory = Mock()
        c.sites_directory.exists.return_value = False
        calls = [
    call(BASE_PATH / "skel/block",c.template_directory,dirs_exist_ok=True),
    call(BASE_PATH / "skel/json_backbone", "./data",dirs_exist_ok=True)
]
        
        c._create_directories()

        mock_c.assert_called_once()
        mock_s.assert_has_calls(calls)


    def test__create_sym_link(self):
        c = Config()
        c.source_dir = Mock()
        c.sites_directory = MagicMock()

        c._create_sym_link()

        c.source_dir.mkdir.assert_called_once_with(exist_ok=True, parents=True)
        new_path = c.sites_directory.__truediv__.return_value
        new_path.symlink_to.assert_called_once_with(c.source_dir.resolve.return_value, target_is_directory=True)
