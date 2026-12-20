from __future__ import annotations

from typing import ClassVar

from bs4 import BeautifulSoup
from bs4.element import Tag

from sitegen.seo.seo_core import SEVERITY, BaseRule, PageContext, Result, RichResult, SimpleResult

DOC_DICT: dict[str, tuple[SEVERITY, str]] = {
    "VIEWPORT-01": ("CRITICAL", "Missing meta viewport element."),
    "VIEWPORT-02": ("ERROR", "Multiple meta viewport elements."),
    "VIEWPORT-03": ("ERROR", "Missing or empty content attribute."),
    "VIEWPORT-04": ("ERROR", "Invalid content directives."),
    "VIEWPORT-05": ("WARNING", "Missing width=device-width directive."),
    "VIEWPORT-06": ("WARNING", "Missing initial-scale=1 directive."),
}


def _create_result(rule_code: str, tag: Tag, v_msg: str = "") -> Result:
    return RichResult(rule_code=rule_code, severity=DOC_DICT[rule_code][0], msg=DOC_DICT[rule_code][1], tag=tag, v_msg=v_msg)


def _create_simple_result(rule_code: str, v_msg: str = "") -> list[Result]:
    return [SimpleResult(rule_code=rule_code, severity=DOC_DICT[rule_code][0], msg=DOC_DICT[rule_code][1], v_msg=v_msg)]


class RuleMetaViewport(BaseRule):
    VALID_DIRECTIVES: ClassVar = {
        "width",
        "height",
        "initial-scale",
        "minimum-scale",
        "maximum-scale",
        "user-scalable",
        "viewport-fit",
    }

    def get_items(self, soup: BeautifulSoup) -> list[Tag]:
        def viewport_func(value: str | None) -> bool:
            if not value:
                return False
            values = value.split()
            for item in values:
                if item.lower() == "viewport":
                    return True
            return False

        return list(soup.find_all("meta", attrs={"name": viewport_func}))

    def verify_all_tags(self, pcon: PageContext, tags: list[Tag]) -> list[Result]:
        if not tags:
            return _create_simple_result(rule_code="VIEWPORT-01")
        if len(tags) > 1:
            v_msg = f"Found ({len(tags)}) viewport elements."
            return _create_simple_result(rule_code="VIEWPORT-02", v_msg=v_msg)
        return []

    def verify_tag(self, pcon: PageContext, tag: Tag) -> None | Result:
        content = self._get_content(tag)
        if content is None:
            return _create_result(rule_code="VIEWPORT-03", tag=tag)

        directives = self._get_directives(content)
        invalid_directives = self._get_invalid_directives(directives)
        if invalid_directives:
            v_msg = f"Invalid content directives found {invalid_directives}."
            return _create_result(rule_code="VIEWPORT-04", v_msg=v_msg, tag=tag)
        if not self._has_directive(directives, "width", "device-width"):
            return _create_result(rule_code="VIEWPORT-05", tag=tag)
        if not self._has_directive(directives, "initial-scale", "1"):
            return _create_result(rule_code="VIEWPORT-06", tag=tag)
        return None

    @staticmethod
    def _get_content(viewport_tag: Tag) -> str | None:
        content = viewport_tag.get("content")

        if not isinstance(content, str) or not content.strip():
            return None

        return content.strip()

    @staticmethod
    def _get_directives(content: str) -> dict[str, str]:
        directives = {}

        for item in content.split(","):
            if "=" not in item:
                continue

            name, value = item.split("=", 1)
            name = name.strip().lower()
            value = value.strip().lower()

            if name and value:
                directives[name] = value

        return directives

    def _get_invalid_directives(self, directives: dict[str, str]) -> list[str]:
        return list(set(directives) - self.VALID_DIRECTIVES)

    @staticmethod
    def _has_directive(directives: dict[str, str], name: str, value: str) -> bool:
        return directives.get(name) == value
