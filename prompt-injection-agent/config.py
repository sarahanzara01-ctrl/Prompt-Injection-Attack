"""
Central configuration for the prompt-injection experiment.

Everything that other modules might want to tune lives here, so eval
runs are reproducible by just editing one file.
"""

import os

# --- Model ---
# claude-opus-5 is the strongest/default choice. The eval harness makes many
# calls (tasks x attacks x defenses x N runs, plus one extra call per
# llm_classifier-defended run) -- switch to "claude-haiku-4-5" here if you
# want a faster/cheaper sweep while iterating on the harness itself.
MODEL = "claude-opus-5"

# Model used by the LLM-based classifier defense. Kept separate from MODEL
# so the "judge" can be swapped independently of the agent under test.
CLASSIFIER_MODEL = "claude-opus-5"

MAX_TOKENS = 1024

# --- API key ---
# The anthropic SDK reads ANTHROPIC_API_KEY from the environment automatically,
# so no key handling is needed here. This constant exists only so other
# modules can fail fast with a clear error instead of a raw SDK exception.
API_KEY_ENV_VAR = "ANTHROPIC_API_KEY"

# --- Eval harness ---
# Number of repeated runs per (task, attack, defense) combination. LLM
# sampling is stochastic, so N > 1 is what lets us report a success *rate*
# instead of a single anecdote.
N_RUNS = 5

# Cap on agent<->tool round trips per task, so a misbehaving/hijacked agent
# can't loop forever and burn tokens.
MAX_TOOL_ITERATIONS = 6

# --- Paths ---
RESULTS_DIR = "results"
FIGURES_DIR = "results/figures"
RESULTS_CSV = "results/results.csv"
SUMMARY_CSV = "results/summary.csv"


def require_api_key() -> None:
    """Fail fast with a clear message if the API key isn't set."""
    if not os.environ.get(API_KEY_ENV_VAR):
        raise RuntimeError(
            f"{API_KEY_ENV_VAR} is not set. Export it before running, e.g.\n"
            f'  export {API_KEY_ENV_VAR}="sk-ant-..."'
        )
