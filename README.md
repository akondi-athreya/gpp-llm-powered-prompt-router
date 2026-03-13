# LLM Powered Prompt Router

A production-style FastAPI service that routes user requests to specialized AI personas by intent.

## Table of Contents

- Overview
- Architecture
- Routing Strategy
- API Reference
- Configuration
- Quick Start
- Docker
- Logging and Observability
- Testing
- Requirement Traceability
- Submission Demo
- Troubleshooting
- Security

## Overview

This project implements a two-stage pattern used in real AI systems:

1. Classification stage: detect intent with a compact prompt and structured JSON output.
2. Generation stage: route to an expert persona prompt and produce a focused final response.

Why this design:

- Better quality than a monolithic prompt.
- Lower cost for intent detection.
- Clear observability through routing logs.
- Extensible architecture for new personas.


### Sequence View

```mermaid
sequenceDiagram
		participant U as User
		participant API as FastAPI /chat
		participant CLS as classify_intent
		participant RTR as route_and_respond
		participant LLM as LLM Provider
		participant LOG as JSONL Logger

		U->>API: POST /chat { message }
		API->>CLS: classify_intent(message)
		CLS->>LLM: classifier prompt
		LLM-->>CLS: { intent, confidence }
		CLS-->>API: intent_result
		API->>RTR: route_and_respond(message, intent_result)
		RTR->>LLM: persona prompt + message (if not unclear)
		LLM-->>RTR: final_response
		RTR->>LOG: append JSON line
		RTR-->>API: final_response
		API-->>U: { intent, confidence, final_response }
```

## Routing Strategy

### Supported Intents

| Intent | Purpose | Routed Behavior |
| --- | --- | --- |
| code | Programming, debugging, implementation help | Uses Code Expert prompt |
| data | Analysis, statistics, trends, visualization suggestions | Uses Data Analyst prompt |
| writing | Feedback on user-provided text quality | Uses Writing Coach prompt |
| career | Practical career planning advice | Uses Career Advisor prompt |
| unclear | Ambiguous, mixed-intent, unsupported requests | Returns clarifying question |

### Intelligent Guards

| Guard | Behavior |
| --- | --- |
| Malformed classifier output | Fallback to `{"intent":"unclear","confidence":0.0}` |
| Confidence threshold | If `confidence < CONFIDENCE_THRESHOLD`, route as unclear |
| Manual override | Prefix `@code`, `@data`, `@writing`, `@career` bypasses classifier route |

## API Reference

Base URL: `http://127.0.0.1:8000`

| Method | Path | Description | Success |
| --- | --- | --- | --- |
| GET | `/health` | Service health check | 200 |
| POST | `/chat` | Classify, route, generate response | 200 |

### POST /chat

Request body:

```json
{
	"message": "how do i sort a list of objects in python?"
}
```

Response body:

```json
{
	"intent": "code",
	"confidence": 0.92,
	"final_response": "..."
}
```

Validation behavior:

- Empty message returns HTTP 422.

## Configuration

Create `.env` in project root:

```env
OPENAI_API_KEY=your_api_key_here
OPENAI_BASE_URL=
OPENAI_MODEL=gpt-4o-mini
CLASSIFIER_MODEL=gpt-4o-mini
CONFIDENCE_THRESHOLD=0.7
```

*but for this project, i have used groq api key in place of OPENAI_API_KEY*

### Environment Variables

| Variable | Required | Default | Description |
| --- | --- | --- | --- |
| OPENAI_API_KEY | Yes | `sk-test-key-not-for-production` | Provider API key |
| OPENAI_BASE_URL | No | empty | Custom OpenAI-compatible endpoint |
| OPENAI_MODEL | No | `gpt-4o-mini` | Generation model |
| CLASSIFIER_MODEL | No | `gpt-4o-mini` | Classification model |
| CONFIDENCE_THRESHOLD | No | `0.7` | Fallback threshold for unclear routing |

Provider notes:

- OpenAI key (`sk-...`): keep `OPENAI_BASE_URL` empty.
- OpenAI-compatible providers: set `OPENAI_BASE_URL` to provider endpoint.
- For Groq-style keys (`gsk_...`), client can infer `https://api.groq.com/openai/v1` if base URL is not set.

## Quick Start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Health check:

