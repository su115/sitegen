from __future__ import annotations

import langcodes
from bs4 import BeautifulSoup
from bs4.element import Tag

from sitegen.seo.seo_core import SEVERITY, BaseRule, PageContext, Result, RichResult, SimpleResult

DOC_DICT: dict[str, tuple[SEVERITY, str]] = {
    "META-LANG-01": ("ERROR", "Missing HTML lang attribute."),
    "META-LANG-02": ("ERROR", "Empty lang attribute."),
    "META-LANG-03": ("ERROR", "Invalid language tag."),
    "META-LANG-04": ("WARNING", "Undetermined language tag."),
}


def _create_result(rule_code: str, tag: Tag, v_msg: str = "") -> Result:
    return RichResult(rule_code=rule_code, severity=DOC_DICT[rule_code][0], msg=DOC_DICT[rule_code][1], tag=tag, v_msg=v_msg)


def _create_simple_result(rule_code: str, v_msg: str = "") -> list[Result]:
    return [SimpleResult(rule_code=rule_code, severity=DOC_DICT[rule_code][0], msg=DOC_DICT[rule_code][1], v_msg=v_msg)]


class RuleMetaLang(BaseRule):
    def get_items(self, soup: BeautifulSoup) -> list[Tag]:
        html_tag = soup.find("html")
        if html_tag:
            return [html_tag]
        return []

    def verify_all_tags(self, pcon: PageContext, tags: list[Tag]) -> list[Result]:
        if not tags:
            return _create_simple_result(rule_code="META-LANG-01")
        return []

    def verify_tag(self, pcon: PageContext, tag: Tag) -> None | Result:
        if not tag.has_attr("lang"):
            return _create_result(rule_code="META-LANG-01", tag=tag)

        lang = self._get_lang(tag)
        if lang is None:
            return _create_result(rule_code="META-LANG-02", tag=tag)

        if not self._is_valid_lang(lang):
            return _create_result(rule_code="META-LANG-03", tag=tag)

        if lang.lower() == "und":
            return _create_result(rule_code="META-LANG-04", tag=tag)
        return None

    @staticmethod
    def _get_lang(html_tag: Tag) -> str | None:
        lang = html_tag.get("lang")

        if not isinstance(lang, str) or not lang.strip():
            return None

        return lang.strip()

    @staticmethod
    def _is_valid_lang(lang: str) -> bool:
        # False for not valid BCP47 input
        return langcodes.tag_is_valid(lang)
