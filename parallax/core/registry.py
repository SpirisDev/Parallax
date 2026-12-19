"""Generator registry for custom and built-in generators."""

from __future__ import annotations

from typing import Any, Callable, Dict, Optional
from parallax.utils.exceptions import ParallaxError


class GeneratorRegistry:
    """Maps generator names to callables.

    Built-in primitive types are registered by name; custom generators
    added via ``Parallax.generator()`` live here too.
    """

    def __init__(self):
        self._generators: Dict[str, Callable] = {}

    def register(self, name: str, func: Callable) -> None:
        """Register a generator function under a name.

        Args:
            name: Generator name.
            func: Callable that accepts (context, **kwargs) and returns a value.

        Raises:
            TypeError: If func is not callable.
        """
        if not callable(func):
            raise TypeError(f"Generator {name!r} must be callable")
        self._generators[name] = func

    def get(self, name: str) -> Optional[Callable]:
        """Return a registered generator by name, or None."""
        return self._generators.get(name)

    def has(self, name: str) -> bool:
        return name in self._generators

    def names(self) -> list:
        return list(self._generators.keys())

    def unregister(self, name: str) -> None:
        if name in self._generators:
            del self._generators[name]

    def clear(self) -> None:
        self._generators.clear()

    def __repr__(self) -> str:
        return f"GeneratorRegistry({self.names()})"


__all__ = ["GeneratorRegistry"]
