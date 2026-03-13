import openai

from app.config import settings


def _resolve_base_url() -> str | None:
    if settings.openai_base_url:
        return settings.openai_base_url

    # Groq uses OpenAI-compatible API and gsk_ keys.
    if settings.openai_api_key.startswith("gsk_"):
        return "https://api.groq.com/openai/v1"

    return None


async def call_llm(
    user_message: str,
    system_prompt: str,
    *,
    model: str | None = None,
    temperature: float = 0.2,
) -> str:
    """Call the OpenAI API with a system and user message.
    
    Args:
        user_message: The user's message to send.
        system_prompt: The system prompt to set context.
        model: The model to use (defaults to settings.openai_model).
        temperature: Sampling temperature (0.0-1.0).
        
    Returns:
        The response text from the LLM.
        
    Raises:
        openai.APIError: If the API call fails.
    """
    client_kwargs: dict[str, str] = {"api_key": settings.openai_api_key}
    base_url = _resolve_base_url()
    if base_url:
        client_kwargs["base_url"] = base_url

    client = openai.AsyncOpenAI(**client_kwargs)
    response = await client.chat.completions.create(
        model=model or settings.openai_model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ],
        temperature=temperature,
    )
    return response.choices[0].message.content