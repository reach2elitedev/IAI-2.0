"""
Finance Agent - revenue analysis, expense analysis, invoices, reporting.
"""
from typing import Any, Dict

from agents.base_agent import BaseAgent
from tools import database


class FinanceAgent(BaseAgent):
    name = "finance"
    tools = ["revenue_analysis", "expense_analysis", "invoice_lookup", "financial_reporting"]

    async def handle(self, question: str, user_ctx: Dict[str, Any]) -> Dict[str, Any]:
        # TODO: route to the right tool based on question content / intent entities
        data = database.query(
            table="financial_transactions",
            company_id=user_ctx.get("company_id"),
        )
        return {
            "agent": self.name,
            "summary": "Finance agent stub response - wire up real analysis here",
            "data_preview": data[:5] if data else [],
        }
