from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import rcssmin
import rjsmin

from sitegen.core.site import Block, BlockHandler

Lang = str
ContentType = str


class Collector:
    @classmethod
    def load_structure(cls, template_dir: Path) -> list[dict[str, str]]:
        structure_file = template_dir / "structure.json"
        if not structure_file.exists():
            raise ValueError(f"File not found {str(structure_file)!r}")
        raw_data = structure_file.read_text(encoding="utf-8")
        result: list[dict[str, Any]] = json.loads(raw_data)
        return result

    @classmethod
    def collect_blocks(cls, template_dir: Path, template_name: str) -> list[Block]:
        block_list = []
        data: list[dict[str, Any]] = cls.load_structure(template_dir=template_dir)
        for block_dict in data:
            inline_blocks = block_dict.get("inline_blocks", [])
            block_name = block_dict["block_name"]
            block = Block(template_name=template_name, inline_blocks=inline_blocks, block_name=block_name)
            block_list.append(block)
        return BlockHandler.setup_blocks(block_list)

    @classmethod
    def _get_asset_content(cls, template_dir: Path, block_name: str, file: str) -> str:
        asset_file = template_dir / str(block_name + file)
        if asset_file.exists():
            return asset_file.read_text(encoding="utf-8")
        return ""

    @classmethod
    def collect_assets(cls, blocks: list[Block], template_dir: Path, minify: bool = False, add_comment: bool = False) -> dict[str, str]:
        text_css = []
        text_js = []
        blocks.reverse()
        for block in blocks:
            if add_comment:
                start = f"/* {block.block_name} START */"
                text_css.append(start)
                text_js.append(start)

            text_css.append(cls._get_asset_content(template_dir, block.block_name, ".css"))
            text_js.append(cls._get_asset_content(template_dir, block.block_name, ".js"))

            if add_comment:
                end = f"/* {block.block_name} END */"
                text_css.append(end)
                text_js.append(end)

        blocks.reverse()
        if minify:
            return {
                "block_css": rcssmin.cssmin("\n".join(text_css)),
                "block_js": rjsmin.jsmin("\n".join(text_js)),
            }
        return {
            "block_css": "\n".join(text_css),
            "block_js": "\n".join(text_js),
        }
