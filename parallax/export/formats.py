"""Export and import format handlers."""

from __future__ import annotations

import csv
import json
from typing import Any, List, Optional, Sequence, Union

from parallax.datasets.dataset import Dataset
from parallax.utils.exceptions import ExportError


class Exporter:
    """Export datasets to various formats.

    Args:
        format: Default format ('json', 'jsonl', 'csv', 'sql').
    """

    def __init__(self, format: Optional[str] = None):
        self.format = format or "json"

    def export(self, dataset: Dataset, path: str, format: Optional[str] = None, **kwargs) -> None:
        """Export a dataset to a file.

        Args:
            dataset: The dataset to export.
            path: Output file path.
            format: Override default format.
            **kwargs: Format-specific options (e.g. table_name for SQL).
        """
        fmt = format or self.format
        if fmt == "json":
            export_json(dataset, path)
        elif fmt == "jsonl":
            export_jsonl(dataset, path)
        elif fmt == "csv":
            export_csv(dataset, path)
        elif fmt == "sql":
            export_sql(dataset, path, **kwargs)
        else:
            raise ExportError(f"Unsupported export format: {fmt!r}")

    def import_file(self, path: str, format: Optional[str] = None) -> Dataset:
        """Import records from a file into a Dataset.

        Args:
            path: Input file path.
            format: Override default format.

        Returns:
            Dataset.
        """
        fmt = format or self.format
        if fmt == "json":
            return import_json(path)
        if fmt == "jsonl":
            return import_jsonl(path)
        if fmt == "csv":
            return import_csv(path)
        if fmt == "sql":
            return import_sql(path)
        raise ExportError(f"Unsupported import format: {fmt!r}")


# ----------------------------------------------------------------------
# JSON
# ----------------------------------------------------------------------


def export_json(dataset: Dataset, path: str) -> None:
    data = dataset.to_list()
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def import_json(path: str) -> Dataset:
    with open(path, "r", encoding="utf-8-sig") as f:
        data = json.load(f)
    if isinstance(data, dict):
        data = [data]
    return Dataset(data)


# ----------------------------------------------------------------------
# JSONL
# ----------------------------------------------------------------------


def export_jsonl(dataset: Dataset, path: str) -> None:
    with open(path, "w", encoding="utf-8") as f:
        for record in dataset.to_list():
            f.write(json.dumps(record, ensure_ascii=False) + "\n")


def import_jsonl(path: str) -> Dataset:
    records = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                records.append(json.loads(line))
    return Dataset(records)


# ----------------------------------------------------------------------
# CSV
# ----------------------------------------------------------------------


def export_csv(dataset: Dataset, path: str) -> None:
    records = dataset.to_list()
    if not records:
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write("")
        return
    columns = dataset.columns()
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        for record in records:
            writer.writerow(record)


def import_csv(path: str) -> Dataset:
    records = []
    with open(path, "r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            records.append(dict(row))
    return Dataset(records)


# ----------------------------------------------------------------------
# SQL
# ----------------------------------------------------------------------


def _sql_literal(value: Any) -> str:
    if value is None:
        return "NULL"
    if isinstance(value, bool):
        return "TRUE" if value else "FALSE"
    if isinstance(value, (int, float)):
        return str(value)
    if isinstance(value, str):
        escaped = value.replace("'", "''")
        return f"'{escaped}'"
    return f"'{str(value)}'"


def export_sql(dataset: Dataset, path: str, table_name: str = "records") -> None:
    records = dataset.to_list()
    if not records:
        with open(path, "w", encoding="utf-8") as f:
            f.write("")
        return
    columns = dataset.columns()
    lines: List[str] = []
    for record in records:
        cols = ", ".join(columns)
        vals = ", ".join(_sql_literal(record.get(c)) for c in columns)
        lines.append(f"INSERT INTO {table_name} ({cols}) VALUES ({vals});")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def import_sql(path: str) -> Dataset:
    """Best-effort import of SQL INSERT statements."""
    import re
    records = []
    insert_re = re.compile(
        r"INSERT\s+INTO\s+(\w+)\s*\(([^)]+)\)\s*VALUES\s*\(([^;]*);?", re.IGNORECASE | re.DOTALL
    )
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()
    for m in insert_re.finditer(content):
        cols = [c.strip() for c in m.group(2).split(",")]
        # crude value split
        vals_raw = m.group(3)
        # Strip a trailing close-paren if present
        if vals_raw.endswith(")"):
            vals_raw = vals_raw[:-1]
        # parse simple literals
        vals = []
        for part in re.split(r",\s*(?=(?:[^']*'[^']*')*[^']*$)", vals_raw):
            part = part.strip()
            if part.upper() == "NULL":
                vals.append(None)
            elif part.startswith("'") and part.endswith("'"):
                vals.append(part[1:-1].replace("''", "'"))
            elif part.upper() in ("TRUE", "FALSE"):
                vals.append(part.upper() == "TRUE")
            else:
                try:
                    if "." in part:
                        vals.append(float(part))
                    else:
                        vals.append(int(part))
                except ValueError:
                    vals.append(part)
        records.append(dict(zip(cols, vals)))
    return Dataset(records)


__all__ = [
    "Exporter",
    "export_json",
    "import_json",
    "export_jsonl",
    "import_jsonl",
    "export_csv",
    "import_csv",
    "export_sql",
    "import_sql",
]
