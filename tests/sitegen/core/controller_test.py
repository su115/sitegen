from unittest import TestCase
from unittest.mock import patch, Mock, MagicMock, call
from pathlib import Path
from sitegen.core.config import Config
from sitegen.core.controller import Controller

PATH = 'sitegen.core.controller'

class ControllerTest(TestCase):
    def setUp(self):
        self.cfg = MagicMock(spec=Config)
        self.cfg.css_asset_path = Path('css_asset_path')
        self.cfg.js_asset_path = Path('js_asset_path')
        self.cfg.sites_directory = Path('sites_directory')
        self.cfg.template_directory = Path('template_directory')
        self.cfg.minify = 'minify'
        self.cfg.auto_comments = 'auto_comments'


        self.c = Controller(self.cfg)

    def test_load_config(self):

        r = self.c.load_config()

        self.assertIs(self.c,r)
        self.cfg.load_config.assert_called_once()

    def test_initialize_skeleton(self):

        self.c.initialize_skeleton()

        self.cfg.init.assert_called_once()
   

    @patch(PATH+'.SchemaValidator',autospec=True)
    def test__validate_content(self, mock_v): 
        content = Mock()

        self.c._validate_content(content,'schema_path')

        mock_v.assert_called_once_with(5)
        mock_v.return_value.verify_json_by_path('schema_path', content.get_content_dict.return_value)

    
    def test__load_content(self):
        content_path = Mock()
        content_path.read_text.return_value = '{"fire": "house"}'

        r = self.c._load_content(content_path)

        self.assertTrue(hasattr(r,'fire'))
        self.assertEqual('house',r.fire)
       

    def test__create_asset_file(self):
        asset_file = MagicMock()
        self.cfg.sites_directory = MagicMock()
        self.cfg.sites_directory.__truediv__.return_value = asset_file

        r = self.c._create_asset_file('rel_path','content')

        self.assertEqual('rel_path', r)
        self.assertEqual([asset_file],self.c.build_artifacts)
        asset_file.parent.mkdir.assert_called_once_with(parents=True, exist_ok=True)
        asset_file.write_text.assert_called_once_with('content', encoding="utf-8")

    @patch(PATH+'.Controller._create_asset_file',autospec=True)
    def test__create_asset_links(self, mock_c):
        asset_dict = {'block_js': 'JS', 'block_css': 'CSS'}        
        mock_c.side_effect = ['css_rel','js_rel']
        expected = {'css_link': '<link rel="stylesheet" href="css_rel" />', 'js_link': '<script src="js_rel" defer></script>'}
        calls = [
call(self.c,Path('css_asset_path/template_name_xxxx.css'),'CSS'),
call(self.c,Path('js_asset_path/template_name_xxxx.js'),'JS'),
]

        r = self.c._create_asset_links(asset_dict,'template_name', '')

        mock_c.assert_has_calls(calls) 
        self.assertEqual(expected,r) 



    @patch(PATH+'.Controller._create_asset_file',autospec=True)
    def test__create_asset_links_another_version(self, mock_c):
        asset_dict = {'block_js': 'JS', 'block_css': 'CSS'}        
        mock_c.side_effect = ['css_rel','js_rel']
        expected = {'css_link': '<link rel="stylesheet" href="css_rel" />', 'js_link': '<script src="js_rel" defer></script>'}
        calls = [
call(self.c,Path('css_asset_path/template_name_xxxy.css'),'CSS'),
call(self.c,Path('js_asset_path/template_name_xxxy.js'),'JS'),
]

        r = self.c._create_asset_links(asset_dict,'template_name', 'xxxy')

        mock_c.assert_has_calls(calls) 
        self.assertEqual(expected,r) 


    @patch(PATH+'.Collector.collect_blocks',autospec=True)
    @patch(PATH+'.Controller._get_template_dir',autospec=True)
    def test__get_blocks(self, mock_t, mock_c):

        r = self.c._get_blocks('template_name')

        self.assertEqual(mock_c.return_value,r)
        mock_t.assert_called_once_with(self.c,'template_name')
        mock_c.assert_called_once_with(mock_t.return_value,'template_name')

    @patch(PATH+'.Controller._get_template_dir',autospec=True)
    @patch(PATH+'.Controller._load_content',autospec=True)
    @patch(PATH+'.Controller._validate_content',autospec=True)
    def test__get_contents(self, mock_v,mock_l,mock_t):
        mock_t.return_value = Path('template_dir')
        self.cfg.json_schema_disable = False

        r = self.c._get_contents('template_name','lang','content_data_path')

        self.assertEqual(mock_l.return_value,r)
        mock_l.assert_called_once_with(self.c,content_path='content_data_path')
        mock_v.assert_called_once_with(self.c,content=mock_l.return_value,schema_path=Path('template_dir/content_data.schema'))


    @patch(PATH+'.Controller._get_template_dir',autospec=True)
    @patch(PATH+'.Controller._load_content',autospec=True)
    @patch(PATH+'.Controller._validate_content',autospec=True)
    def test__get_contents_without_schema(self, mock_v,mock_l,mock_t):
        mock_t.return_value = Path('template_dir')
        self.cfg.json_schema_disable = True

        r = self.c._get_contents('template_name','lang','content_data_path')

        self.assertEqual(mock_l.return_value,r)
        mock_l.assert_called_once_with(self.c,content_path='content_data_path')
        mock_v.assert_not_called()


    
    @patch(PATH+'.Controller._create_asset_links',autospec=True)
    @patch(PATH+'.Jinja2Parser',autospec=True)
    @patch(PATH+'.Collector.collect_assets',autospec=True)
    @patch(PATH+'.Controller._get_template_dir',autospec=True)
    def test__parse_template(self,mock_t,mock_c,mock_j,mock_cc):
        mock_t.return_value = Path('template_dir')
        mock_j.return_value.parse_block.return_value = {'some':'data'}
        mock_cc.return_value = {'main':'data3221'}

        r = self.c._parse_template(['block_1'],'template_name','content_data','version')


        self.assertEqual('data3221',r)
        mock_t.assert_called_once_with(self.c,'template_name')
        mock_c.assert_called_once_with(template_dir=Path('template_dir'),blocks=['block_1'],minify='minify',add_comment='auto_comments')
        mock_cc.assert_called_once_with(self.c,assets_dict=mock_c.return_value,template_name='template_name', version='version')
        mock_j.assert_called_once_with(template_dir=Path('template_dir'),content_data='content_data', add_html_comment='auto_comments')
        mock_j.return_value.parse_block.assert_called_once_with(block='block_1',inline_blocks={'main':'data3221','some':'data'})



    @patch(PATH+'.minify_html.minify',autospec=True)
    def test__write_template_content(self, mock_m):
        self.cfg.sites_directory = MagicMock()
        
        site_file = self.cfg.sites_directory.__truediv__.return_value.__truediv__.return_value

        
        self.c._write_template_content('template_name','lang','file_content', prefix='/prefix')

        self.assertEqual([site_file],self.c.build_artifacts)
        site_file.write_text.assert_called_once_with(mock_m.return_value)
        site_file.parent.mkdir.assert_called_once_with(parents=True, exist_ok=True)
        mock_m.assert_called_once_with('file_content',minify_css='minify',minify_js='minify',remove_processing_instructions=True)

    @patch(PATH+'.minify_html.minify',autospec=True)
    def test__write_template_content_without_minify(self, mock_m):
        self.cfg.sites_directory = MagicMock()
        self.cfg.minify = False 
        site_file = self.cfg.sites_directory.__truediv__.return_value.__truediv__.return_value

        
        self.c._write_template_content('template_name','lang','file_content', prefix='/prefix')

        self.assertEqual([site_file],self.c.build_artifacts)
        site_file.write_text.assert_called_once_with('file_content')
        site_file.parent.mkdir.assert_called_once_with(parents=True, exist_ok=True)
        mock_m.assert_not_called()


    def test__get_template_dir(self):
        
        r = self.c._get_template_dir('template_name')

        self.assertEqual(Path('template_directory/template_name'),r)

    def test_failed_build(self):
        self.cfg.templates = []

        with self.assertRaises(ValueError):
            self.c.build('template_name','lang','content_data_path','version','prefix')


    @patch(PATH+'.Controller._write_template_content',autospec=True)
    @patch(PATH+'.Controller._parse_template',autospec=True)
    @patch(PATH+'.Controller._get_contents',autospec=True)
    @patch(PATH+'.Controller._get_blocks',autospec=True)
    def test_build(self, mock_b,mock_c,mock_p,mock_w):
        self.cfg.templates = [{'template_name':'template_name','lang':'lang'}]

        self.c.build('template_name','lang','content_data_path','version','prefix')

        mock_b.assert_called_once_with(self.c,template_name='template_name')
        mock_c.assert_called_once_with(self.c,template_name='template_name',lang='lang',content_data_path='content_data_path')
        mock_p.assert_called_once_with(self.c,blocks=mock_b.return_value,template_name='template_name',content_data=mock_c.return_value,version='version')
        mock_w.assert_called_once_with(self.c,template_name='template_name',lang='lang',file_content=mock_p.return_value, prefix='prefix')


    @patch(PATH+'.Controller._gen_sitemap_and_robots',autospec=True)
    @patch(PATH+'.Controller.build',autospec=True)
    def test_regenerate(self,mock_b, mock_g):
        self.cfg.data_config = [
{
'template_name': 't',
'lang': 'l',
'data_path': 'data_path',
'version': 'version',
'prefix': 'prefix',
}
]

        self.c.regenerate()

        mock_b.assert_called_once_with(self.c,
template_name='t',
lang='l',
content_data_path=Path('data_path'),
version='version',
prefix='prefix',
)
        mock_g.assert_called_once()

    @patch(PATH+'.SiteMapper',autospec=True)
    def test__gen_sitemap_and_robots(self, mock_s):
        site_mapper = mock_s.return_value.setup.return_value

        self.c._gen_sitemap_and_robots()

        site_mapper.write_robots.assert_called_once()
        site_mapper.write_sitemap.assert_called_once()        

    def test_artifacts(self):
        self.c.build_artifacts = ['a','b','b']

        r = self.c.artifacts

        self.assertEqual(['a','b'],r)


