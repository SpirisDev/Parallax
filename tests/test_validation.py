"""Tests for validation."""

import pytest

from parallax import Schema, fields
from parallax.validation import Validator, ValidationReport


def test_validator_valid():
    schema = Schema({"id": fields.Integer(minimum=1, maximum=10)})
    v = Validator(schema)
    report = v.validate([{"id": 5}, {"id": 7}])
    assert report.valid is True
    assert report.error_count == 0


def test_validator_invalid():
    schema = Schema({"id": fields.Integer(minimum=1, maximum=10)})
    v = Validator(schema)
    report = v.validate([{"id": 99}, {"id": 5}])
    assert report.valid is False
    assert report.error_count == 1
    assert report.error_rate == 0.5


def test_validator_single_record():
    schema = Schema({"name": fields.String(min_length=3)})
    v = Validator(schema)
    report = v.validate({"name": "ab"})
    assert report.valid is False


def test_validator_missing_required():
    schema = Schema({"id": fields.Integer(minimum=1)})
    v = Validator(schema)
    report = v.validate([{ }])
    assert report.valid is False


def test_report_summary():
    r = ValidationReport(valid=True, record_count=10, error_count=0)
    assert "valid=True" in r.summary()
    assert r.error_rate == 0.0

    r2 = ValidationReport(valid=False, record_count=10, error_count=5)
    assert r2.error_rate == 0.5
