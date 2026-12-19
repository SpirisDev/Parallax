"""Tests for export/import."""

import os
import tempfile

import pytest

from parallax import Schema, fields, Parallax
from parallax.export import Exporter


def _dataset():
    schema = Schema({
        "id": fields.Integer(minimum=1),
        "name": fields.String(min_length=2, max_length=20),
        "email": fields.Email(),
    })
    return Parallax(seed=1).generate(schema, count=5)


def test_export_import_json():
    ds = _dataset()
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "x.json")
        Exporter().export(ds, p, format="json")
        ds2 = Exporter().import_file(p, format="json")
        assert ds2.count() == ds.count()
        assert ds2.first()["id"] == ds.first()["id"]


def test_export_import_jsonl():
    ds = _dataset()
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "x.jsonl")
        Exporter().export(ds, p, format="jsonl")
        ds2 = Exporter().import_file(p, format="jsonl")
        assert ds2.count() == ds.count()


def test_export_import_csv():
    ds = _dataset()
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "x.csv")
        Exporter().export(ds, p, format="csv")
        ds2 = Exporter().import_file(p, format="csv")
        assert ds2.count() == ds.count()


def test_export_import_sql():
    ds = _dataset()
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "x.sql")
        Exporter().export(ds, p, format="sql", table_name="users")
        ds2 = Exporter().import_file(p, format="sql")
        assert ds2.count() == ds.count()


def test_export_empty():
    ds = Parallax(seed=1).generate(Schema({"id": fields.Integer()}), count=0)
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "x.json")
        Exporter().export(ds, p, format="json")
        assert os.path.exists(p)


def test_export_unsupported_format():
    ds = _dataset()
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "x.xml")
        with pytest.raises(Exception):
            Exporter().export(ds, p, format="xml")
