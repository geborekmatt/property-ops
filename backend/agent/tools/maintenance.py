from pydantic import BaseModel, ConfigDict, Field

from backend.schemas.intake import MaintenanceCategory


class CreateMaintenanceRequestArgs(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        str_strip_whitespace=True,
    )

    property_id: int = Field(gt=0)
    unit_label: str = Field(min_length=1, max_length=50)
    category: MaintenanceCategory
    description: str = Field(min_length=1, max_length=2000)


class CreateMaintenanceRequestResult(BaseModel):
    request_id: int
    property_id: int
    unit_label: str
    status: str


async def create_maintenance_request(
    args: CreateMaintenanceRequestArgs,
) -> CreateMaintenanceRequestResult:
    return CreateMaintenanceRequestResult(
        request_id=1,
        property_id=args.property_id,
        unit_label=args.unit_label,
        status="simulated",
    )
