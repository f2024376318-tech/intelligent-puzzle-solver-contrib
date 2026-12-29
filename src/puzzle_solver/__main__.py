"""Allow execution via `python -m puzzle_solver`."""

from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
