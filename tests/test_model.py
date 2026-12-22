from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from openai import OpenAIError

from app.agent.model import (
    FakeModel,
    ModelAdapter,
    ModelError,
    ModelResponse,
    OpenAIModel,
)
from app.config import Settings


@pytest.mark.asyncio
async def test_fake_model():
    # Initialize a model with a predetermined response
    model: ModelAdapter = FakeModel("Connection OK")

    # Execute the asynchronous method
    response = await model.generate("Hello")

    # Verify the correct response type
    assert isinstance(response, ModelResponse)

    # Verify the response contents
    assert response.text == "Connection OK"
    assert response.status == "completed"

    # Verify that no tokens were consumed
    assert response.input_tokens == 0
    assert response.output_tokens == 0


@pytest.mark.asyncio
async def test_fake_model_custom_response():
    # Verify that the fake model supports different responses
    model = FakeModel("Maintenance request is open")

    response = await model.generate("blah")

    assert response.text == "Maintenance request is open"


@pytest.mark.asyncio
async def test_fake_model_deterministic():
    model = FakeModel("Connection OK")
    first = await model.generate("First prompt")
    second = await model.generate("Second prompt")
    assert first == second


### Real Model Tests
@pytest.mark.asyncio
async def test_openai_model_success():
    settings = Settings(
        openai_api_key="sk-test-key",
        openai_model="test-model",
        _env_file=None,
    )

    mock_response = MagicMock()
    mock_response.status = "completed"
    mock_response.output_text = "Connection OK"
    mock_response.usage.input_tokens = 15
    mock_response.usage.output_tokens = 3

    # Temporarily replace AsyncOpenAI inside model.py.
    with patch("app.agent.model.AsyncOpenAI") as mock_openai:
        # Simulate entering the asynchronous context manager.
        mock_client = mock_openai.return_value.__aenter__.return_value

        # Replace the asynchronous API method.
        mock_client.responses.create = AsyncMock(return_value=mock_response)

        # Instantiate our real model adapter.
        model = OpenAIModel(settings)

        # Execute our real application code.
        response = await model.generate("Hello")

        # Verify our adapter processed the response correctly.
        assert response.text == "Connection OK"
        assert response.status == "completed"
        assert response.input_tokens == 15
        assert response.output_tokens == 3

        # Verify the API was called with the correct arguments.
        mock_client.responses.create.assert_awaited_once_with(
            model="test-model",
            input="Hello",
            max_output_tokens=settings.openai_max_output_tokens,
            store=False,
            instructions=None,
        )


@pytest.mark.asyncio
async def test_openai_model_incomplete_response():

    settings = Settings(
        openai_api_key="sk-test-key",
        openai_model="test-model",
        _env_file=None,
    )

    # Simulate an incomplete OpenAI response.
    mock_response = MagicMock()
    mock_response.status = "incomplete"

    with patch("app.agent.model.AsyncOpenAI") as mock_openai:
        # mock_client = (
        #     mock_openai.return_value.__aenter__.return_value
        # )
        mock_context_manager = mock_openai.return_value
        mock_enter = mock_context_manager.__aenter__
        mock_client = mock_enter.return_value

        mock_client.responses.create = AsyncMock(return_value=mock_response)

        model = OpenAIModel(settings)

        # Verify that our application raises the correct exception.
        with pytest.raises(
            ModelError,
            match="Model response did not complete",
        ):
            await model.generate("Hello")


@pytest.mark.asyncio
async def test_openai_model_empty_response():
    settings = Settings(
        openai_api_key="sk-test-key",
        openai_model="test-model",
        _env_file=None,
    )

    # Simulate a completed response with empty text.
    mock_response = MagicMock()
    mock_response.status = "completed"
    mock_response.output_text = ""

    with patch("app.agent.model.AsyncOpenAI") as mock_openai:
        # mock_client = (
        #     mock_openai.return_value.__aenter__.return_value
        # )
        mock_context_manager = mock_openai.return_value
        mock_enter = mock_context_manager.__aenter__
        mock_client = mock_enter.return_value

        mock_client.responses.create = AsyncMock(return_value=mock_response)

        model = OpenAIModel(settings)

        # Verify that an empty response raises ModelError.
        with pytest.raises(
            ModelError,
            match="Model returned no text",
        ):
            await model.generate("Hello")


@pytest.mark.asyncio
async def test_openai_model_api_error():
    settings = Settings(
        openai_api_key="sk-test-key",
        openai_model="test-model",
        _env_file=None,
    )

    with patch("app.agent.model.AsyncOpenAI") as mock_openai:
        # mock_client = (
        #     mock_openai.return_value.__aenter__.return_value
        # )
        mock_context_manager = mock_openai.return_value
        mock_enter = mock_context_manager.__aenter__
        mock_client = mock_enter.return_value

        # Raise an SDK exception when the API method is awaited.
        mock_client.responses.create = AsyncMock(
            side_effect=OpenAIError("API request failed")
        )

        model = OpenAIModel(settings)

        # Verify that the SDK exception is converted into ModelError.
        with pytest.raises(
            ModelError,
            match="OpenAI request failed: OpenAIError",
        ):
            await model.generate("Hello")


@pytest.mark.asyncio
async def test_openai_model_missing_usage():
    settings = Settings(
        openai_api_key="sk-test-key",
        openai_model="test-model",
        _env_file=None,
    )

    # Simulate a successful response without token usage data.
    mock_response = MagicMock()
    mock_response.status = "completed"
    mock_response.output_text = "Connection OK"
    mock_response.usage = None

    with patch("app.agent.model.AsyncOpenAI") as mock_openai:
        # mock_client = (
        #     mock_openai.return_value.__aenter__.return_value
        # )
        mock_context_manager = mock_openai.return_value
        mock_enter = mock_context_manager.__aenter__
        mock_client = mock_enter.return_value

        mock_client.responses.create = AsyncMock(return_value=mock_response)

        model = OpenAIModel(settings)

        response = await model.generate("Hello")

        # Verify that the response remains valid.
        assert response.text == "Connection OK"
        assert response.status == "completed"

        # Verify that missing token usage defaults to zero.
        assert response.input_tokens == 0
        assert response.output_tokens == 0


@pytest.mark.asyncio
async def test_openai_model_with_instructions():
    settings = Settings(
        openai_api_key="sk-test-key",
        openai_model="test-model",
        _env_file=None,
    )

    # Create a simulated OpenAI response.
    mock_response = MagicMock()
    mock_response.status = "completed"
    mock_response.output_text = "Hola"
    mock_response.usage = None

    # Replace the real OpenAI client.
    with patch("app.agent.model.AsyncOpenAI") as mock_openai:
        # Retrieve the mocked context manager's client.
        mock_client = mock_openai.return_value.__aenter__.return_value

        # Simulate an asynchronous API response.
        mock_client.responses.create = AsyncMock(return_value=mock_response)

        # Instantiate our real model adapter.
        model = OpenAIModel(settings)

        # Supply both a prompt and system instructions
        response = await model.generate(
            prompt="Hello",
            instructions="Respond using only Spanish.",
        )

        assert response.text == "Hola"

        # Verify that the instructions and prompt were forwarded separately to the OpenAI API method.
        mock_client.responses.create.assert_awaited_once_with(
            model="test-model",
            instructions="Respond using only Spanish.",
            input="Hello",
            max_output_tokens=settings.openai_max_output_tokens,
            store=False,
        )
