# Get started

## Install

```sh
# autocompletion
source <(sitegen completion bash)

# Install by pip
pip install 'git+https://github.com/su115/sitegen.git#main'

# OR

# Install by poetry
poetry add 'git+https://github.com/su115/sitegen.git#main'
```

## Start

```sh
# Initialize environment
sitegen init

# sitegen.toml created [OK]
# templates/ created [OK]
# generation_artifacts/ created [OK]

# Check available sites
sitegen site-names

# /sites/example_en.html

# Build site (relies on sitegen.toml)
sitegen build --site /sites/example_en.html --data data/main_common.json

# Regenerate all sites defined in sitegen.toml
sitegen regenerate

# Check generated artifacts size
sitegen size

# Run basic SEO checks
sitegen seo-scan
```

## Configuration

The configuration file is `sitegen.toml`.

```toml
template_directory = "./templates/"
sites_directory = "./generation_artifacts"

js_asset_path = "/assets/js/"
css_asset_path = "/assets/css/"

jinja2_strict = true
minify = false
auto_comments = true
json_schema_disable = false

seo_scanner_exclude = []
seo_scanner_urls = ["http://extra.example.com"]

source_dir = "sources/"

site_url = "http://example.com"

[[data_config]]
data_path = "data/main_common.json"
template_name = "example"
prefix = "/sites/"
site_name = "example_en.html"
lang = "en"
version = "xxxx"
```

### Configuration parameters

#### Directories

```toml
template_directory = "./templates/"
sites_directory = "./generation_artifacts"
source_dir = "sources/"
```

- `template_directory`: Directory containing templates (`.j2`), CSS, and JS files.
- `sites_directory`: Directory where generated site artifacts are stored. This directory acts as the root of the generated website. You can serve it using `python3 -m http.server`.
- `source_dir`: Directory containing source assets such as images and icons. These assets are made available in `sites_directory`.

#### Assets

```toml
js_asset_path = "/assets/js/"
css_asset_path = "/assets/css/"
```

- `js_asset_path`: URL path for JavaScript assets.
- `css_asset_path`: URL path for CSS assets.

#### Rendering

```toml
jinja2_strict = true
minify = false
auto_comments = true
json_schema_disable = false
```

- `jinja2_strict`: Enables `StrictUndefined` when `true`. Uses `ChainableUndefined` when `false`.
- `minify`: Enables minification of HTML, JavaScript, and CSS.
- `auto_comments`: Wraps generated blocks in comments. Useful for debugging.
- `json_schema_disable`: Disables JSON Schema validation for template input data when `true`.

#### SEO scanner

```toml
seo_scanner_exclude = []
seo_scanner_urls = ["http://extra.example.com"]
```

- `seo_scanner_exclude`: List of files excluded from SEO scanning.
- `seo_scanner_urls`: Additional URLs to be included in SEO scanning.

#### Site configuration

```toml
site_url = "http://example.com"
```

- `site_url`: Base URL of the website.

#### Data configuration

Each `data_config` entry defines a site to be generated.

```toml
[[data_config]]
data_path = "data/main_common.json"
template_name = "example"
prefix = "/sites/"
site_name = "example_en.html"
lang = "en"
version = "xxxx"
```

- `data_path`: Path to the JSON input data used by the template.
- `template_name`: Name of the template.
- `prefix`: URL prefix for the generated site.
- `site_name`: Name of the generated site file.
- `lang`: Language code of the site.
- `version`: Version identifier for JavaScript and CSS assets.

The combination of `prefix` and `site_name` must be unique.

