"""Constraint definitions for schema fields.

Constraints declare valid ranges and shapes for generated values.
The engine and validator both consult them.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence, Union


class Constraint:
    """Base class for a single constraint."""

    def __init__(self, name: str, message: Optional[str] = None):
        self.name = name
        self.message = message or f"Constraint {name} failed"

    def check(self, value: Any) -> bool:
        """Return True if value satisfies the constraint."""
        raise NotImplementedError

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}({self.name})"


class Minimum(Constraint):
    """Value must be >= minimum."""

    def __init__(self, minimum: Union[int, float], message: Optional[str] = None):
        super().__init__("minimum", message)
        self.minimum = minimum

    def check(self, value: Any) -> bool:
        return value >= self.minimum


class Maximum(Constraint):
    """Value must be <= maximum."""

    def __init__(self, maximum: Union[int, float], message: Optional[str] = None):
        super().__init__("maximum", message)
        self.maximum = maximum

    def check(self, value: Any) -> bool:
        return value <= self.maximum


class MinLength(Constraint):
    """Length must be >= min_length."""

    def __init__(self, min_length: int, message: Optional[str] = None):
        super().__init__("min_length", message)
        self.min_length = min_length

    def check(self, value: Any) -> bool:
        return len(value) >= self.min_length


class MaxLength(Constraint):
    """Length must be <= max_length."""

    def __init__(self, max_length: int, message: Optional[str] = None):
        super().__init__("max_length", message)
        self.max_length = max_length

    def check(self, value: Any) -> bool:
        return len(value) <= self.max_length


class Pattern(Constraint):
    """Value (string) must match regex pattern."""

    def __init__(self, pattern: str, message: Optional[str] = None):
        super().__init__("pattern", message)
        self.pattern = pattern
        import re
        self._regex = re.compile(pattern)

    def check(self, value: Any) -> bool:
        return bool(self._regex.fullmatch(str(value)))


class Choices(Constraint):
    """Value must be one of the allowed choices."""

    def __init__(self, choices: Sequence[Any], message: Optional[str] = None):
        super().__init__("choices", message)
        self.choices = list(choices)

    def check(self, value: Any) -> bool:
        return value in self.choices


class MultipleOf(Constraint):
    """Value must be a multiple of the given number."""

    def __init__(self, multiple_of: Union[int, float], message: Optional[str] = None):
        super().__init__("multiple_of", message)
        self.multiple_of = multiple_of

    def check(self, value: Any) -> bool:
        return value % self.multiple_of == 0


class GreaterThan(Constraint):
    """Value must be strictly greater than."""

    def __init__(self, gt: Union[int, float], message: Optional[str] = None):
        super().__init__("gt", message)
        self.gt = gt

    def check(self, value: Any) -> bool:
        return value > self.gt


class LessThan(Constraint):
    """Value must be strictly less than."""

    def __init__(self, lt: Union[int, float], message: Optional[str] = None):
        super().__init__("lt", message)
        self.lt = lt

    def check(self, value: Any) -> bool:
        return value < self.lt


# Constraint factory: name -> constraint class
CONSTRAINT_MAP: dict = {
    "minimum": Minimum,
    "maximum": Maximum,
    "min_length": MinLength,
    "max_length": MaxLength,
    "pattern": Pattern,
    "choices": Choices,
    "multiple_of": MultipleOf,
    "gt": GreaterThan,
    "lt": LessThan,
}


def build_constraint(name: str, *args, **kwargs) -> Constraint:
    """Build a constraint by name."""
    if name not in CONSTRAINT_MAP:
        raise ValueError(f"Unknown constraint: {name}")
    return CONSTRAINT_MAP[name](*args, **kwargs)


__all__ = [
    "Constraint",
    "Minimum",
    "Maximum",
    "MinLength",
    "MaxLength",
    "Pattern",
    "Choices",
    "MultipleOf",
    "GreaterThan",
    "LessThan",
    "CONSTRAINT_MAP",
    "build_constraint",
]
