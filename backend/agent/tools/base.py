from collections.abc import Awaitable, Callable
from dataclasses import dataclass

from pydantic import BaseModel, ValidationError


class ToolError(RuntimeError):
    """Raised when a tool operation fails."""


@dataclass(frozen=True)
class Tool[T: BaseModel]:
    name: str
    description: str
    args_schema: type[T]
    handler: Callable[[T], Awaitable[BaseModel]]

    async def execute(self, arguments: dict[str, object]) -> BaseModel:
        try:
            validated_args = self.args_schema.model_validate(arguments)
        except ValidationError:
            raise ToolError(f"Invalid arguments for tool: {self.name}") from None

        return await self.handler(validated_args)
