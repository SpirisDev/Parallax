"""Parallax - A Python Test Data Engineering SDK."""

from parallax.core.engine import Engine
from parallax.core.context import GenerationContext
from parallax.core.registry import GeneratorRegistry
from parallax.core.pipeline import Pipeline
from parallax.schema.schema import Schema
from parallax.schema import fields
from parallax.schema.fields import (
    Field,
    Integer,
    Float,
    Boolean,
    String,
    Email,
    UUID,
    Date,
    Time,
    Datetime,
    URL,
    IPAddress,
    Enum,
    List,
    Tuple,
    Dict,
    Nested,
    Optional,
    Nullable,
    CustomField,
)
from parallax.datasets.dataset import Dataset
from parallax.validation.validator import Validator
from parallax.transforms.base import Transform
from parallax.export.formats import Exporter
from parallax.templates.registry import TemplateRegistry
from parallax.utils.random import RandomContext
from parallax.utils.identifiers import generate_uuid
from parallax.config import Config

__version__ = "1.0.0"

__all__ = [
    "Engine",
    "GenerationContext",
    "GeneratorRegistry",
    "Pipeline",
    "Schema",
    "Field",
    "Integer",
    "Float",
    "Boolean",
    "String",
    "Email",
    "UUID",
    "Date",
    "Time",
    "Datetime",
    "URL",
    "IPAddress",
    "Enum",
    "List",
    "Tuple",
    "Dict",
    "Nested",
    "Optional",
    "Nullable",
    "CustomField",
    "fields",
    "Dataset",
    "Validator",
    "Transform",
    "Exporter",
    "TemplateRegistry",
    "RandomContext",
    "generate_uuid",
    "Config",
    "Parallax",
]

# Main entry point class
class Parallax:
    """Main entry point for the Parallax SDK.

    Example:
        >>> px = Parallax(seed=42)
        >>> users = px.generate(schema, count=100)
    """

    def __init__(self, seed=None, config=None):
        self.config = config or Config()
        self.seed = seed
        self.context = GenerationContext(seed=seed)
        self.registry = GeneratorRegistry()
        self.pipeline = Pipeline(self.context, self.registry)
        self.engine = Engine(self.context, self.registry, self.pipeline)
        self._custom_generators = {}

    def generate(self, schema, count=1):
        """Generate records from a schema.

        Args:
            schema: A Schema instance or dict of field definitions.
            count: Number of records to generate.

        Returns:
            Dataset: A Dataset containing generated records.
        """
        if isinstance(schema, dict):
            schema = Schema(schema)
        records = self.engine.generate(schema, count=count)
        return Dataset(records)

    def generate_related(self, schemas, count=1, relationship_map=None):
        """Generate related records across multiple schemas.

        Args:
            schemas: Dict of name -> Schema instances.
            count: Number of root records to generate.
            relationship_map: Optional dict describing relationships.

        Returns:
            dict: Mapping of schema name to Dataset.
        """
        result = self.engine.generate_related(schemas, count=count, relationship_map=relationship_map)
        return {name: Dataset(records) for name, records in result.items()}

    def generator(self, name):
        """Decorator to register a custom generator.

        Args:
            name: The name of the generator.

        Returns:
            Callable: A decorator function.
        """
        def decorator(func):
            self._custom_generators[name] = func
            self.registry.register(name, func)
            return func
        return decorator

    def validate(self, data, schema):
        """Validate data against a schema.

        Args:
            data: List of records or a single record.
            schema: A Schema instance.

        Returns:
            ValidationReport: Validation results.
        """
        if isinstance(schema, dict):
            schema = Schema(schema)
        validator = Validator(schema)
        return validator.validate(data)

    def transform(self, data, *transforms):
        """Apply transformations to data.

        Args:
            data: List of records or a Dataset.
            *transforms: Transform instances to apply.

        Returns:
            Dataset: Transformed dataset.
        """
        if isinstance(data, Dataset):
            ds = data
        else:
            ds = Dataset(data)
        for t in transforms:
            ds = ds.apply(t)
        return ds

    def export(self, data, path, format=None):
        """Export data to a file.

        Args:
            data: Dataset or list of records.
            path: Output file path.
            format: Export format ('json', 'csv', 'sql', 'jsonl').
        """
        if isinstance(data, Dataset):
            ds = data
        else:
            ds = Dataset(data)
        exporter = Exporter(format=format)
        exporter.export(ds, path)
