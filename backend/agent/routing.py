from backend.agent.model import ModelAdapter
from backend.agent.prompts import (
    PROPERTYOPS_INSTRUCTIONS,
    ROUTING_INSTRUCTIONS,
)
from backend.schemas.routing import RoutingDecision


async def classify_request(
    model: ModelAdapter,
    prompt: str,
) -> RoutingDecision:
    """Classify a request into a supported PropertyOps operation."""
    return await model.generate_structured(
        prompt=prompt,
        schema=RoutingDecision,
        instructions=(f"{PROPERTYOPS_INSTRUCTIONS}\n\n{ROUTING_INSTRUCTIONS}"),
    )
