"""Generation context: carries state through a generation run."""

from __future__ import annotations

from typing import Any, Dict, Optional
from parallax.utils.random import RandomContext


class GenerationContext:
    """Holds generation state: seed, random context, and record metadata.

    A context is created per ``Parallax`` instance and threaded through
    the engine, schema fields, and generators so that randomness is
    deterministic and isolated.
    """

    def __init__(self, seed=None):
        self.seed = seed
        self.random = RandomContext(seed)
        self.record_index = 0
        self.total_records = 0
        self.depth = 0
        self.metadata: Dict[str, Any] = {}
        self.generated_records: list = []
        self.registry = None

    def reset(self, seed=None, total_records=0) -> None:
        """Reset context for a new generation run."""
        if seed is not None:
            self.seed = seed
            self.random.seed_random(seed)
        self.record_index = 0
        self.total_records = total_records
        self.depth = 0
        self.metadata.clear()
        self.generated_records.clear()

    def increment_depth(self) -> int:
        self.depth += 1
        return self.depth

    def decrement_depth(self) -> int:
        self.depth -= 1
        return self.depth

    def next_index(self) -> int:
        idx = self.record_index
        self.record_index += 1
        return idx

    def __repr__(self) -> str:
        return f"GenerationContext(seed={self.seed}, index={self.record_index}, depth={self.depth})"


__all__ = ["GenerationContext"]
