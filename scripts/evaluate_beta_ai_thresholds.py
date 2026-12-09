"""Evaluate Beta AI Tutor threshold behavior from simulation traces.

Command-line entry point for ``aitutor.beta_ai.simulation_evaluation``. Run it from
the project root after ``scripts/simulate_beta_ai_exercise.py`` wrote its traces:

    uv run python scripts/evaluate_beta_ai_thresholds.py tmp/beta_ai_simulation*.json
"""

from aitutor.beta_ai.simulation_evaluation import main

if __name__ == "__main__":
    main()
