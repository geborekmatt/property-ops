from pydantic import BaseModel, ConfigDict, Field

from backend.schemas.intake import LeasingIntake, MaintenanceIntake
from backend.schemas.routing import RequestRoute


class AgentRequest(BaseModel):
    """Incoming natural-language request to the PO agent"""

    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        str_strip_whitespace=True,
    )

    message: str = Field(
        min_length=1,
        max_length=2000,
    )


class AgentResponse(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        strict=True,
    )

    route: RequestRoute
    intake: MaintenanceIntake | LeasingIntake | None = None
