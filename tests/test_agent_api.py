import json

import pytest
from fastapi.testclient import TestClient

from backend.agent.model import FakeModel
from backend.api.dependencies import get_model
from backend.main import app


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


def test_agent_request_maintenance(client):
    intake = {
        "property_hint": None,
        "unit_label": "336",
        "category": "plumbing",
        "description": "Leaking kitchen sink",
        "missing_fields": ["property_hint"],
    }

    model = FakeModel(
        [
            json.dumps({"route": "maintenance"}),
            json.dumps(intake),
        ]
    )

    app.dependency_overrides[get_model] = lambda: model

    response = client.post(
        "/api/agent/request",
        json={"message": "My kitchen sink in unit 336 is leaking"},
    )

    assert response.status_code == 200
    assert response.json() == {
        "route": "maintenance",
        "intake": intake,
    }


def test_agent_request_leasing(client):
    intake = {
        "request_type": "availability_inquiry",
        "property_hint": None,
        "desired_location": "Indianapolis",
        "bedrooms": 2,
        "budget": 1500.0,
        "move_in_date": None,
        "lease_term": None,
        "pets": None,
        "question": None,
        "missing_fields": [
            "property_hint",
            "move_in_date",
            "lease_term",
            "pets",
            "question",
        ],
    }

    model = FakeModel(
        [
            json.dumps({"route": "leasing"}),
            json.dumps(intake),
        ]
    )

    app.dependency_overrides[get_model] = lambda: model

    response = client.post(
        "/api/agent/request",
        json={
            "message": (
                "I'm looking for a two-bedroom apartment in Indianapolis under $1,500."
            )
        },
    )

    assert response.status_code == 200
    assert response.json() == {
        "route": "leasing",
        "intake": intake,
    }


def test_agent_request_model_error(client):
    model = FakeModel("Invalid JSON")

    app.dependency_overrides[get_model] = lambda: model

    response = client.post(
        "/api/agent/request",
        json={"message": "My dishwasher is broken."},
    )

    assert response.status_code == 502
    assert response.json() == {"detail": "AI model request failed."}
