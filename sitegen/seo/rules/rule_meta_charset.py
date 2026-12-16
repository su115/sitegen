from __future__ import annotations

import codecs

from bs4 import BeautifulSoup
from bs4.element import Tag

from sitegen.seo.seo_core import SEVERITY, BaseRule, PageContext, Result, RichResult, SimpleResult

DOC_DICT: dict[str, tuple[SEVERITY, str]] = {
    "CHARSET-01": ("ERROR", "Missing meta charset element."),
    "CHARSET-02": ("ERROR", "Multiple meta charset elements."),
    "CHARSET-03": ("ERROR", "Missing or empty charset attribute."),
    "CHARSET-04": ("ERROR", "Invalid charset value."),
    "CHARSET-05": ("WARNING", "Charset is not UTF-8."),
}


def _create_result(rule_code: str, tag: Tag, v_msg: str = "") -> Result:
    return RichResult(rule_code=rule_code, severity=DOC_DICT[rule_code][0], msg=DOC_DICT[rule_code][1], tag=tag, v_msg=v_msg)


def _create_simple_result(rule_code: str, v_msg: str = "") -> list[Result]:
    return [SimpleResult(rule_code=rule_code, severity=DOC_DICT[rule_code][0], msg=DOC_DICT[rule_code][1], v_msg=v_msg)]


class RuleMetaCharset(BaseRule):
    RECOMMENDED_CHARSET = "utf-8"

    def get_items(self, soup: BeautifulSoup) -> list[Tag]:
        return list(soup.find_all("meta", charset=True))

    def verify_all_tags(self, pcon: PageContext, tags: list[Tag]) -> list[Result]:
        if not tags:
            return _create_simple_result(rule_code="CHARSET-01")
        if len(tags) > 1:
            return _create_simple_result(rule_code="CHARSET-02")
        return []

    def verify_tag(self, pcon: PageContext, tag: Tag) -> None | Result:
        charset = self._get_charset(tag)
        if charset is None:
            return _create_result(rule_code="CHARSET-03", tag=tag)

        if not self._is_valid_charset(charset):
            return _create_result(rule_code="CHARSET-04", tag=tag)

        if charset.lower() != self.RECOMMENDED_CHARSET:
            return _create_result(rule_code="CHARSET-05", tag=tag)
        return None

    @staticmethod
    def _get_charset(charset_tag: Tag) -> str | None:
        charset = charset_tag.get("charset")

        if not isinstance(charset, str) or not charset.strip():
            return None

        return charset.strip()

    @staticmethod
    def _is_valid_charset(charset: str) -> bool:
        try:
            codecs.lookup(charset)
            return True
        except LookupError:
            return False
