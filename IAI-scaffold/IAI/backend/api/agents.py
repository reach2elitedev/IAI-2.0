"""
Agent query endpoint. This is the single entry point through which
users talk to IAI - the orchestrator decides which agent(s) handle it.
"""
from fastapi import APIRouter, Depends
from pydantic import BaseModel

from agents.orchestrator import Orchestrator
from security.permissions import get_current_user_context

router = APIRouter()
orchestrator = Orchestrator()


class AgentQuery(BaseModel):
    question: str


@router.post("/query")
async def query_agent(payload: AgentQuery, user_ctx: dict = Depends(get_current_user_context)):
    """
    Example: CEO asks "Why did production costs increase this month?"
    -> NLP intent detection -> orchestrator -> Finance + Manufacturing agents
    -> permission-filtered DB access -> synthesized response
    """
    result = await orchestrator.handle(question=payload.question, user_ctx=user_ctx)
    return result
