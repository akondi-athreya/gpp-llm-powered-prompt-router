from unittest.mock import AsyncMock, patch

import pytest

from app.prompts import CLARIFYING_QUESTION, PERSONA_PROMPTS
from app.router_service import route_and_respond


@pytest.mark.asyncio
async def test_route_code_intent_calls_llm_with_code_prompt():
    with patch("app.router_service.call_llm", new=AsyncMock(return_value="code answer")) as mock_call, patch(
        "app.router_service.append_route_log"
    ) as mock_log:
        result = await route_and_respond(
            "how do i sort a list in python?",
            {"intent": "code", "confidence": 0.95},
        )

        assert result == "code answer"
        mock_call.assert_awaited_once()
        kwargs = mock_call.await_args.kwargs
        assert kwargs["system_prompt"] == PERSONA_PROMPTS["code"]
        mock_log.assert_called_once()
        log_kwargs = mock_log.call_args.kwargs
        assert log_kwargs["intent"] == "code"
        assert log_kwargs["confidence"] == 0.95
        assert log_kwargs["user_message"] == "how do i sort a list in python?"
        assert log_kwargs["final_response"] == "code answer"


@pytest.mark.asyncio
async def test_unclear_intent_returns_clarifying_question():
    with patch("app.router_service.call_llm", new=AsyncMock(return_value="should not be used")) as mock_call, patch(
        "app.router_service.append_route_log"
    ) as mock_log:
        result = await route_and_respond(
            "help me make this better",
            {"intent": "unclear", "confidence": 0.2},
        )

        assert result == CLARIFYING_QUESTION
        mock_call.assert_not_awaited()
        mock_log.assert_called_once()


@pytest.mark.asyncio
async def test_low_confidence_forces_unclear():
    with patch("app.router_service.call_llm", new=AsyncMock(return_value="should not be used")) as mock_call, patch(
        "app.router_service.append_route_log"
    ) as mock_log:
        result = await route_and_respond(
            "sort list quickly",
            {"intent": "code", "confidence": 0.3},
        )

        assert result == CLARIFYING_QUESTION
        mock_call.assert_not_awaited()
        mock_log.assert_called_once()
        log_kwargs = mock_log.call_args.kwargs
        assert log_kwargs["intent"] == "code"
        assert log_kwargs["confidence"] == 0.3


@pytest.mark.asyncio
async def test_manual_override_routes_directly():
    with patch("app.router_service.call_llm", new=AsyncMock(return_value="data answer")) as mock_call, patch(
        "app.router_service.append_route_log"
    ) as mock_log:
        result = await route_and_respond(
            "@data what is average of 12,45,23?",
            {"intent": "unclear", "confidence": 0.0},
        )

        assert result == "data answer"
        kwargs = mock_call.await_args.kwargs
        assert kwargs["system_prompt"] == PERSONA_PROMPTS["data"]
        assert kwargs["user_message"] == "what is average of 12,45,23?"
        mock_log.assert_called_once()
        log_kwargs = mock_log.call_args.kwargs
        assert log_kwargs["intent"] == "unclear"


@pytest.mark.asyncio
async def test_manual_override_without_message_asks_clarification():
    with patch("app.router_service.append_route_log") as mock_log:
        result = await route_and_respond(
            "@code",
            {"intent": "code", "confidence": 0.9},
        )
        assert result == CLARIFYING_QUESTION
        mock_log.assert_called_once()


@pytest.mark.asyncio
async def test_route_generation_error_returns_safe_message_and_logs():
    with patch("app.router_service.call_llm", new=AsyncMock(side_effect=RuntimeError("timeout"))), patch(
        "app.router_service.append_route_log"
    ) as mock_log:
        result = await route_and_respond(
            "explain this sql query for me",
            {"intent": "code", "confidence": 0.89},
        )

        assert result == "Could you share a bit more detail so I can give a precise answer?"
        mock_log.assert_called_once()