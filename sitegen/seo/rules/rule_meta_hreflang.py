from __future__ import annotations

from pathlib import Path
from urllib.parse import urljoin, urlsplit

import langcodes
import validators
from bs4 import BeautifulSoup
from bs4.element import Tag

from sitegen.seo.seo_core import SEVERITY, BaseRule, PageContext, Result, RichResult, SimpleResult

DOC_DICT: dict[str, tuple[SEVERITY, str]] = {
    "HREFLANG-01": ("CRITICAL", "Missing hreflang alternate elements."),
    "HREFLANG-02": ("CRITICAL", "Multiple hreflang elements for the same language."),
    "HREFLANG-03": ("CRITICAL", "Missing x-default hreflang."),
    "HREFLANG-04": ("CRITICAL", "Missing self-referencing hreflang."),
    "HREFLANG-05": ("ERROR", "Missing or empty hreflang attribute."),
    "HREFLANG-06": ("ERROR", "Invalid hreflang language tag."),
    "HREFLANG-07": ("ERROR", "Missing or empty href attribute."),
    "HREFLANG-08": ("ERROR", "Invalid hreflang URL."),
    "HREFLANG-09": ("WARNING", "Hreflang URL points to an external domain."),
    "HREFLANG-10": ("ERROR", "Invalid local file path for URL"),
    "HREFLANG-11": ("ERROR", "Referenced HTML file does not exist."),
}


def _create_result(rule_code: str, tag: Tag, v_msg: str = "") -> Result:
    return RichResult(rule_code=rule_code, severity=DOC_DICT[rule_code][0], msg=DOC_DICT[rule_code][1], tag=tag, v_msg=v_msg)


def _create_simple_result(rule_code: str, v_msg: str = "") -> list[Result]:
    return [SimpleResult(rule_code=rule_code, severity=DOC_DICT[rule_code][0], msg=DOC_DICT[rule_code][1], v_msg=v_msg)]


class RuleMetaHreflang(BaseRule):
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
            return _create_simple_result(rule_code="HREFLANG-01")

        if self._has_duplicate_languages(tags):
            return _create_simple_result(rule_code="HREFLANG-02")

        if not self._has_x_default(tags):
            return _create_simple_result(rule_code="HREFLANG-03")

        if not self._has_self_reference(tags, pcon.root_dir, pcon.file_path, pcon.site_url):
            expected = self._get_expected_url(pcon.root_dir, pcon.file_path, pcon.site_url)
            v_msg = f"Expected: {expected!r}"
            return _create_simple_result(rule_code="HREFLANG-04", v_msg=v_msg)

        return []

    def verify_tag(self, pcon: PageContext, tag: Tag) -> None | Result:
        hreflang = self._get_hreflang(tag)
        if hreflang is None:
            return _create_result(rule_code="HREFLANG-05", tag=tag)

        if not self._is_valid_hreflang(hreflang):
            v_msg = f"Tag: {hreflang!r}"
            return _create_result(rule_code="HREFLANG-06", tag=tag, v_msg=v_msg)

        href = self._get_href(tag)
        if href is None:
            return _create_result(rule_code="HREFLANG-07", tag=tag)

        if not validators.url(href):
            v_msg = f"URL: {href!r}"
            return _create_result(rule_code="HREFLANG-08", tag=tag, v_msg=v_msg)

        if self._is_external_domain(href, pcon.site_url):
            return _create_result(rule_code="HREFLANG-09", tag=tag)

        file_path = self._get_local_file_path(href, pcon.root_dir)
        if file_path is None:
            v_msg = f"URL: {href!r}"
            return _create_result(rule_code="HREFLANG-10", tag=tag, v_msg=v_msg)

        if not self._file_exists(file_path):
            v_msg = f"URL: {href!r} -> Path: {file_path!s} not found!"
            return _create_result(rule_code="HREFLANG-11", tag=tag, v_msg=v_msg)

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
        # False for not valid BCP47 input
        return langcodes.tag_is_valid(hreflang)

    def _is_external_domain(self, href: str, site_url: str) -> bool:
        href_domain = urlsplit(href).hostname
        assert href_domain is not None
        site_domain = urlsplit(site_url).hostname
        assert site_domain is not None
        return bool(href_domain.lower() != site_domain.lower())

    def _get_local_file_path(self, href: str, root_dir: Path) -> Path | None:
        parsed = urlsplit(href)
        relative_path = parsed.path.lstrip("/")

        if not relative_path:
            relative_path = "index.html"

        absolute_path = (root_dir / relative_path).resolve()
        if not absolute_path.is_relative_to(root_dir.resolve()):
            return None

        return root_dir / relative_path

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
