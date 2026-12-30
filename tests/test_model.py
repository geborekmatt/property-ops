import json
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from openai import OpenAIError
from pydantic import ValidationError

from backend.agent.model import (
    FakeModel,
    ModelAdapter,
    ModelError,
    ModelResponse,
    OpenAIModel,
)
from backend.config import Settings
from backend.schemas.intake import MaintenanceIntake


@pytest.fixture
def maintenance_payload() -> dict:
    return {
        "property_hint": None,
        "unit_label": "336",
        "category": "plumbing",
        "description": "Leaking kitchen sink",
        "missing_fields": ["property_hint"],
    }


# Fake model: text generation


@pytest.mark.asyncio
async def test_fake_model():
    model: ModelAdapter = FakeModel("Connection OK")

    response = await model.generate("Hello")

    assert isinstance(response, ModelResponse)
    assert response.text == "Connection OK"
    assert response.status == "completed"
    assert response.input_tokens == 0
    assert response.output_tokens == 0


@pytest.mark.asyncio
async def test_fake_model_custom_response():
    model = FakeModel("Maintenance request is open")

    response = await model.generate("Check maintenance status.")

    assert response.text == "Maintenance request is open"


@pytest.mark.asyncio
async def test_fake_model_deterministic():
    model = FakeModel("Connection OK")

    first = await model.generate("First prompt")
    second = await model.generate("Second prompt")

    assert first == second


# Fake model: structured generation


@pytest.mark.asyncio
async def test_fake_model_structured_success(maintenance_payload):
    model: ModelAdapter = FakeModel(json.dumps(maintenance_payload))

    response = await model.generate_structured(
        prompt="My kitchen sink in unit 336 is leaking.",
        schema=MaintenanceIntake,
    )

    assert isinstance(response, MaintenanceIntake)
    assert response.model_dump() == maintenance_payload


@pytest.mark.asyncio
async def test_fake_model_structured_invalid_json():
    model = FakeModel("Invalid JSON response")

    with pytest.raises(
        ModelError,
        match="Structured response failed validation",
    ):
        await model.generate_structured(
            prompt="Report a maintenance issue.",
            schema=MaintenanceIntake,
        )


@pytest.mark.asyncio
async def test_fake_model_structured_invalid_type(maintenance_payload):
    maintenance_payload["unit_label"] = 336
    model = FakeModel(json.dumps(maintenance_payload))

    with pytest.raises(
        ModelError,
        match="Structured response failed validation",
    ):
        await model.generate_structured(
            prompt="Report a maintenance issue.",
            schema=MaintenanceIntake,
        )


@pytest.mark.asyncio
async def test_fake_model_structured_inconsistent_fields(maintenance_payload):
    maintenance_payload["missing_fields"] = []
    model = FakeModel(json.dumps(maintenance_payload))

    with pytest.raises(
        ModelError,
        match="Structured response failed validation",
    ):
        await model.generate_structured(
            prompt="Report a maintenance issue.",
            schema=MaintenanceIntake,
        )


# OpenAI model: text generation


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

    with patch("backend.agent.model.AsyncOpenAI") as mock_openai:
        mock_context_manager = mock_openai.return_value
        mock_enter = mock_context_manager.__aenter__
        mock_client = mock_enter.return_value

        mock_client.responses.create = AsyncMock(return_value=mock_response)

        model = OpenAIModel(settings)
        response = await model.generate("Hello")

        assert response.text == "Connection OK"
        assert response.status == "completed"
        assert response.input_tokens == 15
        assert response.output_tokens == 3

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

    mock_response = MagicMock()
    mock_response.status = "incomplete"

    with patch("backend.agent.model.AsyncOpenAI") as mock_openai:
        mock_context_manager = mock_openai.return_value
        mock_enter = mock_context_manager.__aenter__
        mock_client = mock_enter.return_value

        mock_client.responses.create = AsyncMock(return_value=mock_response)

        model = OpenAIModel(settings)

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

    mock_response = MagicMock()
    mock_response.status = "completed"
    mock_response.output_text = ""

    with patch("backend.agent.model.AsyncOpenAI") as mock_openai:
        mock_context_manager = mock_openai.return_value
        mock_enter = mock_context_manager.__aenter__
        mock_client = mock_enter.return_value

        mock_client.responses.create = AsyncMock(return_value=mock_response)

        model = OpenAIModel(settings)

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

    with patch("backend.agent.model.AsyncOpenAI") as mock_openai:
        mock_context_manager = mock_openai.return_value
        mock_enter = mock_context_manager.__aenter__
        mock_client = mock_enter.return_value

        mock_client.responses.create = AsyncMock(
            side_effect=OpenAIError("API request failed")
        )

        model = OpenAIModel(settings)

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

    mock_response = MagicMock()
    mock_response.status = "completed"
    mock_response.output_text = "Connection OK"
    mock_response.usage = None

    with patch("backend.agent.model.AsyncOpenAI") as mock_openai:
        mock_context_manager = mock_openai.return_value
        mock_enter = mock_context_manager.__aenter__
        mock_client = mock_enter.return_value

        mock_client.responses.create = AsyncMock(return_value=mock_response)

        model = OpenAIModel(settings)
        response = await model.generate("Hello")

        assert response.text == "Connection OK"
        assert response.status == "completed"

        # Token usage may be absent from the provider response.
        assert response.input_tokens == 0
        assert response.output_tokens == 0


