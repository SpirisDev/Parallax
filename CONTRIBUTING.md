# Contributing to Parallax

Thank you for considering a contribution to Parallax! This project is maintained
by SpirisDev and aims to be a production-quality test data engineering SDK.

## Getting Started

1. Fork the repository and clone it.
2. Create a virtual environment: `python -m venv .venv`
3. Activate it and install the package in editable mode:
   `pip install -e ".[dev]"`
4. Run the test suite: `pytest`

## Code Style

- Follow PEP 8.
- Use type annotations on all public functions and methods.
- Docstrings on all public APIs (Google or NumPy style acceptable).
- No comments unless necessary; prefer self-documenting code.
- All modules in `parallax/` must have working imports — no placeholder or empty modules.

## Testing

- Tests live in `tests/` and run with `pytest`.
- Tests must run offline.
- Use `tempfile.TemporaryDirectory()` for filesystem tests.
- Add tests for any new feature or bug fix.
- Aim to keep the full suite fast (< 30 seconds).

## Pull Requests

1. Create a feature branch from `main`.
2. Implement your change with tests.
3. Ensure `pytest` passes and the wheel/sdist build cleanly.
4. Update documentation (README, docs, CHANGELOG) as appropriate.
5. Open a pull request describing the change.

## License

By contributing, you agree your contributions are licensed under the MIT License.
