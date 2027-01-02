from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import rcssmin
import rjsmin

from sitegen.core.config import Config
from sitegen.core.site import Block
from sitegen.helpers.safe_path import SafePath

ENTRY_POINT = "main"

Lang = str
ContentType = str


class Collector:
    @classmethod
    def load_structure(cls, template_dir: Path, template_name: str) -> list[dict[str, str]]:
        structure_file = template_dir / template_name / "structure.json"
        if not structure_file.exists():
            raise ValueError(f"File not found: {str(structure_file)!r}")
        raw_data = structure_file.read_text(encoding="utf-8")
        result: list[dict[str, Any]] = json.loads(raw_data)
        return result

    @classmethod
    def collect_blocks(cls, template_dir: Path, template_name: str) -> list[Block]:
        block_list = []
        data: list[dict[str, Any]] = cls.load_structure(template_dir=template_dir, template_name=template_name)
        for block_dict in data:
            inline_blocks = block_dict.get("inline_blocks", [])
            block_name = block_dict["block_name"]
            block = Block(template_name=template_name, inline_blocks=inline_blocks, block_name=block_name)
            block_list.append(block)
        new_list = cls._setup_blocks_order(block_list)
        cls._setup_blocks(block_list=new_list, template_dir=template_dir, template_name=template_name)
        return new_list

    @classmethod
    def _check_block_name_files(cls, template_dir: Path) -> None:
        names = []
        for block_path in template_dir.rglob("*.j2"):
            if block_path.name in names:
                msg = f"Duplication of block_name found! {block_path.name!r} should be uniq block_name! {block_path!s}"
                raise ValueError(msg)
            names.append(block_path.name)

    @classmethod
    def _setup_blocks(cls, block_list: list[Block], template_dir: Path, template_name: str) -> None:
        if not template_dir.is_dir():
            msg = f"{template_dir!s} is not a directory!"
            raise ValueError(msg)

        cls._check_block_name_files(template_dir)
        for block in block_list:
            for block_path in template_dir.rglob("*.j2"):
                if block_path.stem == block.block_name and block_path.stem != ENTRY_POINT:
                    block.setup(block_path)
                    break
            else:
                if block.block_name == ENTRY_POINT:
                    b_path = template_dir / template_name / (ENTRY_POINT + ".j2")
                    block.setup(b_path)
                else:
                    msg = f"File(s) for block {block.block_name} not found!"
                    raise ValueError(msg)

    @classmethod
    def _create_asset_file(cls, config: Config, rel_path: Path, content: str) -> None:
        asset_file = config.sites_directory / str(rel_path).lstrip("/")
        safe_asset_file = SafePath(str(asset_file))

        safe_asset_file.write_text_if_changed(content, encoding="utf-8")
        print(f"Generated: {asset_file!s} [OK]")

    @classmethod
    def write_assets(cls, config: Config, blocks: list[Block], template_name: str) -> dict[str, str]:
        assets = cls.collect_assets(blocks=blocks, minify=config.minify, add_comment=config.auto_comments)

        css_version = hashlib.md5(assets["block_css"].encode()).hexdigest()
        js_version = hashlib.md5(assets["block_js"].encode()).hexdigest()

        css_rel_path = config.css_asset_path / f"{template_name}_{css_version}.css"
        js_rel_path = config.js_asset_path / f"{template_name}_{js_version}.js"

        cls._create_asset_file(config=config, rel_path=css_rel_path, content=assets["block_css"])
        cls._create_asset_file(config=config, rel_path=js_rel_path, content=assets["block_js"])
        return {
            "css_link": str(css_rel_path),
            "js_link": str(js_rel_path),
        }

    @classmethod
    def collect_assets(cls, blocks: list[Block], minify: bool = False, add_comment: bool = False) -> dict[str, str]:
        text_css = []
        text_js = []
        blocks.reverse()
        for block in blocks:
            if add_comment:
                start = f"/* {block.block_name} START */"
                text_css.append(start)
                text_js.append(start)

            text_css.append(block.content_css())
            text_js.append(block.content_js())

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

    @classmethod
    def _setup_blocks_order(cls, all_blocks: list[Block]) -> list[Block]:
        if not all_blocks:
            msg = "No blocks found!"
            raise ValueError(msg)
        cls._check_block_names(all_blocks)
        return cls._sort_order_by_dependencies(ENTRY_POINT, all_blocks)

    @classmethod
    def _check_block_names(cls, blocks: list[Block]) -> None:
        names = {}
        for block in blocks:
            if block.block_name in names:
                msg = f"Found duplicate block: {block.block_name}"
                raise ValueError(msg)

            names[block.block_name] = block
        if ENTRY_POINT not in names:
            msg = f"Entrypoint {ENTRY_POINT!r} not found!"
            raise ValueError(msg)

    @classmethod
    def _sort_order_by_dependencies(cls, root_name: str, blocks: list[Block]) -> list[Block]:
        graph = {b.block_name: b.inline_blocks for b in blocks}
        temp = set()
        visited = set()
        result = []

        def dfs(node: str) -> None:
            if node in temp:
                raise ValueError(f"Cycle detected at {node}")
            if node in visited:
                return
            temp.add(node)
            for dep in graph.get(node, []):
                if dep not in graph:
                    raise ValueError(f"Dependency {dep} is not part of the dependency tree!")
                dfs(node=dep)
            temp.remove(node)
            result.append(node)
            visited.add(node)

        dfs(root_name)
        name_to_block = {b.block_name: b for b in blocks}
        return [name_to_block[name] for name in result]
