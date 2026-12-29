import pytest
from fastapi.testclient import TestClient

from app.agent.model import FakeModel
from app.api.dependencies import get_model
from app.main import app


@pytest.fixture
def client():
    """Provide a test client with a fake model dependency."""
    app.dependency_overrides[get_model] = lambda: FakeModel(
        '{"route": "clarification"}'
    )

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.pop(get_model, None)


def test_agent_request_clarification(client):
    response = client.post(
        "/api/agent/request",
        json={"message": "Hello"},
    )

    assert response.status_code == 200
    assert response.json() == {
        "route": "clarification",
        "intake": None,
    }

@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"message": ""},
        {"message": "   "},
        {"message": 123},
        {"message": "Hello", "unexpected": True},
        {"message": "a" * 5001},
    ],
)
def test_agent_request_invalid_payload(client, payload):
    response = client.post(
        "/api/agent/request",
        json=payload,
    )

    assert response.status_code == 422