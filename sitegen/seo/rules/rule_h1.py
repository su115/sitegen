from __future__ import annotations

from bs4 import BeautifulSoup
from bs4.element import Tag

from sitegen.seo.rules.common_functions import find_suspicious_chars, is_multiple_whitespaces
from sitegen.seo.seo_core import BaseRule, PageContext, Result


class RuleH1(BaseRule):
    DOC_DICT = {
        "H1-01": ("CRITICAL", "Missing h1 element."),
        "H1-02": ("CRITICAL", "Multiple h1 elements."),
        "H1-03": ("ERROR", "Empty h1 element."),
        "H1-04": ("WARNING", "Suspicious characters."),
        "H1-05": ("WARNING", "Leading or trailing whitespace."),
        "H1-06": ("WARNING", "Multiple consecutive whitespace characters."),
        "H1-07": ("WARNING", "H1 is too short."),
        "H1-08": ("WARNING", "H1 is too long."),
    }

    SUSPICIOUS_CHARS = ["\ufffd", "\x00", "\u200b", "\u200c", "\u200d", "\u2060", "\ufeff", "\n", "\r", "\xa0"]
    MIN_LENGTH = 15
    MAX_LENGTH = 60

    def get_items(self, soup: BeautifulSoup) -> list[Tag]:
        return list(soup.find_all("h1"))

    def _get_text(self, tag: Tag) -> tuple[str, str]:
        text = tag.get_text()
        return text, text.strip()

    def verify_all_tags(self, pcon: PageContext, tags: list[Tag]) -> list[Result]:
        if not tags:
            return self.create_simple_result(rule_code="H1-01")
        if len(tags) > 1:
            return self.create_simple_result(rule_code="H1-02")
        return []

    def verify_tag(self, pcon: PageContext, tag: Tag) -> None | Result:
        txt, clean_txt = self._get_text(tag)
        if not clean_txt:
            return self.create_rich_result(rule_code="H1-03", tag=tag)

        suspicious_chars = find_suspicious_chars(text=txt, suspicious_chars=self.SUSPICIOUS_CHARS)
        if suspicious_chars:
            v_msg = f"Suspicious characters found: {suspicious_chars}"
            return self.create_rich_result(rule_code="H1-04", tag=tag, v_msg=v_msg)

        if txt[0].isspace() or txt[-1].isspace():
            return self.create_rich_result(rule_code="H1-05", tag=tag)

        if is_multiple_whitespaces(txt):
            return self.create_rich_result(rule_code="H1-06", tag=tag)

        if len(clean_txt) < self.MIN_LENGTH:
            v_msg = f"H1 is too short ({len(clean_txt)} chars), minimum recommended: {self.MIN_LENGTH}"
            return self.create_rich_result(rule_code="H1-07", tag=tag, v_msg=v_msg)

        if len(clean_txt) > self.MAX_LENGTH:
            v_msg = f"H1 is too long {len(clean_txt)} chars, maximum recommended: {self.MAX_LENGTH}"
            return self.create_rich_result(rule_code="H1-08", tag=tag, v_msg=v_msg)

        return None
