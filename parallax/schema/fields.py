"""Field types for schema definitions.

Each field knows how to generate a value given a GenerationContext and
how to validate a value against its constraints.
"""

from __future__ import annotations

import datetime
import ipaddress
import re
import string
import uuid as _uuid
from typing import Any, Callable, Dict, List, Optional, Sequence, Union

from parallax.core.context import GenerationContext
from parallax.schema.constraints import (
    Constraint,
    Choices,
    Maximum,
    MaxLength,
    Minimum,
    MinLength,
    MultipleOf,
    build_constraint,
)
from parallax.utils.random import RandomContext
from parallax.utils.identifiers import generate_uuid
from parallax.utils.exceptions import FieldError, ConstraintError


class Field:
    """Base field type.

    Attributes:
        name: Field name (set by Schema).
        default: Default value if generation yields None.
        required: Whether the field must be present.
        constraints: List of Constraint instances.
        depends_on: Name of another field this field depends on.
        choices: Conditional choices mapping (for depends_on).
        generator_name: Name of a custom generator.
        generator_kwargs: Kwargs for the custom generator.
    """

    _type_tag = "field"

    def __init__(
        self,
        name: Optional[str] = None,
        default: Any = None,
        required: bool = True,
        constraints: Optional[List[Constraint]] = None,
        depends_on: Optional[str] = None,
        choices: Optional[Dict[Any, Sequence[Any]]] = None,
        generator_name: Optional[str] = None,
        generator_kwargs: Optional[Dict[str, Any]] = None,
    ):
        self.name = name
        self.default = default
        self.required = required
        self.constraints: List[Constraint] = constraints or []
        self.depends_on = depends_on
        self.choices = choices or {}
        self.generator_name = generator_name
        self.generator_kwargs = generator_kwargs or {}

    def add_constraint(self, constraint: Constraint) -> "Field":
        self.constraints.append(constraint)
        return self

    def validate_value(self, value: Any) -> List[str]:
        """Validate a value against this field's constraints.

        Returns a list of error messages (empty if valid).
        """
        errors: List[str] = []
        if value is None:
            if self.required:
                errors.append(f"Field {self.name!r} is required but got None")
            return errors
        for constraint in self.constraints:
            if not constraint.check(value):
                errors.append(
                    f"Field {self.name!r}: {constraint.message} (value={value!r})"
                )
        return errors

    def generate(self, context: GenerationContext) -> Any:
        """Generate a value for this field.

        Subclasses must override.
        """
        raise NotImplementedError

    def boundary(self, context: GenerationContext, kind: str) -> Any:
        """Generate a boundary value for testing.

        kind: 'min', 'max', 'null', 'empty', 'edge'.
        """
        raise NotImplementedError(f"Boundary generation not supported for {self._type_tag}")

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(name={self.name!r})"


# ----------------------------------------------------------------------
# Numeric
# ----------------------------------------------------------------------


