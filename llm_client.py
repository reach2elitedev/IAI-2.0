from openai import AsyncOpenAI
from app.core.config import settings

client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)


async def analyze_language(user_text: str, system_prompt: str):
    """
    Send a user message to the LLM and request structured NLP output.

    Note:
    The exact OpenAI SDK structured-output API can change over time.
    Verify this call against the current OpenAI API documentation
    before production deployment.
    """
    response = await client.responses.parse(
        model=settings.OPENAI_MODEL,
        input=[
            {
                "role": "system",
                "content": system_prompt,
            },
            {
                "role": "user",
                "content": user_text,
            },
        ],
        text_format={
            "type": "json_schema",
            "name": "intent_result",
            "schema": {
                "type": "object",
                "properties": {
                    "intent": {"type": "string"},
                    "confidence": {"type": "number"},
                    "entities": {"type": "object"},
                    "action": {"type": ["string", "null"]},
                    "requires_confirmation": {"type": "boolean"},
                },
                "required": [
                    "intent",
                    "confidence",
                    "entities",
                    "action",
                    "requires_confirmation",
                ],
                "additionalProperties": False,
            },
        },
    )

    return response.output_parsed
