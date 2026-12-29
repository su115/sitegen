from __future__ import annotations

from urllib.parse import urlsplit

from bs4 import BeautifulSoup
from bs4.element import Tag

from sitegen.seo.rules.common_functions import get_local_file_path, is_external_domain, is_valid_url
from sitegen.seo.seo_core import BaseRule, PageContext, Result


class RuleImage(BaseRule):
    DOC_DICT = {
        # ALT validation
        "IMAGE-01": ("CRITICAL", "Missing alt attribute."),
        "IMAGE-02": ("CRITICAL", "Empty alt attribute."),
        # Dimensions validation
        "IMAGE-03": ("ERROR", "Missing width attribute."),
        "IMAGE-04": ("ERROR", "Width attribute has invalid value."),
        "IMAGE-05": ("ERROR", "Missing height attribute."),
        "IMAGE-06": ("ERROR", "Height attribute has invalid value."),
        # SRC validation
        "IMAGE-07": ("ERROR", "Missing or empty src attribute."),
        "IMAGE-08": ("ERROR", "Invalid image URL."),
        # Path validation
        "IMAGE-09": ("ERROR", "Invalid image path."),
        "IMAGE-10": ("ERROR", "Image uses a relative path instead of a root-relative path."),
        "IMAGE-11": ("ERROR", "Image file does not exist."),
        # Image properties
        "IMAGE-12": ("WARNING", "Image format is not recommended."),
        "IMAGE-13": ("WARNING", "Image URL points to an external domain."),
        # Cross-image validation
        "IMAGE-14": ("ERROR", "Multiple different images use the same alt text."),
    }

    def get_items(self, soup: BeautifulSoup) -> list[Tag]:
        return list(soup.find_all("img"))

    def verify_tag(self, pcon: PageContext, tag: Tag) -> None | Result:
        if not tag.has_attr("alt"):
            return self.create_rich_result(rule_code="IMAGE-01", tag=tag)
        alt = self._get_alt(tag)
        if alt is None:
            return self.create_rich_result(rule_code="IMAGE-02", tag=tag)
        if not tag.has_attr("width"):
            return self.create_rich_result(rule_code="IMAGE-03", tag=tag)
        if not self._is_correct_int_tag(tag, "width"):
            return self.create_rich_result(rule_code="IMAGE-04", tag=tag)
        if not tag.has_attr("height"):
            return self.create_rich_result(rule_code="IMAGE-05", tag=tag)
        if not self._is_correct_int_tag(tag, "height"):
            return self.create_rich_result(rule_code="IMAGE-06", tag=tag)

        src = self._get_src(tag)
        if src is None:
            return self.create_rich_result(rule_code="IMAGE-07", tag=tag)
        if not is_valid_url(src, possibly_file=True):
            v_msg = f"{src!r}"
            return self.create_rich_result(rule_code="IMAGE-08", tag=tag, v_msg=v_msg)

        file_path = get_local_file_path(href=src, pcon=pcon)
        if file_path is None or "index.html" in str(file_path):
            v_msg = f"Src: {src!r}"
            return self.create_rich_result(rule_code="IMAGE-09", tag=tag, v_msg=v_msg)

        if self._is_relative_path(src):
            return self.create_rich_result(rule_code="IMAGE-10", tag=tag)

        if not self._file_exists(file_path):
            v_msg = f"Src: {src!r} -> Path: {file_path!s} not found!"
            return self.create_rich_result(rule_code="IMAGE-11", tag=tag, v_msg=v_msg)

        ext = str(file_path).rsplit(".", 1)[-1]
        if ext in ("png", "jpg", "jpeg"):
            v_msg = "Consider converting the image to WebP or SVG format."
            return self.create_rich_result(rule_code="IMAGE-12", tag=tag, v_msg=v_msg)

        if is_external_domain(src, pcon):
            v_msg = f"Src: {src!r}"
            return self.create_rich_result(rule_code="IMAGE-13", tag=tag, v_msg=v_msg)

        return None

    def verify_all_tags(self, pcon: PageContext, tags: list[Tag]) -> list[Result]:
        duplicated_alt = self._has_duplicate_alt_for_different_images(tags)
        if duplicated_alt:
            v_msg = f"Duplicate: {duplicated_alt!r}"
            return self.create_simple_result(rule_code="IMAGE-14", v_msg=v_msg)
        return []

    def _has_duplicate_alt_for_different_images(self, image_tags: list[Tag]) -> str:
        alt_images: dict[str, str] = {}

        for image_tag in image_tags:
            alt = self._get_alt(image_tag)
            src = self._get_src(image_tag)

            if alt is None or src is None:
                continue

            normalized_alt = alt.casefold()
            normalized_src = self._normalize_image_src(src)

            if normalized_alt in alt_images:
                if alt_images[normalized_alt] != normalized_src:
                    return alt
            else:
                alt_images[normalized_alt] = normalized_src
        return ""

    @staticmethod
    def _normalize_image_src(src: str) -> str:
        parsed = urlsplit(src)
        return parsed.path.rstrip("/") or "/"

    def _is_correct_int_tag(self, image_tag: Tag, tag_name: str) -> bool:
        int_tag = image_tag.get(tag_name)
        try:
            num = int(int_tag)  # type: ignore
        except ValueError:
            return False
        return num > 0

    @staticmethod
    def _get_alt(image_tag: Tag) -> str | None:
        alt = image_tag.get("alt")

        if not isinstance(alt, str) or not alt.strip():
            return None

        return alt.strip()

    @staticmethod
    def _get_src(image_tag: Tag) -> str | None:
        src = image_tag.get("src")

        if not isinstance(src, str) or not src.strip():
            return None

        return src.strip()

    @staticmethod
    def _is_relative_path(src: str) -> bool:
        parsed = urlsplit(src)

        return not parsed.scheme and not parsed.netloc and not parsed.path.startswith("/")
