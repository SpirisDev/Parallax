"""Parallax command-line interface."""

from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from typing import Any, Dict, Optional

from parallax import Parallax, Schema
from parallax.schema.fields import (
    Field,
    Integer,
    Float,
    Boolean,
    String,
    Email,
    UUID as UUIDField,
    Date,
    Time,
    Datetime,
    URL,
    IPAddress,
    Enum,
    List,
    Tuple,
    Dict as DictField,
    Nested,
    Optional as OptField,
    Nullable as NullableField,
)
from parallax.export import Exporter
from parallax.templates import builtin_registry, load_templates_from_dir
from parallax.validation import Validator
from parallax.config import Config
from parallax.utils.exceptions import ParallaxError

FIELD_CONSTRUCTORS = {
    "integer": Integer,
    "float": Float,
    "boolean": Boolean,
    "string": String,
    "email": Email,
    "uuid": UUIDField,
    "date": Date,
    "time": Time,
    "datetime": Datetime,
    "url": URL,
    "ipaddress": IPAddress,
    "enum": Enum,
    "list": List,
    "tuple": Tuple,
    "dict": DictField,
    "nested": Nested,
    "optional": OptField,
    "nullable": NullableField,
}


def _load_schema_from_json(path: str) -> Schema:
    with open(path, "r", encoding="utf-8-sig") as f:
        spec = json.load(f)

    if "fields" not in spec:
        raise ParallaxError(f"Schema file {path} missing 'fields' key")

    fields: Dict[str, Field] = {}
    for fname, fspec in spec["fields"].items():
        if not isinstance(fspec, dict):
            raise ParallaxError(f"Field {fname!r} must be an object")
        fspec = dict(fspec)
        ftype = fspec.pop("type", "string")
        fspec["name"] = fname
        if ftype not in FIELD_CONSTRUCTORS:
            raise ParallaxError(f"Unknown field type: {ftype!r}")
        fields[fname] = FIELD_CONSTRUCTORS[ftype](**fspec)

    return Schema(fields, name=spec.get("name"))


def _cmd_init(args: argparse.Namespace) -> int:
    path = args.path or "parallax.json"
    config = Config()
    try:
        config.to_file(path)
    except Exception as exc:  # noqa: BLE001
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    print(f"Initialized config at {path}")
    return 0


def _cmd_generate(args: argparse.Namespace) -> int:
    try:
        if args.schema:
            schema = _load_schema_from_json(args.schema)
        else:
            # inline minimal default schema
            schema = Schema({
                "id": Integer(minimum=1),
                "name": String(min_length=2, max_length=50),
            })

        px = Parallax(seed=args.seed)
        ds = px.generate(schema, count=args.count)

        if args.output:
            Exporter().export(ds, args.output, format=args.format)
            print(f"Exported {ds.count()} records to {args.output}")
        else:
            for r in ds.to_list()[: args.count]:
                print(json.dumps(r, ensure_ascii=False))
        return 0
    except ParallaxError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


def _cmd_inspect(args: argparse.Namespace) -> int:
    try:
        if args.schema:
            schema = _load_schema_from_json(args.schema)
        else:
            print("Error: --schema required for inspect", file=sys.stderr)
            return 1
        print(f"Schema: {schema.name or '<unnamed>'}")
        print(f"Fields: {len(schema.fields)}")
        for name, field in schema.fields.items():
            constraints = [c.name for c in field.constraints]
            print(f"  {name}: {field._type_tag} (constraints: {constraints})")
        return 0
    except ParallaxError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


def _cmd_validate(args: argparse.Namespace) -> int:
    try:
        schema = _load_schema_from_json(args.schema)
        data_path = args.data
        if data_path.endswith(".json"):
            import json as _json
            with open(data_path, "r", encoding="utf-8-sig") as f:
                data = _json.load(f)
        else:
            # treat as CSV
            import csv
            with open(data_path, "r", encoding="utf-8", newline="") as f:
                data = list(csv.DictReader(f))
        v = Validator(schema)
        report = v.validate(data)
        print(report.summary())
        if not report.valid and args.verbose:
            for rec in report.records:
                for err in rec.errors:
                    print(f"  record {rec.record_index}: {err.field}: {err.message}")
        return 0 if report.valid else 1
    except ParallaxError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


