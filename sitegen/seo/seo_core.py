from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Literal

import yaml
from bs4 import BeautifulSoup
from bs4.element import Tag


class Result(ABC):
    @abstractmethod
    def setup(self, rule_name: str, file_path: Path) -> None: ...

    @abstractmethod
    def show_short(self) -> str: ...

    @abstractmethod
    def show_verbose(self) -> str: ...


class SiteConfig:
    def __init__(self, config_file: str = "sitegen.yaml") -> None:
        self.config_file = Path(config_file)
        self.site_url = ""

    def setup_config(self) -> SiteConfig:
        config_path = self.config_file
        if not config_path.exists():
            raise ValueError(f"Config {self.config_file!s} not found!")

        raw_config_yaml = config_path.read_text(encoding="utf-8")
        config_yaml = yaml.safe_load(raw_config_yaml)
        self.site_url = str(config_yaml["site_url"])
        self.root_dir = Path(config_yaml["sites_directory"])
        self.source_dir = Path(config_yaml["source_dir"])
        return self


SEVERITY = Literal["OK", "WARNING", "ERROR", "CRITICAL"]


class SimpleResult(Result):
    def __init__(self, *, rule_code: str, severity: SEVERITY, msg: str, v_msg: str = "") -> None:
        self.rule_code = rule_code
        self.severity = severity
        self.msg = msg
        self.v_msg = v_msg

    def setup(self, rule_name: str, file_path: Path) -> None:
        self.rule_name = rule_name
        self.file_path = file_path

    def show_short(self) -> str:
        location = f"{self.file_path}:"
        return f"{location:<60} {self.severity:<12}{self.rule_code:<18} {self.msg}"

    def show_verbose(self) -> str:
        return "\n".join(
            [
                "=" * 70,
                f"Rule:     {self.rule_name} ({self.rule_code})",
                f"Severity: {self.severity}",
                f"File:     {self.file_path}",
                f"Message:  {self.msg}",
                self.v_msg,
                "=" * 70,
            ]
        )


class RichResult(SimpleResult):
    def __init__(self, *, rule_code: str, severity: SEVERITY, msg: str, tag: Tag, v_msg: str = "") -> None:
        super().__init__(rule_code=rule_code, severity=severity, msg=msg, v_msg=v_msg)
        self.tag = tag

        self.line = self.tag.sourceline
        self.column = self.tag.sourcepos

    def show_short(self) -> str:
        location = f"{self.file_path}:{self.line}:{self.column}"
        return f"{location:<60} {self.severity:<12}{self.rule_code:<18} {self.msg}"

    def show_verbose(self) -> str:
        location = f"{self.line}:{self.column}"
        return "\n".join(
            [
                "=" * 70,
                f"Rule:     {self.rule_name} ({self.rule_code})",
                f"Severity: {self.severity}",
                f"File:     {self.file_path}",
                f"Line:     {location}",
                f"Message:  {self.msg}",
                self.v_msg,
                "HTML:",
                str(self.tag),
                "=" * 70,
            ]
        )


class PageContext:
    def setup(self, site_config: SiteConfig, file_path: Path) -> PageContext:
        self.site_url = site_config.site_url
        self.root_dir = site_config.root_dir
        self.source_dir = site_config.source_dir

        html = file_path.read_text(encoding="utf-8")
        self.soup = BeautifulSoup(html, "html.parser")
        self.file_path = file_path
        return self


class BaseRule:
    def _file_exists(self, file_path: Path) -> bool:  # pragma: no cover
        return file_path.is_file()

    @abstractmethod
    def get_items(self, soup: BeautifulSoup) -> list[Tag]: ...

    @abstractmethod
    def verify_tag(self, pcon: PageContext, tag: Tag) -> None | Result: ...

    def verify_all_tags(self, pcon: PageContext, tags: list[Tag]) -> list[Result]:
        return []

    def verify(self, pcon: PageContext) -> list[Result]:
        tags = self.get_items(pcon.soup)
        result = []
        for tag in tags:
            r = self.verify_tag(pcon, tag)
            if r:
                r.setup(self.__class__.__name__, pcon.file_path)
                result.append(r)
        rs = self.verify_all_tags(pcon, tags)
        for r in rs:
            r.setup(self.__class__.__name__, pcon.file_path)
            result.append(r)
        return result
