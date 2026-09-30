"""
Entity extraction: pull structured values (dates, amounts, department
names, employee names) out of a user's question.
"""
from typing import Any, Dict


def extract_entities(question: str) -> Dict[str, Any]:
    # TODO: implement with spaCy, regex rules, or an LLM extraction call
    return {
        "dates": [],
        "amounts": [],
        "departments": [],
        "people": [],
    }
