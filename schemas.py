from typing import Any, Dict, Optional
from pydantic import BaseModel, Field


class IntentResult(BaseModel):
    intent: str
    confidence: float = Field(ge=0, le=1)
    entities: Dict[str, Any] = {}
    action: Optional[str] = None
    requires_confirmation: bool = False


class NLPResponse(BaseModel):
    original_text: str
    intent: str
    confidence: float
    entities: Dict[str, Any]
    action: Optional[str]
    requires_confirmation: bool
