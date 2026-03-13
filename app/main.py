from fastapi import FastAPI

from app.classifier import classify_intent
from app.router_service import route_and_respond
from app.schemas import ChatRequest, ChatResponse

app = FastAPI(title="LLM Prompt Router", version="0.1.0")


@app.get("/health")
async def health():
    return {"status": "ok", "service": "llm-prompt-router"}


@app.post("/chat", response_model=ChatResponse)
async def chat(payload: ChatRequest) -> ChatResponse:
    intent_result = await classify_intent(payload.message)
    final_response = await route_and_respond(payload.message, intent_result)

    return ChatResponse(
        intent=intent_result["intent"],
        confidence=float(intent_result["confidence"]),
        final_response=final_response,
    )