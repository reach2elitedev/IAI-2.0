"""
Sales Agent - CRM search, lead creation, customer lookup, sales analytics.
"""
from typing import Any, Dict

from agents.base_agent import BaseAgent
from tools import crm


class SalesAgent(BaseAgent):
    name = "sales"
    tools = ["crm_search", "lead_creation", "customer_lookup", "sales_analytics", "email_generation"]

    async def handle(self, question: str, user_ctx: Dict[str, Any]) -> Dict[str, Any]:
        leads = crm.search_leads(company_id=user_ctx.get("company_id"))
        return {
            "agent": self.name,
            "summary": "Sales agent stub response - wire up real CRM logic here",
            "data_preview": leads[:5] if leads else [],
        }