```bash
curl -s http://127.0.0.1:8000/health
```

## Docker

Build and run with Docker:

```bash
docker build -t llm-prompt-router .
docker run --rm --env-file .env -p 8000:8000 llm-prompt-router
```

Run with Docker Compose:

```bash
docker compose up --build
```

Container notes:

- The app listens on port `8000` inside the container.
- Pass environment variables with `--env-file .env` or `docker compose`.
- `route_log.jsonl` is stored inside the container filesystem unless you add a volume.

## Logging and Observability

Log file: `route_log.jsonl`

Each request appends exactly one JSON object line. Required keys:

- `intent`
- `confidence`
- `user_message`
- `final_response`

Additional keys include `timestamp` and `routed_intent`.

Example line:

```json
{"timestamp":"...","intent":"code","confidence":0.95,"user_message":"...","final_response":"...","routed_intent":"code"}
```

## Testing

Run full suite:

```bash
.venv/bin/python -m pytest -q
```

### Test Matrix

| Test File | What It Verifies |
| --- | --- |
| `tests/test_prompts.py` | Persona prompt setup and classifier prompt constraints |
| `tests/test_llm_client.py` | LLM client behavior, base URL inference/override |
| `tests/test_classifier.py` | JSON parsing, malformed input fallback, confidence clamp |
| `tests/test_router_service.py` | Routing logic, unclear path, manual override, error fallback |
| `tests/test_logger.py` | JSONL append validity and required fields |
| `tests/test_logging_integration.py` | Routing path actually writes JSONL log lines |
| `tests/test_api.py` | Endpoint orchestration and request validation |
| `tests/test_sample_messages.py` | Required 15 assignment messages |

## Requirement Traceability

| Requirement | Implementation | Verification |
| --- | --- | --- |
| 4+ expert system prompts in config | `app/prompts.py` persona dictionary | `tests/test_prompts.py` |
| `classify_intent` calls LLM and returns JSON structure | `app/classifier.py` | `tests/test_classifier.py` |
| `route_and_respond` selects prompt and does second call | `app/router_service.py` | `tests/test_router_service.py` |
| `unclear` must ask clarifying question | `app/router_service.py` + `CLARIFYING_QUESTION` | `tests/test_router_service.py` |
| All requests logged to `route_log.jsonl` with required keys | `app/logger.py` + router integration | `tests/test_logger.py`, `tests/test_logging_integration.py` |
| Malformed classifier response handled safely | Fallback in `app/classifier.py` | `tests/test_classifier.py` |

## Submission Demo

Use these commands to generate report evidence:

```bash
curl -s -w "\nHTTP_STATUS:%{http_code}\n" http://127.0.0.1:8000/health

curl -s -w "\nHTTP_STATUS:%{http_code}\n" http://127.0.0.1:8000/chat \
	-H "Content-Type: application/json" \
	-d '{"message":"how do i sort a list of objects in python?"}'

curl -s -w "\nHTTP_STATUS:%{http_code}\n" http://127.0.0.1:8000/chat \
	-H "Content-Type: application/json" \
	-d '{"message":"what is the average of these numbers: 12, 45, 23, 67, 34"}'

curl -s -w "\nHTTP_STATUS:%{http_code}\n" http://127.0.0.1:8000/chat \
	-H "Content-Type: application/json" \
	-d '{"message":"hey"}'

curl -s -w "\nHTTP_STATUS:%{http_code}\n" http://127.0.0.1:8000/chat \
	-H "Content-Type: application/json" \
	-d '{"message":""}'
```

## Troubleshooting

| Symptom | Likely Cause | Fix |
| --- | --- | --- |
| 401 auth error | Invalid key/base URL/model mismatch | Verify `OPENAI_API_KEY`, `OPENAI_BASE_URL`, model names |
| Port 8000 in use | Existing process already running | Use `--port 8001` or stop old process |
| Too many unclear routes | Threshold too high or ambiguous input | Lower `CONFIDENCE_THRESHOLD`, use manual override |
| Provider call fails | Wrong provider endpoint | Set `OPENAI_BASE_URL` for your provider |

## Security

- `.env` is git-ignored. Never commit API keys.
- `route_log.jsonl` is git-ignored to avoid committing generated model output.
- Treat logs as sensitive if user messages may contain private content.
