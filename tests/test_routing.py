import json
from unittest.mock import AsyncMock

import pytest

from backend.agent.model import FakeModel, ModelAdapter, ModelError
from backend.agent.prompts import (
    PROPERTYOPS_INSTRUCTIONS,
    ROUTING_INSTRUCTIONS,
)
from backend.agent.routing import classify_request
from backend.schemas.routing import RoutingDecision


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("prompt", "expected_route"),
    [
        ("My kitchen sink is leaking.", "maintenance"),
        ("Which leases expire next month?", "lease_report"),
        ("Are residents allowed to have pets?", "policy_question"),
        ("Can you help me?", "clarification"),
        ("Are there any two-bedroom apartments available?", "leasing"),
    ],
)
async def test_classify_request(prompt, expected_route):
    model = FakeModel(json.dumps({"route": expected_route}))

    decision = await classify_request(model, prompt)

    assert isinstance(decision, RoutingDecision)
    assert decision.route == expected_route


@pytest.mark.asyncio
async def test_classify_request_invalid_route():
    model = FakeModel('{"route": "billing"}')

    with pytest.raises(
        ModelError,
        match="Structured response failed validation",
    ):
        await classify_request(model, "What is my balance?")


@pytest.mark.asyncio
async def test_classify_request_invalid_json():
    model = FakeModel("Invalid JSON")

    with pytest.raises(
        ModelError,
        match="Structured response failed validation",
    ):
        await classify_request(model, "My kitchen sink is leaking.")


@pytest.mark.asyncio
async def test_classify_request_forwards_arguments():
    prompt = "My kitchen sink is leaking."
    expected_decision = RoutingDecision(route="maintenance")

    model = AsyncMock(spec=ModelAdapter)
    model.generate_structured.return_value = expected_decision

    decision = await classify_request(model, prompt)

    assert decision == expected_decision

    model.generate_structured.assert_awaited_once_with(
        prompt=prompt,
        schema=RoutingDecision,
        instructions=(f"{PROPERTYOPS_INSTRUCTIONS}\n\n{ROUTING_INSTRUCTIONS}"),
    )