@pytest.mark.asyncio
async def test_openai_model_with_instructions():
    settings = Settings(
        openai_api_key="sk-test-key",
        openai_model="test-model",
        _env_file=None,
    )

    mock_response = MagicMock()
    mock_response.status = "completed"
    mock_response.output_text = "Hola"
    mock_response.usage = None

    with patch("backend.agent.model.AsyncOpenAI") as mock_openai:
        mock_context_manager = mock_openai.return_value
        mock_enter = mock_context_manager.__aenter__
        mock_client = mock_enter.return_value

        mock_client.responses.create = AsyncMock(return_value=mock_response)

        model = OpenAIModel(settings)

        response = await model.generate(
            prompt="Hello",
            instructions="Respond using only Spanish.",
        )

        assert response.text == "Hola"

        mock_client.responses.create.assert_awaited_once_with(
            model="test-model",
            instructions="Respond using only Spanish.",
            input="Hello",
            max_output_tokens=settings.openai_max_output_tokens,
            store=False,
        )


# OpenAI model: structured generation


@pytest.mark.asyncio
async def test_openai_model_structured_success(maintenance_payload):
    settings = Settings(
        openai_api_key="sk-test-key",
        openai_model="test-model",
        _env_file=None,
    )

    mock_response = MagicMock()
    mock_response.status = "completed"
    mock_response.output_parsed = MaintenanceIntake(**maintenance_payload)

    with patch("backend.agent.model.AsyncOpenAI") as mock_openai:
        mock_context_manager = mock_openai.return_value
        mock_enter = mock_context_manager.__aenter__
        mock_client = mock_enter.return_value

        mock_client.responses.parse = AsyncMock(return_value=mock_response)

        model: ModelAdapter = OpenAIModel(settings)

        response = await model.generate_structured(
            prompt="My kitchen sink in unit 336 is leaking.",
            schema=MaintenanceIntake,
            instructions="Extract maintenance request information.",
        )

        assert isinstance(response, MaintenanceIntake)
        assert response.model_dump() == maintenance_payload

        mock_client.responses.parse.assert_awaited_once_with(
            model="test-model",
            instructions="Extract maintenance request information.",
            input="My kitchen sink in unit 336 is leaking.",
            text_format=MaintenanceIntake,
            max_output_tokens=settings.openai_max_output_tokens,
            store=False,
        )


@pytest.mark.asyncio
async def test_openai_model_structured_api_error():
    settings = Settings(
        openai_api_key="sk-test-key",
        openai_model="test-model",
        _env_file=None,
    )

    with patch("backend.agent.model.AsyncOpenAI") as mock_openai:
        mock_context_manager = mock_openai.return_value
        mock_enter = mock_context_manager.__aenter__
        mock_client = mock_enter.return_value

        mock_client.responses.parse = AsyncMock(
            side_effect=OpenAIError("API request failed")
        )

        model = OpenAIModel(settings)

        with pytest.raises(
            ModelError,
            match="OpenAI request failed: OpenAIError",
        ):
            await model.generate_structured(
                prompt="Report a maintenance issue.",
                schema=MaintenanceIntake,
            )


@pytest.mark.asyncio
async def test_openai_model_structured_validation_error(
    maintenance_payload,
):
    settings = Settings(
        openai_api_key="sk-test-key",
        openai_model="test-model",
        _env_file=None,
    )

    maintenance_payload["unit_label"] = 336

    with pytest.raises(ValidationError) as validation_error:
        MaintenanceIntake(**maintenance_payload)

    with patch("backend.agent.model.AsyncOpenAI") as mock_openai:
        mock_context_manager = mock_openai.return_value
        mock_enter = mock_context_manager.__aenter__
        mock_client = mock_enter.return_value

        mock_client.responses.parse = AsyncMock(side_effect=validation_error.value)

        model = OpenAIModel(settings)

        with pytest.raises(
            ModelError,
            match="Structured response failed validation",
        ):
            await model.generate_structured(
                prompt="Report a maintenance issue.",
                schema=MaintenanceIntake,
            )


@pytest.mark.asyncio
async def test_openai_model_structured_refusal():
    settings = Settings(
        openai_api_key="sk-test-key",
        openai_model="test-model",
        _env_file=None,
    )

    mock_response = MagicMock()
    mock_response.status = "completed"
    mock_response.output_parsed = None

    with patch("backend.agent.model.AsyncOpenAI") as mock_openai:
        mock_context_manager = mock_openai.return_value
        mock_enter = mock_context_manager.__aenter__
        mock_client = mock_enter.return_value

        mock_client.responses.parse = AsyncMock(return_value=mock_response)

        model = OpenAIModel(settings)

        with pytest.raises(
            ModelError,
            match="Model returned no structured output",
        ):
            await model.generate_structured(
                prompt="Report a maintenance issue.",
                schema=MaintenanceIntake,
            )


@pytest.mark.asyncio
async def test_openai_model_structured_incomplete_response():
    settings = Settings(
        openai_api_key="sk-test-key",
        openai_model="test-model",
        _env_file=None,
    )

    mock_response = MagicMock()
    mock_response.status = "incomplete"
    mock_response.output_parsed = None

    with patch("backend.agent.model.AsyncOpenAI") as mock_openai:
        mock_context_manager = mock_openai.return_value
        mock_enter = mock_context_manager.__aenter__
        mock_client = mock_enter.return_value

        mock_client.responses.parse = AsyncMock(return_value=mock_response)

        model = OpenAIModel(settings)

        with pytest.raises(
            ModelError,
            match="Model response did not complete",
        ):
            await model.generate_structured(
                prompt="Report a maintenance issue.",
                schema=MaintenanceIntake,
            )


@pytest.mark.asyncio
async def test_fake_model_sequential_responses():
    model = FakeModel(["First response", "Second response"])

    first = await model.generate("First prompt")
    second = await model.generate("Second prompt")

    assert first.text == "First response"
    assert second.text == "Second response"

    with pytest.raises(
        ModelError,
        match="No fake responses remaining.",
    ):
        await model.generate("Third prompt")
