from dataclasses import dataclass
from typing import Protocol

from openai import AsyncOpenAI, OpenAIError

from app.config import Settings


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


class FakeModel:
    """Simulates an AI model without making API requests."""

    def __init__(self, response: str):
        self.response = response

    async def generate(
        self,
        prompt: str,
        instructions: str | None = None,
    ) -> ModelResponse:

        # Return a predetermined response for offline testing.
        return ModelResponse(
            text=self.response,
            status="completed",
            input_tokens=0,
            output_tokens=0,
        )
