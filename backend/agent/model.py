from collections import deque
from dataclasses import dataclass
from typing import Protocol, TypeVar

from openai import AsyncOpenAI, OpenAIError
from pydantic import BaseModel, ValidationError

from backend.config import Settings

T = TypeVar("T", bound=BaseModel)


@dataclass
class ModelResponse:
    """Standard response returned by any adapter"""

    text: str
    status: str
    input_tokens: int
    output_tokens: int


class ModelAdapter(Protocol):
    """Defines interface that model adapters must follow"""

    async def generate(
        self,
        prompt: str,
        instructions: str | None = None,
    ) -> ModelResponse: ...

    async def generate_structured(
        self,
        prompt: str,
        schema: type[T],
        instructions: str | None = None,
    ) -> T: ...


class ModelError(RuntimeError):
    """Custom exception for model-related failures"""


class OpenAIModel:
    """handles communication with the openai api"""

    def __init__(self, settings: Settings):
        self.settings = settings

    async def generate(
        self,
        prompt: str,
        instructions: str | None = None,
    ) -> ModelResponse:

        try:
            # Async context manager
            async with AsyncOpenAI(
                api_key=self.settings.get_api_key(),
                timeout=self.settings.openai_timeout,
                max_retries=self.settings.openai_max_retries,
            ) as client:
                # Send an asynchronous request to OpenAI
                response = await client.responses.create(
                    model=self.settings.openai_model,
                    input=prompt,
                    max_output_tokens=(self.settings.openai_max_output_tokens),
                    store=False,
                    instructions=instructions,
                )

        except OpenAIError as exc:
            # Convert provider exceptions into our own exception
            raise ModelError(f"OpenAI request failed: {type(exc).__name__}") from None

        if response.status != "completed":
            raise ModelError("Model response did not complete.")

        if not response.output_text.strip():
            raise ModelError("Model returned no text.")

        usage = response.usage

        # Convert response into standardized format
        return ModelResponse(
            text=response.output_text,
            status=response.status,
            input_tokens=usage.input_tokens if usage else 0,
            output_tokens=usage.output_tokens if usage else 0,
        )

    async def generate_structured(
        self,
        prompt: str,
        schema: type[T],
        instructions: str | None = None,
    ) -> T:
        """Generate a structured response validated against the supplied schema.

        Raises:
            ModelError: If the request fails, the response is incomplete,
                or the output does not satisfy the schema.
        """
        try:
            async with AsyncOpenAI(
                api_key=self.settings.get_api_key(),
                timeout=self.settings.openai_timeout,
                max_retries=self.settings.openai_max_retries,
            ) as client:
                response = await client.responses.parse(
                    model=self.settings.openai_model,
                    instructions=instructions,
                    input=prompt,
                    text_format=schema,
                    max_output_tokens=self.settings.openai_max_output_tokens,
                    store=False,
                )

        except OpenAIError as exc:
            raise ModelError(f"OpenAI request failed: {type(exc).__name__}") from None

        except ValidationError:
            raise ModelError("Structured response failed validation.") from None

        if response.status != "completed":
            raise ModelError("Model response did not complete.")

        parsed = response.output_parsed

        # A completed response may contain a refusal instead of structured output.
        if parsed is None:
            raise ModelError("Model returned no structured output.")

        return parsed


class FakeModel:
    """Simulates an AI model without making API requests."""

    def __init__(self, response: str | list[str]):
        self.response = response
        self.responses = deque(response if isinstance(response, list) else [])

    def _next_response(self) -> str:

        if isinstance(self.response, str):
            return self.response

        if not self.responses:
            raise ModelError("No fake responses remaining.")

        return self.responses.popleft()

    async def generate(
        self,
        prompt: str,
        instructions: str | None = None,
    ) -> ModelResponse:
        return ModelResponse(
            text=self._next_response(),
            status="completed",
            input_tokens=0,
            output_tokens=0,
        )

    async def generate_structured(
        self,
        prompt: str,
        schema: type[T],
        instructions: str | None = None,
    ) -> T:
        try:
            return schema.model_validate_json(self._next_response())
        except ValidationError:
            raise ModelError("Structured response failed validation.") from None
