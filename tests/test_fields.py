"""Tests for schema field types."""

import pytest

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
    Optional as OptField,
    Nullable as NullableField,
    CustomField,
)
from parallax.schema.schema import Schema
from parallax.core.context import GenerationContext
from parallax.core.engine import Engine
from parallax.utils.random import RandomContext


def ctx(seed=42):
    return GenerationContext(seed=seed)


# -- Integer --

def test_integer_generation_range():
    f = Integer(minimum=5, maximum=10)
    c = ctx(1)
    for _ in range(100):
        v = f.generate(c)
        assert 5 <= v <= 10
        assert isinstance(v, int)


def test_integer_deterministic():
    f = Integer(minimum=0, maximum=100)
    c1 = GenerationContext(seed=5)
    c2 = GenerationContext(seed=5)
    assert [f.generate(c1) for _ in range(10)] == [f.generate(c2) for _ in range(10)]


def test_integer_boundary():
    f = Integer(minimum=1, maximum=100)
    c = ctx()
    assert f.boundary(c, "min") == 1
    assert f.boundary(c, "max") == 100
    assert f.boundary(c, "null") is None


def test_integer_validation():
    f = Integer(minimum=0, maximum=10)
    assert f.validate_value(5) == []
    assert f.validate_value(-1) != []
    assert f.validate_value(11) != []
    errs = f.validate_value(None)
    assert errs != []
    assert any("required" in e for e in errs)


# -- Float --

def test_float_generation_range():
    f = Float(minimum=0.0, maximum=1.0, precision=2)
    c = ctx(1)
    for _ in range(100):
        v = f.generate(c)
        assert 0.0 <= v <= 1.0
        assert isinstance(v, float)


def test_float_boundary():
    f = Float(minimum=0.0, maximum=1.0)
    c = ctx()
    assert f.boundary(c, "min") == 0.0
    assert f.boundary(c, "max") == 1.0


# -- Boolean --

def test_boolean_generation():
    f = Boolean(p_true=1.0)
    assert f.generate(ctx()) is True
    f = Boolean(p_true=0.0)
    assert f.generate(ctx()) is False


# -- String --

def test_string_length_bounds():
    f = String(min_length=3, max_length=5)
    c = ctx(1)
    for _ in range(50):
        v = f.generate(c)
        assert 3 <= len(v) <= 5


def test_string_boundary():
    f = String(min_length=2, max_length=4)
    c = ctx()
    assert f.boundary(c, "min") == "aa"
    assert f.boundary(c, "max") == "zzzz"
    assert f.boundary(c, "empty") == ""
    assert f.boundary(c, "null") is None


# -- Email --

def test_email_generation():
    f = Email()
    c = ctx(1)
    for _ in range(20):
        v = f.generate(c)
        assert "@" in v


def test_email_validation():
    f = Email()
    assert f.validate_value("a@b.com") == []
    assert f.validate_value("not-an-email") != []


# -- UUID --

def test_uuid_generation():
    f = UUID()
    c = ctx(1)
    v = f.generate(c)
    assert "-" in v


# -- Date / Time / Datetime --

def test_date_generation():
    f = Date(minimum="2000-01-01", maximum="2000-12-31")
    c = ctx(1)
    v = f.generate(c)
    assert v.startswith("2000")


def test_time_generation():
    f = Time()
    v = f.generate(ctx())
    parts = v.split(":")
    assert len(parts) == 3


def test_datetime_generation():
    f = Datetime(minimum="2000-01-01T00:00:00", maximum="2000-12-31T23:59:59")
    v = f.generate(ctx(1))
    assert "T" in v


# -- URL / IP --

def test_url_generation():
    f = URL()
    v = f.generate(ctx(1))
    assert v.startswith("http")


def test_ipv4_generation():
    f = IPAddress(version=4)
    v = f.generate(ctx(1))
    assert v.count(".") == 3


def test_ipv6_generation():
    f = IPAddress(version=6)
    v = f.generate(ctx(1))
    assert v.count(":") == 7


# -- Enum --

def test_enum_generation():
    f = Enum(choices=["a", "b", "c"])
    c = ctx(1)
    for _ in range(20):
        assert f.generate(c) in ["a", "b", "c"]


def test_enum_weights():
    f = Enum(choices=["a", "b"], weights=[1.0, 0.0])
    assert f.generate(ctx()) == "a"


# -- List --

def test_list_generation():
    inner = Integer(minimum=1, maximum=10)
    f = List(inner, min_length=2, max_length=4)
    c = ctx(1)
    for _ in range(20):
        v = f.generate(c)
        assert 2 <= len(v) <= 4
        assert all(isinstance(x, int) for x in v)


# -- Tuple --

def test_tuple_generation():
    f = Tuple([Integer(minimum=1, maximum=5), String(min_length=1, max_length=3)])
    v = f.generate(ctx(1))
    assert len(v) == 2
    assert isinstance(v[0], int)
    assert isinstance(v[1], str)


# -- Dict --

def test_dict_generation():
    f = Dict(String(min_length=1, max_length=3), Integer(minimum=0, maximum=9), min_length=1, max_length=3)
    c = ctx(1)
    v = f.generate(c)
    assert 1 <= len(v) <= 3


# -- Nested --

def test_nested_generation():
    inner = Schema({"x": Integer(minimum=1, maximum=5)})
    f = Nested(inner)
    c = ctx(1)
    v = f.generate(c)
    assert "x" in v
    assert 1 <= v["x"] <= 5


# -- Optional / Nullable --

def test_optional_presence():
    inner = Integer(minimum=1, maximum=10)
    f = OptField(inner, presence_probability=1.0)
    c = ctx(1)
    v = f.generate(c)
    assert v is not None

    f2 = OptField(inner, presence_probability=0.0)
    c2 = ctx(1)
    assert f2.generate(c2) is None


def test_nullable():
    inner = Integer(minimum=1, maximum=10)
    f = NullableField(inner, null_probability=1.0)
    assert f.generate(ctx()) is None
    f2 = NullableField(inner, null_probability=0.0)
    assert f2.generate(ctx()) is not None


# -- CustomField --

def test_custom_field():
    from parallax.core.registry import GeneratorRegistry

    def my_gen(context, prefix=""):
        return prefix + "X"

    reg = GeneratorRegistry()
    reg.register("my_gen", my_gen)
    f = CustomField("my_gen", generator_kwargs={"prefix": "P-"})
    c = ctx(1)
    c.registry = reg
    assert f.generate(c) == "P-X"


# -- Field validate required None --

def test_field_required_none():
    f = Integer(required=True)
    assert f.validate_value(None) != []


def test_field_not_required_none():
    f = Integer(required=False)
    assert f.validate_value(None) == []
