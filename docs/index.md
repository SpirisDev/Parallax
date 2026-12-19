# Parallax Documentation

Parallax is a production-quality Python SDK for programmatic test data engineering.

## Contents

- [Installation](installation.md)
- [Quickstart](quickstart.md)
- [API Reference](api.md)
- [Advanced Examples](advanced.md)
- [Architecture](architecture.md)
- [CLI Reference](cli.md)

## Overview

Parallax solves the problem of creating, managing, generating, transforming,
validating, and exporting realistic, structured test datasets.

Philosophy: **Define the structure. Control the generation. Reproduce the results. Export the data.**

All randomness is encapsulated in isolated `RandomContext` instances — there is
no global random-state pollution, so results are deterministic and reproducible.

## Example

```python
from parallax import Schema, fields, Parallax

schema = Schema({
    "id": fields.Integer(minimum=1),
    "name": fields.String(min_length=4, max_length=20),
    "email": fields.Email(),
    "score": fields.Float(minimum=0, maximum=100),
})

px = Parallax(seed=42)
dataset = px.generate(schema, count=1000)
dataset.export("users.json")
```
