"""
Orchestrator: routes a user's question to the correct agent(s),
merges their outputs, and returns a single response.

Flow:
  question -> NLP intent detection -> agent selection -> agent(s) execute
  with tools -> permission-filtered data -> merged response
"""
from typing import Any, Dict, List

from nlp.intent import detect_intent
from security.permissions import filter_by_permission
from security.audit import log_action

from agents.finance_agent import FinanceAgent
from agents.sales_agent import SalesAgent
from agents.hr_agent import HRAgent
from agents.operations_agent import OperationsAgent
from agents.manufacturing_agent import ManufacturingAgent


class Orchestrator:
    def __init__(self):
        self.agents = {
            "finance": FinanceAgent(),
            "sales": SalesAgent(),
            "hr": HRAgent(),
            "operations": OperationsAgent(),
            "manufacturing": ManufacturingAgent(),
        }

    def _select_agents(self, intent: Dict[str, Any]) -> List[str]:
        """Map a detected intent to one or more agent names."""
        # TODO: replace with a real classifier / LLM function-calling routing step
        topics = intent.get("topics", [])
        selected = [name for name in self.agents if name in topics]
        return selected or ["finance"]  # fallback default

    async def handle(self, question: str, user_ctx: Dict[str, Any]) -> Dict[str, Any]:
        intent = detect_intent(question)
        selected_agent_names = self._select_agents(intent)

        responses = {}
        for name in selected_agent_names:
            agent = self.agents[name]

            # Permission check happens before the agent ever touches data
            if not filter_by_permission(user_ctx, agent_name=name):
                responses[name] = {"error": "Not authorized for this data"}
                continue

            responses[name] = await agent.handle(question=question, user_ctx=user_ctx)

        log_action(
            user=user_ctx.get("user_id"),
            action="agent_query",
            agents=selected_agent_names,
            question=question,
        )

        return {
            "question": question,
            "agents_used": selected_agent_names,
            "results": responses,
        }
