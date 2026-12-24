from typing import Literal

from pydantic import BaseModel, ConfigDict

RequestRoute = Literal[
    "maintenance",
    "lease_report",
    "policy_question",
    "clarification",
    "leasing",
]


class RoutingDecision(BaseModel):
    """Classification of a user request into a supported operation."""

    model_config = ConfigDict(extra="forbid", strict=True)

    route: RequestRoute
