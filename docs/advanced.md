# Advanced Examples

## Nested schemas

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

## Relationships with referential integrity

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

## Conditional generation

```python
fields.String(
    depends_on="account_type",
    choices={
        "business": ["Enterprise", "Company"],
        "personal": ["Individual", "Freelancer"],
    }
)
```

## Boundary values (for edge-case testing)

```python
f = schema.fields["id"]
f.boundary(ctx, "min")   # minimum allowed value
f.boundary(ctx, "max")   # maximum allowed value
f.boundary(ctx, "null")  # None
f.boundary(ctx, "empty") # empty value
f.boundary(ctx, "edge")  # just outside the valid range
```

## Custom generators

```python
@px.generator("product_code")
def product_code(ctx):
    return "PRD-" + ctx.random.random_digits(8)

schema = Schema({"code": fields.CustomField("product_code")})
ds = px.generate(schema, count=100)
```

## Validation

```python
from parallax import Validator
report = px.validate(existing_data, user_schema)
print(report.valid, report.error_count, report.error_rate)
```

## Transformations

```python
from parallax.transforms import Rename, Derive, PipelineTransform

pipeline = PipelineTransform([
    Rename({"name": "full_name"}),
    Derive("tier", lambda r: "high" if r["score"] > 80 else "low"),
])
ds = ds.apply(pipeline)
```

## Templates

```python
from parallax.templates import builtin_registry

reg = builtin_registry()
ds = reg.load("users").generate(count=500, seed=1)
```
