"""
RAE — Enterprise Multi-Agent AI Platform
==========================================
Main FastAPI application.

Run with:
    pip install -r requirements.txt
    uvicorn app:app --reload --port 8000

Then open http://localhost:8000 in your browser.
Default logins: admin/admin123  or  demo/demo123
"""
import os
from typing import Optional, List

from fastapi import FastAPI, HTTPException, Header, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

import database as db
from agents import orchestrator
from rag import knowledge_base as kb

FRONTEND_DIR = os.path.join(os.path.dirname(__file__), "..", "frontend")

app = FastAPI(title="RAE - Enterprise Multi-Agent AI Platform")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

db.init_db()


# ---------- Auth dependency ----------
def get_current_user(authorization: Optional[str] = Header(None)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid token")
    token = authorization.split(" ", 1)[1]
    user = db.get_user_by_token(token)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid or expired session")
    return user


def require_admin(user=Depends(get_current_user)):
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Admin privileges required")
    return user


# ---------- Schemas ----------
class LoginRequest(BaseModel):
    username: str
    password: str


class RegisterRequest(BaseModel):
    username: str
    password: str
    department: Optional[str] = None


class ChatRequest(BaseModel):
    message: str
    agent_id: Optional[str] = None
    conversation_id: Optional[str] = None


class DocumentUpload(BaseModel):
    filename: str
    content: str
    category: Optional[str] = "General"


# ---------- Auth routes ----------
@app.post("/api/auth/login")
def login(req: LoginRequest):
    user = db.verify_user(req.username, req.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid username or password")
    token = db.create_session(user["id"])
    db.log_audit(user["id"], "login")
    return {
        "token": token,
        "user": {
            "id": user["id"],
            "username": user["username"],
            "role": user["role"],
            "department": user["department"],
        },
    }


@app.post("/api/auth/register")
def register(req: RegisterRequest):
    uid = db.create_user(req.username, req.password, role="member", department=req.department)
    if not uid:
        raise HTTPException(status_code=400, detail="Username already exists")
    token = db.create_session(uid)
    return {"token": token, "user": {"id": uid, "username": req.username, "role": "member"}}


# ---------- Agent routes ----------
@app.get("/api/agents")
def get_agents():
    return {"agents": orchestrator.list_agents()}


# ---------- Chat / orchestration route ----------
@app.post("/api/chat")
def chat(req: ChatRequest, user=Depends(get_current_user)):
    agent = orchestrator.route_query(req.message, req.agent_id)

    conversation_id = req.conversation_id
    if not conversation_id:
        title = req.message[:60]
        conversation_id = db.create_conversation(user["id"], agent["id"], title)

    history = db.get_messages(conversation_id)
    context_snippets = kb.search(req.message, top_k=3)

    db.add_message(conversation_id, "user", req.message)

    answer = orchestrator.get_agent_response(
        agent, req.message, context_snippets=context_snippets, history=history
    )

    sources_str = ",".join(s["filename"] for s in context_snippets) if context_snippets else None
    db.add_message(conversation_id, "assistant", answer, agent_id=agent["id"], sources=sources_str)
    db.log_audit(user["id"], "chat", f"agent={agent['id']}")

    return {
        "conversation_id": conversation_id,
        "agent": {"id": agent["id"], "name": agent["name"], "icon": agent["icon"], "color": agent["color"]},
        "answer": answer,
        "sources": context_snippets,
    }


@app.get("/api/conversations")
def conversations(user=Depends(get_current_user)):
    return {"conversations": db.get_conversations(user["id"])}


@app.get("/api/conversations/{conversation_id}/messages")
def conversation_messages(conversation_id: str, user=Depends(get_current_user)):
    return {"messages": db.get_messages(conversation_id)}


# ---------- Knowledge base / document routes ----------
@app.get("/api/documents")
def get_documents(user=Depends(get_current_user)):
    return {"documents": kb.list_documents(), "log": db.list_documents()}


@app.post("/api/documents/upload")
def upload_document(doc: DocumentUpload, user=Depends(get_current_user)):
    safe_name = kb.add_document(doc.filename, doc.content)
    db.log_document(safe_name, doc.category, user["username"])
    db.log_audit(user["id"], "document_upload", safe_name)
    return {"filename": safe_name, "status": "indexed"}


# ---------- Dashboard / analytics ----------
@app.get("/api/dashboard/stats")
def dashboard_stats(user=Depends(get_current_user)):
    stats = db.get_stats()
    stats["agents_available"] = len(orchestrator.list_agents())
    return stats


# ---------- Admin ----------
@app.get("/api/admin/users")
def admin_users(user=Depends(require_admin)):
    return {"users": db.list_users()}


@app.get("/api/health")
def health():
    return {"status": "ok", "llm_configured": bool(orchestrator.ANTHROPIC_API_KEY)}


# ---------- Frontend static hosting ----------
app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")


@app.get("/")
def serve_index():
    return FileResponse(os.path.join(FRONTEND_DIR, "index.html"))
