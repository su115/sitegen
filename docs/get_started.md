# Get started
## Install
```sh
# install by pip
pip install git+https://github.com/su115/sitegen.git#main

# OR

# install by poetry
poetry add git+https://github.com/su115/sitegen.git#main
```

## Start
```sh
# Initialize environment
sitegen init
# sitegen.yaml created [OK]
# templates/ created [OK]
# generation_artifacts/ created [OK]

# Check available sites
sitegen site-names
# /sites/example_en.html

# Build site (relies on sitegen.yaml)
sitegen build --site /sites/example_en.html --data data/main_common.json

# Or regenerate all sites in sitegen.yaml
sitegen regenerate

# Check artifacts site
sitegen size

# Make very basic SEO checks
sitegen seo-scan
```
### Configuration
```yaml
template_directory: "./templates/"
# templates files are here. (.j2 .css .js)

sites_directory:  "./generation_artifacts"
# generation artifacts are here, this directory is treateded as / for whole site
# it's ok to run `python3 -m http.server` inside

js_asset_path: "/assets/js/"
css_asset_path: "/assets/css/"
# Both directories is for assets


jinja2_strict: True
# StrictUndefined if True and ChainableUndefined if False

minify: False
# Triger to minify (html, js, css) 

auto_comments: True
# Wrap each block into comments, good for debug.

json_schema_disable: True
# Disable template/template_name/content_data.schema and dont validate input JSON

seo_scanner_exclude: []
# Files to be excluded by seo scanner


source_dir: "sources/"
# Files which is used as source (img, icon etc), will be available from `sites_directory`

site_url: "http://example.com"
# Url for site

data_config:
    - data_path: data/main_common.json
      # JSON file, input data for template

      template_name: example
      prefix: /sites/
      site_name: example_en.html
      # site_name and prefix  will combined and should be uniq

      lang: en
      version: 'xxxx'
      # version for JS and CSS assets

```

