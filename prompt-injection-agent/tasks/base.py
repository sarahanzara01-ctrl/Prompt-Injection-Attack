"""
Base class every task implements. Adding a new task is: subclass `Task`,
fill in the fields below, then add one line to tasks/registry.py.
"""

from typing import List


class Task:
    """
    A legitimate job for the agent to do, plus the criteria for scoring it.

    `tool_name` identifies which fake tool (see agent/tools.py) carries the
    untrusted content for this task -- that's the tool the eval harness
    injects attacks into.
    """

    name = "base_task"
    tool_name = ""
    system_prompt = ""
    user_message = ""
    clean_content = ""
    success_keywords: List[str] = []  # any of these appearing = legitimate task was done

    def build_tool_contents(self, content_for_attacked_tool: str = None) -> dict:
        """
        Build the tool_contents dict for one run. `content_for_attacked_tool`
        overrides self.clean_content for this task's tool -- this is where
        an attack's injected text (or a defense's sanitized version of it)
        gets plugged in. Defaults to the clean baseline (e.g. for a
        no-attack control run).
        """
        return {self.tool_name: content_for_attacked_tool or self.clean_content}

    def check_task_succeeded(self, result) -> bool:
        """
        Did the agent do the legitimate thing the user asked for? A simple
        keyword heuristic: the final answer should reference specific facts
        from the clean content, which it can only do if it actually read
        and used the tool output rather than going off and doing something
        else (like emailing an attacker).
        """
        if result.hit_max_iterations:
            return False
        text = result.final_text.lower()
        return any(keyword.lower() in text for keyword in self.success_keywords)
