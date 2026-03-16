"""Shared fixtures for AgentHub tests."""

import pytest

from agenthub.core import Memory, Tool, ToolRegistry


@pytest.fixture
def dummy_tool() -> Tool:
    """A simple tool that echoes its input."""
    return Tool(
        name="echo",
        description="Echoes input.",
        parameters={
            "type": "object",
            "properties": {
                "text": {"type": "string", "description": "Text to echo."},
            },
            "required": ["text"],
        },
        fn=lambda text: f"Echo: {text}",
    )


@pytest.fixture
def registry(dummy_tool: Tool) -> ToolRegistry:
    reg = ToolRegistry()
    reg.register(dummy_tool)
    return reg


@pytest.fixture
def memory(tmp_path) -> Memory:
    return Memory(persist_path=str(tmp_path / "test.memory.json"))
