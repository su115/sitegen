from __future__ import annotations

from urllib.parse import urljoin
from xml.etree.ElementTree import Element, ElementTree, SubElement, indent, tostring

from sitegen.core.config import Config


class SiteMapper:
    def setup(self, config: Config) -> SiteMapper:
        self.config = config
        self.urlset = Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
        self.tree = ElementTree(self.urlset)
        self._parse_data_config(config.data_config)
        return self

    def _parse_data_config(self, data_config: list[dict[str, str]]) -> None:
        for config_item in data_config:
            url = self._build_url(prefix=config_item["prefix"], template_name=config_item["template_name"], lang=config_item["lang"])
            self._add_url(url)
            print(f"Found: {url}")

    def _build_url(self, template_name: str, lang: str, prefix: str) -> str:
        base = self.config.site_url.rstrip("/") + "/"
        clean_prefix = prefix.strip("/")
        filename = f"{template_name}_{lang}.html"
        path = f"{clean_prefix}/{filename}" if clean_prefix else filename
        return urljoin(base, path)

    def _add_url(self, url: str) -> None:
        url_el = SubElement(self.urlset, "url")
        loc_el = SubElement(url_el, "loc")
        loc_el.text = url

    def get_sitemap(self) -> str:
        indent(self.urlset, space="  ")
        xml_bytes = tostring(self.urlset, encoding="utf-8", xml_declaration=True)
        return str(xml_bytes.decode("utf-8"))

    def write_sitemap(self) -> None:
        sitemap = self.config.sites_directory / "sitemap.xml"
        sitemap.write_text(self.get_sitemap(), encoding="utf-8")
        print(f"Generated: {sitemap!s} [OK]")

    def get_robots(self) -> str:
        sitemap_url = self.config.site_url.rstrip("/") + "/sitemap.xml"
        return f"""
User-agent: *
Disallow: /$
Allow: /

Sitemap: {sitemap_url}
"""

    def write_robots(self) -> None:
        robots = self.config.sites_directory / "robots.txt"
        robots.write_text(self.get_robots(), encoding="utf-8")
        print(f"Generated: {robots!s} [OK]")


if __name__ == "__main__":  # pragma: no cover
    c = Config().load_config()
    s = SiteMapper().setup(c)
    s.write_sitemap()
    s.write_robots()