class Integer(Field):
    """Integer field with optional range constraints."""

    _type_tag = "integer"

    def __init__(
        self,
        name: Optional[str] = None,
        minimum: Optional[int] = None,
        maximum: Optional[int] = None,
        default: Any = None,
        required: bool = True,
        constraints: Optional[List[Constraint]] = None,
        depends_on: Optional[str] = None,
        choices: Optional[Dict[Any, Sequence[Any]]] = None,
        generator_name: Optional[str] = None,
        generator_kwargs: Optional[Dict[str, Any]] = None,
        multiple_of: Optional[int] = None,
    ):
        super().__init__(
            name=name,
            default=default,
            required=required,
            constraints=constraints,
            depends_on=depends_on,
            choices=choices,
            generator_name=generator_name,
            generator_kwargs=generator_kwargs,
        )
        if minimum is not None:
            self.add_constraint(Minimum(minimum))
        if maximum is not None:
            self.add_constraint(Maximum(maximum))
        if multiple_of is not None:
            self.add_constraint(MultipleOf(multiple_of))
        self.minimum = minimum
        self.maximum = maximum
        self.multiple_of = multiple_of

    def generate(self, context: GenerationContext) -> Any:
        if self.generator_name:
            gen = getattr(context, "registry", None).get(self.generator_name) if getattr(context, "registry", None) else None
            if gen:
                return gen(context, **self.generator_kwargs)
        lo = self.minimum if self.minimum is not None else 0
        hi = self.maximum if self.maximum is not None else 1000
        value = context.random.integer(lo, hi)
        if self.multiple_of is not None:
            # Snap to nearest multiple
            value = ((value + self.multiple_of // 2) // self.multiple_of) * self.multiple_of
            value = max(lo, min(hi, value))
        return value

    def boundary(self, context: GenerationContext, kind: str) -> Any:
        lo = self.minimum if self.minimum is not None else 0
        hi = self.maximum if self.maximum is not None else 1000
        if kind == "min":
            return lo
        if kind == "max":
            return hi
        if kind == "null":
            return None
        if kind == "empty":
            return 0
        if kind == "edge":
            return lo - 1 if lo > 0 else hi + 1
        raise ValueError(f"Unknown boundary kind: {kind}")


class Float(Field):
    """Floating-point field with optional range constraints."""

    _type_tag = "float"

    def __init__(
        self,
        name: Optional[str] = None,
        minimum: Optional[float] = None,
        maximum: Optional[float] = None,
        precision: int = 2,
        default: Any = None,
        required: bool = True,
        constraints: Optional[List[Constraint]] = None,
        depends_on: Optional[str] = None,
        choices: Optional[Dict[Any, Sequence[Any]]] = None,
        generator_name: Optional[str] = None,
        generator_kwargs: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            name=name,
            default=default,
            required=required,
            constraints=constraints,
            depends_on=depends_on,
            choices=choices,
            generator_name=generator_name,
            generator_kwargs=generator_kwargs,
        )
        if minimum is not None:
            self.add_constraint(Minimum(minimum))
        if maximum is not None:
            self.add_constraint(Maximum(maximum))
        self.minimum = minimum
        self.maximum = maximum
        self.precision = precision

    def generate(self, context: GenerationContext) -> Any:
        lo = self.minimum if self.minimum is not None else 0.0
        hi = self.maximum if self.maximum is not None else 1.0
        value = context.random.uniform(lo, hi)
        return round(value, self.precision)

    def boundary(self, context: GenerationContext, kind: str) -> Any:
        lo = self.minimum if self.minimum is not None else 0.0
        hi = self.maximum if self.maximum is not None else 1.0
        if kind == "min":
            return lo
        if kind == "max":
            return hi
        if kind == "null":
            return None
        if kind == "empty":
            return 0.0
        if kind == "edge":
            return lo - 0.001 if lo > 0 else hi + 0.001
        raise ValueError(f"Unknown boundary kind: {kind}")


class Boolean(Field):
    """Boolean field."""

    _type_tag = "boolean"

    def __init__(
        self,
        name: Optional[str] = None,
        p_true: float = 0.5,
        default: Any = None,
        required: bool = True,
        constraints: Optional[List[Constraint]] = None,
        depends_on: Optional[str] = None,
        choices: Optional[Dict[Any, Sequence[Any]]] = None,
        generator_name: Optional[str] = None,
        generator_kwargs: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            name=name,
            default=default,
            required=required,
            constraints=constraints,
            depends_on=depends_on,
            choices=choices,
            generator_name=generator_name,
            generator_kwargs=generator_kwargs,
        )
        self.p_true = p_true

    def generate(self, context: GenerationContext) -> Any:
        return context.random.boolean(self.p_true)

    def boundary(self, context: GenerationContext, kind: str) -> Any:
        if kind in ("min", "max", "edge"):
            return False
        if kind == "null":
            return None
        if kind == "empty":
            return False
        raise ValueError(f"Unknown boundary kind: {kind}")


# ----------------------------------------------------------------------
# Text
# ----------------------------------------------------------------------


class String(Field):
    """String field with length constraints."""

    _type_tag = "string"

    def __init__(
        self,
        name: Optional[str] = None,
        min_length: int = 0,
        max_length: int = 100,
        pattern: Optional[str] = None,
        default: Any = None,
        required: bool = True,
        constraints: Optional[List[Constraint]] = None,
        depends_on: Optional[str] = None,
        choices: Optional[Dict[Any, Sequence[Any]]] = None,
        generator_name: Optional[str] = None,
        generator_kwargs: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            name=name,
            default=default,
            required=required,
            constraints=constraints,
            depends_on=depends_on,
            choices=choices,
            generator_name=generator_name,
            generator_kwargs=generator_kwargs,
        )
        if min_length > 0:
            self.add_constraint(MinLength(min_length))
        if max_length is not None:
            self.add_constraint(MaxLength(max_length))
        if pattern is not None:
            from parallax.schema.constraints import Pattern
            self.add_constraint(Pattern(pattern))
        self.min_length = min_length
        self.max_length = max_length
        self.pattern = pattern

    def generate(self, context: GenerationContext) -> Any:
        # Conditional choices
        if self.depends_on and self.choices:
            # Look up parent value from context metadata
            parent_val = context.metadata.get(self.depends_on)
            if parent_val in self.choices:
                return context.random.choice(self.choices[parent_val])
        length = context.random.integer(self.min_length, self.max_length)
        chars = string.ascii_letters + string.digits + " "
        return context.random.random_string(length, chars)

    def boundary(self, context: GenerationContext, kind: str) -> Any:
        if kind == "min":
            return "a" * self.min_length
        if kind == "max":
            return "z" * self.max_length
        if kind == "null":
            return None
        if kind == "empty":
            return ""
        if kind == "edge":
            return " " * self.max_length
        raise ValueError(f"Unknown boundary kind: {kind}")


class Email(Field):
    """Email field."""

    _type_tag = "email"

    _EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    def __init__(
        self,
        name: Optional[str] = None,
        default: Any = None,
        required: bool = True,
        constraints: Optional[List[Constraint]] = None,
        depends_on: Optional[str] = None,
        choices: Optional[Dict[Any, Sequence[Any]]] = None,
        generator_name: Optional[str] = None,
        generator_kwargs: Optional[Dict[str, Any]] = None,
        domain: Optional[str] = None,
    ):
        super().__init__(
            name=name,
            default=default,
            required=required,
            constraints=constraints,
            depends_on=depends_on,
            choices=choices,
            generator_name=generator_name,
            generator_kwargs=generator_kwargs,
        )
        self.domain = domain

    def generate(self, context: GenerationContext) -> Any:
        name = context.random.random_string(8, string.ascii_lowercase + string.digits)
        domain = self.domain or "example.com"
        return f"{name}@{domain}"

    def validate_value(self, value: Any) -> List[str]:
        errors = super().validate_value(value)
        if value is not None and not self._EMAIL_RE.fullmatch(str(value)):
            errors.append(f"Field {self.name!r}: invalid email format (value={value!r})")
        return errors

    def boundary(self, context: GenerationContext, kind: str) -> Any:
        if kind == "null":
            return None
        if kind == "empty":
            return ""
        if kind == "edge":
            return "not-an-email"
        return self.generate(context)


class UUIDField(Field):
    """UUID field."""

    _type_tag = "uuid"

    def __init__(
        self,
        name: Optional[str] = None,
        version: int = 4,
        default: Any = None,
        required: bool = True,
        constraints: Optional[List[Constraint]] = None,
        depends_on: Optional[str] = None,
        choices: Optional[Dict[Any, Sequence[Any]]] = None,
        generator_name: Optional[str] = None,
        generator_kwargs: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            name=name,
            default=default,
            required=required,
            constraints=constraints,
            depends_on=depends_on,
            choices=choices,
            generator_name=generator_name,
            generator_kwargs=generator_kwargs,
        )
        self.version = version

    def generate(self, context: GenerationContext) -> Any:
        return generate_uuid(version=self.version, ctx=context.random)

    def boundary(self, context: GenerationContext, kind: str) -> Any:
        if kind == "null":
            return None
        if kind == "empty":
            return "00000000-0000-0000-0000-000000000000"
        if kind == "edge":
            return "not-a-uuid"
        return self.generate(context)


# ----------------------------------------------------------------------
# Temporal
# ----------------------------------------------------------------------


class Date(Field):
    """Date field (ISO format string)."""

    _type_tag = "date"

    def __init__(
        self,
        name: Optional[str] = None,
        minimum: Optional[str] = None,
        maximum: Optional[str] = None,
        default: Any = None,
        required: bool = True,
        constraints: Optional[List[Constraint]] = None,
        depends_on: Optional[str] = None,
        choices: Optional[Dict[Any, Sequence[Any]]] = None,
        generator_name: Optional[str] = None,
        generator_kwargs: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            name=name,
            default=default,
            required=required,
            constraints=constraints,
            depends_on=depends_on,
            choices=choices,
            generator_name=generator_name,
            generator_kwargs=generator_kwargs,
        )
        self.minimum = minimum
        self.maximum = maximum

    def generate(self, context: GenerationContext) -> Any:
        start = datetime.date(2000, 1, 1)
        end = datetime.date(2030, 12, 31)
        if self.minimum:
            start = datetime.date.fromisoformat(self.minimum)
        if self.maximum:
            end = datetime.date.fromisoformat(self.maximum)
        days = (end - start).days
        value = start + datetime.timedelta(days=context.random.integer(0, days))
        return value.isoformat()

    def boundary(self, context: GenerationContext, kind: str) -> Any:
        if kind == "null":
            return None
        if kind == "empty":
            return ""
        if kind == "edge":
            return "not-a-date"
        return self.generate(context)


class Time(Field):
    """Time field (ISO format string)."""

    _type_tag = "time"

    def generate(self, context: GenerationContext) -> Any:
        h = context.random.integer(0, 23)
        m = context.random.integer(0, 59)
        s = context.random.integer(0, 59)
        return f"{h:02d}:{m:02d}:{s:02d}"

    def boundary(self, context: GenerationContext, kind: str) -> Any:
        if kind == "null":
            return None
        if kind == "empty":
            return ""
        if kind == "edge":
            return "25:00:00"
        return self.generate(context)


class Datetime(Field):
    """Datetime field (ISO format string)."""

    _type_tag = "datetime"

    def __init__(
        self,
        name: Optional[str] = None,
        minimum: Optional[str] = None,
        maximum: Optional[str] = None,
        default: Any = None,
        required: bool = True,
        constraints: Optional[List[Constraint]] = None,
        depends_on: Optional[str] = None,
        choices: Optional[Dict[Any, Sequence[Any]]] = None,
        generator_name: Optional[str] = None,
        generator_kwargs: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            name=name,
            default=default,
            required=required,
            constraints=constraints,
            depends_on=depends_on,
            choices=choices,
            generator_name=generator_name,
            generator_kwargs=generator_kwargs,
        )
        self.minimum = minimum
        self.maximum = maximum

    def generate(self, context: GenerationContext) -> Any:
        start = datetime.datetime(2000, 1, 1)
        end = datetime.datetime(2030, 12, 31, 23, 59, 59)
        if self.minimum:
            start = datetime.datetime.fromisoformat(self.minimum)
        if self.maximum:
            end = datetime.datetime.fromisoformat(self.maximum)
        delta = end - start
        seconds = context.random.integer(0, int(delta.total_seconds()))
        value = start + datetime.timedelta(seconds=seconds)
        return value.isoformat()

    def boundary(self, context: GenerationContext, kind: str) -> Any:
        if kind == "null":
            return None
        if kind == "empty":
            return ""
        if kind == "edge":
            return "not-a-datetime"
        return self.generate(context)


# ----------------------------------------------------------------------
# Network
# ----------------------------------------------------------------------


class URL(Field):
    """URL field."""

    _type_tag = "url"

    def __init__(
        self,
        name: Optional[str] = None,
        schemes: Optional[List[str]] = None,
        default: Any = None,
        required: bool = True,
        constraints: Optional[List[Constraint]] = None,
        depends_on: Optional[str] = None,
        choices: Optional[Dict[Any, Sequence[Any]]] = None,
        generator_name: Optional[str] = None,
        generator_kwargs: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            name=name,
            default=default,
            required=required,
            constraints=constraints,
            depends_on=depends_on,
            choices=choices,
            generator_name=generator_name,
            generator_kwargs=generator_kwargs,
        )
        self.schemes = schemes or ["https", "http"]

    def generate(self, context: GenerationContext) -> Any:
        scheme = context.random.choice(self.schemes)
        domain = context.random.random_string(8, string.ascii_lowercase + string.digits)
        path = context.random.random_string(5, string.ascii_lowercase + string.digits + "/")
        return f"{scheme}://{domain}.com/{path}"

    def boundary(self, context: GenerationContext, kind: str) -> Any:
        if kind == "null":
            return None
        if kind == "empty":
            return ""
        if kind == "edge":
            return "not-a-url"
        return self.generate(context)


class IPAddress(Field):
    """IP address field (IPv4 or IPv6)."""

    _type_tag = "ipaddress"

    def __init__(
        self,
        name: Optional[str] = None,
        version: int = 4,
        default: Any = None,
        required: bool = True,
        constraints: Optional[List[Constraint]] = None,
        depends_on: Optional[str] = None,
        choices: Optional[Dict[Any, Sequence[Any]]] = None,
        generator_name: Optional[str] = None,
        generator_kwargs: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            name=name,
            default=default,
            required=required,
            constraints=constraints,
            depends_on=depends_on,
            choices=choices,
            generator_name=generator_name,
            generator_kwargs=generator_kwargs,
        )
        self.version = version

    def generate(self, context: GenerationContext) -> Any:
        if self.version == 4:
            parts = [str(context.random.integer(0, 255)) for _ in range(4)]
            return ".".join(parts)
        # IPv6
        parts = [f"{context.random.integer(0, 65535):04x}" for _ in range(8)]
        return ":".join(parts)

    def boundary(self, context: GenerationContext, kind: str) -> Any:
        if kind == "null":
            return None
        if kind == "empty":
            return ""
        if kind == "edge":
            return "999.999.999.999"
        return self.generate(context)


# ----------------------------------------------------------------------
# Enum
# ----------------------------------------------------------------------


class Enum(Field):
    """Enum field: value chosen from a list."""

    _type_tag = "enum"

    def __init__(
        self,
        name: Optional[str] = None,
        choices: Optional[Sequence[Any]] = None,
        weights: Optional[Sequence[float]] = None,
        default: Any = None,
        required: bool = True,
        constraints: Optional[List[Constraint]] = None,
        depends_on: Optional[str] = None,
        conditional_choices: Optional[Dict[Any, Sequence[Any]]] = None,
        generator_name: Optional[str] = None,
        generator_kwargs: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            name=name,
            default=default,
            required=required,
            constraints=constraints,
            depends_on=depends_on,
            choices=choices or {},
            generator_name=generator_name,
            generator_kwargs=generator_kwargs,
        )
        self._choices = list(choices or [])
        self.weights = list(weights) if weights is not None else None
        self.conditional_choices = conditional_choices or {}

    def generate(self, context: GenerationContext) -> Any:
        # Conditional based on depends_on
        if self.depends_on and self.conditional_choices:
            parent_val = context.metadata.get(self.depends_on)
            if parent_val in self.conditional_choices:
                opts = self.conditional_choices[parent_val]
                return context.random.choice(list(opts))
        if self._choices:
            if self.weights:
                return context.random.weighted_choice(self._choices, self.weights)
            return context.random.choice(self._choices)
        return self.default

    def boundary(self, context: GenerationContext, kind: str) -> Any:
        if kind == "null":
            return None
        if kind == "empty":
            return ""
        if kind == "edge":
            return "__invalid_enum__"
        return self.generate(context)


# ----------------------------------------------------------------------
# Collections
# ----------------------------------------------------------------------


class List(Field):
    """List field: generates a list of values from an inner field."""

    _type_tag = "list"

    def __init__(
        self,
        inner: Field,
        min_length: int = 0,
        max_length: int = 10,
        name: Optional[str] = None,
        default: Any = None,
        required: bool = True,
        constraints: Optional[List[Constraint]] = None,
        depends_on: Optional[str] = None,
        choices: Optional[Dict[Any, Sequence[Any]]] = None,
        generator_name: Optional[str] = None,
        generator_kwargs: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            name=name,
            default=default,
            required=required,
            constraints=constraints,
            depends_on=depends_on,
            choices=choices,
            generator_name=generator_name,
            generator_kwargs=generator_kwargs,
        )
        self.inner = inner
        self.inner.name = name
        self.min_length = min_length
        self.max_length = max_length

    def generate(self, context: GenerationContext) -> Any:
        n = context.random.integer(self.min_length, self.max_length)
        return [self.inner.generate(context) for _ in range(n)]

    def validate_value(self, value: Any) -> List[str]:
        errors = super().validate_value(value)
        if value is None:
            return errors
        if not isinstance(value, list):
            errors.append(f"Field {self.name!r}: expected list, got {type(value).__name__}")
            return errors
        for i, item in enumerate(value):
            item_errors = self.inner.validate_value(item)
            for e in item_errors:
                errors.append(f"Field {self.name!r}[{i}]: {e}")
        return errors

    def boundary(self, context: GenerationContext, kind: str) -> Any:
        if kind == "null":
            return None
        if kind == "empty":
            return []
        if kind == "min":
            return [self.inner.generate(context) for _ in range(self.min_length)]
        if kind == "max":
            return [self.inner.generate(context) for _ in range(self.max_length)]
        return self.generate(context)


class Tuple(Field):
    """Tuple field: fixed-length tuple of typed fields."""

    _type_tag = "tuple"

    def __init__(
        self,
        fields: Sequence[Field],
        name: Optional[str] = None,
        default: Any = None,
        required: bool = True,
        constraints: Optional[List[Constraint]] = None,
        depends_on: Optional[str] = None,
        choices: Optional[Dict[Any, Sequence[Any]]] = None,
        generator_name: Optional[str] = None,
        generator_kwargs: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            name=name,
            default=default,
            required=required,
            constraints=constraints,
            depends_on=depends_on,
            choices=choices,
            generator_name=generator_name,
            generator_kwargs=generator_kwargs,
        )
        self.fields = list(fields)
        for f in self.fields:
            f.name = name

    def generate(self, context: GenerationContext) -> Any:
        return tuple(f.generate(context) for f in self.fields)

    def validate_value(self, value: Any) -> List[str]:
        errors = super().validate_value(value)
        if value is None:
            return errors
        if not isinstance(value, (tuple, list)):
            errors.append(f"Field {self.name!r}: expected tuple, got {type(value).__name__}")
            return errors
        if len(value) != len(self.fields):
            errors.append(
                f"Field {self.name!r}: expected {len(self.fields)} items, got {len(value)}"
            )
            return errors
        for f, item in zip(self.fields, value):
            for e in f.validate_value(item):
                errors.append(f"Field {self.name!r}: {e}")
        return errors


class Dict(Field):
    """Dictionary field: generates key-value pairs."""

    _type_tag = "dict"

    def __init__(
        self,
        keys: Field,
        values: Field,
        min_length: int = 0,
        max_length: int = 5,
        name: Optional[str] = None,
        default: Any = None,
        required: bool = True,
        constraints: Optional[List[Constraint]] = None,
        depends_on: Optional[str] = None,
        choices: Optional[Dict[Any, Sequence[Any]]] = None,
        generator_name: Optional[str] = None,
        generator_kwargs: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            name=name,
            default=default,
            required=required,
            constraints=constraints,
            depends_on=depends_on,
            choices=choices,
            generator_name=generator_name,
            generator_kwargs=generator_kwargs,
        )
        self.keys = keys
        self.values = values
        self.min_length = min_length
        self.max_length = max_length

    def generate(self, context: GenerationContext) -> Any:
        n = context.random.integer(self.min_length, self.max_length)
        result = {}
        for _ in range(n):
            key = self.keys.generate(context)
            val = self.values.generate(context)
            result[key] = val
        return result

    def validate_value(self, value: Any) -> List[str]:
        errors = super().validate_value(value)
        if value is None:
            return errors
        if not isinstance(value, dict):
            errors.append(f"Field {self.name!r}: expected dict, got {type(value).__name__}")
            return errors
        for k, v in value.items():
            for e in self.keys.validate_value(k):
                errors.append(f"Field {self.name!r} key: {e}")
            for e in self.values.validate_value(v):
                errors.append(f"Field {self.name!r} value: {e}")
        return errors


# ----------------------------------------------------------------------
# Nested / Optional / Nullable / Custom
# ----------------------------------------------------------------------


class Nested(Field):
    """Nested schema field."""

    _type_tag = "nested"

    def __init__(
        self,
        schema: "Schema",
        count: Optional[int] = None,
        max_depth: int = 10,
        name: Optional[str] = None,
        default: Any = None,
        required: bool = True,
        constraints: Optional[List[Constraint]] = None,
        depends_on: Optional[str] = None,
        choices: Optional[Dict[Any, Sequence[Any]]] = None,
        generator_name: Optional[str] = None,
        generator_kwargs: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            name=name,
            default=default,
            required=required,
            constraints=constraints,
            depends_on=depends_on,
            choices=choices,
            generator_name=generator_name,
            generator_kwargs=generator_kwargs,
        )
        self.schema = schema
        self.count = count
        self.max_depth = max_depth

    def generate(self, context: GenerationContext) -> Any:
        count = self.count if self.count is not None else 1
        from parallax.core.engine import Engine
        eng = Engine(context)
        if count == 1:
            return eng._generate_record(self.schema)
        return [eng._generate_record(self.schema) for _ in range(count)]


class OptionalField(Field):
    """Wrapper making a field optional (may be omitted)."""

    _type_tag = "optional"

    def __init__(
        self,
        inner: Field,
        presence_probability: float = 0.5,
        name: Optional[str] = None,
        default: Any = None,
        required: bool = False,
        constraints: Optional[List[Constraint]] = None,
        depends_on: Optional[str] = None,
        choices: Optional[Dict[Any, Sequence[Any]]] = None,
        generator_name: Optional[str] = None,
        generator_kwargs: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            name=name,
            default=default,
            required=required,
            constraints=constraints,
            depends_on=depends_on,
            choices=choices,
            generator_name=generator_name,
            generator_kwargs=generator_kwargs,
        )
        self.inner = inner
        self.presence_probability = presence_probability

    def generate(self, context: GenerationContext) -> Any:
        if not context.random.boolean(self.presence_probability):
            return None
        return self.inner.generate(context)


class NullableField(Field):
    """Wrapper making a field nullable (may be None)."""

    _type_tag = "nullable"

    def __init__(
        self,
        inner: Field,
        null_probability: float = 0.1,
        name: Optional[str] = None,
        default: Any = None,
        required: bool = True,
        constraints: Optional[List[Constraint]] = None,
        depends_on: Optional[str] = None,
        choices: Optional[Dict[Any, Sequence[Any]]] = None,
        generator_name: Optional[str] = None,
        generator_kwargs: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            name=name,
            default=default,
            required=required,
            constraints=constraints,
            depends_on=depends_on,
            choices=choices,
            generator_name=generator_name,
            generator_kwargs=generator_kwargs,
        )
        self.inner = inner
        self.null_probability = null_probability

    def generate(self, context: GenerationContext) -> Any:
        if context.random.boolean(self.null_probability):
            return None
        return self.inner.generate(context)


class CustomField(Field):
    """A field backed by a registered custom generator."""

    _type_tag = "custom"

    def __init__(
        self,
        generator_name: str,
        name: Optional[str] = None,
        default: Any = None,
        required: bool = True,
        constraints: Optional[List[Constraint]] = None,
        depends_on: Optional[str] = None,
        choices: Optional[Dict[Any, Sequence[Any]]] = None,
        generator_kwargs: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            name=name,
            default=default,
            required=required,
            constraints=constraints,
            depends_on=depends_on,
            choices=choices,
            generator_name=generator_name,
            generator_kwargs=generator_kwargs or {},
        )

    def generate(self, context: GenerationContext) -> Any:
        from parallax.core.registry import GeneratorRegistry
        reg = getattr(context, "registry", None) or GeneratorRegistry()
        gen = reg.get(self.generator_name)
        if gen is None:
            raise FieldError(f"No generator registered for {self.generator_name!r}")
        return gen(context, **self.generator_kwargs)


# Aliases for convenient importing
UUID = UUIDField
Optional = OptionalField
Nullable = NullableField


__all__ = [
    "Field",
    "Integer",
    "Float",
    "Boolean",
    "String",
    "Email",
    "UUIDField",
    "UUID",
    "Date",
    "Time",
    "Datetime",
    "URL",
    "IPAddress",
    "Enum",
    "List",
    "Tuple",
    "Dict",
    "Nested",
    "OptionalField",
    "NullableField",
    "CustomField",
    "Optional",
    "Nullable",
]
