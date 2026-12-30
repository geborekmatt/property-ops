import pytest
from pydantic import ValidationError

from backend.agent.tools.reporting import (
    GetExpiringLeasesArgs,
    get_expiring_leases,
)


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("filters", "expected_ids"),
    [
        ({}, [1]),
        ({"days": 30}, [1]),
        ({"days": 60}, [1, 2]),
        ({"days": 90}, [1, 2, 3]),
        ({"days": 15}, [1]),
        ({"days": 14}, []),
        ({"days": 90, "property_id": 1}, [1, 2]),
        ({"days": 90, "property_id": 2}, [3]),
        ({"days": 90, "property_id": 3}, []),
    ],
)
async def test_get_expiring_leases(filters, expected_ids):
    args = GetExpiringLeasesArgs(**filters)

    result = await get_expiring_leases(args)

    assert [lease.lease_id for lease in result.leases] == expected_ids
    assert result.total_count == len(expected_ids)


@pytest.mark.parametrize(
    "filters",
    [
        {"days": 0},
        {"days": -1},
        {"days": 366},
        {"days": "30"},
        {"property_id": 0},
        {"property_id": -1},
        {"property_id": "1"},
        {"unsupported_field": True},
    ],
)
def test_invalid_expiring_leases_args(filters):
    with pytest.raises(ValidationError):
        GetExpiringLeasesArgs(**filters)
