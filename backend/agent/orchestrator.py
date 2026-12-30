from backend.agent.intake import (
    extract_leasing_intake,
    extract_maintenance_intake,
)
from backend.agent.model import ModelAdapter
from backend.agent.routing import classify_request
from backend.schemas.intake import LeasingIntake, MaintenanceIntake
from backend.schemas.routing import RoutingDecision


async def process_request(
    model: ModelAdapter,
    prompt: str,
) -> MaintenanceIntake | LeasingIntake | RoutingDecision:
    """Route a user request to the appropriate workflow."""
    decision = await classify_request(model, prompt)

    match decision.route:
        case "maintenance":
            return await extract_maintenance_intake(model, prompt)

        case "leasing":
            return await extract_leasing_intake(model, prompt)

        case _:
            return decision