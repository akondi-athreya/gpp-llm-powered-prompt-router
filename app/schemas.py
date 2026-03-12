from typing import Literal, TypedDict

IntentLabel = Literal["code", "data", "writing", "career", "unclear"]

class IntentResult(TypedDict):
    intent: IntentLabel
    confidence: float
    

class RouteLogEntry(TypedDict):
    intent: IntentLabel
    confidence: float
    user_message: str
    final_response: str