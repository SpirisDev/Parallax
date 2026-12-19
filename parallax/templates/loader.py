"""Template loader: load templates from files or built-in definitions."""

from __future__ import annotations

import json
import os
from typing import Any, Dict, List, Optional

from parallax.schema.schema import Schema
from parallax.schema.fields import (
    Field,
    Integer,
    String,
    Email,
    UUID as UUIDField,
    Boolean,
    Float,
    Date,
    Datetime,
    Enum,
)
from parallax.templates.registry import Template, TemplateRegistry
from parallax.utils.exceptions import TemplateError


def _field_from_dict(spec: Dict[str, Any]) -> Field:
    ftype = spec.get("type", "string")
    name = spec.get("name")
    kwargs = {k: v for k, v in spec.items() if k not in ("type", "name")}
    constructors = {
        "integer": Integer,
        "float": Float,
        "boolean": Boolean,
        "string": String,
        "email": Email,
        "uuid": UUIDField,
        "date": Date,
        "datetime": Datetime,
        "enum": Enum,
    }
    if ftype not in constructors:
        raise TemplateError(f"Unknown field type: {ftype!r}")
    return constructors[ftype](name=name, **kwargs)


def schema_from_dict(spec: Dict[str, Any]) -> Schema:
    """Build a Schema from a dict spec."""
    fields = {}
    for fname, fspec in spec.get("fields", {}).items():
        if isinstance(fspec, dict):
            fspec = dict(fspec)
            fspec["name"] = fname
            fields[fname] = _field_from_dict(fspec)
        elif isinstance(fspec, Field):
            fields[fname] = fspec
    return Schema(fields, name=spec.get("name"))


def load_templates_from_dir(directory: str) -> TemplateRegistry:
    """Load all JSON template files from a directory."""
    registry = TemplateRegistry()
    if not os.path.isdir(directory):
        return registry
    for fname in os.listdir(directory):
        if fname.endswith(".json"):
            path = os.path.join(directory, fname)
            try:
                with open(path, "r", encoding="utf-8") as f:
                    spec = json.load(f)
                tpl_name = spec.get("name", os.path.splitext(fname)[0])
                schema = schema_from_dict(spec)
                desc = spec.get("description", "")
                tpl = Template(name=tpl_name, schema=schema, description=desc)
                registry.register(tpl)
            except (OSError, json.JSONDecodeError) as exc:
                raise TemplateError(f"Failed to load template {path}: {exc}") from exc
    return registry


# ----------------------------------------------------------------------
# Built-in templates
# ----------------------------------------------------------------------


def users_template() -> Template:
    schema = Schema({
        "id": Integer(minimum=1),
        "name": String(min_length=2, max_length=50),
        "email": Email(),
        "age": Integer(minimum=18, maximum=90),
        "active": Boolean(),
    }, name="users")
    return Template(
        name="users",
        schema=schema,
        description="Fictional user records",
    )


def products_template() -> Template:
    schema = Schema({
        "id": Integer(minimum=1),
        "sku": String(min_length=5, max_length=20),
        "name": String(min_length=2, max_length=100),
        "price": Float(minimum=0, maximum=10000),
        "in_stock": Boolean(),
    }, name="products")
    return Template(name="products", schema=schema, description="Fictional product records")


def orders_template() -> Template:
    schema = Schema({
        "id": Integer(minimum=1),
        "user_id": Integer(minimum=1),
        "product_id": Integer(minimum=1),
        "quantity": Integer(minimum=1, maximum=100),
        "total": Float(minimum=0, maximum=10000),
    }, name="orders")
    return Template(name="orders", schema=schema, description="Fictional order records")


def employees_template() -> Template:
    schema = Schema({
        "id": Integer(minimum=1),
        "name": String(min_length=2, max_length=50),
        "department": Enum(choices=["Engineering", "Marketing", "Sales", "HR"]),
        "salary": Float(minimum=30000, maximum=300000),
        "hire_date": Date(),
    }, name="employees")
    return Template(name="employees", schema=schema, description="Fictional employee records")


def inventory_template() -> Template:
    schema = Schema({
        "id": Integer(minimum=1),
        "item": String(min_length=2, max_length=50),
        "quantity": Integer(minimum=0, maximum=10000),
        "location": String(min_length=2, max_length=50),
    }, name="inventory")
    return Template(name="inventory", schema=schema, description="Fictional inventory records")


def banking_template() -> Template:
    schema = Schema({
        "id": Integer(minimum=1),
        "account_number": String(min_length=8, max_length=20),
        "balance": Float(minimum=-100000, maximum=1000000),
        "currency": Enum(choices=["USD", "EUR", "GBP"]),
    }, name="banking")
    return Template(name="banking", schema=schema, description="Fictional banking records")


def social_media_template() -> Template:
    schema = Schema({
        "id": Integer(minimum=1),
        "username": String(min_length=3, max_length=30),
        "post": String(min_length=1, max_length=280),
        "likes": Integer(minimum=0, maximum=100000),
    }, name="social_media")
    return Template(name="social_media", schema=schema, description="Fictional social media records")


def ecommerce_template() -> Template:
    return Template(
        name="ecommerce",
        schema=products_template().schema,
        description="Fictional e-commerce dataset",
    )


def builtin_registry() -> TemplateRegistry:
    """Return a registry with all built-in templates."""
    reg = TemplateRegistry()
    for tpl in [
        users_template(),
        products_template(),
        orders_template(),
        employees_template(),
        inventory_template(),
        banking_template(),
        social_media_template(),
        ecommerce_template(),
    ]:
        reg.register(tpl)
    return reg


__all__ = [
    "Template",
    "TemplateRegistry",
    "schema_from_dict",
    "load_templates_from_dir",
    "builtin_registry",
]
