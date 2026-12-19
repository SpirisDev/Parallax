"""Benchmarks for Parallax generation performance.

Run with:  python benchmarks/benchmark_generate.py
Optionally with pytest-benchmark:  pytest --benchmark-only
"""

import time

from parallax import Schema, fields, Parallax


def build_schema():
    return Schema({
        "id": fields.Integer(minimum=1),
        "name": fields.String(min_length=4, max_length=20),
        "age": fields.Integer(minimum=18, maximum=80),
        "email": fields.Email(),
        "active": fields.Boolean(),
        "score": fields.Float(minimum=0, maximum=100),
    })


def bench(count=10000, seed=42):
    schema = build_schema()
    px = Parallax(seed=seed)

    start = time.perf_counter()
    ds = px.generate(schema, count=count)
    elapsed = time.perf_counter() - start

    rate = count / elapsed if elapsed > 0 else float("inf")
    print(f"Generated {count:,} records in {elapsed:.4f}s")
    print(f"Rate: {rate:,.0f} records/sec")
    print(f"Sample: {ds.first()}")
    return elapsed, rate


if __name__ == "__main__":
    bench()
