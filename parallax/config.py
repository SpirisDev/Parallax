"""Configuration management for Parallax."""

from dataclasses import dataclass, field
from typing import Any, Dict, Optional
import json
import os


@dataclass
class Config:
    """Global configuration for Parallax.

    Attributes:
        seed: Default random seed for deterministic generation.
        batch_size: Default batch size for generation loops.
        max_nesting_depth: Maximum depth for nested schema generation.
        strict_validation: Whether validation is strict by default.
        default_export_format: Default format for exports.
        temp_dir: Directory for temporary files.
    """

    seed: Optional[int] = None
    batch_size: int = 1000
    max_nesting_depth: int = 10
    strict_validation: bool = True
    default_export_format: str = "json"
    temp_dir: Optional[str] = None

    @classmethod
    def from_file(cls, path: str) -> "Config":
        """Load configuration from a JSON file.

        Args:
            path: Path to the JSON config file.

        Returns:
            Config: A configured Config instance.

        Raises:
            ConfigurationError: If the file cannot be read or parsed.
        """
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            return cls(**data)
        except (OSError, json.JSONDecodeError, TypeError) as exc:
            raise ConfigurationError(f"Failed to load config from {path}: {exc}") from exc

    def to_file(self, path: str) -> None:
        """Save configuration to a JSON file.

        Args:
            path: Path to write the config file.

        Raises:
            ConfigurationError: If the file cannot be written.
        """
        try:
            data = {
                "seed": self.seed,
                "batch_size": self.batch_size,
                "max_nesting_depth": self.max_nesting_depth,
                "strict_validation": self.strict_validation,
                "default_export_format": self.default_export_format,
                "temp_dir": self.temp_dir,
            }
            with open(path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
        except OSError as exc:
            raise ConfigurationError(f"Failed to write config to {path}: {exc}") from exc

    def __post_init__(self) -> None:
        if self.batch_size <= 0:
            raise ConfigurationError("batch_size must be positive")
        if self.max_nesting_depth <= 0:
            raise ConfigurationError("max_nesting_depth must be positive")


__all__ = ["Config"]
