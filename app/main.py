from fastapi import FastAPI

app = FastAPI(title="LLM Prompt Router", version="0.1.0")


@app.get("/health")
async def health():
    return {"status": "ok", "service": "llm-prompt-router"}