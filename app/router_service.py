from app.config import settings
from app.llm_client import call_llm
from app.logger import append_route_log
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

    # Only allow explicit expert personas as overrides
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

    # Optional stretch goal: confidence threshold fallback
    if confidence < settings.confidence_threshold:
        return "unclear"

    return intent


def _parse_classification(intent_result: IntentResult) -> tuple[IntentLabel, float]:
    raw_intent = str(intent_result.get("intent", "unclear"))
    intent = normalize_intent(raw_intent)

    try:
        confidence = float(intent_result.get("confidence", 0.0))
    except (TypeError, ValueError):
        confidence = 0.0

    confidence = max(0.0, min(1.0, confidence))
    return intent, confidence


async def route_and_respond(message: str, intent_result: IntentResult) -> str:
    classified_intent, classified_confidence = _parse_classification(intent_result)
    override_intent, cleaned_message = _extract_manual_override(message)

    if override_intent is not None:
        if not cleaned_message:
            final_intent: IntentLabel = "unclear"
            final_response = CLARIFYING_QUESTION
            append_route_log(
                intent=classified_intent,
                confidence=classified_confidence,
                user_message=message,
                final_response=final_response,
                routed_intent=final_intent,
            )
            return final_response
        final_intent = override_intent
        user_message = cleaned_message
    else:
        final_intent = _effective_intent(intent_result)
        user_message = message

    if final_intent == "unclear":
        final_response = CLARIFYING_QUESTION
        append_route_log(
            intent=classified_intent,
            confidence=classified_confidence,
            user_message=message,
            final_response=final_response,
            routed_intent=final_intent,
        )
        return final_response

    system_prompt = PERSONA_PROMPTS[final_intent]

    try:
        final_response = await call_llm(
            user_message=user_message,
            system_prompt=system_prompt,
            model=settings.openai_model,
            temperature=0.3,
        )
    except Exception:
        # Safe fallback: still guide the user rather than crashing.
        final_response = "Could you share a bit more detail so I can give a precise answer?"

    append_route_log(
        intent=classified_intent,
        confidence=classified_confidence,
        user_message=message,
        final_response=final_response,
        routed_intent=final_intent,
    )
    return final_response