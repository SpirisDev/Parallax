"""Tests for templates."""

import os
import tempfile

import pytest

from parallax.schema.fields import Integer
from parallax.schema.schema import Schema
from parallax.templates import (
    builtin_registry,
    Template,
    TemplateRegistry,
    schema_from_dict,
    load_templates_from_dir,
    users_template,
    products_template,
    orders_template,
    employees_template,
    inventory_template,
    banking_template,
    social_media_template,
    ecommerce_template,
)
from parallax.utils.exceptions import TemplateError


def test_builtin_templates():
    reg = builtin_registry()
    names = reg.names()
    for expected in ["users", "products", "orders", "employees", "inventory",
                     "banking", "social_media", "ecommerce"]:
        assert expected in names


def test_template_generate():
    reg = builtin_registry()
    ds = reg.load("users").generate(count=5, seed=1)
    assert ds.count() == 5
    assert "id" in ds.first()


def test_template_registry_register_get():
    reg = TemplateRegistry()
    tpl = Template(name="test", schema=Schema({"a": Integer()}))
    reg.register(tpl)
    assert reg.get("test") is tpl
    assert reg.names() == ["test"]


def test_template_load_missing():
    reg = TemplateRegistry()
    with pytest.raises(TemplateError):
        reg.load("does_not_exist")


def test_schema_from_dict():
    s = schema_from_dict({
        "name": "test",
        "fields": {
            "id": {"type": "integer", "minimum": 1},
            "name": {"type": "string", "min_length": 1, "max_length": 10},
        },
    })
    assert s.has("id")
    assert s.has("name")
    assert s.name == "test"


def test_load_templates_from_dir_nonexistent():
    reg = load_templates_from_dir("/nonexistent/path")
    assert reg.names() == []


def test_all_template_generates():
    reg = builtin_registry()
    for name in reg.names():
        ds = reg.load(name).generate(count=3, seed=1)
        assert ds.count() == 3


def test_individual_template_constructors():
    for fn in [users_template, products_template, orders_template,
               employees_template, inventory_template, banking_template,
               social_media_template, ecommerce_template]:
        tpl = fn()
        ds = tpl.generate(count=2, seed=1)
        assert ds.count() == 2
