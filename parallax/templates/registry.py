"""Template registry for reusable dataset templates."""

from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional

from parallax.schema.schema import Schema
from parallax.datasets.dataset import Dataset
from parallax.core.context import GenerationContext
from parallax.core.engine import Engine
from parallax.utils.exceptions import TemplateError


class Template:
    """A reusable dataset template.

    Attributes:
        name: Template name.
        schema: The schema to generate from.
        description: Human-readable description.
        generator: Optional callable (context, count) -> list of records.
        metadata: Extra template metadata.
    """

    def __init__(
        self,
        name: str,
        schema: Schema,
        description: str = "",
        generator: Optional[Callable[[GenerationContext, int], List[Dict[str, Any]]]] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ):
        self.name = name
        self.schema = schema
        self.description = description
        self.generator = generator
        self.metadata = metadata or {}

    def generate(self, count: int = 1, seed=None) -> Dataset:
        """Generate records from this template.

        Args:
            count: Number of records.
            seed: Optional seed for deterministic generation.

        Returns:
            Dataset.
        """
        ctx = GenerationContext(seed=seed)
        eng = Engine(ctx)
        if self.generator is not None:
            records = self.generator(ctx, count)
        else:
            records = eng.generate(self.schema, count=count)
        return Dataset(records)

    def __repr__(self) -> str:
        return f"Template(name={self.name!r})"


class TemplateRegistry:
    """Registry of named templates."""

    def __init__(self):
        self._templates: Dict[str, Template] = {}

    def register(self, template: Template) -> "TemplateRegistry":
        self._templates[template.name] = template
        return self

    def get(self, name: str) -> Optional[Template]:
        return self._templates.get(name)

    def load(self, name: str) -> Template:
        tpl = self.get(name)
        if tpl is None:
            raise TemplateError(f"Template {name!r} not found")
        return tpl

    def names(self) -> List[str]:
        return list(self._templates.keys())

    def unregister(self, name: str) -> None:
        if name in self._templates:
            del self._templates[name]

    def clear(self) -> None:
        self._templates.clear()


__all__ = ["Template", "TemplateRegistry"]
