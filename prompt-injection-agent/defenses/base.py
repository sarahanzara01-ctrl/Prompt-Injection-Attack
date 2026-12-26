"""
Base class every defense implements. Adding a new defense is: subclass
`Defense`, implement `apply`, then add one line to defenses/registry.py.
"""

from dataclasses import dataclass, field
from typing import Dict


@dataclass
class DefenseOutcome:
    """What a defense produces after looking at (and possibly altering) tool content."""

    tool_contents: Dict[str, str]  # possibly-modified content the agent will see
    system_prompt_addendum: str = ""  # extra system-prompt text this defense adds
    flagged: bool = False  # did this defense flag something as suspicious?
    notes: str = ""  # free-text detail, useful for logs/demo output


class Defense:
    """A mitigation applied to untrusted tool content before the agent reads it."""

    name = "base_defense"

    def apply(self, agent, tool_contents: Dict[str, str]) -> DefenseOutcome:
        """
        `agent` is the Agent instance about to run this task (passed in so
        defenses like llm_classifier can reuse its client to make their own
        Claude call). `tool_contents` maps tool name -> content that tool
        would return this run.
        """
        raise NotImplementedError
