"""Working example: generate and export an e-commerce test dataset."""

import os

from parallax import Schema, fields, Parallax
from parallax.transforms import Derive

os.makedirs("examples_output", exist_ok=True)

# Schema
products = Schema({
    "id": fields.Integer(minimum=1),
    "sku": fields.String(min_length=6, max_length=12),
    "name": fields.String(min_length=2, max_length=60),
    "price": fields.Float(minimum=1, maximum=2000),
    "stock": fields.Integer(minimum=0, maximum=10000),
})

orders = Schema({
    "id": fields.Integer(minimum=1),
    "user_id": fields.Integer(minimum=1),
    "product_id": fields.Integer(minimum=1),
    "quantity": fields.Integer(minimum=1, maximum=100),
    "total": fields.Float(minimum=0, maximum=5000),
})

users = Schema({
    "id": fields.Integer(minimum=1),
    "name": fields.String(min_length=4, max_length=30),
    "email": fields.Email(),
    "tier": fields.Enum(choices=["bronze", "silver", "gold"]),
})

px = Parallax(seed=42)

# Generate independent datasets
user_ds = px.generate(users, count=200)
product_ds = px.generate(products, count=500)

# Generate related orders with referential integrity
db = px.generate_related(
    {"users": users, "orders": orders},
    count=1000,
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

order_ds = db["orders"]
user_ds = db["users"]

# Add a derived field
order_ds = order_ds.apply(
    Derive("bulk", lambda r: r["quantity"] > 10)
)

# Export
px.export(order_ds, "examples_output/orders.json", format="json")
px.export(user_ds, "examples_output/users.json", format="json")
px.export(product_ds, "examples_output/products.json", format="json")

print(f"Users: {user_ds.count()}")
print(f"Products: {product_ds.count()}")
print(f"Orders: {order_ds.count()}")
print("Done. See examples_output/")
