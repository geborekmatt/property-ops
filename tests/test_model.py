import pytest

from app.agent.model import FakeModel, ModelAdapter, ModelResponse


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
