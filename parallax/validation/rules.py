"""Validation rules: reusable predicates for field validation."""

from __future__ import annotations

from typing import Any, Callable, List

from parallax.schema.constraints import Constraint


class Rule:
    """A validation rule with a name and a predicate."""

    def __init__(self, name: str, predicate: Callable[[Any], bool], message: str = ""):
        self.name = name
        self.predicate = predicate
        self.message = message or f"Rule {name} failed"

    def check(self, value: Any) -> bool:
        return self.predicate(value)

    def __repr__(self) -> str:
        return f"Rule({self.name!r})"


def required(value: Any) -> bool:
    return value is not None


def not_empty(value: Any) -> bool:
    if value is None:
        return False
    if isinstance(value, (str, list, dict, tuple, set)):
        return len(value) > 0
    return True


def is_type(type_: type) -> Rule:
    return Rule(
        f"is_{type_.__name__}",
        lambda v: isinstance(v, type_),
        f"must be of type {type_.__name__}",
    )


def in_range(minimum, maximum) -> Rule:
    return Rule(
        "in_range",
        lambda v: minimum <= v <= maximum,
        f"must be between {minimum} and {maximum}",
    )


def one_of(choices: List[Any]) -> Rule:
    return Rule(
        "one_of",
        lambda v: v in choices,
        f"must be one of {choices}",
    )


__all__ = ["Rule", "required", "not_empty", "is_type", "in_range", "one_of"]
