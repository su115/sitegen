from unittest import TestCase
from unittest.mock import MagicMock, Mock, patch, call
from pathlib import Path
from sitegen.core.site import Block
from sitegen.core.collector import Collector

PATH = "sitegen.core.collector"


class CollectorLoadStructureTest(TestCase):
    @patch(PATH + ".json.loads")
    def test_ok(self, mock_load):
        structure_file = MagicMock()
        template_dir = MagicMock()
        template_dir.__truediv__.return_value.__truediv__.return_value = structure_file
        structure_file.exists.return_value = True

        result = Collector.load_structure(template_dir,'template_name')

        self.assertEqual(mock_load.return_value, result)
        mock_load.assert_called_once_with(structure_file.read_text.return_value)
        structure_file.exists.assert_called_once()

    @patch(PATH + ".json.loads")
    def test_file_not_found(self, mock_load):
        structure_file = MagicMock()
        template_dir = MagicMock()
        template_dir.__truediv__.return_value.__truediv__.return_value = structure_file
        structure_file.exists.return_value = False

        with self.assertRaises(ValueError):
            Collector.load_structure(template_dir, 'template_name')

        mock_load.assert_not_called()


class CollectorCollectBlocks(TestCase):
    @patch(PATH + ".Collector._setup_blocks",autospec=True)
    @patch(PATH + ".Collector._setup_blocks_order", autospec=True)
    @patch(PATH + ".Collector.load_structure", autospec=True)
    def test_ok(self, mock_load, mock_hsetup, mock_s):
        data = [{"block_name": "test_block"}]
        mock_load.return_value = data

        result = Collector.collect_blocks("t_dir", "t_name")

        self.assertEqual(mock_hsetup.return_value, result)
        mock_s.assert_called_once()
        mock_hsetup.assert_called_once()
        block = mock_hsetup.call_args.args[0][0]
        self.assertEqual("t_name", block.template_name)
        self.assertEqual("test_block", block.block_name)
        self.assertEqual([], block.inline_blocks)


def get_asset_content(t, b, n):
    return f"{t}/{b}{n}"


def get_same(e):
    return e


class CollectorCollectAssetsTest(TestCase):
    @patch(PATH + ".rjsmin.jsmin", side_effect=get_same, autospec=True)
    @patch(PATH + ".rcssmin.cssmin", side_effect=get_same, autospec=True)
    def test_with_minify(self, mock_css, mock_js):
        expected = {'block_css': 't_dir/b2.css\nt_dir/b1.css', 'block_js': 't_dir/b2.js\nt_dir/b1.js'}
        b1 = Mock(block_name="b1")
        b1.content_css.return_value = 't_dir/b1.css'
        b1.content_js.return_value = 't_dir/b1.js'
        b2 = Mock(block_name="b2")
        b2.content_css.return_value = 't_dir/b2.css'
        b2.content_js.return_value = 't_dir/b2.js'

        result = Collector.collect_assets([b1,b2], minify=True)
        print(result)
        self.assertEqual(expected, result)
        mock_css.assert_called_once_with(expected["block_css"])
        mock_js.assert_called_once_with(expected["block_js"])

    @patch(PATH + ".rjsmin.jsmin", autospec=True)
    @patch(PATH + ".rcssmin.cssmin",  autospec=True)
    def test_without_minify(self, mock_css, mock_js):
        expected = {'block_css': 't_dir/b2.css\nt_dir/b1.css', 'block_js': 't_dir/b2.js\nt_dir/b1.js'}
        b1 = Mock(block_name="b1")
        b1.content_css.return_value = 't_dir/b1.css'
        b1.content_js.return_value = 't_dir/b1.js'
        b2 = Mock(block_name="b2")
        b2.content_css.return_value = 't_dir/b2.css'
        b2.content_js.return_value = 't_dir/b2.js'


        result = Collector.collect_assets([b1,b2], minify=False)

        self.assertEqual(expected, result)
        mock_css.assert_not_called()
        mock_js.assert_not_called()

    @patch(PATH + ".rjsmin.jsmin", autospec=True)
    @patch(PATH + ".rcssmin.cssmin",  autospec=True)
    def test_with_comments(self, mock_css, mock_js):
        expected =  {'block_css': '/* b2 START */\nt_dir/b2.css\n/* b2 END */\n/* b1 START */\nt_dir/b1.css\n/* b1 END */', 'block_js': '/* b2 START */\nt_dir/b2.js\n/* b2 END */\n/* b1 START */\nt_dir/b1.js\n/* b1 END */'}
        b1 = Mock(block_name="b1")
        b1.content_css.return_value = 't_dir/b1.css'
        b1.content_js.return_value = 't_dir/b1.js'
        b2 = Mock(block_name="b2")
        b2.content_css.return_value = 't_dir/b2.css'
        b2.content_js.return_value = 't_dir/b2.js'

        result = Collector.collect_assets([b1,b2], minify=False, add_comment=True)

        self.assertEqual(expected, result)
        mock_css.assert_not_called()
        mock_js.assert_not_called()




