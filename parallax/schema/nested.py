"""Nested schema helpers."""

from __future__ import annotations

from typing import Any, Optional
from parallax.schema.fields import Nested
from parallax.schema.schema import Schema


def nested(
    schema: Schema,
    count: Optional[int] = None,
    max_depth: int = 10,
) -> Nested:
    """Create a Nested field referencing another schema.

    Args:
        schema: The nested Schema.
        count: Number of nested records (1 = single object, None = single).
        max_depth: Maximum nesting depth.

    Returns:
        A Nested field instance.
    """
    return Nested(schema=schema, count=count, max_depth=max_depth)


__all__ = ["nested"]
