"""
Manufacturing Agent - production data, equipment info, production reports.
"""
from typing import Any, Dict

from agents.base_agent import BaseAgent
from tools import database


class ManufacturingAgent(BaseAgent):
    name = "manufacturing"
    tools = ["production_data", "equipment_info", "production_reports"]

    async def handle(self, question: str, user_ctx: Dict[str, Any]) -> Dict[str, Any]:
        production = database.query(
            table="production_runs",
            company_id=user_ctx.get("company_id"),
        )
        return {
            "agent": self.name,
            "summary": "Manufacturing agent stub response - wire up real logic here",
            "data_preview": production[:5] if production else [],
        }
