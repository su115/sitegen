# Sitegen Architecture

This document describes the architecture of Sitegen, its rendering model, and the principles for working with templates and content data.

## Overview

Sitegen generates websites using a pipeline built around the following responsibilities:

1. Load and interpret configuration.
2. Resolve the template structure and its dependencies.
3. Load JSON content and expose it through the `Content` class.
4. Render Jinja2 blocks and assemble the final HTML.
5. Collect and write CSS and JavaScript assets.

The architecture is designed around independent template blocks. Each block represents a complete element of the overall page and can be implemented, maintained, and decomposed independently.

Sitegen uses Jinja2 for template rendering and JTD for defining data contracts.

## Main components

### Content

`Content` is a dynamic wrapper around dictionary-based JSON data.

It makes JSON fields accessible as object attributes inside templates. Nested dictionaries are also wrapped as `Content` instances, and lists are recursively processed.

The `Content` class provides methods for interacting with the underlying content:

```python
class Content:
    def has_attr(self, attr: str) -> bool: ...

    def get_items(self) -> Iterator[tuple[str, Any]]: ...

    def get_content_dict(self) -> dict[str, Any]: ...

    def content_startswith(self, prefix: str) -> list[Content]: ...
```

Use the methods provided by `Content` instead of reimplementing their functionality.

#### Attribute access

Accessing a missing attribute raises an error. Missing attributes do not automatically return `None`.

```python
# Raises an error if page_title does not exist.
title = c_data.page_title
```

When an attribute is optional or its existence is uncertain, use `has_attr()`:

```python
if c_data.has_attr("page_title"):
    title = c_data.page_title
```

The same principle applies to Jinja2 templates:

```jinja2
{% if c_data.has_attr("page_title") %}
  {{ c_data.page_title }}
{% endif %}
```

Do not assume that missing attributes return `None`.

#### Polymorphic content

Some data structures may contain dynamically named fields or polymorphic values.

When a fixed structure cannot be assumed, use dictionary-based access or the appropriate `Content` methods.

For example:

```python
c_data.tags.content_startswith("p")
```

This method retrieves values associated with keys beginning with the specified prefix.

Polymorphic structures should be handled through the actual data contract, existing methods, and explicit checks rather than assumptions about field names or types.

## Template architecture

### Independent blocks

Each template block is a complete component of the overall page.

A block is responsible for rendering its own section using the available content data and Jinja2 functionality.

The overall page structure determines how these blocks are combined.

A block does not need to contain all of its rendering logic in a single template file. Large blocks can be decomposed into smaller components using Jinja2 imports and macros.

This allows Sitegen templates to use the full capabilities of Jinja2 while maintaining a clear separation of responsibilities.

### Jinja2 decomposition

Jinja2 imports and macros can be used to split large templates into smaller, reusable components.

For example, a template may import multiple rendering macros:

```jinja2
{% from "templates/pages/hero2_lib/acc_service.j2"
   import render_acc_service %}

{% from "templates/pages/hero2_lib/acc_process.j2"
   import render_acc_process %}

{% from "templates/pages/hero2_lib/acc_team.j2"
   import render_acc_team %}

{% from "templates/pages/hero2_lib/acc_office.j2"
   import render_acc_office %}
```

The main template can dispatch rendering according to the content structure:

```jinja2
{% for section in c_data.page.hero2.sections %}
  {% set sec_key = section.type ~ "_" ~ loop.index %}

  {% if section.type in ["acc_service", "acc_service1"] %}
    {{ render_acc_service(c_data, section, sec_key) }}

  {% elif section.type == "acc_process" %}
    {{ render_acc_process(c_data, section, sec_key) }}

  {% elif section.type == "acc_team" %}
    {{ render_acc_team(c_data, section, sec_key) }}

  {% elif section.type == "acc_office" %}
    {{ render_acc_office(c_data, section, sec_key) }}
  {% endif %}
{% endfor %}
```

Each imported macro can contain its own rendering logic and may import additional macros.

This approach allows complex page sections to be decomposed without introducing a separate component system.

### Explicit content passing

When using imported macros, pass `c_data` explicitly as a parameter.

For example:

```jinja2
{{ render_acc_team(c_data, section, sec_key) }}
```

Macro definition:

```jinja2
{% macro render_acc_team(c_data, section, key="team") %}
  {% for member in section.members %}
    <div class="acc-team__item">
      <div class="acc-team__name">
        {{ member.name }}
      </div>

      <div class="acc-team__role">
        {{ member.role }}
      </div>

      <div class="acc-team__text">
        {{ member.description }}
      </div>
    </div>
  {% endfor %}
{% endmacro %}
```

Explicitly passing `c_data` ensures that the macro receives the content object it requires.

## Data contracts

### JTD

Sitegen uses JTD (JSON Type Definition) to define contracts for JSON input data.

JTD provides a simpler and more understandable way to describe data structures than JSON Schema.

The data contract defines the expected structure of the input data. However, the contract does not eliminate the need for runtime checks and polymorphic handling.

When working with data:

- Follow the defined JTD contract.
- Do not assume that the contract covers every runtime condition.
- Use explicit checks where necessary.
- Handle polymorphic structures according to their actual definition.
- Do not introduce assumptions about fields or values that are not defined by the contract or established by the implementation.

### Schema design policy

The intended schema design favors simple and understandable structures.

The planned schema policy prohibits the use of `definitions` and `nullable`. Schemas should use simple primitive types, while polymorphism should be represented using JTD features such as `values`.

This policy is intended to keep schema definitions straightforward and understandable.

## Rendering context

Each Jinja2 block receives two primary variables:

| Variable | Meaning |
|---|---|
| `c_data` | The content loaded from the configured JSON file and wrapped in `Content`. |
| `inline_blocks` | A `Content` object containing asset links and outputs of blocks rendered earlier in the pipeline. |

The names of fields inside `c_data` are determined by the JSON data file and its associated data contract.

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

The actual field names depend on the input JSON.

## Implementation principles

When implementing or generating Sitegen templates:

- Treat each block as an independent, complete component of the overall page.
- Use the full capabilities of Jinja2 when appropriate.
- Decompose large templates using imports and macros.
- Pass `c_data` explicitly to imported macros.
- Use the existing `Content` API instead of reimplementing its functionality.
- Use `has_attr()` when attribute existence is uncertain.
- Do not assume that missing attributes return `None`.
- Respect the JTD data contract.
- Use explicit checks and polymorphism when the contract does not provide a fixed structure.
- Avoid unnecessary logic, abstractions, or assumptions that are not required by the implementation.

