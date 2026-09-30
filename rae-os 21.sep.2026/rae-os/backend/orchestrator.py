"""
AI Orchestrator — classifies the incoming request, picks a specialist agent,
pulls live business context for it, and calls Claude for the final answer.

This is the piece that makes RAE more than a single chatbot: each agent has
its own system prompt and its own view of the database.
"""
import os
import json
from sqlalchemy.orm import Session
import anthropic

from agents import sales_agent, finance_agent, hr_agent, crm_agent, general_agent

CONFIG_PATH = os.path.join(os.path.dirname(__file__), "config.json")
with open(CONFIG_PATH) as f:
    AGENT_CONFIG = json.load(f)

client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from env

AGENTS = {
    "sales": sales_agent,
    "finance": finance_agent,
    "hr": hr_agent,
    "crm": crm_agent,
    "general": general_agent,
}

# Simple keyword classifier. Swap this for an embeddings-based or LLM-based
# classifier once you have enough real traffic to justify it.
KEYWORDS = {
    "sales": ["lead", "pipeline", "conversion", "deal", "prospect", "quota"],
    "finance": ["invoice", "revenue", "cash flow", "payment", "expense", "overdue", "budget"],
    "hr": ["employee", "headcount", "hire", "department", "staff", "payroll"],
    "crm": ["customer", "churn", "retention", "account", "client relationship"],
}


def classify_intent(message: str) -> str:
    lowered = message.lower()
    scores = {agent: 0 for agent in KEYWORDS}
    for agent, words in KEYWORDS.items():
        for word in words:
            if word in lowered:
                scores[agent] += 1
    best_agent = max(scores, key=scores.get)
    return best_agent if scores[best_agent] > 0 else "general"


def run_orchestrator(message: str, history: list, db: Session) -> dict:
    agent_name = classify_intent(message)
    agent_module = AGENTS[agent_name]

    context = agent_module.get_context(db)
    system_prompt = agent_module.SYSTEM_PROMPT
    if context:
        system_prompt += f"\n\n{context}"

    messages = [{"role": m.role, "content": m.content} for m in history]
    messages.append({"role": "user", "content": message})

    response = client.messages.create(
        model=AGENT_CONFIG["model"],
        max_tokens=AGENT_CONFIG["max_tokens"],
        system=system_prompt,
        messages=messages,
    )
    reply_text = "".join(block.text for block in response.content if block.type == "text")

    return {"reply": reply_text, "agent_used": agent_name}