class SetupOrderTest(TestCase):
    def test_empty(self):
        with self.assertRaises(ValueError):
            Collector._setup_blocks_order([])

    def test_same_block_names(self):
        blocks = [Block("templ", "aa", []), Block("templ", "aa", [])]
        with self.assertRaises(ValueError):
            Collector._setup_blocks_order(blocks)

    def test_block_order(self):
        blocks = [
            Block("t", "aa", ["ee"]),
            Block("t", "bb", []),
            Block("t", "cc", ["dd", "bb"]),
            Block("t", "dd", []),
            Block("t", "ee", []),
            Block("t", "main", ["aa", "bb", "cc"]),
        ]
        expected_order = ["ee", "aa", "bb", "dd", "cc", "main"]

        r_blocks = Collector._setup_blocks_order(blocks)

        result = [b.block_name for b in r_blocks]
        self.assertEqual(expected_order, result)

    def test_entry_point_exists(self):
        blocks = [
            Block("t", "aa", ["ee"]),
            Block("t", "bb", []),
            Block("t", "cc", ["dd", "bb"]),
            Block("t", "dd", []),
            Block("t", "ee", []),
        ]
        with self.assertRaises(ValueError):
            Collector._setup_blocks_order(blocks)

    def test_cycle(self):
        blocks = [
            Block("t", "aa", ["ee"]),
            Block("t", "bb", ["cc"]),
            Block("t", "cc", ["dd", "bb"]),
            Block("t", "dd", []),
            Block("t", "ee", []),
            Block("t", "main", ["aa", "bb", "cc"]),
        ]
        with self.assertRaises(ValueError):
            Collector._setup_blocks_order(blocks)

    def test_not_part_of_tree(self):
        blocks = [
            Block("t", "aa", ["e1111111"]),
            Block("t", "bb", []),
            Block("t", "cc", ["dd", "bb"]),
            Block("t", "dd", []),
            Block("t", "ee", []),
            Block("t", "main", ["aa", "bb", "cc"]),
        ]
        with self.assertRaises(ValueError):
            Collector._setup_blocks_order(blocks)



class SetupBlockTest(TestCase):
    def test_is_not_directory(self):
        template_dir = Mock()
        template_dir.is_dir.return_value = False

        with self.assertRaises(ValueError):
            Collector._setup_blocks('block_list', template_dir,'template_name')

    def test_normal_setup(self):
        template_dir = MagicMock()
        template_dir.is_dir.return_value = True

        pb1 = Mock(stem='main')
        pb2 = Mock(stem='a_block')
        template_dir.rglob.return_value = [pb2,pb1]
        b_path = template_dir.__truediv__.return_value.__truediv__.return_value
        b1 = Mock(block_name='main')
        b2 = Mock(block_name='a_block')
        
        Collector._setup_blocks([b2,b1],template_dir,'template_name')

        
        b1.setup.assert_called_once_with(b_path)
        b2.setup.assert_called_once_with(pb2)


    def test_block_not_found(self):
        template_dir = MagicMock()
        template_dir.is_dir.return_value = True

        pb1 = Mock(stem='main')
        pb2 = Mock(stem='b_block')
        template_dir.rglob.return_value = [pb2,pb1]
        b_path = template_dir.__truediv__.return_value.__truediv__.return_value
        b1 = Mock(block_name='main')
        b2 = Mock(block_name='a_block')
        
        with self.assertRaises(ValueError):
            Collector._setup_blocks([b2,b1],template_dir,'template_name')

        



class WriteAssetsTest(TestCase):
    @patch(PATH + '.SafePath', autospec=True)
    @patch(PATH + '.Collector.collect_assets',autospec=True)
    def test_write_assets(self, mock_c, mock_s):
        mock_c.return_value = {'block_css':'CSS', 'block_js': 'JS'}
        config = MagicMock()
        config.sites_directory.__truediv__.return_value = 'sites_directory'
        js_rel_path = config.js_asset_path.__truediv__.return_value
        css_rel_path = config.css_asset_path.__truediv__.return_value
        js_rel_path.__str__.return_value = '/js_rel_path'
        css_rel_path.__str__.return_value = '/css_rel_path'
        calls = [call('CSS',encoding='utf-8'),call('JS',encoding='utf-8')]
        sites_directory_calls = [call('css_rel_path'),call('js_rel_path')]
        expected = {'css_link': '/css_rel_path','js_link':'/js_rel_path'}

        result = Collector.write_assets(config=config, blocks='blocks', template_name='template_name')

        config.css_asset_path.__truediv__.assert_called_once_with('template_name_2c56c360580420d293172f42d85dfbed.css')
        
        config.js_asset_path.__truediv__.assert_called_once_with('template_name_5bc06f5800d415cc95e1349edbaca425.js')
        mock_s.return_value.write_text_if_changed.assert_has_calls(calls)
        self.assertEqual(expected,result)
        config.sites_directory.__truediv__.assert_has_calls(sites_directory_calls)
        

class CheckBlockNameFile(TestCase):
    def test__check_block_name_files_ok(self):
        f1 = Path('templates/f1.j2')
        f2 = Path('templates/lib/f2.j2')
        template_dir = Mock()
        template_dir.rglob.return_value = [f1,f2]      

        Collector._check_block_name_files(template_dir)

    def test__check_block_name_files_err(self):
        f1 = Path('templates/f1.j2')
        f2 = Path('templates/lib/f1.j2')
        template_dir = Mock()
        template_dir.rglob.return_value = [f1,f2]      

        with self.assertRaises(ValueError): 
            Collector._check_block_name_files(template_dir)


