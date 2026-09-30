import anthropic
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from auth import get_current_user
from audit import create_audit_log
from models import Conversation, Message
from schemas import ChatRequest, ChatResponse
from orchestrator import run_orchestrator

router = APIRouter(prefix="/orchestrator", tags=["AI Orchestrator"])


@router.post("/chat", response_model=ChatResponse)
def chat(payload: ChatRequest, db: Session = Depends(get_db), user=Depends(get_current_user)):
    try:
        result = run_orchestrator(payload.message, payload.history, db)
    except anthropic.AuthenticationError:
        raise HTTPException(status_code=502, detail="Anthropic API key is missing or invalid.")
    except anthropic.APIError as e:
        raise HTTPException(status_code=502, detail=f"Anthropic API error: {str(e)}")

    conversation = Conversation(user_id=user["id"], agent_used=result["agent_used"])
    db.add(conversation)
    db.commit()
    db.refresh(conversation)

    db.add(Message(conversation_id=conversation.id, role="user", content=payload.message))
    db.add(Message(conversation_id=conversation.id, role="assistant", content=result["reply"]))
    db.commit()

    create_audit_log(db, user["id"], "AI_CHAT", f"agent:{result['agent_used']}")

    return ChatResponse(reply=result["reply"], agent_used=result["agent_used"])
