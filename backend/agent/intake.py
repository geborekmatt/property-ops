from backend.agent.model import ModelAdapter
from backend.agent.prompts import (
    LEASING_INTAKE_INSTRUCTIONS,
    MAINTENANCE_INTAKE_INSTRUCTIONS,
    PROPERTYOPS_INSTRUCTIONS,
)
from backend.schemas.intake import LeasingIntake, MaintenanceIntake


async def extract_maintenance_intake(
    model: ModelAdapter,
    prompt: str,
) -> MaintenanceIntake:
    return await model.generate_structured(
        prompt=prompt,
        schema=MaintenanceIntake,
        instructions=(
            f"{PROPERTYOPS_INSTRUCTIONS}\n\n"
            f"{MAINTENANCE_INTAKE_INSTRUCTIONS}"
        ),
    )


async def extract_leasing_intake(
    model: ModelAdapter,
    prompt: str,
) -> LeasingIntake:
    return await model.generate_structured(
        prompt=prompt,
        schema=LeasingIntake,
        instructions=(
            f"{PROPERTYOPS_INSTRUCTIONS}\n\n"
            f"{LEASING_INTAKE_INSTRUCTIONS}"
        ),
    )