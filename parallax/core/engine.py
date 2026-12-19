"""Core generation engine.

The Engine is responsible for turning a Schema into concrete records,
handling batching, nested schemas, relationships, and conditional
generation. It is the heart of Parallax's deterministic generation.
"""

from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional, Tuple
from parallax.core.context import GenerationContext
from parallax.core.registry import GeneratorRegistry
from parallax.core.pipeline import Pipeline
from parallax.schema.schema import Schema
from parallax.schema.fields import Field, Nested, Optional as OptField, Nullable
from parallax.utils.random import RandomContext
from parallax.utils.exceptions import GenerationError, SchemaError


class Engine:
    """Generate records from schemas using an isolated random context.

    Args:
        context: The GenerationContext to use.
        registry: Optional GeneratorRegistry for custom generators.
        pipeline: Optional Pipeline for field-level transforms.
    """

    def __init__(self, context: GenerationContext, registry=None, pipeline=None):
        self.context = context
        self.registry = registry or GeneratorRegistry()
        self.pipeline = pipeline or Pipeline(context, registry)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def generate(self, schema: Schema, count: int = 1) -> List[Dict[str, Any]]:
        """Generate ``count`` records from ``schema``.

        Args:
            schema: A Schema instance.
            count: Number of records to generate.

        Returns:
            A list of record dicts.
        """
        if not isinstance(schema, Schema):
            raise SchemaError("generate() requires a Schema instance")
        if count < 0:
            raise GenerationError("count must be non-negative")

        self.context.reset(seed=self.context.seed, total_records=count)
        self.context.registry = self.registry
        records: List[Dict[str, Any]] = []

        for _ in range(count):
            record = self._generate_record(schema)
            records.append(record)

        return records

    def generate_related(
        self,
        schemas: Dict[str, Schema],
        count: int = 1,
        relationship_map: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, List[Dict[str, Any]]]:
        """Generate related records across multiple schemas.

        Supports one-to-many and many-to-many relationships via a
        relationship_map that defines how records reference one another.

        Args:
            schemas: Mapping of name -> Schema.
            count: Number of root records per schema.
            relationship_map: Optional dict describing relationships.

        Returns:
            Mapping of name -> list of records.
        """
        if count < 0:
            raise GenerationError("count must be non-negative")

        self.context.reset(seed=self.context.seed, total_records=count)
        self.context.registry = self.registry

        # First pass: generate all records independently
        results: Dict[str, List[Dict[str, Any]]] = {}
        for name, schema in schemas.items():
            results[name] = self.generate(schema, count=count)

        # Second pass: apply relationships if a map is provided
        if relationship_map:
            self._apply_relationships(results, relationship_map)

        return results

    # ------------------------------------------------------------------
    # Internal generation
    # ------------------------------------------------------------------

    def _generate_record(self, schema: Schema) -> Dict[str, Any]:
        record: Dict[str, Any] = {}
        self.context.increment_depth()

        try:
            for name, field in schema.fields.items():
                try:
                    value = self._generate_field(field)
                    record[name] = value
                    # Store for conditional/depends_on resolution
                    self.context.metadata[name] = value
                except Exception as exc:
                    raise GenerationError(
                        f"Failed to generate field {name!r}: {exc}"
                    ) from exc
        finally:
            self.context.decrement_depth()

        return record

    def _generate_field(self, field: Field) -> Any:
        # Handle Optional: may omit the field
        if isinstance(field, OptField):
            if not self.context.random.boolean(field.presence_probability):
                return None  # sentinel: engine strips Nones later if needed
            field = field.inner

        # Handle Nullable: may produce None
        if isinstance(field, Nullable):
            if self.context.random.boolean(field.null_probability):
                return None
            field = field.inner

        # Conditional generation
        if field.depends_on is not None:
            return self._generate_conditional(field)

        # Nested schema
        if isinstance(field, Nested):
            return self._generate_nested(field)

        # Custom generator by name
        if field.generator_name is not None:
            gen = self.registry.get(field.generator_name)
            if gen is None:
                raise GenerationError(
                    f"No generator registered for {field.generator_name!r}"
                )
            return gen(self.context, **field.generator_kwargs)

        # Primitive field: use its generate method
        return field.generate(self.context)

    def _generate_conditional(self, field: Field) -> Any:
        """Generate a field whose value depends on another field in the record."""
        depends_on = field.depends_on
        # We need the parent record's value for depends_on. The engine
        # builds records field by field; for conditional we look at the
        # partially-built record via the context's last generated value.
        # Simpler approach: field.generate receives the context which holds
        # the current record being built through _record_stack.
        return field.generate(self.context)

    def _generate_nested(self, field: Nested) -> Any:
        """Generate a nested schema record or list of records."""
        if self.context.depth >= field.max_depth:
            raise GenerationError(
                f"Max nesting depth {field.max_depth} exceeded for {field.name}"
            )

        schema = field.schema
        count = field.count if field.count is not None else 1

        if count == 1:
            return self._generate_record(schema)
        return [self._generate_record(schema) for _ in range(count)]

    def _apply_relationships(
        self,
        results: Dict[str, List[Dict[str, Any]]],
        relationship_map: Dict[str, Any],
    ) -> None:
        """Wire foreign-key references between generated record sets."""
        for target_name, spec in relationship_map.items():
            source_name = spec.get("source")
            fk_field = spec.get("foreign_key")
            pk_field = spec.get("primary_key", "id")
            cardinality = spec.get("cardinality", "one_to_many")

            if source_name not in results:
                raise GenerationError(
                    f"Relationship source {source_name!r} not in results"
                )
            if target_name not in results:
                raise GenerationError(
                    f"Relationship target {target_name!r} not in results"
                )

            source_records = results[source_name]
            target_records = results[target_name]

            if cardinality == "one_to_many":
                # Each target record references a random source record
                for target in target_records:
                    source = self.context.random.choice(source_records)
                    target[fk_field] = source[pk_field]
            elif cardinality == "many_to_one":
                # Each source record references a random target record
                for source in source_records:
                    target = self.context.random.choice(target_records)
                    source[fk_field] = target[pk_field]
            elif cardinality == "one_to_one":
                n = min(len(source_records), len(target_records))
                for i in range(n):
                    source_records[i][fk_field] = target_records[i][pk_field]
            elif cardinality == "many_to_many":
                # Each target references multiple sources
                for target in target_records:
                    k = self.context.random.integer(1, len(source_records))
                    chosen = self.context.random.sample(source_records, k)
                    target[fk_field] = [s[pk_field] for s in chosen]
            else:
                raise GenerationError(
                    f"Unknown cardinality: {cardinality!r}"
                )


__all__ = ["Engine"]
