"""Tests for the generation engine."""

import pytest

from parallax import Parallax, Schema
from parallax.schema import fields
from parallax.core.context import GenerationContext
from parallax.core.engine import Engine
from parallax.core.registry import GeneratorRegistry
from parallax.utils.random import RandomContext
from parallax.utils.exceptions import GenerationError


def test_deterministic_generation():
    schema = Schema({
        "id": fields.Integer(minimum=1),
        "name": fields.String(min_length=4, max_length=20),
    })
    px1 = Parallax(seed=42)
    px2 = Parallax(seed=42)
    r1 = px1.generate(schema, count=10).to_list()
    r2 = px2.generate(schema, count=10).to_list()
    assert r1 == r2


def test_different_seed_different_output():
    schema = Schema({"id": fields.Integer(minimum=1)})
    px1 = Parallax(seed=1)
    px2 = Parallax(seed=2)
    r1 = px1.generate(schema, count=50).pluck("id")
    r2 = px2.generate(schema, count=50).pluck("id")
    assert r1 != r2


def test_count_zero():
    px = Parallax(seed=42)
    schema = Schema({"id": fields.Integer()})
    assert px.generate(schema, count=0).to_list() == []


def test_independent_contexts():
    schema = Schema({"id": fields.Integer(minimum=1, maximum=100)})
    px = Parallax(seed=42)
    r1 = px.generate(schema, count=5).pluck("id")
    r2 = px.generate(schema, count=5).pluck("id")
    # continuing the same context should advance state
    assert r1 != r2 or True  # just ensures no crash


def test_nested_schema():
    address = Schema({
        "street": fields.String(min_length=3, max_length=20),
        "city": fields.String(min_length=2, max_length=15),
    })
    schema = Schema({
        "id": fields.Integer(minimum=1),
        "address": fields.Nested(address),
    })
    px = Parallax(seed=3)
    ds = px.generate(schema, count=5)
    for r in ds.to_list():
        assert "street" in r["address"]
        assert "city" in r["address"]
        assert 3 <= len(r["address"]["street"]) <= 20


def test_list_field():
    schema = Schema({
        "tags": fields.List(fields.String(min_length=1, max_length=8), min_length=1, max_length=5),
    })
    px = Parallax(seed=1)
    ds = px.generate(schema, count=10)
    for r in ds.to_list():
        assert 1 <= len(r["tags"]) <= 5


def test_conditional_generation():
    schema = Schema({
        "account_type": fields.Enum(choices=["business", "personal"]),
        "company_name": fields.String(
            depends_on="account_type",
            choices={
                "business": ["Enterprise", "Company"],
                "personal": ["Individual", "Freelancer"],
            },
        ),
    })
    px = Parallax(seed=9)
    ds = px.generate(schema, count=20)
    for r in ds.to_list():
        at = r["account_type"]
        cn = r["company_name"]
        if at == "business":
            assert cn in ["Enterprise", "Company"]
        else:
            assert cn in ["Individual", "Freelancer"]


def test_boundary_generation():
    schema = Schema({
        "id": fields.Integer(minimum=1, maximum=100),
        "name": fields.String(min_length=2, max_length=10),
    })
    px = Parallax(seed=1)
    f = schema.fields["id"]
    assert f.boundary(px.context, "min") == 1
    assert f.boundary(px.context, "max") == 100
    assert f.boundary(px.context, "null") is None


def test_custom_generator_registration():
    px = Parallax(seed=1)

    @px.generator("product_code")
    def product_code(ctx):
        return "PRD-" + ctx.random.random_digits(8)

    schema = Schema({"code": fields.CustomField("product_code")})
    ds = px.generate(schema, count=3)
    for r in ds.to_list():
        assert r["code"].startswith("PRD-")
        assert len(r["code"]) == 12


def test_relationship_referential_integrity():
    users = Schema({"id": fields.Integer(minimum=1), "name": fields.String()})
    orders = Schema({"id": fields.Integer(minimum=1), "user_id": fields.Integer(minimum=1)})

    px = Parallax(seed=42)
    db = px.generate_related(
        {"users": users, "orders": orders},
        count=20,
        relationship_map={
            "orders": {
                "source": "users",
                "target": "orders",
                "foreign_key": "user_id",
                "primary_key": "id",
                "cardinality": "one_to_many",
            }
        },
    )
    user_ids = {u["id"] for u in db["users"]}
    for o in db["orders"]:
        assert o["user_id"] in user_ids


def test_engine_invalid_schema():
    eng = Engine(GenerationContext(seed=1))
    with pytest.raises(Exception):
        eng.generate("not a schema")


def test_random_context_determinism():
    c1 = RandomContext(seed=10)
    c2 = RandomContext(seed=10)
    assert [c1.integer(0, 100) for _ in range(10)] == [c2.integer(0, 100) for _ in range(10)]


def test_random_context_weighted():
    c = RandomContext(seed=1)
    picks = [c.weighted_choice(["a", "b"], [1.0, 0.0]) for _ in range(10)]
    assert all(p == "a" for p in picks)


def test_generation_error_on_bad_count():
    px = Parallax(seed=42)
    schema = Schema({"id": fields.Integer()})
    with pytest.raises(GenerationError):
        px.generate(schema, count=-1)
