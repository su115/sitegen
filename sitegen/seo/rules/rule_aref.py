from __future__ import annotations

from urllib.parse import urlsplit

from bs4 import BeautifulSoup
from bs4.element import Tag

from sitegen.seo.rules.common_functions import get_local_file_path, is_external_domain, is_valid_url
from sitegen.seo.seo_core import BaseRule, PageContext, Result


class RuleAref(BaseRule):
    DOC_DICT = {
        "AREF-01": ("CRITICAL", "Missing href attribute."),
        "AREF-02": ("CRITICAL", "Empty href attribute."),
        "AREF-03": ("CRITICAL", "Invalid or forbidden URL."),
        "AREF-04": ("CRITICAL", "Missing anchor text and title."),
        "AREF-06": ("CRITICAL", "Local linked file does not exist."),
        "AREF-07": ("ERROR", "Invalid rel value."),
        "AREF-08": ("ERROR", "Duplicate rel values."),
        "AREF-09": ("ERROR", 'All external domains should have target="_blank"'),
        "AREF-10": ("ERROR", 'External target="_blank" without noopener/noreferrer.'),
        "AREF-11": ("ERROR", "More than one img element inside a link."),
    }

    VALID_REL = {
        "alternate",
        "author",
        "bookmark",
        "external",
        "help",
        "license",
        "next",
        "nofollow",
        "noopener",
        "noreferrer",
        "opener",
        "prev",
        "search",
        "tag",
        "sponsored",
        "ugc",
    }

    def get_items(self, soup: BeautifulSoup) -> list[Tag]:
        return list(soup.find_all("a"))

    def verify_tag(self, pcon: PageContext, tag: Tag) -> Result | None:
        if not tag.has_attr("href"):
            return self.create_rich_result("AREF-01", tag=tag)

        href = tag.get("href", "")
        assert isinstance(href, str)
        href = href.strip()
        if not href:
            return self.create_rich_result("AREF-02", tag=tag)

        if not self._is_valid_url(href):
            v_msg = f"{href!r} is an invalid URL!"
            return self.create_rich_result("AREF-03", tag=tag, v_msg=v_msg)

        if not self._has_anchor_text(tag):
            return self.create_rich_result("AREF-04", tag=tag)

        if not is_external_domain(href=href, pcon=pcon):
            r = self._verify_local_domain(pcon, tag)
            if r:
                return r

        if tag.has_attr("rel"):
            rel_values = tag.get("rel")
            if not self._is_valid_rel(tag):
                v_msg = f"Invalid rel value: {rel_values}."
                return self.create_rich_result("AREF-07", tag=tag, v_msg=v_msg)

            if self._has_duplicate_rel(tag):
                v_msg = f"Duplicate rel values: {rel_values}"
                return self.create_rich_result("AREF-08", tag=tag, v_msg=v_msg)

        if is_external_domain(href=href, pcon=pcon):
            r = self._verify_external_domain(pcon, tag)
            if r:
                return r

        if len(tag.find_all("img")) > 1:
            return self.create_rich_result("AREF-11", tag=tag)

        return None

    def _verify_local_domain(self, pcon: PageContext, tag: Tag) -> None | Result:
        href = tag.get("href", "")
        assert isinstance(href, str)
        href = href.strip()
        if href.lower().startswith(("mailto:", "tel:", "#")):
            # Skip this cases
            return None

        local_path = get_local_file_path(href, pcon)
        if local_path is None:  # pragma: no cover
            msg = "Imposible case, code logic is broken!"
            raise ValueError(msg)

        if not self._file_exists(local_path):
            v_msg = f"href: {href!r} -> local_path: {local_path!s} not found!"
            return self.create_rich_result("AREF-06", tag=tag, v_msg=v_msg)
        return None

    def _verify_external_domain(self, pcon: PageContext, tag: Tag) -> None | Result:
        if not self._has_target(tag):
            return self.create_rich_result("AREF-09", tag=tag)

        if not self._has_noopener(tag):
            return self.create_rich_result("AREF-10", tag=tag)
        return None

    def _has_noopener(self, a_tag: Tag) -> bool:
        rel_values = self._get_rel_values(a_tag)
        return "noopener" in rel_values and "noreferrer" in rel_values

    def _has_target(self, a_tag: Tag) -> bool:
        if a_tag.has_attr("target"):
            return a_tag.get("target") == "_blank"
        return False

    @staticmethod
    def _is_valid_url(href: str) -> bool:
        parsed = urlsplit(href)

        if href.startswith("#"):
            return len(href) > 1

        if parsed.scheme.lower() in ("mailto", "tel"):
            return bool(parsed.path)

        if parsed.scheme.lower() in ("http", "https"):
            return bool(is_valid_url(href))

        return parsed.path.startswith("/") and not href.startswith("//")

    @staticmethod
    def _get_anchor_text(a_tag: Tag) -> str:
        return " ".join(a_tag.get_text().split())

    def _has_anchor_text(self, a_tag: Tag) -> bool:
        if a_tag.find_all("img"):
            return True
        anchor_text = self._get_anchor_text(a_tag)

        if anchor_text:
            return True
        title = a_tag.get("title")
        return isinstance(title, str) and bool(title.strip())

    def _is_valid_rel(self, a_tag: Tag) -> bool:
        rel: list[str] = a_tag.get("rel", [])  # type: ignore
        if isinstance(rel, list):
            rel_values = rel
        else:  # pragma: no cover
            msg = 'Impossible case! <a rel="..."> is not a list!'
            raise TypeError(msg)

        for value in rel_values:
            if not (isinstance(value, str) and value.lower() in self.VALID_REL):
                return False

        return True

    @staticmethod
    def _get_rel_values(a_tag: Tag) -> list[str]:
        rel: list[str] = a_tag.get("rel", [])  # type: ignore

        if isinstance(rel, list):
            return [str(value).lower() for value in rel]
        else:  # pragma: no cover
            msg = 'Impossible case! <a rel="..."> is not a list!'
            raise TypeError(msg)
        return []

    def _has_duplicate_rel(self, a_tag: Tag) -> bool:
        rel_values = self._get_rel_values(a_tag)
        return len(rel_values) != len(set(rel_values))
