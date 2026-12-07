"""Conversion helpers used by the generated dataclasses (hand-written, no endpoint knowledge)."""

from __future__ import annotations

from typing import Any, Optional, Protocol, TypeVar


class _FromDict(Protocol):
    @classmethod
    def from_dict(cls, data: Any) -> Any: ...


T = TypeVar("T", bound=_FromDict)


def from_obj(cls: type[T], value: Any) -> Optional[T]:
    """Build a generated dataclass from a JSON object; anything else (None, wrong type) becomes None."""
    if isinstance(value, dict):
        return cls.from_dict(value)  # type: ignore[no-any-return]
    return None


def from_list(cls: type[T], value: Any) -> Optional[list[T]]:
    """Build a list of generated dataclasses; non-object items are skipped, a non-list becomes None."""
    if not isinstance(value, list):
        return None
    return [cls.from_dict(item) for item in value if isinstance(item, dict)]


def to_json(value: Any) -> Any:
    """Turn generated dataclasses (and lists/dicts of them) back into JSON-ready values."""
    if hasattr(value, "to_dict"):
        return value.to_dict()
    if isinstance(value, list):
        return [to_json(item) for item in value]
    if isinstance(value, dict):
        return {key: to_json(item) for key, item in value.items()}
    return value
