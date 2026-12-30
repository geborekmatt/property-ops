from backend.agent.tools.base import Tool
from backend.agent.tools.leasing import (
    SearchAvailableUnitsArgs,
    search_available_units,
)
from backend.agent.tools.maintenance import (
    CreateMaintenanceRequestArgs,
    create_maintenance_request,
)
from backend.agent.tools.policies import (
    SearchPropertyPolicyArgs,
    search_property_policy,
)
from backend.agent.tools.registry import ToolRegistry
from backend.agent.tools.reporting import (
    GetExpiringLeasesArgs,
    get_expiring_leases,
)


def build_tool_registry() -> ToolRegistry:
    registry = ToolRegistry()

    registry.register(
        Tool(
            name="search_available_units",
            description="Search available rental units using property and unit filters.",
            args_schema=SearchAvailableUnitsArgs,
            handler=search_available_units,
        )
    )

    registry.register(
        Tool(
            name="create_maintenance_request",
            description="Simulate creating a maintenance request for a property unit.",
            args_schema=CreateMaintenanceRequestArgs,
            handler=create_maintenance_request,
        )
    )

    registry.register(
        Tool(
            name="get_expiring_leases",
            description="Retrieve leases expiring within a specified number of days.",
            args_schema=GetExpiringLeasesArgs,
            handler=get_expiring_leases,
        )
    )

    registry.register(
        Tool(
            name="search_property_policy",
            description="Search property policy documents for relevant information.",
            args_schema=SearchPropertyPolicyArgs,
            handler=search_property_policy,
        )
    )

    return registry
