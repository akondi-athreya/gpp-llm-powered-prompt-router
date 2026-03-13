import json
from unittest.mock import AsyncMock, patch

import pytest

import app.logger as logger_module
from app.prompts import CLARIFYING_QUESTION
from app.router_service import route_and_respond


@pytest.mark.asyncio
async def test_route_and_respond_writes_jsonl_entry_for_generation(tmp_path, monkeypatch):
    log_file = tmp_path / "route_log.jsonl"
    monkeypatch.setattr(logger_module, "LOG_FILE_PATH", log_file)

    with patch("app.router_service.call_llm", new=AsyncMock(return_value="code answer")):
        result = await route_and_respond(
            "how do i sort a list in python?",
            {"intent": "code", "confidence": 0.95},
        )

    assert result == "code answer"
    assert log_file.exists()

    lines = log_file.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1

    entry = json.loads(lines[0])
    for key in ("intent", "confidence", "user_message", "final_response"):
        assert key in entry
    assert entry["intent"] == "code"
    assert entry["confidence"] == 0.95
    assert entry["user_message"] == "how do i sort a list in python?"
    assert entry["final_response"] == "code answer"


@pytest.mark.asyncio
async def test_route_and_respond_writes_jsonl_entry_for_unclear(tmp_path, monkeypatch):
    log_file = tmp_path / "route_log.jsonl"
    monkeypatch.setattr(logger_module, "LOG_FILE_PATH", log_file)

    result = await route_and_respond(
        "help me make this better",
        {"intent": "unclear", "confidence": 0.2},
    )

    assert result == CLARIFYING_QUESTION
    assert log_file.exists()

    lines = log_file.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1

    entry = json.loads(lines[0])
    for key in ("intent", "confidence", "user_message", "final_response"):
        assert key in entry
    assert entry["intent"] == "unclear"
    assert entry["user_message"] == "help me make this better"
    assert entry["final_response"] == CLARIFYING_QUESTION
