from fastapi import APIRouter
from pydantic import BaseModel

from app.nlp.processor import process_user_message
from app.orchestrator.router import route_request


router = APIRouter(
    prefix="/chat",
    tags=["IAI Chat"],
)


class ChatRequest(BaseModel):
    message: str


@router.post("/")
async def chat(request: ChatRequest):
    # STEP 1 — NLP
    nlp_result = await process_user_message(request.message)

    # STEP 2 — Route to the appropriate agent
    agent_result = await route_request(nlp_result)

    return {
        "message": request.message,
        "nlp": nlp_result.model_dump(),
        "agent_result": agent_result,
    }
