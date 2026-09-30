"""
Conversation context manager - keeps short-term memory of a user's
session so follow-up questions ("what about last month?") resolve correctly.
"""
from typing import Any, Dict, List

# In-memory placeholder; replace with Redis or a DB-backed session store
_SESSION_STORE: Dict[str, List[Dict[str, Any]]] = {}


def get_context(session_id: str) -> List[Dict[str, Any]]:
    return _SESSION_STORE.get(session_id, [])


def append_context(session_id: str, question: str, response: Dict[str, Any]) -> None:
    _SESSION_STORE.setdefault(session_id, []).append(
        {"question": question, "response": response}
    )
