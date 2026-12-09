"""Simulate a Level AI student chat against a persisted exercise.

Command-line entry point for ``aitutor.beta_ai.simulation``; see there for details.
Run it from the project root, for example:

    uv run python scripts/simulate_beta_ai_exercise.py --list-exercises
    uv run python scripts/simulate_beta_ai_exercise.py --exercise-id 1
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

# Support direct terminal execution without requiring an editable installation.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def set_database_override() -> None:
    """Point Reflex at the database selected with ``--db`` or ``--db-url``.

    This has to happen before Reflex is imported through the app's model modules.
    """
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--db")
    parser.add_argument("--db-url")
    args, _ = parser.parse_known_args()
    if args.db_url:
        os.environ["REFLEX_DB_URL"] = args.db_url
    elif args.db:
        os.environ["REFLEX_DB_URL"] = f"sqlite:///{Path(args.db).resolve()}"


if __name__ == "__main__":
    set_database_override()

    from aitutor.beta_ai.simulation import main

    sys.exit(main())
