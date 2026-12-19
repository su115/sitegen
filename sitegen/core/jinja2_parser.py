from __future__ import annotations

from jinja2 import ChainableUndefined, Environment, FileSystemLoader, StrictUndefined, Template

from sitegen.core.config import Config
from sitegen.core.site import Block, Content

Lang = str
ContentType = str


class Jinja2Parser:
    def __init__(self, config: Config, content_data: Content, debug: bool = False) -> None:
        self.config = config
        self.template_dir = config.template_directory
        self.content_data = content_data
        self.env: Environment

        if not debug:  # pragma: no cover
            self._setup()

    def _setup(self) -> None:
        if self.config.jinja2_strict:
            self.env = Environment(
                loader=FileSystemLoader("."),
                undefined=StrictUndefined,
                autoescape=False,
            )
        else:
            self.env = Environment(
                loader=FileSystemLoader("."),
                undefined=ChainableUndefined,
                autoescape=False,
            )

    def _get_template(self, block: Block) -> Template:
        self.env.globals["raise"] = RuntimeError
        template_path = block.template_j2_path
        return self.env.get_template(str(template_path))

    def parse_block(self, block: Block, inline_blocks: dict[str, str]) -> dict[str, str]:
        print(f"Parse block: {block.block_name!r} ...", end="")
        template = self._get_template(block)
        inline_content = Content().setup_fields(**inline_blocks)  # type: ignore

        template_dictionary = {
            "c_data": self.content_data,
            "inline_blocks": inline_content,
        }
        result = template.render(**template_dictionary)

        print(" [OK]")

        return self._split_content(block.block_name, result)

    def _comment_result(self, block_name: str, data: str) -> str:
        if self.config.auto_comments:
            return "\n".join([f"<!-- {block_name} START -->", data, f"<!-- {block_name} END -->"])
        return data

    def _split_content(self, block_name: str, data: str) -> dict[str, str]:
        splited_data = data.split("<!-- SPLIT -->")
        if len(splited_data) == 1:
            return {block_name: self._comment_result(block_name, data)}
        result = {}
        for number, part in enumerate(splited_data):
            new_block_name = f"{block_name}_part{number + 1}"
            result[new_block_name] = self._comment_result(new_block_name, part)
        return result
