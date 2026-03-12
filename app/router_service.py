from app.config import settings
from app.llm_client import call_llm
from app.prompts import CLARIFYING_QUESTION, PERSONA_PROMPTS, normalize_intent
from app.schemas import IntentLabel, IntentResult

def _extract_manual_override(message: str) -> tuple[IntentLabel | None, str]:
    """
    Supports optional prefixes like:
    @code fix this bug
    @data what is the mean?
    """
    
    stripped = message.strip()
    
    if not stripped.startswith("@"):
        return None, message
    
    first_token, sep, rest = stripped.partition(" ")
    requested = normalize_intent(first_token[1:])
    
    if requested in {"code", "data", "writing", "career"}:
        cleaned_message = rest.strip() if sep else ""
        return requested, cleaned_message
        
    return None, message


def _effective_intent(intent_result: IntentResult) -> IntentLabel:
    raw_intent = str(intent_result.get("intent", "unclear"))
    intent = normalize_intent(raw_intent)
    
    try:
        confidence = float(intent_result.get("confidence", 0.0))
    except (TypeError, ValueError):
        confidence = 0.0
        
    if confidence < settings.confidence_threshold:
        return "unclear"
    
    return intent

