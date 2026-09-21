# RAE — Enterprise Multi-Agent AI Platform (Starter Build)

A working scaffold of the architecture you outlined: Frontend → Backend →
Database → AI Layer → RAG → Multi-Agent System → Security/Admin. It runs
out of the box with **zero API keys** (mock agent responses), and becomes
a real LLM-powered platform the moment you add `ANTHROPIC_API_KEY`.

**What this is:** a real, runnable foundation you build outward from —
not a finished enterprise product. Integrations (Salesforce, SAP,
Slack…), Kubernetes deployment, SSO/MFA, and a vector-embedding RAG
pipeline are the natural next layers; this scaffold is built so each of
those slots in without a rewrite.

## What's included

| Layer | Implementation |
|---|---|
| Frontend | Vanilla HTML/CSS/JS — dashboard, chat UI, agent directory, document manager, admin panel |
| Backend | Python + FastAPI — REST API, session auth |
| Database | SQLite (schema is ORM-ready — swap for PostgreSQL by changing `database.py`) |
| AI Layer | `agents/orchestrator.py` — prompt assembly + Claude API call, with offline mock fallback |
| Knowledge Base (RAG) | `rag/knowledge_base.py` — keyword-overlap retrieval over local `.txt` docs (swap for embeddings + a vector DB later) |
| AI Agents | 12 personas defined in `agents/personas.json` — CEO, Finance, Legal, HR, Sales, Marketing, Manufacturing, Procurement, Support, Compliance, Executive Assistant, Research |
| Security | Hashed+salted passwords, token sessions, role-based admin routes, audit log table |
| Admin & Analytics | `/api/dashboard/stats`, `/api/admin/users`, agent usage breakdown |

## Quick start (local, no Docker)

```bash
cd backend
pip install -r requirements.txt
uvicorn app:app --reload --port 8000
```

Open **http://localhost:8000**

Demo logins:
- `admin / admin123` (admin role — can see the Admin panel)
- `demo / demo123` (member role)

## Quick start (Docker)

```bash
cp .env.example .env      # optionally add your ANTHROPIC_API_KEY
docker compose up --build
```

## Enabling real AI responses

By default every agent replies with a clearly-labeled demo message so
you can see the full routing + RAG pipeline work without any external
calls. To get real Claude-generated responses:

```bash
export ANTHROPIC_API_KEY=sk-ant-...
uvicorn app:app --reload --port 8000
```

The dashboard's "System status" panel tells you which mode you're in.

## How a chat message flows through the system

1. `POST /api/chat` receives the message.
2. `orchestrator.route_query()` keyword-scores the message against all
   12 agent personas and picks the best match (or honors an explicit
   `agent_id` from the frontend's agent picker).
3. `knowledge_base.search()` retrieves the most relevant paragraphs from
   the local knowledge base documents.
4. `orchestrator.get_agent_response()` assembles persona system prompt +
   retrieved context + recent conversation history into one prompt and
   calls the Claude API (or returns the mock response).
5. The exchange is persisted to SQLite (`conversations`, `messages`
   tables) and an audit log entry is written.
6. The frontend renders the agent's reply with its color/icon and lists
   which knowledge base files were cited.

## Extending this toward the full architecture

- **Real RAG**: replace `knowledge_base.py`'s scoring with embeddings
  (e.g. `voyage` or `openai` embeddings) stored in `pgvector` or Chroma.
- **PostgreSQL**: `database.py`'s functions map directly onto SQLAlchemy
  models — the schema is already normalized for that migration.
- **Integrations**: add a `integrations/` package with one module per
  system (Slack, Microsoft 365, Salesforce...) that agents can call as
  tools from `orchestrator.get_agent_response()`.
- **True multi-agent collaboration**: currently one agent handles a
  turn; add an orchestration step where the CEO Agent can delegate
  sub-questions to other agents and merge their answers.
- **Infra**: the included `Dockerfile` + `docker-compose.yml` are a
  starting point for a Kubernetes deployment (add a Helm chart, health
  probes hitting `/api/health`, and horizontal pod autoscaling).
- **Compliance layer**: the `audit_log` table already captures who did
  what and when — build a reporting view on top of it for audit exports.

## Project structure

```
RAE/
├── backend/
│   ├── app.py                 FastAPI app + all REST routes
│   ├── database.py            SQLite schema + queries
│   ├── requirements.txt
│   ├── agents/
│   │   ├── personas.json      12 agent definitions
│   │   └── orchestrator.py    routing + prompt assembly + LLM call
│   ├── rag/
│   │   ├── knowledge_base.py  retrieval engine
│   │   └── documents/         sample company documents
│   └── data/                  rae.db created here at runtime
├── frontend/
│   ├── index.html
│   ├── css/style.css
│   └── js/app.js
├── Dockerfile
├── docker-compose.yml
└── .env.example
```
