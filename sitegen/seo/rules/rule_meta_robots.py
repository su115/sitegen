from __future__ import annotations

import re
from typing import ClassVar

from bs4 import BeautifulSoup
from bs4.element import Tag

from sitegen.seo.seo_core import SEVERITY, BaseRule, PageContext, Result, RichResult, SimpleResult

DOC_DICT: dict[str, tuple[SEVERITY, str]] = {
    "META-ROBOTS-01": ("CRITICAL", "Missing meta robots element."),
    "META-ROBOTS-02": ("ERROR", "Multiple meta robots elements."),
    "META-ROBOTS-03": ("ERROR", "Missing or empty content attribute."),
    "META-ROBOTS-04": ("ERROR", "Invalid content directives found."),
    "META-ROBOTS-05": ("WARNING", "noindex directive."),
    "META-ROBOTS-06": ("WARNING", "nofollow directive."),
    "META-ROBOTS-07": ("WARNING", "none directive."),
}


def _create_result(rule_code: str, tag: Tag, v_msg: str = "") -> Result:
    return RichResult(rule_code=rule_code, severity=DOC_DICT[rule_code][0], msg=DOC_DICT[rule_code][1], tag=tag, v_msg=v_msg)


def _create_simple_result(rule_code: str, v_msg: str = "") -> list[Result]:
    return [SimpleResult(rule_code=rule_code, severity=DOC_DICT[rule_code][0], msg=DOC_DICT[rule_code][1], v_msg=v_msg)]


class RuleMetaRobots(BaseRule):
    VALID_DIRECTIVES: ClassVar = {
        "index",
        "noindex",
        "follow",
        "nofollow",
        "all",
        "none",
        "noarchive",
        "nosnippet",
        "noimageindex",
        "notranslate",
        "max-snippet",
        "max-image-preview",
        "max-video-preview",
        "unavailable_after",
    }

    def verify_all_tags(self, pcon: PageContext, tags: list[Tag]) -> list[Result]:
        if not tags:
            return _create_simple_result(rule_code="META-ROBOTS-01")
        if len(tags) > 1:
            return _create_simple_result(rule_code="META-ROBOTS-02")
        return []

    def verify_tag(self, pcon: PageContext, tag: Tag) -> None | Result:
        directives = self._get_directives(tag)
        if directives is None:
            return _create_result(rule_code="META-ROBOTS-03", tag=tag)
        invalid_directives = self._get_invalid_directives(directives)
        if invalid_directives:
            v_msg = f"Invalid content directives: {invalid_directives}"
            return _create_result(rule_code="META-ROBOTS-04", tag=tag, v_msg=v_msg)
        if "noindex" in directives:
            return _create_result(rule_code="META-ROBOTS-05", tag=tag)
        if "nofollow" in directives:
            return _create_result(rule_code="META-ROBOTS-06", tag=tag)
        if "none" in directives:
            return _create_result(rule_code="META-ROBOTS-07", tag=tag)
        return None

    def get_items(self, soup: BeautifulSoup) -> list[Tag]:
        def robots_func(value: str | None) -> bool:
            if not value:
                return False
            values = value.split()
            for item in values:
                if item.lower() == "robots":
                    return True
            return False

        return list(soup.find_all("meta", attrs={"name": robots_func}))

    @staticmethod
    def _get_directives(robots_tag: Tag) -> set[str] | None:
        content = robots_tag.get("content")
        if not isinstance(content, str) or not content.strip():
            return None

        result = set()
        for directive in content.split(","):
            if directive.strip():
                result.add(directive.strip().lower())
        return result

    def _get_invalid_directives(self, directives: set[str]) -> list[str]:
        invalid_directives = []

        for directive in directives:
            if directive in self.VALID_DIRECTIVES:
                continue

            name, separator, value = directive.partition(":")

            if not separator:
                invalid_directives.append(directive)
                continue

            if name == "max-snippet":
                is_valid = bool(re.fullmatch(r"-1|\d+", value))

            elif name == "max-image-preview":
                is_valid = value in {"none", "standard", "large"}

            elif name == "max-video-preview":
                is_valid = bool(re.fullmatch(r"-1|\d+", value))

            else:
                is_valid = False

            if not is_valid:
                invalid_directives.append(directive)

        return sorted(invalid_directives)
