from __future__ import annotations

from jinja2 import ChainableUndefined, Environment, FileSystemLoader, StrictUndefined, Template
from markupsafe import Markup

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
                autoescape=True,
            )
        else:
            self.env = Environment(
                loader=FileSystemLoader("."),
                undefined=ChainableUndefined,
                autoescape=True,
            )

    def _get_template(self, block: Block) -> Template:
        self.env.globals["raise"] = RuntimeError
        template_path = block.template_j2_path
        return self.env.get_template(str(template_path))

    def parse_block(self, block: Block, inline_blocks: dict[str, Markup | str]) -> dict[str, Markup]:
        print(f"Parse block: {block.block_name!r} ...", end="")
        template = self._get_template(block)
        inline_content = Content().setup_fields(**inline_blocks)  # type: ignore

        template_dictionary = {
            "c_data": self.content_data,
            "inline_blocks": inline_content,
        }
        result = template.render(**template_dictionary)

        print(" [OK]")

        parts = self._split_content(block.block_name, result)
        return {name: Markup(html) for name, html in parts.items()}

    def _comment_result(self, block_name: str, data: str) -> str:
        if self.config.auto_comments:
            return "\n".join([f"<!-- {block_name} START -->", data, f"<!-- {block_name} END -->"])
        return data

    def _split_content(self, block_name: str, data: str) -> dict[str, str]:
        parts = data.split("<!-- SPLIT -->")
        if len(parts) == 1:
            return {block_name: self._comment_result(block_name, data)}
        result = {}
        for number, part in enumerate(parts):
            new_block_name = f"{block_name}_part{number + 1}"
            result[new_block_name] = self._comment_result(new_block_name, part)
        return result
