from __future__ import annotations

import re
from typing import ClassVar

from bs4 import BeautifulSoup
from bs4.element import Tag

from sitegen.seo.seo_core import SEVERITY, BaseRule, PageContext, Result, RichResult, SimpleResult

DOC_DICT: dict[str, tuple[SEVERITY, str]] = {
    "META-DESC-01": ("CRITICAL", "Missing meta description element."),
    "META-DESC-02": ("CRITICAL", "Multiple meta description elements."),
    "META-DESC-03": ("ERROR", "Empty meta description element."),
    "META-DESC-04": ("WARNING", "Suspicious characters."),
    "META-DESC-05": ("WARNING", "Leading or trailing whitespace."),
    "META-DESC-06": ("WARNING", "Multiple consecutive whitespace characters."),
    "META-DESC-07": ("WARNING", "Description is too short."),
    "META-DESC-08": ("WARNING", "Description is too long."),
}


def _create_result(rule_code: str, tag: Tag, v_msg: str = "") -> RichResult:
    return RichResult(rule_code=rule_code, severity=DOC_DICT[rule_code][0], msg=DOC_DICT[rule_code][1], tag=tag, v_msg=v_msg)


def _create_simple_result(rule_code: str, v_msg: str = "") -> list[Result]:
    return [SimpleResult(rule_code=rule_code, severity=DOC_DICT[rule_code][0], msg=DOC_DICT[rule_code][1], v_msg=v_msg)]


class RuleMetaDescription(BaseRule):
    SUSPICIOUS_CHARS: ClassVar = ["\ufffd", "\x00", "\u200b", "\u200c", "\u200d", "\u2060", "\ufeff", "\n", "\r", "\xa0"]
    MIN_LENGTH = 70
    MAX_LENGTH = 160

    def get_items(self, soup: BeautifulSoup) -> list[Tag]:
        def desc_func(value: str | None) -> bool:
            if not value:
                return False
            values = value.split()
            for item in values:
                if item.lower() == "description":
                    return True
            return False

        return list(soup.find_all("meta", attrs={"name": desc_func}))

    def _find_suspicious_chars(self, text: str) -> str:
        suspicious_chars = sorted({f"U+{ord(char):04X}" for char in self.SUSPICIOUS_CHARS if char in text})
        if not suspicious_chars:
            return ""
        return ", ".join(suspicious_chars)

    def _is_multiple_whitespaces(self, text: str) -> bool:
        return bool(re.search(r"\s{2,}", text))

    def _get_text(self, tag: Tag) -> tuple[str, str]:
        text = tag.get("content", "")
        assert isinstance(text, str)
        return text, text.strip()

    def verify_all_tags(self, pcon: PageContext, tags: list[Tag]) -> list[Result]:
        if not tags:
            return _create_simple_result(rule_code="META-DESC-01")
        if len(tags) > 1:
            return _create_simple_result(rule_code="META-DESC-02")
        return []

    def verify_tag(self, pcon: PageContext, tag: Tag) -> None | Result:
        txt, clean_txt = self._get_text(tag)
        if not clean_txt:
            return _create_result(rule_code="META-DESC-03", tag=tag)

        suspicious_chars = self._find_suspicious_chars(txt)
        if suspicious_chars:
            v_msg = f"Suspicious characters found: {suspicious_chars}"
            return _create_result(rule_code="META-DESC-04", tag=tag, v_msg=v_msg)

        if txt[0].isspace() or txt[-1].isspace():
            return _create_result(rule_code="META-DESC-05", tag=tag)

        if self._is_multiple_whitespaces(txt):
            return _create_result(rule_code="META-DESC-06", tag=tag)

        if len(clean_txt) < self.MIN_LENGTH:
            v_msg = f"Description is too short {len(clean_txt)} chars, minimum recommended: {self.MIN_LENGTH}"
            return _create_result(rule_code="META-DESC-07", tag=tag, v_msg=v_msg)

        if len(clean_txt) > self.MAX_LENGTH:
            v_msg = f"Description is too long {len(clean_txt)} chars, maximum recommended: {self.MAX_LENGTH}"
            return _create_result(rule_code="META-DESC-08", tag=tag, v_msg=v_msg)

        return None
