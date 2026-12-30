import pytest

from backend.agent.tools.catalog import build_tool_registry
from backend.agent.tools.leasing import SearchAvailableUnitsResult
from backend.agent.tools.maintenance import CreateMaintenanceRequestResult
from backend.agent.tools.policies import SearchPropertyPolicyResult
from backend.agent.tools.reporting import GetExpiringLeasesResult


def test_build_tool_registry():
    registry = build_tool_registry()

    expected_names = {
        "search_available_units",
        "create_maintenance_request",
        "get_expiring_leases",
        "search_property_policy",
    }

    assert {tool.name for tool in registry.list_tools()} == expected_names


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("name", "arguments", "expected_type"),
    [
        (
            "search_available_units",
            {"bedrooms": 2},
            SearchAvailableUnitsResult,
        ),
        (
            "create_maintenance_request",
            {
                "property_id": 1,
                "unit_label": "101",
                "category": "plumbing",
                "description": "Leaking kitchen sink",
            },
            CreateMaintenanceRequestResult,
        ),
        (
            "get_expiring_leases",
            {"days": 30},
            GetExpiringLeasesResult,
        ),
        (
            "search_property_policy",
            {"query": "pet"},
            SearchPropertyPolicyResult,
        ),
    ],
)
async def test_execute_registered_tool(name, arguments, expected_type):
    registry = build_tool_registry()

    tool = registry.get(name)
    result = await tool.execute(arguments)

    assert isinstance(result, expected_type)
