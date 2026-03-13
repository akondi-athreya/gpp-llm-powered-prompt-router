# LLM Powered Prompt Router

This project implements intent-based prompt routing using a two-step flow:

1. Classify user intent with a lightweight LLM call.
2. Route to a specialized persona prompt and generate a focused response.

Supported intents:

- code
- data
- writing
- career
- unclear

## Architecture

- app/prompts.py: classifier prompt + persona prompts.
- app/classifier.py: classify_intent(message) with JSON parsing and safe fallback.
- app/router_service.py: route_and_respond(message, intent_result).
- app/logger.py: append-only JSONL route logging.
- app/main.py: FastAPI endpoints.

## API

Health check:

```bash
curl -s http://127.0.0.1:8000/health
```

Chat route:

```bash
curl -s http://127.0.0.1:8000/chat \
	-H "Content-Type: application/json" \
	-d '{"message":"how do i sort a list of objects in python?"}'
```

Example response shape:

```json
{
	"intent": "code",
	"confidence": 0.92,
	"final_response": "..."
}
```

## Run

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Environment file (.env):

```env
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_BASE_URL=
OPENAI_MODEL=gpt-4o-mini
CLASSIFIER_MODEL=gpt-4o-mini
CONFIDENCE_THRESHOLD=0.7
```

Provider notes:

- For OpenAI keys, keep OPENAI_BASE_URL empty.
- For OpenAI-compatible providers (for example Groq), set OPENAI_BASE_URL to the provider endpoint and choose a model available on that provider.

## Logging

Each request appends one JSON line in route_log.jsonl with at least:

- intent
- confidence
- user_message
- final_response

## Testing

Run all tests:

```bash
.venv/bin/python -m pytest -q
```

The suite includes:

- Unit tests for classifier JSON parsing and fallback behavior.
- Unit tests for routing and unclear handling.
- Logger tests for JSONL append behavior.
- API endpoint tests.
- A 15-message sample test set from the assignment prompt.
