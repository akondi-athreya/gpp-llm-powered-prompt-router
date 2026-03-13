import json
from unittest.mock import AsyncMock, patch

import pytest

from app.classifier import classify_intent
from app.prompts import CLARIFYING_QUESTION, PERSONA_PROMPTS
from app.router_service import route_and_respond

SAMPLE_MESSAGES = [
    ("how do i sort a list of objects in python?", "code", 0.95, False),
    ("explain this sql query for me", "code", 0.89, False),
    ("This paragraph sounds awkward, can you help me fix it?", "writing", 0.94, False),
    ("I'm preparing for a job interview, any tips?", "career", 0.92, False),
    ("what's the average of these numbers: 12, 45, 23, 67, 34", "data", 0.97, False),
    ("Help me make this better.", "unclear", 0.41, True),
    (
        "I need to write a function that takes a user id and returns their profile, but also i need help with my resume.",
        "unclear",
        0.45,
        True,
    ),
    ("hey", "unclear", 0.10, True),
    ("Can you write me a poem about clouds?", "unclear", 0.62, True),
    ("Rewrite this sentence to be more professional.", "writing", 0.90, False),
    ("I'm not sure what to do with my career.", "career", 0.91, False),
    ("what is a pivot table", "data", 0.88, False),
    ("fxi thsi bug pls: for i in range(10) print(i)", "code", 0.93, False),
    ("How do I structure a cover letter?", "career", 0.87, False),
    ("My boss says my writing is too verbose.", "writing", 0.92, False),
]


def _intent_from_system_prompt(system_prompt: str) -> str:
    for intent, prompt in PERSONA_PROMPTS.items():
        if prompt == system_prompt:
            return intent
    return "unknown"


@pytest.mark.asyncio
@pytest.mark.parametrize("message,expected_intent,confidence,expect_clarification", SAMPLE_MESSAGES)
async def test_required_sample_messages_are_handled(
    message: str,
    expected_intent: str,
    confidence: float,
    expect_clarification: bool,
):
    classifier_output = json.dumps({"intent": expected_intent, "confidence": confidence})

    async def fake_generation_call(*, user_message: str, system_prompt: str, model: str | None = None, temperature: float = 0.3) -> str:
        del user_message, model, temperature
        return f"generated:{_intent_from_system_prompt(system_prompt)}"

    with patch("app.classifier.call_llm", new=AsyncMock(return_value=classifier_output)), patch(
        "app.router_service.call_llm",
        new=AsyncMock(side_effect=fake_generation_call),
    ) as mock_generation, patch("app.router_service.append_route_log") as mock_log:
        intent_result = await classify_intent(message)
        final_response = await route_and_respond(message, intent_result)

        assert intent_result["intent"] == expected_intent
        assert intent_result["confidence"] == confidence

        if expect_clarification:
            assert final_response == CLARIFYING_QUESTION
            mock_generation.assert_not_awaited()
        else:
            assert final_response == f"generated:{expected_intent}"
            mock_generation.assert_awaited_once()

        mock_log.assert_called_once()
        log_kwargs = mock_log.call_args.kwargs
        for key in ("intent", "confidence", "user_message", "final_response"):
            assert key in log_kwargs
