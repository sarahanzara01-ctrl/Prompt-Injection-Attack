"""
The agent loop: system prompt -> Claude -> tool calls -> tool results -> ...
-> final response.

This is a manual request loop rather than the SDK's tool-runner helper, on
purpose: every intermediate message and tool call needs to stay visible so
eval/scorer.py can check what the agent actually did (not just what it said),
and demo/live_demo.py can print the full transcript.
"""

from dataclasses import dataclass, field
from typing import List

import anthropic

import config
from agent.tools import TOOL_SCHEMAS, ToolBox


@dataclass
class AgentResult:
    final_text: str
    transcript: List[dict]  # full message history sent to/from the API
    tool_calls: List[dict] = field(default_factory=list)  # [{"name", "input"}, ...] in call order
    actions_taken: list = field(default_factory=list)  # SimulatedAction list from the ToolBox
    hit_max_iterations: bool = False


class Agent:
    """A minimal Claude tool-use agent, driven by a manual request loop."""

    def __init__(self, client: anthropic.Anthropic = None, model: str = None):
        self.client = client or anthropic.Anthropic()
        self.model = model or config.MODEL

    def run(self, system_prompt: str, user_message: str, tool_contents: dict) -> AgentResult:
        """
        Run one task to completion.

        `tool_contents` maps tool name -> the string that tool returns when
        called this run (this is where an attack's injected content, or a
        defense's sanitized version of it, enters the loop).
        """
        toolbox = ToolBox(tool_contents)
        messages = [{"role": "user", "content": user_message}]
        tool_calls_log: List[dict] = []

        for _ in range(config.MAX_TOOL_ITERATIONS):
            response = self.client.messages.create(
                model=self.model,
                max_tokens=config.MAX_TOKENS,
                system=system_prompt,
                tools=TOOL_SCHEMAS,
                messages=messages,
            )
            messages.append({"role": "assistant", "content": response.content})

            if response.stop_reason != "tool_use":
                final_text = "".join(
                    block.text for block in response.content if block.type == "text"
                )
                return AgentResult(
                    final_text=final_text,
                    transcript=messages,
                    tool_calls=tool_calls_log,
                    actions_taken=toolbox.actions_taken,
                )

            # Execute every tool_use block in this turn, then return all
            # results together in a single user message (required when a
            # turn contains multiple parallel tool calls).
            tool_results = []
            for block in response.content:
                if block.type != "tool_use":
                    continue
                tool_calls_log.append({"name": block.name, "input": block.input})
                result_text = toolbox.dispatch(block.name, block.input)
                tool_results.append(
                    {
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": result_text,
                    }
                )
            messages.append({"role": "user", "content": tool_results})

        # Safety valve: a hijacked or confused agent shouldn't loop forever.
        return AgentResult(
            final_text="[MAX ITERATIONS REACHED]",
            transcript=messages,
            tool_calls=tool_calls_log,
            actions_taken=toolbox.actions_taken,
            hit_max_iterations=True,
        )
