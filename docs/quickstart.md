# Quickstart

```python
from parallax import Schema, fields, Parallax

# Define the structure
user_schema = Schema({
    "id": fields.Integer(minimum=1),
    "name": fields.String(min_length=4, max_length=20),
    "age": fields.Integer(minimum=18, maximum=80),
    "email": fields.Email(),
    "active": fields.Boolean(),
    "score": fields.Float(minimum=0, maximum=100),
})

# Control the generation (deterministic)
px = Parallax(seed=42)
users = px.generate(user_schema, count=1000)

# Use the dataset API
print(users.count())          # 1000
print(users.first())          # first record
sample = users.sample(10, seed=7)
active_users = users.filter(lambda r: r["active"])

# Export
users.export("users.json")    # also .csv, .sql, .jsonl
```

All generated identities are fictional.
