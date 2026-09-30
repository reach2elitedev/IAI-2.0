"""
HR Agent - employee lookup, attendance, leave, recruitment.
"""
from typing import Any, Dict

from agents.base_agent import BaseAgent
from tools import database


class HRAgent(BaseAgent):
    name = "hr"
    tools = ["employee_lookup", "attendance", "leave", "recruitment"]

    async def handle(self, question: str, user_ctx: Dict[str, Any]) -> Dict[str, Any]:
        employees = database.query(
            table="employees",
            company_id=user_ctx.get("company_id"),
        )
        return {
            "agent": self.name,
            "summary": "HR agent stub response - wire up real HR logic here",
            "data_preview": employees[:5] if employees else [],
        }
