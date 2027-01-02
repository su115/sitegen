from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import htmlmin as minify_html

from sitegen.core.collector import ENTRY_POINT, Collector
from sitegen.core.config import Config
from sitegen.core.jinja2_parser import Jinja2Parser
from sitegen.core.site import Block, Content
from sitegen.core.validate_json import SchemaValidator
from sitegen.helpers.safe_path import SafePath
from sitegen.helpers.sitemapper import SiteMapper


class Controller:
    def __init__(self, config: Config) -> None:
        self.c = config

    def load_config(self) -> Controller:
        self.c.load_config()
        return self

    def initialize_skeleton(self) -> None:
        self.c.init()

    def _validate_content(self, content: Content, schema_path: Path) -> None:
        sc = SchemaValidator(5, True)
        sc.verify_json_by_path(schema_path, content.get_content_dict())
        print(f"Validate {schema_path}.")

    def _load_content(self, content_path: Path) -> Content:
        raw_content = content_path.read_text(encoding="utf-8")
        content_dict: dict[str, Any] = json.loads(raw_content)
        return Content().setup_fields(**content_dict)

    def _get_blocks(self, template_name: str) -> list[Block]:
        return Collector.collect_blocks(self.c.template_directory, template_name)

    def _get_contents(self, template_name: str, content_data_path: Path) -> Content:
        template_dir = self._get_template_dir(template_name)
        content_data = self._load_content(content_path=content_data_path)
        if not self.c.json_schema_disable:
            content_data_schema_path = template_dir / "content_data.schema"
            self._validate_content(content=content_data, schema_path=content_data_schema_path)
        return content_data

    def _parse_template(self, blocks: list[Block], template_name: str, content_data: Content) -> str:
        block_dict = Collector.write_assets(config=self.c, template_name=template_name, blocks=blocks)
        parser = Jinja2Parser(content_data=content_data, config=self.c)
        for block in blocks:
            block_dict.update(parser.parse_block(block=block, inline_blocks=block_dict))
        return block_dict[ENTRY_POINT]

    def _write_template_content(self, site_name: str, file_content: str, prefix: str = "") -> None:
        site_file = self.c.sites_directory / prefix.lstrip("/") / site_name
        safe_site_file = SafePath(str(site_file))

        if self.c.minify:
            file_content = minify_html.minify(file_content, remove_comments=True, remove_empty_space=True)
        safe_site_file.write_text_if_changed(file_content)
        print(f"Generated: {site_file!s} [OK]")

    def _get_template_dir(self, template_name: str) -> Path:
        return self.c.template_directory / template_name

    def build(self, content_data_path: Path, site_name: str, prefix: str = "") -> None:
        self.c.check_site_name(prefix=prefix, site_name=site_name)
        template_name = self.c.get_data_config_value("template_name", site_name=site_name, prefix=prefix)

        blocks = self._get_blocks(template_name=template_name)

        content_data = self._get_contents(template_name=template_name, content_data_path=content_data_path)

        file_content = self._parse_template(blocks=blocks, template_name=template_name, content_data=content_data)
        self._write_template_content(site_name=site_name, file_content=file_content, prefix=prefix)

    def regenerate(self) -> None:
        for t_dict in self.c.data_config:
            self.build(
                content_data_path=Path(t_dict["data_path"]),
                site_name=t_dict["site_name"],
                prefix=t_dict["prefix"],
            )
        self._gen_sitemap_and_robots()

    def _gen_sitemap_and_robots(self) -> None:
        site_mapper = SiteMapper().setup(self.c)
        site_mapper.write_robots()
        site_mapper.write_sitemap()


if __name__ == "__main__":  # pragma: no cover
    import sys

    print(sys.argv)
#
#    if len(sys.argv) == 4:
#        data_path = sys.argv[3]
#        sname = sys.argv[1]
#        lang = sys.argv[2]
#        config = Config()
#        c = Controller(config)
#        c.load_config()
#        c.build(sname, lang, Path(data_path))
#    else:
#        print("Example: python3 sitegen/core/cli_core3.py example en  data/main_common.json")
