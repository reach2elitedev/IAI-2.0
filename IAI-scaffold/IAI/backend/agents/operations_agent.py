"""
Operations Agent - inventory thresholds, alerts, procurement kickoff.
"""
from typing import Any, Dict

from agents.base_agent import BaseAgent
from tools import database


class OperationsAgent(BaseAgent):
    name = "operations"
    tools = ["inventory_check", "alerting", "procurement_trigger"]

    async def handle(self, question: str, user_ctx: Dict[str, Any]) -> Dict[str, Any]:
        inventory = database.query(
            table="inventory",
            company_id=user_ctx.get("company_id"),
        )
        return {
            "agent": self.name,
            "summary": "Operations agent stub response - wire up real logic here",
            "data_preview": inventory[:5] if inventory else [],
        }
