from collections.abc import Iterator, Mapping
from typing import Any

from typing_extensions import TypeAlias

JsonValue: TypeAlias = dict[str, Any] | list[Any] | str | int | float | bool | None

class ValidationError:
    instance_path: list[str]
    schema_path: list[str]
    message: str

class Schema:
    @classmethod
    def from_dict(cls, schema: Mapping[str, Any]) -> Schema: ...

def validate(
    schema: Schema,
    instance: Any,
) -> Iterator[ValidationError]: ...
