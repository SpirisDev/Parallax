# Parallax

A production-quality Python SDK for programmatic test data engineering.

Define the structure. Control the generation. Reproduce the results. Export the data.

## Problem Statement

Developers frequently need realistic, structured test datasets for unit testing,
integration testing, database testing, API testing, performance testing, and
prototyping. Existing approaches involve manually constructing dictionaries,
writing repetitive generators, or combining disconnected libraries with
inconsistent results.

Parallax provides a unified, extensible SDK for creating, managing, generating,
transforming, validating, and exporting test datasets — all with deterministic,
seed-controlled randomness and no global random-state pollution.

## Feature Overview

- **Schema-driven generation** — declarative field definitions with constraints
- **Primitive types** — Integer, Float, Boolean, String, Email, UUID, Date, Time,
  Datetime, URL, IP address, Enum
- **Collections** — Lists, Tuples, Dictionaries
- **Nested schemas** — arbitrarily deep nested structures
- **Relationships** — one-to-one, one-to-many, many-to-many with referential integrity
- **Conditional generation** — field values derived from other fields
- **Distributions** — uniform, normal, exponential, weighted categorical
- **Boundary generation** — min, max, null, empty, edge-case values
- **Dataset API** — filter, map, sort, group, sample, dedupe, project, concatenate
- **Transformations** — composable pipelines (rename, remove, convert, derive, etc.)
- **Validation** — schema-based validation with detailed reports
- **Import/Export** — JSON, JSONL, CSV, SQL
- **Templates** — reusable, editable, composable dataset templates
- **Custom extensions** — register your own generators, fields, transforms, rules
- **CLI** — `parallax generate`, `validate`, `export`, `inspect`, `templates`, `benchmark`, `init`
- **Deterministic** — isolated random contexts, no global state

## Installation

```bash
pip install gparallax
```

From source:

```bash
git clone https://github.com/SpirisDev/Parallax.git
cd parallax
pip install .
```

Optional Parquet support:

```bash
pip install gparallax[parquet]
```

## Quickstart

```python
from parallax import Schema, fields, Parallax

# 1. Define the structure
user_schema = Schema({
    "id": fields.Integer(minimum=1),
    "name": fields.String(min_length=4, max_length=20),
    "age": fields.Integer(minimum=18, maximum=80),
    "email": fields.Email(),
    "active": fields.Boolean(),
    "score": fields.Float(minimum=0, maximum=100),
})

# 2. Control the generation (deterministic, seed-controlled)
px = Parallax(seed=42)
users = px.generate(user_schema, count=1000)

# 3. Use the dataset API
print(users.count())          # 1000
print(users.first())          # first record
sample = users.sample(10, seed=7)
active = users.filter(lambda r: r["active"])

# 4. Export
users.export("users.json")    # or .csv, .sql, .jsonl
```

All generated identities are fictional — no real private data is used.

## API Examples

### Nested schemas

```python
address = Schema({
    "street": fields.String(min_length=3, max_length=30),
    "city": fields.String(min_length=2, max_length=20),
})
schema = Schema({
    "id": fields.Integer(minimum=1),
    "address": fields.Nested(address),
    "tags": fields.List(fields.String(min_length=1, max_length=10), min_length=1, max_length=3),
})
ds = px.generate(schema, count=100)
```

### Relationships

```python
db = px.generate_related({
    "users": user_schema,
    "orders": order_schema,
}, count=50, relationship_map={
    "orders": {
        "source": "users",
        "target": "orders",
        "foreign_key": "user_id",
        "primary_key": "id",
        "cardinality": "one_to_many",
    }
})
```

### Conditional generation

```python
fields.String(
    depends_on="account_type",
    choices={
        "business": ["Enterprise", "Company"],
        "personal": ["Individual", "Freelancer"],
    }
)
```

### Custom generators

```python
@px.generator("product_code")
def product_code(ctx):
    return "PRD-" + ctx.random.random_digits(8)

schema = Schema({"code": fields.CustomField("product_code")})
ds = px.generate(schema, count=100)
```

### Validation

```python
from parallax import Validator
report = px.validate(data, user_schema)
print(report.valid, report.error_count)
```

### Transformations

```python
from parallax.transforms import Rename, Derive
ds = ds.apply(Rename({"name": "full_name"}))
ds = ds.apply(Derive("score_tier", lambda r: "high" if r["score"] > 80 else "low"))
```

## CLI Examples

```bash
parallax init                                    # create config file
parallax generate --schema schema.json --count 100 --seed 42 --output data.json
parallax inspect --schema schema.json
parallax validate --schema schema.json --data data.json --verbose
parallax export --schema schema.json --count 1000 --output out.csv --format csv
parallax templates --list
parallax benchmark --count 10000 --seed 42
```

## Architecture

Parallax is organized into logical modules:

| Module | Responsibility |
|--------|----------------|
| `core` | Engine, context, registry, pipeline |
| `schema` | Schema, fields, constraints, relationships, nested |
| `generators` | Primitive, numeric, text, temporal, collections, structured, custom |
| `datasets` | Dataset, operations, sampling, statistics |
| `validation` | Validator, rules, reports |
| `transforms` | Composable transformation pipelines |
| `export` | JSON, JSONL, CSV, SQL exporters/importers |
| `templates` | Template registry and loader |
| `utils` | Random context, identifiers, exceptions |
| `cli` | Command-line interface |

Randomness is encapsulated in `RandomContext` — there is no global random state.

## Performance

Parallax uses efficient generation loops and isolated `random.Random` instances.
Benchmark (seed=42, 10,000 records, 6-field schema):

```
Generated 10000 records in 0.10s (~100,000 records/sec)
```

Actual results vary by hardware. See `benchmarks/` for the benchmark suite.

## Contributing

See CONTRIBUTING.md. Parallax is MIT licensed.

## License

MIT License. See LICENSE.

---

**Author:** SpirisDev  
**Organization:** SpirisDev  
**Distribution:** PyPI
