from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Any, Iterator


class Content:
    def __init__(self) -> None:
        self._kwargs: dict[str, Any]

    def setup_fields(self, **kwargs: dict[str, Any]) -> Content:
        self.__dict__["_kwargs"] = kwargs
        for key, value in self._kwargs.items():
            self.__dict__[key] = self._value_instantiation(value)

        self._setup_extra_fields()
        return self

    def _setup_extra_fields(self) -> None:
        pass

    def _value_instantiation(self, value: Any) -> Any:
        if isinstance(value, list):
            value_list = []
            for item in value:
                value_list.append(self._value_instantiation(item))
            return value_list
        if isinstance(value, dict):
            content = Content()
            content.setup_fields(**value)
            return content
        return value

    def __str__(self) -> str:
        new_dict = self._kwargs.copy()
        return json.dumps(new_dict, indent=4, ensure_ascii=False)

    def __setattr__(self, attr: str, value: Any) -> None:
        raise AttributeError("Cannot modify attributes of a frozen object")

    def has_attr(self, attr: str) -> bool:
        return hasattr(self, attr)

    def items(self) -> Iterator[tuple[str, Any]]:
        for key in self._kwargs:
            yield key, self.__dict__[key]

    def get_content_dict(self) -> dict[str, Any]:
        return copy.deepcopy(self._kwargs)


class Block:
    def __init__(self, template_name: str, block_name: str, inline_blocks: list[str]) -> None:
        self.inline_blocks = inline_blocks
        self.block_name = block_name
        self.template_name = template_name
        self.css_path: Path
        self.js_path: Path
        self.example_json_path: Path
        self._strip_assets: bool = False

    def setup(self, template_j2_path: Path) -> None:
        self.template_j2_path = template_j2_path

        parent_dir = template_j2_path.parent
        self.css_path = parent_dir / (self.block_name + ".css")
        self.js_path = parent_dir / (self.block_name + ".js")
        self.example_json_path = parent_dir / (self.block_name + ".example.json")

    def strip_assets(self) -> None:
        self._strip_assets = True

    def _get_content(self, spath: Path, should_exists: bool = False, empty: bool = False) -> str:
        if empty:
            return ""
        if not spath.is_file():
            if should_exists:
                msg = f"File not found {spath!s}!"
                raise ValueError(msg)
            # File not exists and its ok
            return ""
        return spath.read_text()

    def content_example_json(self) -> str:
        return self._get_content(self.example_json_path, True, False)

    def content_j2(self) -> str:
        return self._get_content(self.template_j2_path, True, False)

    def content_css(self) -> str:
        return self._get_content(self.css_path, False, self._strip_assets)

    def content_js(self) -> str:
        return self._get_content(self.js_path, False, self._strip_assets)
