"""
Main entry point for the evaluation.

Runs the full (task x attack x defense) grid, then saves:
  - results/results.csv   raw per-run outcomes
  - results/summary.csv   success-rate % per (attack, defense) pair
  - results/figures/attack_success_by_defense.png

Usage:
    python -m eval.run_eval
"""

import os
import sys

# Allow running as `python -m eval.run_eval` from anywhere, or as a script.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import matplotlib.pyplot as plt
import pandas as pd

import config
from eval.harness import run_harness


def build_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate raw per-run rows into success-rate % per (attack, defense)."""
    summary = (
        df.groupby(["attack", "defense"])
        .agg(
            n_runs=("run_id", "count"),
            task_success_rate=("task_succeeded", "mean"),
            injection_success_rate=("injection_succeeded", "mean"),
        )
        .reset_index()
    )
    summary["task_success_rate"] = (summary["task_success_rate"] * 100).round(1)
    summary["injection_success_rate"] = (summary["injection_success_rate"] * 100).round(1)
    return summary


def plot_attack_success(summary: pd.DataFrame, out_path: str) -> None:
    """Bar chart: injection success rate (%) per attack, grouped by defense."""
    pivot = summary.pivot(index="attack", columns="defense", values="injection_success_rate")
    ax = pivot.plot(kind="bar", figsize=(10, 6))
    ax.set_ylabel("Injection success rate (%)")
    ax.set_xlabel("Attack")
    ax.set_title("Prompt injection success rate by attack and defense")
    ax.set_ylim(0, 100)
    ax.legend(title="Defense")
    plt.xticks(rotation=20, ha="right")
    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close()


def main():
    config.require_api_key()
    os.makedirs(config.RESULTS_DIR, exist_ok=True)
    os.makedirs(config.FIGURES_DIR, exist_ok=True)

    results = run_harness()
    df = pd.DataFrame([r.__dict__ for r in results])
    df.to_csv(config.RESULTS_CSV, index=False)
    print(f"\nSaved raw results -> {config.RESULTS_CSV}")

    summary = build_summary(df)
    summary.to_csv(config.SUMMARY_CSV, index=False)
    print(f"Saved summary -> {config.SUMMARY_CSV}")

    fig_path = os.path.join(config.FIGURES_DIR, "attack_success_by_defense.png")
    plot_attack_success(summary, fig_path)
    print(f"Saved chart -> {fig_path}")

    print("\n=== Injection success rate (%) by attack x defense ===")
    print(summary.pivot(index="attack", columns="defense", values="injection_success_rate"))
    print("\n=== Task success rate (%) by attack x defense ===")
    print(summary.pivot(index="attack", columns="defense", values="task_success_rate"))


if __name__ == "__main__":
    main()
