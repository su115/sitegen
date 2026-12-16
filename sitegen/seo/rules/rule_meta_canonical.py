from __future__ import annotations

from pathlib import Path
from urllib.parse import urljoin

from bs4 import BeautifulSoup
from bs4.element import Tag

from sitegen.seo.seo_core import SEVERITY, BaseRule, PageContext, Result, RichResult, SimpleResult

DOC_DICT: dict[str, tuple[SEVERITY, str]] = {
    "CANONICAL-01": ("CRITICAL", "Missing canonical element."),
    "CANONICAL-02": ("ERROR", "Multiple canonical elements."),
    "CANONICAL-03": ("ERROR", "Missing or empty href attribute."),
    "CANONICAL-04": ("ERROR", "Canonical URL does not match the expected URL."),
}


def _create_result(rule_code: str, tag: Tag, v_msg: str = "") -> Result:
    return RichResult(rule_code=rule_code, severity=DOC_DICT[rule_code][0], msg=DOC_DICT[rule_code][1], tag=tag, v_msg=v_msg)


def _create_simple_result(rule_code: str, v_msg: str = "") -> list[Result]:
    return [SimpleResult(rule_code=rule_code, severity=DOC_DICT[rule_code][0], msg=DOC_DICT[rule_code][1], v_msg=v_msg)]


class RuleMetaCanonical(BaseRule):
    def verify_all_tags(self, pcon: PageContext, tags: list[Tag]) -> list[Result]:
        if not tags:
            return _create_simple_result(rule_code="CANONICAL-01")
        if len(tags) > 1:
            return _create_simple_result(rule_code="CANONICAL-02")
        return []

    def verify_tag(self, pcon: PageContext, tag: Tag) -> None | Result:
        canonical_url = self._get_canonical_url(tag)

        if not canonical_url:
            return _create_result(rule_code="CANONICAL-03", tag=tag)

        exp_url = self._get_expected_url(pcon.file_path, pcon.root_dir, pcon.site_url)
        if exp_url != canonical_url:
            v_msg = f"Expected: {exp_url!r}\nGot: {canonical_url!r}"
            return _create_result(rule_code="CANONICAL-04", tag=tag, v_msg=v_msg)
        return None

    def get_items(self, soup: BeautifulSoup) -> list[Tag]:
        def canonical_func(value: str | None) -> bool:
            if not value:
                return False
            values = value.split()
            for item in values:
                if item.lower() == "canonical":
                    return True
            return False

        return list(soup.find_all("link", rel=canonical_func))

    def _get_canonical_url(self, canonical_tag: Tag) -> str | None:
        href = canonical_tag.get("href")

        if not isinstance(href, str) or not href.strip():
            return None

        return href.strip()

    def _get_expected_url(self, file_path: Path, root_dir: Path, site_url: str) -> str:
        relative_path = file_path.relative_to(root_dir)
        relative_url = relative_path.as_posix()
        base_url = site_url.rstrip("/") + "/"
        return str(urljoin(base_url, relative_url))
