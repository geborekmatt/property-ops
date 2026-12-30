from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException

from backend.agent.model import ModelAdapter, ModelError
from backend.agent.orchestrator import process_request
from backend.api.dependencies import get_model
from backend.schemas.agent import AgentRequest, AgentResponse
from backend.schemas.intake import LeasingIntake, MaintenanceIntake

router = APIRouter(prefix="/api/agent", tags=["Agent"])


@router.post("/request", response_model=AgentResponse)
async def agent_request(
    request: AgentRequest,
    model: Annotated[ModelAdapter, Depends(get_model)],
) -> AgentResponse:
    """Process a natural-language agent request."""
    try:
        result = await process_request(model, request.message)
    except ModelError as exc:
        raise HTTPException(
            status_code=502,
            detail="AI model request failed.",
        ) from exc

    if isinstance(result, MaintenanceIntake):
        return AgentResponse(route="maintenance", intake=result)

    if isinstance(result, LeasingIntake):
        return AgentResponse(route="leasing", intake=result)

    return AgentResponse(route=result.route)
