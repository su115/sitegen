from __future__ import annotations

from bs4 import BeautifulSoup
from bs4.element import Tag

from sitegen.seo.rules.common_functions import is_valid_lang
from sitegen.seo.seo_core import BaseRule, PageContext, Result


class RuleMetaLang(BaseRule):
    DOC_DICT = {
        "META-LANG-01": ("ERROR", "Missing HTML lang attribute."),
        "META-LANG-02": ("ERROR", "Empty lang attribute."),
        "META-LANG-03": ("ERROR", "Invalid language tag."),
        "META-LANG-04": ("WARNING", "Undetermined language tag."),
    }

    def get_items(self, soup: BeautifulSoup) -> list[Tag]:
        html_tag = soup.find("html")
        if html_tag:
            return [html_tag]
        return []

    def verify_all_tags(self, pcon: PageContext, tags: list[Tag]) -> list[Result]:
        if not tags:
            return self.create_simple_result(rule_code="META-LANG-01")
        return []

    def verify_tag(self, pcon: PageContext, tag: Tag) -> None | Result:
        if not tag.has_attr("lang"):
            return self.create_rich_result(rule_code="META-LANG-01", tag=tag)

        lang = self._get_lang(tag)
        if lang is None:
            return self.create_rich_result(rule_code="META-LANG-02", tag=tag)

        if not is_valid_lang(lang):
            return self.create_rich_result(rule_code="META-LANG-03", tag=tag)

        if lang.lower() == "und":
            return self.create_rich_result(rule_code="META-LANG-04", tag=tag)
        return None

    @staticmethod
    def _get_lang(html_tag: Tag) -> str | None:
        lang = html_tag.get("lang")

        if not isinstance(lang, str) or not lang.strip():
            return None

        return lang.strip()
