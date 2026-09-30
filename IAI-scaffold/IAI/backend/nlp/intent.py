"""
Intent detection: turns a raw natural-language question into a
structured intent the orchestrator can route on.

Swap this stub for a real classifier or an LLM function-calling call.
"""
from typing import Any, Dict

# Very simple keyword map as a placeholder for a real NLP/LLM classifier
TOPIC_KEYWORDS = {
    "finance": ["cost", "revenue", "expense", "invoice", "profit", "budget"],
    "sales": ["lead", "customer", "deal", "pipeline", "sales"],
    "hr": ["employee", "attendance", "leave", "hire", "recruit"],
    "operations": ["inventory", "stock", "supply", "procurement"],
    "manufacturing": ["production", "equipment", "factory", "output", "defect"],
}


def detect_intent(question: str) -> Dict[str, Any]:
    q = question.lower()
    topics = [topic for topic, keywords in TOPIC_KEYWORDS.items() if any(k in q for k in keywords)]

    return {
        "raw_question": question,
        "topics": topics,
        "entities": {},  # TODO: named entity extraction (dates, amounts, departments)
    }
