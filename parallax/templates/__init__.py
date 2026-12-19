"""Templates package."""

from parallax.templates.registry import Template, TemplateRegistry
from parallax.templates.loader import (
    schema_from_dict,
    load_templates_from_dir,
    builtin_registry,
    users_template,
    products_template,
    orders_template,
    employees_template,
    inventory_template,
    banking_template,
    social_media_template,
    ecommerce_template,
)

__all__ = [
    "Template",
    "TemplateRegistry",
    "schema_from_dict",
    "load_templates_from_dir",
    "builtin_registry",
    "users_template",
    "products_template",
    "orders_template",
    "employees_template",
    "inventory_template",
    "banking_template",
    "social_media_template",
    "ecommerce_template",
]
