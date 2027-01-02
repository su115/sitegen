from unittest import TestCase
from unittest.mock import ANY, MagicMock, Mock, patch

from markupsafe import Markup
from sitegen.core.jinja2_parser import Jinja2Parser, StrictUndefined, ChainableUndefined

PATH = "sitegen.core.jinja2_parser"


class Jinja2ParserTest(TestCase):
    @patch(PATH + ".FileSystemLoader", autospec=True)
    @patch(PATH + ".Environment", autospec=True)
    def test__get_template(self, mock_env, mock_fsl):
        template_dir = MagicMock()
        jp = Jinja2Parser(Mock(template_dir=template_dir), "content_data", debug=False)
        block = Mock(block_name="block_name", template_j2_path="template_dir/b.j2")
        mock_env.return_value.globals = {}
        expected_env = {"raise": RuntimeError}

        result = jp._get_template(block)

        mock_fsl.assert_called_once_with(".")
        mock_env.assert_called_once_with(
            loader=mock_fsl.return_value,
            undefined=StrictUndefined,
            autoescape=True,
        )
        self.assertEqual(expected_env, mock_env.return_value.globals)
        self.assertEqual(mock_env.return_value.get_template.return_value, result)
        mock_env.return_value.get_template.assert_called_once_with("template_dir/b.j2")

    @patch(PATH + ".Jinja2Parser._get_template", autospec=True)
    @patch(PATH + ".Jinja2Parser._split_content", autospec=True)
    def test_parse_block(self, mock_spl, mock_gt):
        jp = Jinja2Parser(Mock(template_dir="block_dir"), "content_data", debug=True)
        block = Mock(block_name="b1", content="block_cont")
        template = mock_gt.return_value
        mock_spl.return_value = {'name': 'value'}

        result = jp.parse_block(block, inline_blocks={"some": "staff"})

        mock_gt.assert_called_once_with(jp, block)
        template.render.assert_called_once_with(c_data="content_data", inline_blocks=ANY)
        mock_spl.assert_called_once_with(jp, "b1", template.render.return_value)
        inline_dict = template.render.call_args.kwargs["inline_blocks"].get_content_dict()
        self.assertEqual({"some": "staff"}, inline_dict)
        self.assertEqual({'name': Markup('value')}, result)

    def test__split_content_slit(self):
        data = "data1\n<!-- SPLIT -->\ndata2"
        expected = {"block_1_part1": "data1\n", "block_1_part2": "\ndata2"}
        jp = Jinja2Parser(Mock(template_dir="block_dir",auto_comments=False), "content_data", debug=True)

        result = jp._split_content("block_1", data)

        self.assertEqual(expected, result)

    def test__split_content_not_slit(self):
        data = "data1\ndata2"
        expected = {"block_1": data}
        jp = Jinja2Parser(Mock(template_dir="block_dir",auto_comments=False), "content_data", debug=True)

        result = jp._split_content("block_1", data)

        self.assertEqual(expected, result)

    

    def test_without_comments(self):
        expected =  'data'
        jp = Jinja2Parser(Mock(template_dir="block_dir",auto_comments=False), "content_data", debug=True)

        result = jp._comment_result('block_1','data')
        
        self.assertEqual(expected, result)


    def test_with_comments(self):
        expected =  '<!-- block_1 START -->\ndata\n<!-- block_1 END -->'
        jp = Jinja2Parser(Mock(template_dir="block_dir",auto_comments=True), "content_data", debug=True)

        result = jp._comment_result('block_1','data')
        
        self.assertEqual(expected, result)

    @patch(PATH+'.Environment',autospec=True)
    def test_setup_strict(self, mock_e):
        jp = Jinja2Parser(Mock(template_dir="block_dir",jinja2_strict=True), "content_data", debug=True)

        jp._setup()

        self.assertEqual(mock_e.return_value,jp.env)
        mock_e.assert_called_once_with(loader=ANY,undefined=StrictUndefined,autoescape=True)

 
    @patch(PATH+'.Environment',autospec=True)
    def test_setup_not_strict(self, mock_e):
        jp = Jinja2Parser(Mock(template_dir="block_dir",jinja2_strict=False), "content_data", debug=True)

        jp._setup()

        self.assertEqual(mock_e.return_value,jp.env)
        mock_e.assert_called_once_with(loader=ANY,undefined=ChainableUndefined,autoescape=True)

               
