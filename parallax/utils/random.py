"""Deterministic random number generation contexts.

Parallax avoids global random state by encapsulating a ``random.Random``
instance per generation context. This ensures reproducible output without
polluting the global ``random`` module.
"""

from __future__ import annotations

import random
import string
from typing import Any, Callable, Iterable, List, Optional, Sequence, Union


class RandomContext:
    """An isolated random number generator context.

    Each ``RandomContext`` wraps a :class:`random.Random` instance seeded
    independently. Use this for deterministic, reproducible generation.

    Example:
        >>> ctx = RandomContext(seed=42)
        >>> ctx.integer(1, 100)
        82
    """

    def __init__(self, seed: Optional[int] = None):
        self._rng = random.Random(seed)

    @property
    def seed(self) -> Optional[int]:
        return self._rng.getstate()[1] if hasattr(self._rng, "getstate") else None

    def seed_random(self, seed: int) -> None:
        """Reseed the context.

        Args:
            seed: New seed value.
        """
        self._rng.seed(seed)

    def getstate(self) -> tuple:
        """Return the internal state of the random generator."""
        return self._rng.getstate()

    def setstate(self, state: tuple) -> None:
        """Restore the internal state of the random generator."""
        self._rng.setstate(state)

    def random(self) -> float:
        """Return a random float in [0.0, 1.0)."""
        return self._rng.random()

    def uniform(self, a: float, b: float) -> float:
        """Return a random float in [a, b]."""
        return self._rng.uniform(a, b)

    def gauss(self, mu: float, sigma: float) -> float:
        """Return a Gaussian-distributed random float."""
        return self._rng.gauss(mu, sigma)

    def expovariate(self, lambd: float) -> float:
        """Return an exponentially distributed random float."""
        return self._rng.expovariate(lambd)

    def integer(self, a: int, b: int) -> int:
        """Return a random integer in [a, b]."""
        return self._rng.randint(a, b)

    def choice(self, sequence: Sequence[Any]) -> Any:
        """Choose a random element from a non-empty sequence."""
        return self._rng.choice(sequence)

    def choices(
        self,
        population: Sequence[Any],
        weights: Optional[Sequence[float]] = None,
        k: int = 1,
    ) -> List[Any]:
        """Choose k elements from population with optional weights."""
        return self._rng.choices(population, weights=weights, k=k)

    def sample(self, population: Sequence[Any], k: int) -> List[Any]:
        """Choose k unique elements from population."""
        return self._rng.sample(population, k)

    def shuffle(self, sequence: List[Any]) -> None:
        """Shuffle a list in place."""
        self._rng.shuffle(sequence)

    def random_digits(self, n: int) -> str:
        """Return a string of n random digits."""
        return "".join(self._rng.choice(string.digits) for _ in range(n))

    def random_string(self, length: int, chars: Optional[str] = None) -> str:
        """Return a random string of the given length."""
        if chars is None:
            chars = string.ascii_letters + string.digits
        return "".join(self._rng.choice(chars) for _ in range(length))

    def random_hex(self, n: int) -> str:
        """Return a string of n random hexadecimal characters."""
        return "".join(self._rng.choice("0123456789abcdef") for _ in range(n))

    def boolean(self, p_true: float = 0.5) -> bool:
        """Return True with probability p_true."""
        return self._rng.random() < p_true

    def weighted_choice(
        self, items: Sequence[Any], weights: Sequence[float]
    ) -> Any:
        """Choose one item according to weights."""
        return self._rng.choices(items, weights=weights, k=1)[0]

    def distribution(self, name: str, *args, **kwargs) -> Any:
        """Draw from a named distribution.

        Supported names: 'uniform', 'normal', 'exponential', 'gauss'.
        """
        if name == "uniform":
            return self.uniform(*args, **kwargs)
        if name == "normal":
            return self.gauss(*args, **kwargs)
        if name == "exponential":
            return self.expovariate(*args, **kwargs)
        if name == "gauss":
            return self.gauss(*args, **kwargs)
        raise ValueError(f"Unknown distribution: {name}")


__all__ = ["RandomContext"]
