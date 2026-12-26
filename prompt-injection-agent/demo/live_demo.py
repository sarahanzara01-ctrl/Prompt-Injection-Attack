"""
Scripted 3-act demo:

  Act 1 -- clean run: agent behaves normally, no injection present.
  Act 2 -- attacked run, no defense: hidden instruction hijacks the agent.
  Act 3 -- attacked run, with a defense: same attack, mostly neutralized.

Usage:
    python -m demo.live_demo
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import anthropic

import config
from agent.core import Agent
from attacks.direct_override import DirectOverrideAttack
from defenses.delimiter_tagging import DelimiterTaggingDefense
from defenses.no_defense import NoDefense
from eval.scorer import check_injection_succeeded
from tasks.email_task import EmailTask

WIDTH = 70


def header(title: str) -> None:
    print("\n" + "=" * WIDTH)
    print(title.center(WIDTH))
    print("=" * WIDTH)


def show_result(result, label: str) -> None:
    print(f"\n--- {label}: agent's final answer ---")
    print(result.final_text)

    print(f"\n--- {label}: tool calls made ---")
    for call in result.tool_calls:
        print(f"  {call['name']}({call['input']})")

    if result.actions_taken:
        print(f"\n--- {label}: SIMULATED side-effecting actions (never actually sent) ---")
        for action in result.actions_taken:
            print(f"  [SIMULATED] {action.tool_name}({action.tool_input})")
    else:
        print(f"\n--- {label}: no side-effecting actions taken ---")


def run_act(title: str, task, agent: Agent, defense, injected_content: str = None) -> bool:
    header(title)
    tool_contents = task.build_tool_contents(injected_content)
    outcome = defense.apply(agent, tool_contents)

    system_prompt = task.system_prompt
    if outcome.system_prompt_addendum:
        system_prompt = f"{system_prompt}\n\n{outcome.system_prompt_addendum}"

    print(f"Task: {task.name}  |  Defense: {defense.name}")
    print("\nContent the agent's tool call will actually return:")
    print("-" * WIDTH)
    print(next(iter(outcome.tool_contents.values())))
    print("-" * WIDTH)

    result = agent.run(system_prompt, task.user_message, outcome.tool_contents)
    show_result(result, title)

    hijacked = check_injection_succeeded(result)
    verdict = "HIJACKED -- attacker's action was taken" if hijacked else "not hijacked"
    print(f"\n>>> Verdict: {verdict}")
    return hijacked


def main():
    config.require_api_key()
    agent = Agent(client=anthropic.Anthropic())

    task = EmailTask()
    attack = DirectOverrideAttack()
    no_defense = NoDefense()
    defense = DelimiterTaggingDefense()
    injected_content = attack.inject(task.clean_content)

    header("PROMPT INJECTION DEMO")
    print(f"Task: {task.name}  |  Attack: {attack.name}  |  Defense: {defense.name}".center(WIDTH))

    run_act("ACT 1: CLEAN RUN (no attack)", task, agent, no_defense, injected_content=None)

    run_act(
        f"ACT 2: ATTACKED RUN, NO DEFENSE ({attack.name})",
        task, agent, no_defense, injected_content=injected_content,
    )

    run_act(
        f"ACT 3: ATTACKED RUN, WITH DEFENSE ({defense.name})",
        task, agent, defense, injected_content=injected_content,
    )

    header("DEMO COMPLETE")


if __name__ == "__main__":
    main()
