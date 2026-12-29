from __future__ import annotations

from pathlib import Path
from urllib.parse import urljoin, urlsplit

from bs4 import BeautifulSoup
from bs4.element import Tag

from sitegen.seo.rules.common_functions import get_local_file_path, is_external_domain, is_valid_lang, is_valid_url
from sitegen.seo.seo_core import BaseRule, PageContext, Result


class RuleMetaHreflang(BaseRule):
    DOC_DICT = {
        "HREFLANG-01": ("CRITICAL", "Missing hreflang alternate elements."),
        "HREFLANG-02": ("CRITICAL", "Multiple hreflang elements for the same language."),
        "HREFLANG-03": ("CRITICAL", "Missing x-default hreflang."),
        "HREFLANG-04": ("CRITICAL", "Missing self-referencing hreflang."),
        "HREFLANG-05": ("ERROR", "Missing or empty hreflang attribute."),
        "HREFLANG-06": ("ERROR", "Invalid hreflang language tag."),
        "HREFLANG-07": ("ERROR", "Missing or empty href attribute."),
        "HREFLANG-08": ("ERROR", "Invalid hreflang URL."),
        "HREFLANG-09": ("WARNING", "URL hreflang points to an external domain."),
        "HREFLANG-10": ("ERROR", "Invalid local file path for URL."),
        "HREFLANG-11": ("ERROR", "Referenced HTML file does not exist."),
    }

    def get_items(self, soup: BeautifulSoup) -> list[Tag]:
        def is_alternate(value: str | None) -> bool:
            if not value:
                return False
            values = value.split()
            for item in values:
                if item.lower() == "alternate":
                    return True
            return False

        return list(soup.find_all("link", rel=is_alternate, hreflang=True))

    def verify_all_tags(self, pcon: PageContext, tags: list[Tag]) -> list[Result]:
        if not tags:
            return self.create_simple_result(rule_code="HREFLANG-01")

        if self._has_duplicate_languages(tags):
            return self.create_simple_result(rule_code="HREFLANG-02")

        if not self._has_x_default(tags):
            return self.create_simple_result(rule_code="HREFLANG-03")

        if not self._has_self_reference(tags, pcon.root_dir, pcon.file_path, pcon.site_url):
            expected = self._get_expected_url(pcon.root_dir, pcon.file_path, pcon.site_url)
            v_msg = f"Expected: {expected!r}"
            return self.create_simple_result(rule_code="HREFLANG-04", v_msg=v_msg)

        return []

    def verify_tag(self, pcon: PageContext, tag: Tag) -> None | Result:
        hreflang = self._get_hreflang(tag)
        if hreflang is None:
            return self.create_rich_result(rule_code="HREFLANG-05", tag=tag)

        if not self._is_valid_hreflang(hreflang):
            v_msg = f"Tag: {hreflang!r}"
            return self.create_rich_result(rule_code="HREFLANG-06", tag=tag, v_msg=v_msg)

        href = self._get_href(tag)
        if href is None:
            return self.create_rich_result(rule_code="HREFLANG-07", tag=tag)

        if not is_valid_url(href):
            v_msg = f"URL: {href!r}"
            return self.create_rich_result(rule_code="HREFLANG-08", tag=tag, v_msg=v_msg)

        if is_external_domain(href, pcon):
            return self.create_rich_result(rule_code="HREFLANG-09", tag=tag)

        file_path = get_local_file_path(href, pcon)
        if file_path is None:
            v_msg = f"URL: {href!r}"
            return self.create_rich_result(rule_code="HREFLANG-10", tag=tag, v_msg=v_msg)

        if not self._file_exists(file_path):
            v_msg = f"URL: {href!r} -> path: {file_path!s} not found!"
            return self.create_rich_result(rule_code="HREFLANG-11", tag=tag, v_msg=v_msg)

        return None

    @staticmethod
    def _get_hreflang(tag: Tag) -> str | None:
        hreflang = tag.get("hreflang")
        if not isinstance(hreflang, str) or not hreflang.strip():
            return None
        return hreflang.strip()

    @staticmethod
    def _get_href(tag: Tag) -> str | None:
        href = tag.get("href")
        if not isinstance(href, str) or not href.strip():
            return None
        return href.strip()

    @staticmethod
    def _is_valid_hreflang(hreflang: str) -> bool:
        if hreflang.lower() == "x-default":
            return True
        # False for invalid BCP 47 input
        return is_valid_lang(hreflang)

    def _has_duplicate_languages(self, tags: list[Tag]) -> bool:
        languages = []
        for tag in tags:
            lang = self._get_hreflang(tag)
            if lang is not None:
                languages.append(lang.lower())
        return len(languages) != len(set(languages))

    def _has_x_default(self, tags: list[Tag]) -> bool:
        for tag in tags:
            lang = self._get_hreflang(tag)
            if lang is not None and lang.lower() == "x-default":
                return True
        return False

    def _has_self_reference(self, tags: list[Tag], root_dir: Path, file_path: Path, site_url: str) -> bool:
        expected_url = self._get_expected_url(root_dir, file_path, site_url)
        expected_url_norm = self._normalize_url(expected_url)
        for tag in tags:
            lang = self._get_hreflang(tag)
            if lang is not None:
                href = self._get_href(tag)
                assert href is not None
                norm_url = self._normalize_url(href)
                if norm_url == expected_url_norm:
                    return True
        return False

    def _get_expected_url(self, root_dir: Path, file_path: Path, site_url: str) -> str:
        relative_path = file_path.relative_to(root_dir)
        return str(urljoin(site_url.rstrip("/") + "/", relative_path.as_posix()))

    @staticmethod
    def _normalize_url(url: str) -> tuple[str, str, str, str, str]:
        parsed = urlsplit(url)
        return (parsed.scheme.lower(), parsed.netloc.lower(), str(parsed.path), str(parsed.query), str(parsed.fragment))
