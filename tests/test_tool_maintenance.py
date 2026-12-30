import pytest
from pydantic import ValidationError

from backend.agent.tools.maintenance import (
    CreateMaintenanceRequestArgs,
    CreateMaintenanceRequestResult,
    create_maintenance_request,
)


@pytest.fixture
def maintenance_payload() -> dict:
    return {
        "property_id": 1,
        "unit_label": "101",
        "category": "plumbing",
        "description": "Leaking kitchen sink",
    }


@pytest.mark.asyncio
async def test_create_maintenance_request(maintenance_payload):
    args = CreateMaintenanceRequestArgs(**maintenance_payload)

    result = await create_maintenance_request(args)

    assert isinstance(result, CreateMaintenanceRequestResult)
    assert result.request_id == 1
    assert result.property_id == 1
    assert result.unit_label == "101"
    assert result.status == "simulated"


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("property_id", 0),
        ("property_id", -1),
        ("property_id", "1"),
        ("unit_label", ""),
        ("unit_label", " "),
        ("category", "invalid_category"),
        ("description", ""),
        ("description", "a" * 2001),
    ],
)
def test_invalid_maintenance_args(maintenance_payload, field, value):
    maintenance_payload[field] = value

    with pytest.raises(ValidationError):
        CreateMaintenanceRequestArgs(**maintenance_payload)


def test_unexpected_maintenance_arg(maintenance_payload):
    maintenance_payload["priority"] = "high"

    with pytest.raises(ValidationError):
        CreateMaintenanceRequestArgs(**maintenance_payload)
