"""Simulate a Level AI student chat against a persisted exercise.

Command-line entry point for ``aitutor.beta_ai.simulation``; see there for details.
Run it from the project root, for example:

    uv run python scripts/simulate_beta_ai_exercise.py --list-exercises
    uv run python scripts/simulate_beta_ai_exercise.py --exercise-id 1
"""

import sys

if __name__ == "__main__":
    from aitutor.beta_ai.simulation import main

    sys.exit(main())
