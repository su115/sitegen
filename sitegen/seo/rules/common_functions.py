from __future__ import annotations

import codecs
import re
from pathlib import Path
from urllib.parse import urlsplit

from sitegen.seo.seo_core import PageContext


def is_valid_url(url: str, possibly_file: bool = False) -> bool:
    result = urlsplit(url)
    if " " in url:
        return False
    if not possibly_file or result.scheme or result.netloc:
        return result.scheme in ("http", "https") and bool(result.netloc) and bool(result.hostname)
    return not url.startswith("//") and bool(result.path)


def is_valid_charset(charset: str) -> bool:
    try:
        codecs.lookup(charset)
        return True
    except LookupError:
        return False


def find_suspicious_chars(text: str, suspicious_chars: list[str]) -> str:
    chars = sorted({f"U+{ord(char):04X}" for char in suspicious_chars if char in text})
    if not chars:
        return ""
    return ", ".join(chars)


def is_multiple_whitespaces(text: str) -> bool:
    return bool(re.search(r"\s{2,}", text))


def is_external_domain(href: str, pcon: PageContext) -> bool:
    parsed = urlsplit(href)

    if parsed.hostname is None:
        # Doesn't have a hostname -> local
        return False

    urls = [url.rstrip("/") for url in pcon.seo_scanner_urls]
    urls.append(pcon.site_url.rstrip("/"))
    for url in urls:
        parsed_url = urlsplit(url)
        if isinstance(parsed.hostname, str) and parsed.hostname == parsed_url.hostname:
            # pcon.seo_scanner_urls: url -> not extrenal url
            return False
    # external url
    return True


def get_local_file_path(href: str, pcon: PageContext) -> Path | None:
    parsed = urlsplit(href)
    relative_path = parsed.path.lstrip("/")

    if parsed.path and parsed.path[-1] == "/":
        relative_path = parsed.path.lstrip("/") + "index.html"

    if not relative_path and not parsed.hostname:  # pragma: no cover
        # Cases 'imposible case'
        return None

    file_path = (pcon.root_dir / relative_path).resolve()
    if file_path.is_relative_to(pcon.root_dir.resolve()):
        return (pcon.root_dir / relative_path).resolve()
    return None


def is_valid_lang(lang: str) -> bool:
    if lang.lower() == "und":
        return True

    pattern = (
        r"^[a-zA-Z]{2,3}"
        r"(?:-[a-zA-Z]{4})?"
        r"(?:-(?:[a-zA-Z]{2}|[0-9]{3}))?"
        r"(?:-[a-zA-Z0-9]{5,8})*$"
    )

    return bool(re.fullmatch(pattern, lang))
