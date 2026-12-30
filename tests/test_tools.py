from unittest.mock import AsyncMock

import pytest
from pydantic import BaseModel

from backend.agent.tools.base import Tool, ToolError
from backend.agent.tools.registry import ToolRegistry


class SampleArgs(BaseModel):
    value: int


class SampleResult(BaseModel):
    value: int


@pytest.fixture
def tool():
    return Tool(
        name="sample_tool",
        description="Return the supplied value.",
        args_schema=SampleArgs,
        handler=AsyncMock(return_value=SampleResult(value=10)),
    )


@pytest.mark.asyncio
async def test_tool_execute(tool):
    result = await tool.execute({"value": 10})

    assert result == SampleResult(value=10)
    tool.handler.assert_awaited_once_with(SampleArgs(value=10))


@pytest.mark.asyncio
async def test_tool_invalid_arguments(tool):
    with pytest.raises(ToolError, match="Invalid arguments"):
        await tool.execute({"value": "invalid"})


@pytest.mark.asyncio
async def test_tool_invalid_arguments_skips_handler(tool):
    with pytest.raises(ToolError):
        await tool.execute({})

    tool.handler.assert_not_called()


def test_registry_register(tool):
    registry = ToolRegistry()
    registry.register(tool)

    assert registry.get(tool.name) is tool


def test_registry_get(tool):
    registry = ToolRegistry()
    registry.register(tool)

    assert registry.get("sample_tool") is tool


def test_registry_list_tools(tool):
    registry = ToolRegistry()
    registry.register(tool)

    assert registry.list_tools() == [tool]


def test_registry_duplicate_tool(tool):
    registry = ToolRegistry()
    registry.register(tool)

    with pytest.raises(ToolError, match="Tool already registered"):
        registry.register(tool)


def test_registry_unknown_tool():
    registry = ToolRegistry()

    with pytest.raises(ToolError, match="Unknown tool"):
        registry.get("unknown_tool")