def _cmd_export(args: argparse.Namespace) -> int:
    try:
        schema = _load_schema_from_json(args.schema)
        px = Parallax(seed=args.seed)
        ds = px.generate(schema, count=args.count)
        Exporter().export(ds, args.output, format=args.format)
        print(f"Exported {ds.count()} records to {args.output} ({args.format})")
        return 0
    except ParallaxError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


def _cmd_templates(args: argparse.Namespace) -> int:
    reg = builtin_registry()
    if args.list:
        for name in reg.names():
            tpl = reg.get(name)
            print(f"  {name}: {tpl.description}")
        return 0
    if args.name:
        tpl = reg.load(args.name)
        print(f"Template: {tpl.name}")
        print(f"Description: {tpl.description}")
        print("Fields:")
        for fname, field in tpl.schema.fields:
            print(f"  {fname}: {field._type_tag}")
        return 0
    print("Use --list or --name <template>")
    return 0


def _cmd_benchmark(args: argparse.Namespace) -> int:
    try:
        import time
        schema = _load_schema_from_json(args.schema) if args.schema else Schema({
            "id": Integer(minimum=1),
            "name": String(min_length=2, max_length=50),
            "email": Email(),
            "score": Float(minimum=0, maximum=100),
        })
        px = Parallax(seed=args.seed)
        count = args.count
        start = time.perf_counter()
        ds = px.generate(schema, count=count)
        elapsed = time.perf_counter() - start
        rate = count / elapsed if elapsed > 0 else float("inf")
        print(f"Generated {count} records in {elapsed:.4f}s ({rate:,.0f} records/sec)")
        if args.output:
            Exporter().export(ds, args.output, format=args.format)
            print(f"Exported to {args.output}")
        return 0
    except ParallaxError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="parallax",
        description="Parallax - Test Data Engineering SDK",
    )
    parser.add_argument("--version", action="version", version="parallax 1.0.0")
    sub = parser.add_subparsers(dest="command", required=True)

    # init
    p_init = sub.add_parser("init", help="Initialize a parallax config file")
    p_init.add_argument("path", nargs="?", default="parallax.json")
    p_init.set_defaults(func=_cmd_init)

    # generate
    p_gen = sub.add_parser("generate", help="Generate data from a schema")
    p_gen.add_argument("--schema", help="Path to schema JSON file")
    p_gen.add_argument("--count", type=int, default=10)
    p_gen.add_argument("--seed", type=int, default=None)
    p_gen.add_argument("--output", "-o", help="Output file path")
    p_gen.add_argument("--format", "-f", default="json", choices=["json", "jsonl", "csv", "sql"])
    p_gen.set_defaults(func=_cmd_generate)

    # inspect
    p_ins = sub.add_parser("inspect", help="Inspect a schema file")
    p_ins.add_argument("--schema", required=True, help="Path to schema JSON file")
    p_ins.set_defaults(func=_cmd_inspect)

    # validate
    p_val = sub.add_parser("validate", help="Validate data against a schema")
    p_val.add_argument("--schema", required=True, help="Path to schema JSON file")
    p_val.add_argument("--data", required=True, help="Path to data file (json or csv)")
    p_val.add_argument("--verbose", "-v", action="store_true")
    p_val.set_defaults(func=_cmd_validate)

    # export
    p_exp = sub.add_parser("export", help="Generate and export data")
    p_exp.add_argument("--schema", required=True, help="Path to schema JSON file")
    p_exp.add_argument("--count", type=int, default=10)
    p_exp.add_argument("--seed", type=int, default=None)
    p_exp.add_argument("--output", "-o", required=True, help="Output file path")
    p_exp.add_argument("--format", "-f", default="json", choices=["json", "jsonl", "csv", "sql"])
    p_exp.set_defaults(func=_cmd_export)

    # templates
    p_tpl = sub.add_parser("templates", help="List or inspect templates")
    p_tpl.add_argument("--list", action="store_true", help="List available templates")
    p_tpl.add_argument("--name", help="Inspect a specific template")
    p_tpl.set_defaults(func=_cmd_templates)

    # benchmark
    p_bench = sub.add_parser("benchmark", help="Benchmark generation speed")
    p_bench.add_argument("--schema", help="Path to schema JSON file")
    p_bench.add_argument("--count", type=int, default=10000)
    p_bench.add_argument("--seed", type=int, default=None)
    p_bench.add_argument("--output", "-o", help="Output file path")
    p_bench.add_argument("--format", "-f", default="json", choices=["json", "jsonl", "csv", "sql"])
    p_bench.set_defaults(func=_cmd_benchmark)

    return parser


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
