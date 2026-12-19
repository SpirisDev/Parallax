# API Reference

## Parallax

```python
class Parallax:
    def __init__(self, seed=None, config=None)
    def generate(self, schema, count=1) -> Dataset
    def generate_related(self, schemas, count=1, relationship_map=None) -> dict
    def generator(self, name) -> decorator
    def validate(self, data, schema) -> ValidationReport
    def transform(self, data, *transforms) -> Dataset
    def export(self, data, path, format=None)
```

## Schema

```python
class Schema:
    def __init__(self, fields=None, name=None)
    def add(self, name, field) -> Schema
    def remove(self, name) -> Schema
    def get(self, name) -> Field | None
    def validate(self, record) -> list[str]
    def validate_many(self, records) -> list[list[str]]
```

## Fields

- `Integer(minimum, maximum, multiple_of)`
- `Float(minimum, maximum, precision)`
- `Boolean(p_true)`
- `String(min_length, max_length, pattern)`
- `Email(domain)`
- `UUID(version)`
- `Date(minimum, maximum)`
- `Time()`
- `Datetime(minimum, maximum)`
- `URL(schemes)`
- `IPAddress(version)`
- `Enum(choices, weights)`
- `List(inner, min_length, max_length)`
- `Tuple(fields)`
- `Dict(keys, values, min_length, max_length)`
- `Nested(schema, count, max_depth)`
- `Optional(inner, presence_probability)`
- `Nullable(inner, null_probability)`
- `CustomField(generator_name, generator_kwargs)`

Every field supports `.generate(context)` and `.boundary(context, kind)`.

## Dataset

```python
class Dataset:
    count(), first(), last(), at(i)
    columns(), select(cols), pluck(col)
    filter(predicate), map(func), apply(transform)
    sort(key, reverse), group_by(key)
    sample(n, seed), unique(column), distinct(column)
    concat(other), statistics(), to_list(), to_dict(), copy()
```

## Validation

```python
class Validator:
    def __init__(self, schema, strict=True)
    def validate(data) -> ValidationReport
    def validate_field(field, value) -> list[str]
```

`ValidationReport`: `valid`, `record_count`, `error_count`, `error_rate`, `summary()`.

## Export

```python
class Exporter:
    def __init__(self, format=None)
    def export(dataset, path, format=None, **kwargs)
    def import_file(path, format=None) -> Dataset
```

Formats: `json`, `jsonl`, `csv`, `sql`.

## Templates

```python
class Template:
    def __init__(self, name, schema, description="", generator=None, metadata=None)
    def generate(self, count=1, seed=None) -> Dataset

class TemplateRegistry:
    def register(template)
    def get(name) -> Template | None
    def load(name) -> Template
    def names() -> list[str]

builtin_registry() -> TemplateRegistry
```

## Utils

```python
class RandomContext:
    def __init__(self, seed=None)
    def random(), uniform(a, b), gauss(mu, sigma), expovariate(lambd)
    def integer(a, b), choice(seq), choices(seq, weights, k), sample(seq, k)
    def boolean(p_true), weighted_choice(items, weights)
    def random_digits(n), random_string(n, chars), random_hex(n)

def generate_uuid(version=4, ctx=None) -> str
def generate_ulid(ctx=None) -> str
```

## Config

```python
class Config:
    seed, batch_size, max_nesting_depth, strict_validation,
    default_export_format, temp_dir
    @classmethod from_file(path)
    def to_file(path)
```

## Exceptions

`ParallaxError`, `SchemaError`, `FieldError`, `ConstraintError`,
`GenerationError`, `ValidationError`, `ExportError`, `ImportError`,
`TemplateError`, `CLIError`, `ConfigurationError`, `RelationshipError`,
`TransformError`.
