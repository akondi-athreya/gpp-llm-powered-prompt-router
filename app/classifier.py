import json

from app.config import settings
from app.llm_client import call_llm
from app.prompts import CLASSIFIER_SYSTEM_PROMPT, normalize_intent
from app.schemas import IntentResult

def _fallback_intent() -> IntentResult:
    return {"intent": "unclear", "confidence": 0.0}

async def classify_intent(message: str) -> IntentResult:
    """
    Classify user intent using a lightweight LLM call.

    Rules:
    - Must return {"intent": <label>, "confidence": <float>}
    - If parsing or validation fails, return unclear/0.0
    """
    
    try:
        raw_response = await call_llm(
            user_message=message,
            system_prompt=CLASSIFIER_SYSTEM_PROMPT,
            model=settings.classifier_model,
            temperature=0.0,  # Deterministic output for classification
        )
        
        parsed = json.loads(raw_response)
        
        if not isinstance(parsed, dict):
            return _fallback_intent()
        
        if "intent" not in parsed or "confidence" not in parsed:
            return _fallback_intent()
        
        raw_intent = str(parsed["intent"])
        intent = normalize_intent(raw_intent)
        
        if intent == "unclear" and raw_intent.strip().lower() != "unclear":
            return _fallback_intent()
        
        confidence = float(parsed["confidence"])
        confidence = max(0.0, min(1.0, confidence))
        
        return {"intent": intent, "confidence": confidence}
    
    except (json.JSONDecodeError, KeyError, TypeError, ValueError): 
        return _fallback_intent()
    except Exception:
        return _fallback_intent()