from app.nlp.llm_client import analyze_language
from app.nlp.prompts import SYSTEM_PROMPT
from app.nlp.schemas import NLPResponse


async def process_user_message(message: str) -> NLPResponse:
    result = await analyze_language(
        user_text=message,
        system_prompt=SYSTEM_PROMPT,
    )

    return NLPResponse(
        original_text=message,
        intent=result.intent,
        confidence=result.confidence,
        entities=result.entities,
        action=result.action,
        requires_confirmation=result.requires_confirmation,
    )
