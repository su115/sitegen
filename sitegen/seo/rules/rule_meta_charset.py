from __future__ import annotations

from bs4 import BeautifulSoup
from bs4.element import Tag

from sitegen.seo.rules.common_functions import is_valid_charset
from sitegen.seo.seo_core import BaseRule, PageContext, Result


class RuleMetaCharset(BaseRule):
    DOC_DICT = {
        "CHARSET-01": ("ERROR", "Missing meta charset element."),
        "CHARSET-02": ("ERROR", "Multiple meta charset elements."),
        "CHARSET-03": ("ERROR", "Missing or empty charset attribute."),
        "CHARSET-04": ("ERROR", "Invalid charset value."),
        "CHARSET-05": ("WARNING", "Charset is not UTF-8."),
    }

    RECOMMENDED_CHARSET = "utf-8"

    def get_items(self, soup: BeautifulSoup) -> list[Tag]:
        return list(soup.find_all("meta", charset=True))

    def verify_all_tags(self, pcon: PageContext, tags: list[Tag]) -> list[Result]:
        if not tags:
            return self.create_simple_result(rule_code="CHARSET-01")
        if len(tags) > 1:
            return self.create_simple_result(rule_code="CHARSET-02")
        return []

    def verify_tag(self, pcon: PageContext, tag: Tag) -> None | Result:
        charset = self._get_charset(tag)
        if charset is None:
            return self.create_rich_result(rule_code="CHARSET-03", tag=tag)

        if not is_valid_charset(charset):
            return self.create_rich_result(rule_code="CHARSET-04", tag=tag)

        if charset.lower() != self.RECOMMENDED_CHARSET:
            return self.create_rich_result(rule_code="CHARSET-05", tag=tag)
        return None

    @staticmethod
    def _get_charset(charset_tag: Tag) -> str | None:
        charset = charset_tag.get("charset")

        if not isinstance(charset, str) or not charset.strip():
            return None

        return charset.strip()
