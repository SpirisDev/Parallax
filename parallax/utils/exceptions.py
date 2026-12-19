"""Structured exceptions for the Parallax SDK."""


class ParallaxError(Exception):
    """Base exception for all Parallax errors."""


class SchemaError(ParallaxError):
    """Raised when a schema definition is invalid."""


class FieldError(ParallaxError):
    """Raised when a field definition is invalid."""


class ConstraintError(ParallaxError):
    """Raised when a constraint is violated or invalid."""


class GenerationError(ParallaxError):
    """Raised when data generation fails."""


class ValidationError(ParallaxError):
    """Raised when validation fails."""


class ExportError(ParallaxError):
    """Raised when export fails."""


class ImportError(ParallaxError):
    """Raised when import fails."""


class TemplateError(ParallaxError):
    """Raised when template operations fail."""


class CLIError(ParallaxError):
    """Raised when CLI operations fail."""


class ConfigurationError(ParallaxError):
    """Raised when configuration is invalid."""


class RelationshipError(ParallaxError):
    """Raised when relationship generation fails."""


class TransformError(ParallaxError):
    """Raised when a transformation fails."""


__all__ = [
    "ParallaxError",
    "SchemaError",
    "FieldError",
    "ConstraintError",
    "GenerationError",
    "ValidationError",
    "ExportError",
    "ImportError",
    "TemplateError",
    "CLIError",
    "ConfigurationError",
    "RelationshipError",
    "TransformError",
]
