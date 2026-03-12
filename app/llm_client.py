async def call_llm(
    user_message: str,
    system_prompt: str,
    *,
    model: str | Node = Node,
    temperature: float = 0.2,
) -> str:
    """Call the LLM with the given system prompt and user message."""
    if isinstance(model, str):
        model = Node(model)
    response = await model.acall(
        system=system_prompt,
        user=user_mesage,
        temperature=temperature,
    )
    return response.strip()