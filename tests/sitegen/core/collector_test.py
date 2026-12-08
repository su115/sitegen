from unittest import TestCase
from unittest.mock import MagicMock, Mock, patch

from sitegen.core.collector import Collector

PATH = "sitegen.core.collector"


class CollectorLoadStructureTest(TestCase):
    @patch(PATH + ".json.loads")
    def test_ok(self, mock_load):
        structure_file = MagicMock()
        template_dir = MagicMock()
        template_dir.__truediv__.return_value = structure_file
        structure_file.exists.return_value = True

        result = Collector.load_structure(template_dir)

        self.assertEqual(mock_load.return_value, result)
        mock_load.assert_called_once_with(structure_file.read_text.return_value)
        structure_file.exists.assert_called_once()

    @patch(PATH + ".json.loads")
    def test_file_not_found(self, mock_load):
        structure_file = MagicMock()
        template_dir = MagicMock()
        template_dir.__truediv__.return_value = structure_file
        structure_file.exists.return_value = False

        with self.assertRaises(ValueError):
            Collector.load_structure(template_dir)

        mock_load.assert_not_called()


class CollectorCollectBlocks(TestCase):
    @patch(PATH + ".BlockHandler.setup_blocks", autospec=True)
    @patch(PATH + ".Collector.load_structure", autospec=True)
    def test_ok(self, mock_load, mock_hsetup):
        data = [{"block_name": "test_block"}]
        mock_load.return_value = data

        result = Collector.collect_blocks("t_dir", "t_name")

        self.assertEqual(mock_hsetup.return_value, result)
        mock_hsetup.assert_called_once()
        block = mock_hsetup.call_args.args[0][0]
        self.assertEqual("t_name", block.template_name)
        self.assertEqual("test_block", block.block_name)
        self.assertEqual([], block.inline_blocks)


class CollectorGetAssetContent(TestCase):
    def test_empty(self):
        asset_file = Mock()
        asset_file.exists.return_value = False
        template_dir = MagicMock()
        template_dir.__truediv__.return_value = asset_file

        result = Collector._get_asset_content(template_dir, "test_block", "style.css")

        self.assertEqual("", result)
        template_dir.__truediv__.assert_called_with("test_blockstyle.css")

    def test_ok(self):
        asset_file = Mock()
        asset_file.exists.return_value = True
        template_dir = MagicMock()
        template_dir.__truediv__.return_value = asset_file

        result = Collector._get_asset_content(template_dir, "test_block", "style.css")

        self.assertEqual(asset_file.read_text.return_value, result)
        template_dir.__truediv__.assert_called_with("test_blockstyle.css")
        asset_file.read_text.assert_called_once_with(encoding="utf-8")


def get_asset_content(t, b, n):
    return f"{t}/{b}{n}"


def get_same(e):
    return e


class CollectorCollectAssetsTest(TestCase):
    def setUp(self):
        self.expected_with_comments =  {'block_css': '/* b2 START */\nt_dir/b2.css\n/* b2 END */\n/* b1 START */\nt_dir/b1.css\n/* b1 END */', 'block_js': '/* b2 START */\nt_dir/b2.js\n/* b2 END */\n/* b1 START */\nt_dir/b1.js\n/* b1 END */'}

        self.expected = {'block_css': 't_dir/b2.css\nt_dir/b1.css', 'block_js': 't_dir/b2.js\nt_dir/b1.js'}
        self.blocks = [Mock(block_name="b1"), Mock(block_name="b2")]

    @patch(PATH + ".rjsmin.jsmin", side_effect=get_same, autospec=True)
    @patch(PATH + ".rcssmin.cssmin", side_effect=get_same, autospec=True)
    @patch(PATH + ".Collector._get_asset_content", autospec=True)
    def test_with_minify(self, mock_gac, mock_css, mock_js):
        mock_gac.side_effect = get_asset_content

        result = Collector.collect_assets(self.blocks, "t_dir", minify=True)
        print(result)
        self.assertEqual(self.expected, result)
        self.assertEqual("b1", self.blocks[0].block_name)
        self.assertEqual("b2", self.blocks[1].block_name)
        mock_css.assert_called_once_with(self.expected["block_css"])
        mock_js.assert_called_once_with(self.expected["block_js"])

    @patch(PATH + ".rjsmin.jsmin", autospec=True)
    @patch(PATH + ".rcssmin.cssmin",  autospec=True)
    @patch(PATH + ".Collector._get_asset_content", autospec=True)
    def test_without_minify(self, mock_gac, mock_css, mock_js):
        mock_gac.side_effect = get_asset_content

        result = Collector.collect_assets(self.blocks, "t_dir", minify=False)

        self.assertEqual(self.expected, result)
        self.assertEqual("b1", self.blocks[0].block_name)
        self.assertEqual("b2", self.blocks[1].block_name)
        mock_css.assert_not_called()
        mock_js.assert_not_called()

    @patch(PATH + ".rjsmin.jsmin", autospec=True)
    @patch(PATH + ".rcssmin.cssmin",  autospec=True)
    @patch(PATH + ".Collector._get_asset_content", autospec=True)
    def test_with_comments(self, mock_gac, mock_css, mock_js):
        mock_gac.side_effect = get_asset_content

        result = Collector.collect_assets(self.blocks, "t_dir", minify=False, add_comment=True)

        self.assertEqual(self.expected_with_comments, result)
        self.assertEqual("b1", self.blocks[0].block_name)
        self.assertEqual("b2", self.blocks[1].block_name)
        mock_css.assert_not_called()
        mock_js.assert_not_called()


