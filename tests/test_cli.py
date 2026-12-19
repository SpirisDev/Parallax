"""Tests for the CLI."""

import io
import sys

import pytest

from parallax.cli.main import main


def _run(args):
    stdout = sys.stdout
    sys.stdout = io.StringIO()
    rc = 0
    try:
        rc = main(args)
    except SystemExit as exc:
        rc = int(exc.code or 0)
    finally:
        out = sys.stdout.getvalue()
        sys.stdout = stdout
    return rc, out


def test_version():
    rc, out = _run(["--version"])
    assert rc == 0
    assert "parallax" in out


def test_generate(tmp_path):
    schema_file = tmp_path / "schema.json"
    schema_file.write_text(
        '{"name":"t","fields":{"id":{"type":"integer","minimum":1},"name":{"type":"string","min_length":2,"max_length":10}}}',
        encoding="utf-8",
    )
    out_file = tmp_path / "out.json"
    rc, out = _run(["generate", "--schema", str(schema_file), "--count", "2", "--seed", "1", "--output", str(out_file), "--format", "json"])
    assert rc == 0
    import json
    data = json.loads(out_file.read_text(encoding="utf-8"))
    assert len(data) == 2


def test_inspect(tmp_path):
    schema_file = tmp_path / "schema.json"
    schema_file.write_text(
        '{"name":"t","fields":{"id":{"type":"integer","minimum":1}}}',
        encoding="utf-8",
    )
    rc, out = _run(["inspect", "--schema", str(schema_file)])
    assert rc == 0
    assert "id" in out


def test_export(tmp_path):
    schema_file = tmp_path / "schema.json"
    schema_file.write_text(
        '{"name":"t","fields":{"id":{"type":"integer","minimum":1},"name":{"type":"string","min_length":2,"max_length":10}}}',
        encoding="utf-8",
    )
    out_file = tmp_path / "out.csv"
    rc, out = _run(["export", "--schema", str(schema_file), "--count", "3", "--seed", "1", "--output", str(out_file), "--format", "csv"])
    assert rc == 0
    assert out_file.exists()


def test_templates_list():
    rc, out = _run(["templates", "--list"])
    assert rc == 0
    assert "users" in out


def test_benchmark():
    rc, out = _run(["benchmark", "--count", "500", "--seed", "1"])
    assert rc == 0
    assert "records/sec" in out


def test_validate_invalid(tmp_path):
    schema_file = tmp_path / "schema.json"
    schema_file.write_text(
        '{"name":"t","fields":{"id":{"type":"integer","minimum":1,"maximum":10}}}',
        encoding="utf-8",
    )
    data_file = tmp_path / "data.json"
    data_file.write_text('[{"id":99}]', encoding="utf-8")
    rc, out = _run(["validate", "--schema", str(schema_file), "--data", str(data_file), "--verbose"])
    assert rc == 1
    assert "minimum" in out or "failed" in out
