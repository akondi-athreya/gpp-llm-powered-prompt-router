import json
from datetime import datetime, timezone
from pathlib import Path


LOG_FILE_PATH = Path("route_log.jsonl")


def append_route_log(
    *,
    intent: str,
    confidence: float,
    user_message: str,
    final_response: str,
    routed_intent: str | None = None,
    log_file: Path | None = None,
) -> None:
    """Append a single request entry to a JSONL route log file."""
    target_file = log_file or LOG_FILE_PATH

    try:
        safe_confidence = float(confidence)
    except (TypeError, ValueError):
        safe_confidence = 0.0

    safe_confidence = max(0.0, min(1.0, safe_confidence))

    entry: dict[str, object] = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "intent": str(intent),
        "confidence": safe_confidence,
        "user_message": str(user_message),
        "final_response": str(final_response),
    }

    if routed_intent is not None:
        entry["routed_intent"] = str(routed_intent)

    try:
        with target_file.open("a", encoding="utf-8") as file:
            file.write(json.dumps(entry, ensure_ascii=True) + "\n")
    except Exception:
        # Logging must not break request handling.
        return
