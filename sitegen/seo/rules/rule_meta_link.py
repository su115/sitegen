from __future__ import annotations

from pathlib import Path
from typing import ClassVar
from urllib.parse import urlsplit

import validators
from bs4 import BeautifulSoup
from bs4.element import Tag

from sitegen.seo.seo_core import SEVERITY, BaseRule, PageContext, Result, RichResult

DOC_DICT: dict[str, tuple[SEVERITY, str]] = {
    "LINK-01": ("ERROR", "Missing or empty href attribute."),
    "LINK-02": ("ERROR", "Invalid hreflang URL."),
    "LINK-03": ("WARNING", "URL hreflang points to an external domain."),
    "LINK-04": ("ERROR", "Referenced HTML file does not exist."),
}


def _create_result(rule_code: str, tag: Tag, v_msg: str = "") -> Result:
    return RichResult(rule_code=rule_code, severity=DOC_DICT[rule_code][0], msg=DOC_DICT[rule_code][1], tag=tag, v_msg=v_msg)


class RuleMetaLink(BaseRule):
    MANDATORY_HREF: ClassVar = ["stylesheet", "canonical", "alternate", "icon", "preload", "preconnect", "dns-prefetch", "manifest"]

    def get_items(self, soup: BeautifulSoup) -> list[Tag]:
        return list(soup.find_all("link"))

    def verify_tag(self, pcon: PageContext, tag: Tag) -> None | Result:
        missing_rel = self._get_missing_mandatory_rel(tag)
        if missing_rel is not None:
            v_msg = f"Missing href for rel={missing_rel!r}"
            return _create_result(rule_code="LINK-01", tag=tag, v_msg=v_msg)

        href = self._get_href(tag)
        if href is None:
            # All mandatory href for rel was checked before
            return None

        if not href.startswith("/"):
            # href = 'https://...'
            if not validators.url(href):
                v_msg = f"URL: {href!r}"
                return _create_result(rule_code="LINK-02", tag=tag, v_msg=v_msg)

            if self._is_external_urls(pcon=pcon, href=href):
                return _create_result(rule_code="LINK-03", tag=tag)

        file_path = self._get_local_file_path(href, pcon.root_dir)

        if not self._file_exists(file_path):
            v_msg = f"URL: {href!r} -> path: {file_path!s} not found!"
            return _create_result(rule_code="LINK-04", tag=tag, v_msg=v_msg)

        return None

    @staticmethod
    def _get_href(tag: Tag) -> str | None:
        href = tag.get("href")
        if not isinstance(href, str) or not href.strip():
            return None
        return href.strip()

    def _get_local_file_path(self, href: str, root_dir: Path) -> Path:
        parsed = urlsplit(href)
        relative_path = parsed.path.lstrip("/")
        if href and href[-1] == "/":
            return root_dir / relative_path / "index.html"
        return root_dir / relative_path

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

    def _is_external_urls(self, pcon: PageContext, href: str) -> bool:
        urls = [url.rstrip("/") for url in pcon.seo_scanner_urls]
        urls.append(pcon.site_url.rstrip("/"))
        for url in urls:
            if href.startswith(url):
                return False
        return True
