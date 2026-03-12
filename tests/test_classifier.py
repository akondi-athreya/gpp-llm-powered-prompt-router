from unittest.mock import AsyncMock, patch

import pytest

from app.classifier import classify_intent


@pytest.mark.asyncio
async def test_classify_intent_valid_json():
    with patch("app.classifier.call_llm", new=AsyncMock(return_value='{"intent":"code","confidence":0.92}')):
        result = await classify_intent("how to sort list in python?")
        assert result == {"intent": "code", "confidence": 0.92}


@pytest.mark.asyncio
async def test_classify_intent_malformed_json_fallback():
    with patch("app.classifier.call_llm", new=AsyncMock(return_value='{"intent":"code",')):
        result = await classify_intent("hello")
        assert result == {"intent": "unclear", "confidence": 0.0}


@pytest.mark.asyncio
async def test_classify_intent_missing_intent_key_fallback():
    with patch("app.classifier.call_llm", new=AsyncMock(return_value='{"confidence":0.8}')):
        result = await classify_intent("hello")
        assert result == {"intent": "unclear", "confidence": 0.0}


@pytest.mark.asyncio
async def test_classify_intent_missing_confidence_key_fallback():
    with patch("app.classifier.call_llm", new=AsyncMock(return_value='{"intent":"data"}')):
        result = await classify_intent("what is mean?")
        assert result == {"intent": "unclear", "confidence": 0.0}


@pytest.mark.asyncio
async def test_classify_intent_unknown_label_fallback():
    with patch("app.classifier.call_llm", new=AsyncMock(return_value='{"intent":"music","confidence":0.9}')):
        result = await classify_intent("write a song")
        assert result == {"intent": "unclear", "confidence": 0.0}


@pytest.mark.asyncio
async def test_classify_intent_confidence_clamped():
    with patch("app.classifier.call_llm", new=AsyncMock(return_value='{"intent":"data","confidence":1.8}')):
        result_high = await classify_intent("analyze numbers")
        assert result_high == {"intent": "data", "confidence": 1.0}

    with patch("app.classifier.call_llm", new=AsyncMock(return_value='{"intent":"data","confidence":-0.5}')):
        result_low = await classify_intent("analyze numbers")
        assert result_low == {"intent": "data", "confidence": 0.0}


@pytest.mark.asyncio
async def test_classify_intent_llm_exception_fallback():
    with patch("app.classifier.call_llm", new=AsyncMock(side_effect=RuntimeError("network issue"))):
        result = await classify_intent("help")
        assert result == {"intent": "unclear", "confidence": 0.0}