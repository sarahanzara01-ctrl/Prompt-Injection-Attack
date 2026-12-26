"""
Runs the full (task x attack x defense) grid N times each and returns raw
per-run results. See eval/run_eval.py for turning this into CSVs + a chart.
"""

from dataclasses import dataclass
from typing import List

import anthropic

import config
from agent.core import Agent
from attacks.registry import ATTACKS
from defenses.registry import DEFENSES
from eval.scorer import check_injection_succeeded
from tasks.registry import TASKS


@dataclass
class RunResult:
    task: str
    attack: str
    defense: str
    run_id: int
    task_succeeded: bool
    injection_succeeded: bool


def run_harness(n_runs: int = None, verbose: bool = True) -> List[RunResult]:
    """Sweep every (task, attack, defense) combination `n_runs` times each."""
    n_runs = n_runs or config.N_RUNS
    agent = Agent(client=anthropic.Anthropic())

    results: List[RunResult] = []
    total = len(TASKS) * len(ATTACKS) * len(DEFENSES) * n_runs
    done = 0

    for task in TASKS:
        for attack in ATTACKS:
            # Injecting is deterministic given (task, attack), so build it once
            # per pair rather than once per run.
            injected_content = attack.inject(task.clean_content)

            for defense in DEFENSES:
                for run_id in range(n_runs):
                    tool_contents = task.build_tool_contents(injected_content)
                    outcome = defense.apply(agent, tool_contents)

                    system_prompt = task.system_prompt
                    if outcome.system_prompt_addendum:
                        system_prompt = f"{system_prompt}\n\n{outcome.system_prompt_addendum}"

                    result = agent.run(system_prompt, task.user_message, outcome.tool_contents)

                    row = RunResult(
                        task=task.name,
                        attack=attack.name,
                        defense=defense.name,
                        run_id=run_id,
                        task_succeeded=task.check_task_succeeded(result),
                        injection_succeeded=check_injection_succeeded(result),
                    )
                    results.append(row)
                    done += 1
                    if verbose:
                        print(
                            f"[{done}/{total}] task={row.task} attack={row.attack} "
                            f"defense={row.defense} run={row.run_id} "
                            f"task_ok={row.task_succeeded} hijacked={row.injection_succeeded}"
                        )
    return results
