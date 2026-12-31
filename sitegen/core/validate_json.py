from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import jtd

ERR_PATH = list[str]


class DFS:
    def _walk(self, data: Any, current_path: ERR_PATH) -> int:
        if current_path == self.target_path:
            self.found = True
            return self.line_number

        if isinstance(data, dict):
            for key, value in data.items():
                self.line_number += 1  # newline перед наступним ключем
                self._walk(value, current_path + [key])
                if self.found:
                    return self.line_number
            if data:
                self.line_number += 1  # newline перед "}"

        elif isinstance(data, list):
            for i, value in enumerate(data):
                self.line_number += 1  # newline перед наступним елементом
                self._walk(value, current_path + [str(i)])
                if self.found:
                    return self.line_number
            if data:
                self.line_number += 1  # newline перед "]"
        return self.line_number

    def find_error_line(self, data: Any, err_path: ERR_PATH) -> int:
        self.target_path = err_path
        self.found = False
        self.line_number = 1

        if not self.target_path:
            return 1
        line = self._walk(data, [])
        if not self.found:  # pragma: no cover
            p_msg = f"Path {self.target_path!r} not found"
            msg = f"Imposible case! Code logic is broken! {p_msg}"
            raise KeyError(msg)
        return max(1, line)


class SchemaError(Exception):
    def __init__(self, schema: Any, data: Any, schema_path: ERR_PATH, instance_path: ERR_PATH, message: str = "") -> None:
        self.schema = schema
        self.data = data
        self.schema_path = schema_path
        self.instance_path = instance_path
        self.message = message or f"Schema validation failed at {instance_path!r} (schema: {schema_path!r})"
        super().__init__(self.message)

        self._setup()

    def _setup(self) -> None:
        dfs = DFS()
        self.data_error_line = dfs.find_error_line(data=self.data, err_path=self.instance_path)
        self.schema_error_line = dfs.find_error_line(data=self.schema, err_path=self.schema_path)

    def _print_context(self, data: Any, error_line: int, indent: int, err_scope: int) -> str:
        lines = json.dumps(data, indent=indent, ensure_ascii=False).splitlines()
        if not lines:  # pragma: no cover
            msg = "Imposible case! Code logic is broken! There is no lines for {data!r}"
            raise ValueError(msg)

        error_line = min(len(lines), max(1, error_line))
        start = max(1, error_line - err_scope)
        end = min(len(lines), error_line + err_scope)

        out: list[str] = []
        for i in range(start, end + 1):
            marker = " "
            if i == error_line:
                marker = ">"
            out.append(f"{marker} {i:4d} | {lines[i - 1].rstrip()}")
        return "\n".join(out) + "\n"

    def print_data(self, indent: int = 2, err_scope: int = 5) -> str:
        return self._print_context(data=self.data, error_line=self.data_error_line, indent=indent, err_scope=err_scope)

    def print_schema(self, indent: int = 2, err_scope: int = 5) -> str:
        return self._print_context(data=self.schema, error_line=self.schema_error_line, indent=indent, err_scope=err_scope)

    def print_error(self, indent: int = 2, err_scope: int = 5) -> str:
        schema_str = self.print_schema(err_scope=err_scope, indent=indent)
        data_str = self.print_data(err_scope=err_scope, indent=indent)
        return f"\nSchema:\n{schema_str}\n\nData:\n{data_str}"


class SchemaValidator:
    def __init__(self, error_scope: int = 5, print_err: bool = False, raise_err: bool = False) -> None:
        self.error_scope = error_scope
        self.print_err = print_err
        self.raise_err = raise_err

    def verify_json(self, schema_dict: Any, data: Any) -> list[SchemaError]:
        schema = jtd.Schema.from_dict(schema_dict)
        err_list = []
        for err in jtd.validate(schema=schema, instance=data):
            error = SchemaError(
                schema=schema_dict,
                data=data,
                instance_path=err.instance_path,
                schema_path=err.schema_path,
            )
            if self.print_err:
                print(error.print_error(err_scope=self.error_scope))
            if self.raise_err:
                raise error
            err_list.append(error)
        return err_list

    def verify_json_by_path(self, schema_path: Path, data: Any) -> list[SchemaError]:
        raw_schema = schema_path.read_text()
        schema_dict = json.loads(raw_schema)
        return self.verify_json(schema_dict=schema_dict, data=data)
