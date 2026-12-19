"""Tests for the Schema class."""

import pytest

from parallax.schema.schema import Schema
from parallax.schema.fields import Integer, String, Email
from parallax.utils.exceptions import SchemaError


def test_schema_add_and_get():
    s = Schema()
    s.add("id", Integer(minimum=1))
    assert s.has("id")
    assert s.get("id") is not None
    assert len(s) == 1


def test_schema_from_dict():
    s = Schema({
        "id": Integer(minimum=1),
        "name": String(min_length=2),
    })
    assert s.has("id")
    assert s.has("name")
    assert len(s) == 2


def test_schema_remove():
    s = Schema({"id": Integer(minimum=1), "name": String()})
    s.remove("id")
    assert not s.has("id")
    assert len(s) == 1


def test_schema_remove_missing():
    s = Schema({"id": Integer(minimum=1)})
    with pytest.raises(SchemaError):
        s.remove("missing")


def test_schema_validate_valid():
    s = Schema({"id": Integer(minimum=1, maximum=10)})
    assert s.validate({"id": 5}) == []


def test_schema_validate_invalid():
    s = Schema({"id": Integer(minimum=1, maximum=10)})
    errs = s.validate({"id": 99})
    assert errs != []


def test_schema_validate_missing_required():
    s = Schema({"id": Integer(minimum=1)})
    errs = s.validate({})
    assert any("required" in e.lower() for e in errs)


def test_schema_validate_unknown_field():
    s = Schema({"id": Integer(minimum=1)})
    errs = s.validate({"id": 1, "nope": 2})
    assert any("unknown" in e.lower() for e in errs)


def test_schema_validate_email():
    s = Schema({"email": Email()})
    assert s.validate({"email": "a@b.com"}) == []
    assert s.validate({"email": "bad"}) != []


def test_schema_iter_and_contains():
    s = Schema({"a": Integer(), "b": String()})
    assert "a" in s
    assert "z" not in s
    names = [n for n, _ in s]
    assert names == ["a", "b"]


def test_schema_clone():
    s = Schema({"a": Integer(minimum=1)}, name="test")
    c = s.clone()
    assert c.name == "test"
    assert c.has("a")
    assert c is not s
