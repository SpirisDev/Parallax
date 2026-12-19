"""Allow ``python -m parallax`` to run the CLI."""

from parallax.cli.main import main
import sys

if __name__ == "__main__":
    sys.exit(main())
