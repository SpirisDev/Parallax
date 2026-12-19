"""Schema-based validator."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from parallax.schema.schema import Schema
from parallax.schema.fields import Field
from parallax.validation.reports import FieldError, RecordError, ValidationReport
from parallax.utils.exceptions import ValidationError


class Validator:
    """Validate records against a schema.

    Example:
        >>> validator = Validator(schema)
        >>> report = validator.validate(records)
    """

    def __init__(self, schema: Schema, strict: bool = True):
        if not isinstance(schema, Schema):
            raise ValidationError("Validator requires a Schema instance")
        self.schema = schema
        self.strict = strict

    def validate(self, data: Any) -> ValidationReport:
        """Validate a single record or a list of records.

        Args:
            data: A dict record or a list of dict records.

        Returns:
            ValidationReport.
        """
        if isinstance(data, dict):
            records = [data]
        elif isinstance(data, list):
            records = data
        else:
            raise ValidationError("validate() expects a dict or a list of dicts")

        record_errors: List[RecordError] = []
        total_errors = 0

        for index, record in enumerate(records):
            rec_error = RecordError(record_index=index)
            errors = self.schema.validate(record)
            for msg in errors:
                # Parse field name from message if possible
                field_name = self._extract_field(msg)
                rec_error.add(field_name, msg, record.get(field_name) if field_name else None)
                total_errors += 1
            record_errors.append(rec_error)

        valid = total_errors == 0
        return ValidationReport(
            valid=valid,
            record_count=len(records),
            error_count=total_errors,
            records=record_errors,
            strict=self.strict,
        )

    def validate_field(self, field: Field, value: Any) -> List[str]:
        """Validate a single value against a field."""
        return field.validate_value(value)

    @staticmethod
    def _extract_field(message: str) -> Optional[str]:
        # Messages look like: "Field 'name': ..." or "Missing required field: name"
        import re
        m = re.search(r"Field\s+'([^']+)'", message)
        if m:
            return m.group(1)
        m = re.search(r"Missing required field:\s*(\S+)", message)
        if m:
            return m.group(1)
        m = re.search(r"Unknown field:\s*(\S+)", message)
        if m:
            return m.group(1)
        return None


__all__ = ["Validator"]
