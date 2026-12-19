"""Transformation pipeline for composing field-level and record-level transforms."""

from __future__ import annotations

from typing import Any, Callable, List, Optional
from parallax.core.context import GenerationContext
from parallax.utils.exceptions import TransformError


class Pipeline:
    """A composable pipeline of transformations.

    Transforms are applied in registration order. Each transform receives
    (value, context) and returns a (possibly modified) value.
    """

    def __init__(self, context: GenerationContext, registry=None):
        self.context = context
        self._steps: List[Callable] = []

    def add(self, func: Callable) -> "Pipeline":
        """Append a transform step.

        Args:
            func: Callable (value, context) -> value.

        Returns:
            self for chaining.
        """
        if not callable(func):
            raise TypeError("Pipeline step must be callable")
        self._steps.append(func)
        return self

    def run(self, value: Any) -> Any:
        """Run value through all steps.

        Args:
            value: The value to transform.

        Returns:
            The transformed value.
        """
        result = value
        for step in self._steps:
            try:
                result = step(result, self.context)
            except Exception as exc:
                raise TransformError(f"Pipeline step {step!r} failed: {exc}") from exc
        return result

    def clear(self) -> None:
        self._steps.clear()

    def __len__(self) -> int:
        return len(self._steps)

    def __repr__(self) -> str:
        return f"Pipeline(steps={len(self._steps)})"


__all__ = ["Pipeline"]
