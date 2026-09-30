# RAE — Executive AI OS (starter build)

A working scaffold of the architecture from our earlier design: FastAPI backend
with an AI orchestrator that routes questions to specialist agents (Sales,
Finance, HR, CRM), backed by a real database, JWT auth, RBAC, audit logging,
and a workflow/automation engine — plus an executive dashboard frontend.

This has been syntax-checked and run end-to-end (login → analytics → agent
routing) during development. It's a foundation to build on, not a finished
product — see "What's stubbed" and "Suggested next features" below.

## Structure

```
backend/
  main.py              FastAPI app entrypoint
  database.py           SQLAlchemy engine/session (SQLite by default, swap in Postgres)
  models.py              All tables: users, customers, leads, employees, invoices,
                          documents, conversations, workflows, audit logs
  schemas.py             Pydantic request/response models
  security.py / auth.py / permissions.py   JWT auth + RBAC
  audit.py                Audit logging helper
  orchestrator.py         Classifies each question, picks an agent, calls Claude
  agents/                 sales_agent.py, finance_agent.py, hr_agent.py, crm_agent.py,
                          general_agent.py — each with its own system prompt + live
                          database context
  routers/                auth, analytics, workflows, chat (orchestrator) endpoints
  config.json             Agent roster, model name, quick prompts
  init_db.py              Creates tables + seeds demo data
  requirements.txt

frontend/
  index.html / style.css / script.js   Executive dashboard: login, KPI strip,
                                        agent rail, orchestrated chat
  config.json             Copy of backend config so the UI can render agent labels
```

## Run it

**Backend:**
```bash
cd backend
pip install -r requirements.txt
cp .env.example .env     # then fill in JWT_SECRET_KEY and ANTHROPIC_API_KEY
python init_db.py        # creates tables + seeds demo data (admin@demo.com / admin123)
python -m uvicorn main:app --reload --port 8000
```

By default `DATABASE_URL` isn't required for local dev — `database.py` falls
back to a local SQLite file if it's unset, so you can try the whole thing
before standing up Postgres. Set `DATABASE_URL` in `.env` to a real Postgres
URL when you're ready (see `.env.example`).

**Frontend:**
Just open `frontend/index.html` in a browser (or serve it: `python -m http.server 8080`
from inside `frontend/`). Log in with `admin@demo.com` / `admin123`.

## How the orchestrator works

1. A message comes in via `/orchestrator/chat`.
2. `orchestrator.py` classifies it (keyword-based right now — see next features)
   into `sales`, `finance`, `hr`, `crm`, or `general`.
3. The matching agent module pulls live context from the database (e.g. the
   CRM agent computes churn risk from the `customers` table).
4. That context is appended to the agent's system prompt and sent to Claude.
5. The conversation, agent used, and action are all logged (`conversations`,
   `messages`, `audit_logs` tables).

## What's stubbed (intentionally)

- **Integrations** (`workflow_router.execute_action`): `send_email`,
  `create_task`, and `notification` actions return placeholder results. Wire
  them to real SMTP/CRM/Slack calls when you're ready.
- **Classifier**: keyword-based. Fine for a demo, but swap for embeddings or
  an LLM-based router once you have real traffic patterns to tune against.
- **Multi-tenant isolation**: the `organization_id` columns exist on every
  table, but queries don't yet filter by org — fine for a single-tenant
  deployment, required before onboarding a second customer.

## Suggested next features

**Make the AI actually more capable**
- **RAG / document intelligence** — PDF upload → text extraction → chunking →
  embeddings → pgvector search, so agents can cite your actual contracts and
  policies instead of only structured DB rows.
- **Tool-calling agents** — let agents call the analytics/workflow endpoints
  themselves (via Claude's tool use) instead of you pre-fetching context, so
  RAE can chain multi-step requests like "find contracts expiring in 90 days
  and schedule renewal meetings."
- **Agent memory** — persist per-user or per-org preferences and past
  decisions so RAE gets better at your business over time.

**Trust and governance** (important before anything touches real money or customers)
- **Approval workflow** — for high-risk actions (send external email, delete
  records, financial transactions), require human sign-off before execution,
  as flagged in the original design notes.
- **Source citations** — when an agent answer is based on retrieved documents,
  show which document and section it came from.
- **Per-user AI usage/cost tracking** — meter tokens per user/org, useful for
  both billing and abuse prevention.

**Experience**
- **Streaming responses** — swap the chat call to Claude's streaming API and
  push tokens over WebSocket so replies appear incrementally instead of after
  a full round trip.
- **Voice interface** — speech-to-text in, RAE reasoning, text-to-speech out,
  for a true "executive assistant" feel.
- **Daily executive briefing** — a scheduled job (Celery/cron) that runs the
  general agent every morning and emails/Slacks a summary.

**Scale**
- **Multi-tenant SaaS layer** — subscription tiers, per-org usage limits,
  billing (Stripe), proper org-scoped queries everywhere.
- **Real integrations** — Gmail/Outlook, Google/Microsoft Calendar, Slack,
  WhatsApp Business API, and a real CRM (HubSpot/Salesforce) behind the
  `Integration` interface already stubbed in the workflow engine.
- **Observability** — structured logging, request tracing, and alerting so
  you know when an agent is failing or hallucinating in production.

Pick whichever of these maps to what you actually need next — happy to build
any of them out in full (I already did the RAG/document intelligence pattern
in the original design notes; that's a natural next module if documents
matter most to your use case).
