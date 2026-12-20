# Sitegen Architecture

This document describes the confirmed internal architecture of Sitegen and the process used to generate a page.

## Overview

Sitegen uses a pipeline built around five main responsibilities:

1. Load and interpret configuration.
2. Resolve the template structure and its dependencies.
3. Load JSON content and expose it through the `Content` class.
4. Render Jinja2 blocks and assemble the final HTML.
5. Collect and write CSS and JavaScript assets.

## Main components


### Content

`Content` is a dynamic wrapper around dictionary-based JSON data.

It makes JSON fields accessible as object attributes inside templates. Nested dictionaries are also wrapped as `Content` instances, and lists are recursively processed.
```python
class Content:
    def has_attr(self, attr: str) -> bool: ...

    def items(self) -> Iterator[tuple[str, Any]]: ...

    def get_content_dict(self) -> dict[str, Any]: ...
```
## Rendering context

Each Jinja2 block receives two primary variables:

| Variable | Meaning |
|---|---|
| `c_data` | The content loaded from the configured JSON file and wrapped in `Content`. |
| `inline_blocks` | A `Content` object containing asset links and outputs of blocks rendered earlier in the pipeline. |

The names of fields inside `c_data` are determined by the JSON data file.
For example, if the JSON file contains:

```json
{
  "page_title": "Example page",
  "footer": {
    "text": "Example footer"
  }
}
```

A Jinja2 template can access these values using:

```jinja2
{{ c_data.page_title }}
{{ c_data.footer.text }}
```
The actual field names depend on the user's JSON file.


