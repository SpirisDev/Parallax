"""Relationship definitions for multi-schema generation."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from parallax.utils.exceptions import RelationshipError


class Relationship:
    """Describes a relationship between two record sets.

    Attributes:
        source: Name of the source schema/record set.
        target: Name of the target schema/record set.
        foreign_key: Field name in the target that references the source.
        primary_key: Field name in the source that is referenced.
        cardinality: 'one_to_many', 'many_to_one', 'one_to_one', 'many_to_many'.
    """

    CARDINALITIES = ("one_to_many", "many_to_one", "one_to_one", "many_to_many")

    def __init__(
        self,
        source: str,
        target: str,
        foreign_key: str,
        primary_key: str = "id",
        cardinality: str = "one_to_many",
    ):
        if cardinality not in self.CARDINALITIES:
            raise RelationshipError(f"Unknown cardinality: {cardinality!r}")
        self.source = source
        self.target = target
        self.foreign_key = foreign_key
        self.primary_key = primary_key
        self.cardinality = cardinality

    def to_spec(self) -> dict:
        return {
            "source": self.source,
            "target": self.target,
            "foreign_key": self.foreign_key,
            "primary_key": self.primary_key,
            "cardinality": self.cardinality,
        }

    def __repr__(self) -> str:
        return (
            f"Relationship({self.source} -> {self.target}, "
            f"{self.foreign_key} -> {self.primary_key}, {self.cardinality})"
        )


class RelationshipMap:
    """A collection of Relationships applied during related generation."""

    def __init__(self, relationships: Optional[List[Relationship]] = None):
        self.relationships: List[Relationship] = list(relationships or [])

    def add(self, relationship: Relationship) -> "RelationshipMap":
        self.relationships.append(relationship)
        return self

    def to_spec(self) -> Dict[str, Any]:
        spec: Dict[str, Any] = {}
        for rel in self.relationships:
            spec.setdefault(rel.target, []).append(rel.to_spec())
        return spec

    def __iter__(self):
        return iter(self.relationships)


__all__ = ["Relationship", "RelationshipMap"]
