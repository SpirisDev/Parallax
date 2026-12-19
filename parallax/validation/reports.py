"""Validation reports."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class FieldError:
    """A single field-level validation error."""

    field: str
    message: str
    value: Any = None

    def __repr__(self) -> str:
        return f"FieldError(field={self.field!r}, message={self.message!r})"


@dataclass
class RecordError:
    """A single record-level validation error."""

    record_index: int
    errors: List[FieldError] = field(default_factory=list)

    def add(self, field: str, message: str, value: Any = None) -> None:
        self.errors.append(FieldError(field, message, value))

    @property
    def is_valid(self) -> bool:
        return len(self.errors) == 0


@dataclass
class ValidationReport:
    """Detailed result of validating a dataset against a schema."""

    valid: bool
    record_count: int
    error_count: int
    records: List[RecordError] = field(default_factory=list)
    strict: bool = True

    @property
    def error_rate(self) -> float:
        if self.record_count == 0:
            return 0.0
        return self.error_count / self.record_count

    def record_errors(self, index: int) -> Optional[RecordError]:
        if 0 <= index < len(self.records):
            return self.records[index]
        return None

    def summary(self) -> str:
        return (
            f"ValidationReport(valid={self.valid}, "
            f"records={self.record_count}, errors={self.error_count})"
        )

    def __repr__(self) -> str:
        return self.summary()


__all__ = ["FieldError", "RecordError", "ValidationReport"]
