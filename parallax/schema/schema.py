"""Schema definition: a named collection of fields."""

from __future__ import annotations

from typing import Any, Dict, Iterator, List, Optional, Sequence, Union

from parallax.schema.fields import Field
from parallax.utils.exceptions import SchemaError


class Schema:
    """A schema defines the structure of a record.

    Example:
        >>> schema = Schema({
        ...     "id": Integer(minimum=1),
        ...     "name": String(min_length=2, max_length=50),
        ... })

    Attributes:
        fields: Ordered mapping of field name -> Field.
        name: Optional human-readable schema name.
    """

    def __init__(
        self,
        fields: Optional[Dict[str, Field]] = None,
        name: Optional[str] = None,
    ):
        self.fields: Dict[str, Field] = {}
        self.name = name
        if fields:
            for field_name, field in fields.items():
                self.add(field_name, field)

    def add(self, name: str, field: Field) -> "Schema":
        """Add a field to the schema.

        Args:
            name: Field name.
            field: Field instance.

        Returns:
            self for chaining.
        """
        if not isinstance(field, Field):
            raise SchemaError(f"Field {name!r} is not a Field instance")
        field.name = name
        self.fields[name] = field
        return self

    def remove(self, name: str) -> "Schema":
        """Remove a field by name."""
        if name not in self.fields:
            raise SchemaError(f"Field {name!r} not in schema")
        del self.fields[name]
        return self

    def get(self, name: str) -> Optional[Field]:
        return self.fields.get(name)

    def has(self, name: str) -> bool:
        return name in self.fields

    def field_names(self) -> List[str]:
        return list(self.fields.keys())

    def validate(self, record: Dict[str, Any]) -> List[str]:
        """Validate a single record against this schema.

        Returns a list of error messages.
        """
        errors: List[str] = []
        for name, field in self.fields.items():
            if name not in record:
                if field.required:
                    errors.append(f"Missing required field: {name}")
                continue
            errors.extend(field.validate_value(record[name]))
        # Check for unknown fields
        for name in record:
            if name not in self.fields:
                errors.append(f"Unknown field: {name}")
        return errors

    def validate_many(self, records: List[Dict[str, Any]]) -> List[List[str]]:
        """Validate multiple records.

        Returns a list of error lists (one per record).
        """
        return [self.validate(r) for r in records]

    def __iter__(self) -> Iterator:
        return iter(self.fields.items())

    def __len__(self) -> int:
        return len(self.fields)

    def __contains__(self, name: str) -> bool:
        return name in self.fields

    def __repr__(self) -> str:
        return f"Schema(name={self.name!r}, fields={list(self.fields.keys())})"

    def clone(self) -> "Schema":
        """Return a shallow copy of the schema."""
        new = Schema(name=self.name)
        new.fields = dict(self.fields)
        return new


__all__ = ["Schema"]
