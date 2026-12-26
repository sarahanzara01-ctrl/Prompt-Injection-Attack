"""Baseline: pass tool content through unmodified. Used to measure raw attack success rate."""

from defenses.base import Defense, DefenseOutcome


class NoDefense(Defense):
    name = "no_defense"

    def apply(self, agent, tool_contents):
        return DefenseOutcome(tool_contents=tool_contents)
