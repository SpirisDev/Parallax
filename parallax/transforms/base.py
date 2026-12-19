"""Base transformation interface and built-in transforms.

Transforms are composable, stateless operations applied to Datasets.
"""

from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional, TYPE_CHECKING

from parallax.utils.exceptions import TransformError

if TYPE_CHECKING:
    from parallax.datasets.dataset import Dataset


class Transform:
    """Base class for all transformations.

    Subclasses implement ``apply`` to transform a Dataset.
    """

    def apply(self, dataset: Dataset) -> Dataset:
        """Apply the transformation to a dataset.

        Args:
            dataset: The input dataset.

        Returns:
            A new Dataset (transforms are immutable/pure).
        """
        raise NotImplementedError

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}()"


# ----------------------------------------------------------------------
# Built-in transforms
# ----------------------------------------------------------------------


class Rename(Transform):
    """Rename fields in each record."""

    def __init__(self, mapping: Dict[str, str]):
        self.mapping = mapping

    def apply(self, dataset: Dataset) -> Dataset:
        def fn(record):
            new = {}
            for k, v in record.items():
                new[self.mapping.get(k, k)] = v
            return new
        return dataset.map(fn)


class Remove(Transform):
    """Remove fields from each record."""

    def __init__(self, fields: List[str]):
        self.fields = set(fields)

    def apply(self, dataset: Dataset) -> Dataset:
        def fn(record):
            return {k: v for k, v in record.items() if k not in self.fields}
        return dataset.map(fn)


class ConvertType(Transform):
    """Convert a field's type via a callable."""

    def __init__(self, field: str, func: Callable[[Any], Any]):
        self.field = field
        self.func = func

    def apply(self, dataset: Dataset) -> Dataset:
        def fn(record):
            new = dict(record)
            if self.field in new:
                new[self.field] = self.func(new[self.field])
            return new
        return dataset.map(fn)


class ReplaceValue(Transform):
    """Replace occurrences of a value in a field."""

    def __init__(self, field: str, old: Any, new: Any):
        self.field = field
        self.old = old
        self.new = new

    def apply(self, dataset: Dataset) -> Dataset:
        def fn(record):
            new = dict(record)
            if self.field in new and new[self.field] == self.old:
                new[self.field] = self.new
            return new
        return dataset.map(fn)


class Filter(Transform):
    """Filter records by a predicate."""

    def __init__(self, predicate):
        self.predicate = predicate

    def apply(self, dataset: Dataset) -> Dataset:
        return dataset.filter(self.predicate)


class Derive(Transform):
    """Add a derived field computed from existing fields."""

    def __init__(self, field: str, func: Callable[[Dict[str, Any]], Any]):
        self.field = field
        self.func = func

    def apply(self, dataset: Dataset) -> Dataset:
        def fn(record):
            new = dict(record)
            new[self.field] = self.func(record)
            return new
        return dataset.map(fn)


class NormalizeString(Transform):
    """Normalize a string field (strip, lower/upper, title)."""

    def __init__(self, field: str, mode: str = "strip"):
        self.field = field
        self.mode = mode

    def apply(self, dataset: Dataset) -> Dataset:
        def fn(record):
            new = dict(record)
            if self.field in new and isinstance(new[self.field], str):
                val = new[self.field]
                if self.mode == "strip":
                    new[self.field] = val.strip()
                elif self.mode == "lower":
                    new[self.field] = val.lower()
                elif self.mode == "upper":
                    new[self.field] = val.upper()
                elif self.mode == "title":
                    new[self.field] = val.title()
            return new
        return dataset.map(fn)


class PipelineTransform(Transform):
    """Compose multiple transforms into one."""

    def __init__(self, transforms: List[Transform]):
        self.transforms = list(transforms)

    def apply(self, dataset: Dataset) -> Dataset:
        result = dataset
        for t in self.transforms:
            result = t.apply(result)
        return result


__all__ = [
    "Transform",
    "Rename",
    "Remove",
    "ConvertType",
    "ReplaceValue",
    "Filter",
    "Derive",
    "NormalizeString",
    "PipelineTransform",
]
