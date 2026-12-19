# Architecture

Parallax is organized into logical modules to keep concerns separated and the
public API stable.

## Module overview

```
parallax/
  __init__.py        # Public API: Parallax, Schema, fields, Dataset, etc.
  core/
    engine.py        # Record generation engine
    context.py       # GenerationContext (isolated random state)
    registry.py      # GeneratorRegistry (custom generators)
    pipeline.py      # Composable field pipelines
  schema/
    schema.py        # Schema definition
    fields.py        # All field types
    constraints.py   # Constraint validators
    relationships.py # Relationship definitions
    nested.py        # Nested field helper
  generators/        # Primitive, numeric, text, temporal, collections, structured, custom
  datasets/
    dataset.py       # Dataset container and operations
  validation/
    validator.py     # Schema-based Validator
    rules.py         # Reusable validation rules
    reports.py       # ValidationReport, FieldError, RecordError
  transforms/
    base.py          # Transform base + built-in transforms
  export/
    formats.py       # JSON, JSONL, CSV, SQL exporters/importers
  templates/
    registry.py      # Template and TemplateRegistry
    loader.py        # Built-in templates + file loading
  utils/
    random.py        # RandomContext (isolated RNG)
    identifiers.py   # UUID / ULID generation
    exceptions.py    # Structured exceptions
  cli/
    main.py          # CLI entry point and subcommands
  config.py          # Config dataclass
```

## Key design decisions

- **No global random state:** Every generation run uses an isolated
  `RandomContext` wrapping `random.Random`. This makes output deterministic and
  thread-friendly.
- **No silent exception swallowing:** Errors raise structured exceptions
  (`GenerationError`, `SchemaError`, `ValidationError`, etc.).
- **Immutable transforms:** Transformations return new `Dataset` instances.
- **Modular:** Each module has a single responsibility; avoid unnecessary
  fragmentation.

## Public API stability

The names exported from `parallax.__init__` are considered stable public API.
Internal modules (prefixed with `_`) are not guaranteed stable.
