"""
RAE Multi-Agent Orchestrator
-----------------------------
Responsible for:
  1. Routing a user query to the most relevant agent persona (keyword
     scoring here; swap for an embedding classifier or an LLM router
     for production).
  2. Assembling the final prompt (persona system prompt + RAG context
     + conversation history).
  3. Calling the LLM (Anthropic Claude) if ANTHROPIC_API_KEY is set,
     otherwise returning a clearly-labeled mock response so the whole
     platform is runnable out of the box with zero API keys.
"""
import os
import json
import requests

PERSONAS_PATH = os.path.join(os.path.dirname(__file__), "personas.json")

with open(PERSONAS_PATH, "r", encoding="utf-8") as f:
    _AGENTS = json.load(f)["agents"]

AGENTS_BY_ID = {a["id"]: a for a in _AGENTS}

ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
ANTHROPIC_URL = "https://api.anthropic.com/v1/messages"
ANTHROPIC_MODEL = "claude-sonnet-4-6"


def list_agents():
    return _AGENTS


def route_query(query, requested_agent_id=None):
    """Pick the best agent for a query. Explicit agent selection wins."""
    if requested_agent_id and requested_agent_id in AGENTS_BY_ID:
        return AGENTS_BY_ID[requested_agent_id]

    q = query.lower()
    scores = {}
    for agent in _AGENTS:
        score = sum(1 for kw in agent["keywords"] if kw in q)
        if score > 0:
            scores[agent["id"]] = score

    if not scores:
        return AGENTS_BY_ID["ea"]  # default fallback: Executive Assistant

    best_id = max(scores, key=scores.get)
    return AGENTS_BY_ID[best_id]


def _build_prompt(agent, query, context_snippets, history):
    context_block = ""
    if context_snippets:
        joined = "\n\n".join(
            f"[Source: {s['filename']}] {s['snippet']}" for s in context_snippets
        )
        context_block = (
            "\n\nRelevant internal knowledge base context "
            "(use only if relevant, and cite the source filename if you use it):\n"
            f"{joined}"
        )

    history_block = ""
    if history:
        lines = []
        for h in history[-6:]:
            role = "User" if h["role"] == "user" else agent["name"]
            lines.append(f"{role}: {h['content']}")
        history_block = "\n\nRecent conversation history:\n" + "\n".join(lines)

    return f"{agent['system_prompt']}{context_block}{history_block}\n\nUser: {query}"


def _mock_response(agent, query, context_snippets):
    """Deterministic offline fallback so the app works with no API key."""
    lines = [
        f"**{agent['icon']} {agent['name']} (demo mode — no ANTHROPIC_API_KEY set)**",
        "",
        f"I received your request: \"{query.strip()}\"",
        "",
        f"As the {agent['name']}, I would normally analyze this using the "
        f"{agent['department']} domain context and respond accordingly.",
    ]
    if context_snippets:
        lines.append("")
        lines.append("Relevant knowledge base matches I found:")
        for s in context_snippets:
            lines.append(f"- ({s['filename']}) {s['snippet'][:160]}...")
    lines.append("")
    lines.append(
        "To get real AI-generated responses, set the ANTHROPIC_API_KEY environment "
        "variable before starting the backend."
    )
    return "\n".join(lines)


def get_agent_response(agent, query, context_snippets=None, history=None):
    context_snippets = context_snippets or []
    history = history or []

    if not ANTHROPIC_API_KEY:
        return _mock_response(agent, query, context_snippets)

    prompt = _build_prompt(agent, query, context_snippets, history)

    try:
        resp = requests.post(
            ANTHROPIC_URL,
            headers={
                "x-api-key": ANTHROPIC_API_KEY,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
            },
            json={
                "model": ANTHROPIC_MODEL,
                "max_tokens": 1024,
                "messages": [{"role": "user", "content": prompt}],
            },
            timeout=30,
        )
        resp.raise_for_status()
        data = resp.json()
        text_parts = [b["text"] for b in data.get("content", []) if b.get("type") == "text"]
        return "\n".join(text_parts) if text_parts else "(no response text returned)"
    except Exception as exc:
        return (
            f"⚠️ Error calling the LLM API: {exc}\n\n"
            f"Falling back to demo mode:\n\n{_mock_response(agent, query, context_snippets)}"
        )
