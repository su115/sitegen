from unittest import TestCase
from unittest.mock import patch, Mock, MagicMock
from sitegen.helpers.sitemapper import SiteMapper

PATH = 'sitegen.helpers.sitemapper'


class SiteMapperTest(TestCase):
    def setUp(self):
        self.config = Mock()
        self.config.site_url = 'http://test.me'
        self.config.sites_directory = MagicMock()
        self.s = SiteMapper()
        self.config.data_config = [
{"site_name": "temp1.html","prefix": "/sites/"},
{"site_name": "temp2.html","prefix": "/sites/"},
{"site_name": "temp3.html","prefix": "/slides/"},
{"site_name": "temp4.html","prefix": "/slides/"},
]
    def test_xml(self):
        expected = '''<?xml version='1.0' encoding='utf-8'?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url>
    <loc>http://test.me/sites/temp1.html</loc>
  </url>
  <url>
    <loc>http://test.me/sites/temp2.html</loc>
  </url>
  <url>
    <loc>http://test.me/slides/temp3.html</loc>
  </url>
  <url>
    <loc>http://test.me/slides/temp4.html</loc>
  </url>
</urlset>'''
        r = self.s.setup(self.config).get_sitemap()
        self.assertEqual(expected, r)

    def test_robots(self):
        expected = '''
User-agent: *
Disallow: /$
Allow: /

Sitemap: http://test.me/sitemap.xml
'''
        r = self.s.setup(self.config).get_robots()
        self.assertEqual(expected, r)



    def test_write_sitemap_xml(self):
        sitemap = self.config.sites_directory.__truediv__.return_value

        self.s.setup(self.config).write_sitemap()

        sitemap.write_text.assert_called_once_with(self.s.get_sitemap(),encoding="utf-8")
        self.config.sites_directory.__truediv__.assert_called_once_with('sitemap.xml')   


    def test_write_robots_txt(self):
        sitemap = self.config.sites_directory.__truediv__.return_value

        self.s.setup(self.config).write_robots()

        sitemap.write_text.assert_called_once_with(self.s.get_robots(),encoding="utf-8")
        self.config.sites_directory.__truediv__.assert_called_once_with('robots.txt')   




