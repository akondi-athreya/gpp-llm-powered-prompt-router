from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_chat_endpoint_orchestrates_classifier_and_router():
    with patch("app.main.classify_intent", new=AsyncMock(return_value={"intent": "code", "confidence": 0.93})) as mock_classify, patch(
        "app.main.route_and_respond",
        new=AsyncMock(return_value="Use sorted with a key function."),
    ) as mock_route:
        response = client.post("/chat", json={"message": "sort a list of dicts"})

        assert response.status_code == 200
        assert response.json() == {
            "intent": "code",
            "confidence": 0.93,
            "final_response": "Use sorted with a key function.",
        }

        mock_classify.assert_awaited_once_with("sort a list of dicts")
        mock_route.assert_awaited_once_with(
            "sort a list of dicts",
            {"intent": "code", "confidence": 0.93},
        )


def test_chat_endpoint_rejects_empty_message():
    response = client.post("/chat", json={"message": ""})
    assert response.status_code == 422
