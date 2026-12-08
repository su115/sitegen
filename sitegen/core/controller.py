from __future__ import annotations

import copy
import json
import shutil
from datetime import datetime
from pathlib import Path
from typing import Any

import minify_html
import yaml

from sitegen.core.collector import Collector
from sitegen.core.jinja2_parser import Jinja2Parser
from sitegen.core.site import ENTRY_POINT, Block, Content
from sitegen.core.validate_json import SchemaValidator

BASE_PATH = Path(__file__).resolve().parent.parent
CONFIG_SCHEMA_PATH = BASE_PATH / "config_schema.json"


class Controller:
    def __init__(self, config_file: str = "sitegen.yaml") -> None:
        self.config_file = config_file
        self._templates: list[dict[str, str]] = []

        self.json_directory: Path
        self.template_directory: Path
        self.sites_directory: Path
        self.keys_schema_disable: bool = False
        self.stun_version: bool = False
        self.minify: bool = False
        self.auto_comments: bool = False
        self.js_asset_path: Path
        self.css_asset_path: Path

        self.build_artifacts: list[Path] = []

    @property
    def templates(self) -> list[dict[str, str]]:
        return copy.deepcopy(self._templates)

    @property
    def data_config(self) -> list[dict[str, str]]:
        return copy.deepcopy(self._data_config)

    def load_config(self) -> Controller:
        config_path = Path(self.config_file)
        if not config_path.exists():
            raise ValueError(f"Config {self.config_file} not found!")

        raw_config_yaml = config_path.read_text(encoding="utf-8")
        config_yaml = yaml.safe_load(raw_config_yaml)

        sc = SchemaValidator(5)
        sc.verify_json_by_path(CONFIG_SCHEMA_PATH, config_yaml)

        self.js_asset_path = Path(config_yaml["js_asset_path"])
        self.css_asset_path = Path(config_yaml["css_asset_path"])
        self.json_directory = Path(config_yaml["json_directory"])
        self.template_directory = Path(config_yaml["template_directory"])
        self.sites_directory = Path(config_yaml["sites_directory"])
        self.keys_schema_disable = config_yaml["keys_schema_disable"]
        self.stun_version = config_yaml["stun_version"]
        self.minify = config_yaml["minify"]
        self.auto_comments = config_yaml["auto_comments"]

        self._templates = config_yaml["templates"]
        # [{"template_name": s["template_name"], "lang": s["lang"]} for s in config_yaml["templates"]]
        self._data_config = config_yaml["data_config"]
        return self

    def initialize_skeleton(self) -> None:
        config_file = Path(self.config_file)
        if not config_file.is_file():
            print(f"Config file not found {str(config_file)!r}!")
            shutil.copy(BASE_PATH / "skel/sitegen.yaml", config_file)
            print("Config file was generated!")

        self.load_config()
        if self.json_directory.exists() or self.template_directory.exists() or self.sites_directory.exists():
            msg = f"""Please cleanup environment!
{str(self.json_directory)!r} or {str(self.template_directory)!r} or {str(self.sites_directory)!r} exists!
"""
            raise ValueError(msg)

        self.json_directory.mkdir(exist_ok=True, parents=True)
        self.template_directory.mkdir(exist_ok=True, parents=True)
        self.sites_directory.mkdir(exist_ok=True, parents=True)

        shutil.copytree(BASE_PATH / "skel/block", self.template_directory, dirs_exist_ok=True)
        shutil.copytree(BASE_PATH / "skel/json_backbone", self.json_directory, dirs_exist_ok=True)

    def _validate_content(self, content: Content, schema_path: Path) -> None:
        sc = SchemaValidator(5)
        sc.verify_json_by_path(schema_path, content.get_content_dict())
        print(f"Validate {schema_path}.")

    def _load_content(self, content_path: Path) -> Content:
        raw_content = content_path.read_text(encoding="utf-8")
        content_dict: dict[str, Any] = json.loads(raw_content)
        return Content().setup_fields(**content_dict)

    def _create_asset_file(self, rel_path: Path, content: str) -> str:
        asset_file = self.sites_directory / str(rel_path).lstrip("/")
        asset_file.parent.mkdir(parents=True, exist_ok=True)
        asset_file.write_text(content, encoding="utf-8")
        self.build_artifacts.append(asset_file)
        return str(rel_path)

    def _create_asset_links(self, assets_dict: dict[str, str], template_name: str, version: str) -> dict[str, str]:
        if not version:
            if not self.stun_version:
                version = datetime.now().strftime("%Y_%m_%d-%H_%M_%S")
            else:
                version = "xxxx"

        css_rel_path = self.css_asset_path / f"{template_name}_{version}.css"
        css_rel = self._create_asset_file(css_rel_path, assets_dict["block_css"])

        js_rel_path = self.js_asset_path / f"{template_name}_{version}.js"
        js_rel = self._create_asset_file(js_rel_path, assets_dict["block_js"])
        #    <link rel="stylesheet" href="/assets/css/example_2026_12_05-13_09_40.css" />
        #    <script src="/assets/js/example_2026_12_05-13_09_40.js" defer></script>
        return {
            "css_link": f'<link rel="stylesheet" href="{css_rel}" />',
            "js_link": f'<script src="{js_rel}" defer></script>',
        }

    def _get_blocks(self, template_name: str) -> list[Block]:
        return Collector.collect_blocks(self._get_template_dir(template_name), template_name)

    def _get_contents(self, template_name: str, lang: str, content_data_path: Path) -> tuple[Content, Content]:
        template_dir = self._get_template_dir(template_name)

        content_keys_path = template_dir / f"content_keys_{lang}.json"
        content_keys_schema_path = template_dir / "content_keys.schema"
        content_data_schema_path = template_dir / "content_data.schema"

        content_keys = self._load_content(content_path=content_keys_path)
        content_data = self._load_content(content_path=content_data_path)

        self._validate_content(content=content_data, schema_path=content_data_schema_path)
        if not self.keys_schema_disable:
            self._validate_content(content=content_keys, schema_path=content_keys_schema_path)
        return content_keys, content_data

    def _parse_template(self, blocks: list[Block], template_name: str, content_data: Content, content_keys: Content, version: str) -> str:
        template_dir = self._get_template_dir(template_name)

        assets = Collector.collect_assets(template_dir=template_dir, blocks=blocks, minify=self.minify, add_comment=self.auto_comments)
        block_dict = self._create_asset_links(assets_dict=assets, template_name=template_name, version=version)
        parser = Jinja2Parser(template_dir=template_dir, content_data=content_data, content_keys=content_keys, add_html_comment=self.auto_comments)
        for block in blocks:
            block_dict.update(parser.parse_block(block=block, inline_blocks=block_dict))
        return block_dict[ENTRY_POINT]

    def _write_template_content(self, template_name: str, lang: str, file_content: str, minify: bool = False) -> None:
        site_file = self.sites_directory / f"{template_name}_{lang}.html"
        if self.minify:
            file_content = minify_html.minify(
                file_content,
                minify_css=self.minify,
                minify_js=self.minify,
                remove_processing_instructions=True,
            )
        site_file.write_text(file_content)
        self.build_artifacts.append(site_file)
        print(f"Generated {site_file!s} [OK]")

    def _get_template_dir(self, template_name: str) -> Path:
        return self.template_directory / template_name

    def build(self, template_name: str, lang: str, content_data_path: Path, version: str = "") -> None:
        if {"template_name": template_name, "lang": lang} not in self.templates:
            msg = f"Template {template_name!r} with lang {lang!r} is not supported!"
            raise ValueError(msg)
        blocks = self._get_blocks(template_name=template_name)

        content_keys, content_data = self._get_contents(template_name=template_name, lang=lang, content_data_path=content_data_path)

        file_content = self._parse_template(
            blocks=blocks, template_name=template_name, content_data=content_data, content_keys=content_keys, version=version
        )
        self._write_template_content(template_name=template_name, lang=lang, file_content=file_content)

    def regenerate(self) -> None:
        for t_dict in self.data_config:
            self.build(
                template_name=t_dict["template_name"], lang=t_dict["lang"], content_data_path=Path(t_dict["data_path"]), version=t_dict["version"]
            )

    @property
    def artifacts(self) -> list[str]:
        result = []
        for file_path in self.build_artifacts:
            if str(file_path) not in result:
                result.append(str(file_path))
        return result


if __name__ == "__main__":  # pragma: no cover
    import sys

    print(sys.argv)

    if len(sys.argv) == 4:
        data_path = sys.argv[3]
        sname = sys.argv[1]
        lang = sys.argv[2]

        c = Controller()
        c.load_config()
        c.build(sname, lang, Path(data_path))
    else:
        print("Example: python3 sitegen/core/cli_core3.py example en  data/main_common.json")
