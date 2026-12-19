"""Dataset: a container for generated records with rich operations."""

from __future__ import annotations

import copy
import random
from typing import Any, Callable, Dict, Iterator, List, Optional, Sequence, Union

from parallax.transforms.base import Transform
from parallax.utils.exceptions import ParallaxError


class Dataset:
    """An ordered collection of records with querying and transformation operations.

    Example:
        >>> ds = dataset([{"id": 1, "name": "a"}, {"id": 2, "name": "b"}])
        >>> ds.count()
        2
        >>> ds.first()
        {'id': 1, 'name': 'a'}
    """

    def __init__(self, records: Optional[Sequence[Dict[str, Any]]] = None):
        self._records: List[Dict[str, Any]] = list(records or [])
        self._dirty = False

    # -- core accessors -------------------------------------------------

    def __len__(self) -> int:
        return len(self._records)

    def __iter__(self) -> Iterator[Dict[str, Any]]:
        return iter(self._records)

    def __getitem__(self, index: Union[int, slice]) -> Any:
        return self._records[index]

    def __repr__(self) -> str:
        return f"Dataset(count={len(self._records)})"

    def count(self) -> int:
        """Return the number of records."""
        return len(self._records)

    def is_empty(self) -> bool:
        return len(self._records) == 0

    def first(self) -> Optional[Dict[str, Any]]:
        return self._records[0] if self._records else None

    def last(self) -> Optional[Dict[str, Any]]:
        return self._records[-1] if self._records else None

    def at(self, index: int) -> Optional[Dict[str, Any]]:
        if 0 <= index < len(self._records):
            return self._records[index]
        return None

    # -- column / projection -------------------------------------------

    def columns(self) -> List[str]:
        """Return sorted list of column names across all records."""
        cols: set = set()
        for r in self._records:
            cols.update(r.keys())
        return sorted(cols)

    def select(self, columns: Sequence[str]) -> "Dataset":
        """Project only the given columns."""
        result = []
        for r in self._records:
            result.append({c: r.get(c) for c in columns})
        return Dataset(result)

    def pluck(self, column: str) -> List[Any]:
        """Return a list of values for a single column."""
        return [r.get(column) for r in self._records]

    # -- filtering / mapping ------------------------------------------

    def filter(self, predicate: Callable[[Dict[str, Any]], bool]) -> "Dataset":
        """Keep records where predicate(record) is True."""
        return Dataset([r for r in self._records if predicate(r)])

    def map(self, func: Callable[[Dict[str, Any]], Dict[str, Any]]) -> "Dataset":
        """Transform each record with func."""
        return Dataset([func(r) for r in self._records])

    def apply(self, transform: Transform) -> "Dataset":
        """Apply a Transform to the dataset."""
        return transform.apply(self)

    # -- sorting / grouping -------------------------------------------

    def sort(
        self,
        key: Callable[[Dict[str, Any]], Any],
        reverse: bool = False,
    ) -> "Dataset":
        """Return a sorted copy."""
        result = Dataset(list(self._records))
        result._records.sort(key=key, reverse=reverse)
        return result

    def group_by(self, key: Callable[[Dict[str, Any]], Any]) -> Dict[Any, "Dataset"]:
        """Group records by key function."""
        groups: Dict[Any, List[Dict[str, Any]]] = {}
        for r in self._records:
            groups.setdefault(key(r), []).append(r)
        return {k: Dataset(v) for k, v in groups.items()}

    # -- sampling / dedup ---------------------------------------------

    def sample(self, n: int, seed: Optional[int] = None) -> "Dataset":
        """Return n random records (without replacement)."""
        if n < 0:
            raise ParallaxError("sample size must be non-negative")
        if n > len(self._records):
            n = len(self._records)
        rng = random.Random(seed)
        return Dataset(rng.sample(self._records, n))

    def unique(self, column: str) -> "Dataset":
        """Deduplicate by a column value, keeping first occurrence."""
        seen = set()
        result = []
        for r in self._records:
            v = r.get(column)
            if v not in seen:
                seen.add(v)
                result.append(r)
        return Dataset(result)

    def distinct(self, column: str) -> List[Any]:
        """Return distinct values for a column."""
        return list({r.get(column) for r in self._records})

    # -- concatenation -------------------------------------------------

    def concat(self, other: "Dataset") -> "Dataset":
        """Concatenate another dataset."""
        return Dataset(self._records + list(other._records))

    def __add__(self, other: "Dataset") -> "Dataset":
        return self.concat(other)

    # -- statistics ----------------------------------------------------

    def statistics(self) -> Dict[str, Any]:
        """Compute basic statistics for numeric columns."""
        stats: Dict[str, Any] = {}
        cols = self.columns()
        for col in cols:
            values = [r.get(col) for r in self._records if isinstance(r.get(col), (int, float))]
            if not values:
                continue
            stats[col] = {
                "count": len(values),
                "min": min(values),
                "max": max(values),
                "mean": sum(values) / len(values),
            }
        return stats

    # -- conversion ----------------------------------------------------

    def to_list(self) -> List[Dict[str, Any]]:
        return list(self._records)

    def to_dict(self) -> Dict[str, List[Any]]:
        """Column-oriented dict."""
        cols = self.columns()
        return {c: [r.get(c) for r in self._records] for c in cols}

    def copy(self) -> "Dataset":
        return Dataset(copy.deepcopy(self._records))


__all__ = ["Dataset"]
