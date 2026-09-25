# IAI NLP + LLM Module

This module adds the Natural Language Understanding layer to IAI (Industrialists AI Agent).

## Architecture

User
  ↓
NLP / LLM
  ↓
Intent + Entities
  ↓
Orchestrator
  ↓
Specialized Agent
  ↓
Tool / API
  ↓
Database or external service
  ↓
Response

## Included

- `app/nlp/schemas.py` — structured NLP output models
- `app/nlp/prompts.py` — IAI NLU system prompt
- `app/nlp/llm_client.py` — OpenAI LLM connection
- `app/nlp/processor.py` — main NLP processor
- `app/orchestrator/router.py` — maps intents to agents
- `app/api/routes/chat.py` — FastAPI chat endpoint

## Integration

This module assumes your existing IAI backend contains:

- `app.core.config.settings`
- `app.agents.sales_agent.SalesAgent`
- `app.agents.crm_agent.CRMAgent`
- `app.agents.finance_agent.FinanceAgent`
- `app.agents.email_agent.EmailAgent`

Each agent should expose an async `execute(entities=..., action=...)` method.

## Configuration

Copy `.env.example` to `.env` and add your API key.

Do NOT commit `.env` or real API keys to GitHub.

Your existing `app/main.py` should include the chat router:

```python
from app.api.routes.chat import router as chat_router

app.include_router(chat_router)
```

## Install

```bash
pip install -r requirements.txt
```

## Endpoint

```text
POST /chat/
```

Example request:

```json
{
  "message": "Show me customers who haven't responded to quotations in the last 14 days."
}
```

The NLP layer should identify the intent and entities, then the orchestrator routes the request to the appropriate agent.

## Important

The OpenAI SDK and structured-output interfaces can evolve. Verify the current OpenAI API documentation before deploying the LLM client to production.
