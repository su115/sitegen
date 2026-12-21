# stubs/htmlmin.pyi
from collections.abc import Iterable

def minify(
    html: str,
    *,
    remove_comments: bool = ...,
    remove_empty_space: bool = ...,
    remove_all_empty_space: bool = ...,
    reduce_boolean_attributes: bool = ...,
    reduce_empty_attributes: bool = ...,
    keep_pre: bool = ...,
    pre_tags: Iterable[str] | None = ...,
    pre_attr: str = ...,
) -> str: ...

