from typing import Any

from backend.agent.tools.base import Tool, ToolError


class ToolRegistry:
    """Registry of available agent tools."""

    def __init__(self) -> None:
        self._tools: dict[str, Tool[Any]] = {}

    def register(self, tool: Tool[Any]) -> None:
        if tool.name in self._tools:
            raise ToolError(f"Tool already registered: {tool.name}")

        self._tools[tool.name] = tool

    def get(self, name: str) -> Tool[Any]:
        if name not in self._tools:
            raise ToolError(f"Unknown tool: {name}")

        return self._tools[name]

    def list_tools(self) -> list[Tool[Any]]:
        return list(self._tools.values())
