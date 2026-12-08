from __future__ import annotations

import copy
import json
from typing import Any, Iterator

ENTRY_POINT = "main"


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


class BlockHandler:
    @classmethod
    def setup_blocks(cls, all_blocks: list[Block]) -> list[Block]:
        if not all_blocks:
            msg = "No block found!"
            raise ValueError(msg)
        cls._check_block_names(all_blocks)
        return cls._sort_order_by_dependecies(ENTRY_POINT, all_blocks)

    @classmethod
    def _check_block_names(cls, blocks: list[Block]) -> None:
        names = {}
        for block in blocks:
            if block.block_name in names:
                msg = f"Found duplication {block.block_name}"
                raise ValueError(msg)

            names[block.block_name] = block
        if ENTRY_POINT not in names:
            msg = f"Not found entrypoint {ENTRY_POINT!r}!"
            raise ValueError(msg)

    @classmethod
    def _sort_order_by_dependecies(cls, root_name: str, blocks: list[Block]) -> list[Block]:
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
                    raise ValueError(f"Dependecy {dep} is not part of dependecy tree!")
                dfs(node=dep)
            temp.remove(node)
            result.append(node)
            visited.add(node)

        dfs(root_name)
        name_to_block = {b.block_name: b for b in blocks}
        return [name_to_block[name] for name in result]
