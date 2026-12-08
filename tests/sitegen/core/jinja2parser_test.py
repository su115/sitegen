from unittest import TestCase
from unittest.mock import ANY, MagicMock, Mock, patch

from sitegen.core.jinja2_parser import Jinja2Parser, StrictUndefined

PATH = "sitegen.core.jinja2_parser"


class Jinja2ParserTest(TestCase):
    @patch(PATH + ".FileSystemLoader", autospec=True)
    @patch(PATH + ".Environment", autospec=True)
    def test__get_template(self, mock_env, mock_fsl):
        template_dir = MagicMock()
        template_dir.__truediv__.return_value = "template_dir/b.j2"
        jp = Jinja2Parser(template_dir, "content_data", "content_keys",debug=False)
        block = Mock(block_name="block_name")
        mock_env.return_value.globals = {}
        expected_env = {"raise": RuntimeError}

        result = jp._get_template(block)

        mock_fsl.assert_called_once_with(".")
        mock_env.assert_called_once_with(
            loader=mock_fsl.return_value,
            undefined=StrictUndefined,
            autoescape=False,
        )
        self.assertEqual(expected_env, mock_env.return_value.globals)
        self.assertEqual(mock_env.return_value.get_template.return_value, result)
        mock_env.return_value.get_template.assert_called_once_with("template_dir/b.j2")

    @patch(PATH + ".Jinja2Parser._get_template", autospec=True)
    @patch(PATH + ".Jinja2Parser._split_content", autospec=True)
    def test_parse_block(self, mock_spl, mock_gt):
        jp = Jinja2Parser("block_dir", "content_data", "content_keys",debug=True)
        block = Mock(block_name="b1", content="block_cont")
        template = mock_gt.return_value

        result = jp.parse_block(block, inline_blocks={"some": "staff"})

        mock_gt.assert_called_once_with(jp, block)
        template.render.assert_called_once_with(c_keys="content_keys", c_data="content_data", inline_blocks=ANY)
        mock_spl.assert_called_once_with(jp, "b1", template.render.return_value)
        inline_dict = template.render.call_args.kwargs["inline_blocks"].get_content_dict()
        self.assertEqual({"some": "staff"}, inline_dict)
        self.assertEqual(mock_spl.return_value, result)

    def test__split_content_slit(self):
        data = "data1\n<!-- SPLIT -->\ndata2"
        expected = {"block_1_part1": "data1\n", "block_1_part2": "\ndata2"}
        jp = Jinja2Parser("block_dir", "content_data", "content_keys",debug=True)

        result = jp._split_content("block_1", data)

        self.assertEqual(expected, result)

    def test__split_content_not_slit(self):
        data = "data1\ndata2"
        expected = {"block_1": data}
        jp = Jinja2Parser("block_dir", "content_data", "content_keys", debug=True)

        result = jp._split_content("block_1", data)

        self.assertEqual(expected, result)

    

    def test_without_comments(self):
        expected =  'data'
        jp = Jinja2Parser("block_dir", "content_data", "content_keys",add_html_comment=False, debug=True)

        result = jp._comment_result('block_1','data')
        
        self.assertEqual(expected, result)


    def test_with_comments(self):
        expected =  '<!-- block_1 START -->\ndata\n<!-- block_1 END -->'
        jp = Jinja2Parser("block_dir", "content_data", "content_keys",add_html_comment=True, debug=True)

        result = jp._comment_result('block_1','data')
        
        self.assertEqual(expected, result)


