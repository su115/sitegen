from __future__ import annotations

import validators
from bs4 import BeautifulSoup
from bs4.element import Tag

from sitegen.seo.rules.common_functions import get_local_file_path, is_external_domain
from sitegen.seo.seo_core import BaseRule, PageContext, Result


class RuleMetaLink(BaseRule):
    DOC_DICT = {
        "LINK-01": ("ERROR", "Missing or empty href attribute."),
        "LINK-02": ("ERROR", "Invalid link href URL."),
        "LINK-03": ("WARNING", "URL link points to an external domain."),
        "LINK-04": ("ERROR", "Referenced HTML file does not exist."),
    }

    MANDATORY_HREF = ["stylesheet", "canonical", "alternate", "icon", "preload", "preconnect", "dns-prefetch", "manifest"]

    def get_items(self, soup: BeautifulSoup) -> list[Tag]:
        return list(soup.find_all("link"))

    def verify_tag(self, pcon: PageContext, tag: Tag) -> None | Result:
        missing_rel = self._get_missing_mandatory_rel(tag)
        if missing_rel is not None:
            v_msg = f"Missing href for rel={missing_rel!r}"
            return self.create_rich_result(rule_code="LINK-01", tag=tag, v_msg=v_msg)

        href = self._get_href(tag)
        if href is None:
            # All mandatory href for rel was checked before
            return None

        if not href.startswith("/"):
            # href = 'https://...'
            if not validators.url(href):
                v_msg = f"URL: {href!r}"
                return self.create_rich_result(rule_code="LINK-02", tag=tag, v_msg=v_msg)

            if is_external_domain(pcon=pcon, href=href):
                return self.create_rich_result(rule_code="LINK-03", tag=tag)

        file_path = get_local_file_path(href, pcon)
        if file_path is None:  # pragma: no cover
            msg = "Impossible case, Code logic is broken!"
            raise ValueError(msg)

        if not self._file_exists(file_path):
            v_msg = f"URL: {href!r} -> path: {file_path!s} not found!"
            return self.create_rich_result(rule_code="LINK-04", tag=tag, v_msg=v_msg)

        return None

    @staticmethod
    def _get_href(tag: Tag) -> str | None:
        href = tag.get("href")
        if not isinstance(href, str) or not href.strip():
            return None
        return href.strip()

    def _get_missing_mandatory_rel(self, tag: Tag) -> str | None:
        rel = tag.get("rel")

        if isinstance(rel, str):  # pragma: no cover
            rel_items = rel.split()
        elif isinstance(rel, list):
            rel_items = rel
        else:
            rel_items = []

        for item in rel_items:
            if item.lower() in self.MANDATORY_HREF and self._get_href(tag) is None:
                return item

        return None
