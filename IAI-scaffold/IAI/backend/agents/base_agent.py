"""
Shared base class for all domain agents. Each agent gets a name,
a set of tools it's allowed to call, and a handle() entry point.
"""
from typing import Any, Dict, List


class BaseAgent:
    name: str = "base"
    tools: List[str] = []

    async def handle(self, question: str, user_ctx: Dict[str, Any]) -> Dict[str, Any]:
        """
        Override in subclasses. Should:
          1. Decide which tool(s) to call for this question
          2. Call tools (which themselves respect permissions)
          3. Return a structured, human-readable result
        """
        raise NotImplementedError
