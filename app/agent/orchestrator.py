from app.agent.intake import (
    extract_leasing_intake,
    extract_maintenance_intake,
)
from app.agent.model import ModelAdapter
from app.agent.routing import classify_request
from app.schemas.intake import LeasingIntake, MaintenanceIntake
from app.schemas.routing import RoutingDecision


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