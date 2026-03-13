from typing import Literal, TypedDict

from pydantic import BaseModel, Field

IntentLabel = Literal["code", "data", "writing", "career", "unclear"]

class IntentResult(TypedDict):
    intent: IntentLabel
    confidence: float
    

class RouteLogEntry(TypedDict):
    intent: IntentLabel
    confidence: float
    user_message: str
    final_response: str


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=10000)


class ChatResponse(BaseModel):
    intent: IntentLabel
    confidence: float
    final_response: str