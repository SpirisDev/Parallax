# Changelog

## [1.0.0] - 2026-12-18

### Added
- Complete Parallax SDK: schema engine, generation engine, dataset API, validation, transforms, export/import, templates, CLI
- Schema-driven data generation with constraints
- Primitive field types: Integer, Float, Boolean, String, Email, UUID, Date, Time, Datetime, URL, IPAddress, Enum
- Collection field types: List, Tuple, Dict
- Nested schemas with configurable depth limits
- Relationships: one-to-one, one-to-many, many-to-many with referential integrity
- Conditional generation (depends_on / choices)
- Distributions: uniform, normal, exponential, weighted categorical
- Boundary-value generation (min, max, null, empty, edge)
- Dataset operations: filter, map, sort, group_by, sample, unique, select, pluck, concat
- Composable transformation pipelines
- Schema-based validation with detailed reports
- Import/export: JSON, JSONL, CSV, SQL
- Built-in templates: users, products, orders, employees, inventory, banking, social media, e-commerce
- Custom generator registration
- Deterministic, isolated random contexts (no global state)
- Command-line interface: init, generate, inspect, validate, export, templates, benchmark
- Comprehensive test suite (101 tests)
- Benchmarks
- Packaging: pyproject.toml, console script entry point `parallax`
