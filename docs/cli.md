# CLI Reference

Parallax provides a command-line interface installed as the `parallax` command.

## Global options

```
--version   Show the version and exit
```

## Commands

### parallax init

Initialize a configuration file.

```
parallax init [path]
```

### parallax generate

Generate records from a schema file and print or export them.

```
parallax generate --schema SCHEMA [--count N] [--seed S]
                  [--output PATH] [--format FORMAT]
```

- `--format`: json, jsonl, csv, sql (default: json)

### parallax inspect

Inspect a schema file, listing fields and constraints.

```
parallax inspect --schema SCHEMA
```

### parallax validate

Validate a data file against a schema.

```
parallax validate --schema SCHEMA --data DATA [--verbose]
```

Exits non-zero when validation fails.

### parallax export

Generate records and export them to a file.

```
parallax export --schema SCHEMA [--count N] [--seed S]
                --output PATH [--format FORMAT]
```

### parallax templates

List or inspect built-in templates.

```
parallax templates [--list] [--name NAME]
```

### parallax benchmark

Benchmark generation speed.

```
parallax benchmark [--schema SCHEMA] [--count N] [--seed S]
                   [--output PATH] [--format FORMAT]
```

## Exit codes

- `0` — success
- `1` — error (validation failure, invalid input, etc.)
