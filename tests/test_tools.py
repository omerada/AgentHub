"""Tests for the Tool and ToolRegistry classes."""

from agenthub.core.tools import Tool, ToolRegistry


class TestTool:
    def test_execute(self, dummy_tool: Tool) -> None:
        assert dummy_tool.execute(text="hello") == "Echo: hello"

    def test_execute_no_fn(self) -> None:
        tool = Tool(name="empty", description="No fn", parameters={})
        try:
            tool.execute()
            assert False, "Should raise RuntimeError"
        except RuntimeError as e:
            assert "no callable" in str(e)

    def test_repr(self, dummy_tool: Tool) -> None:
        assert "echo" in repr(dummy_tool)


class TestToolRegistry:
    def test_register_and_get(self, registry: ToolRegistry, dummy_tool: Tool) -> None:
        assert registry.get("echo") is dummy_tool
        assert registry.get("nonexistent") is None

    def test_openai_schema(self, registry: ToolRegistry) -> None:
        schema = registry.to_openai_schema()
        assert len(schema) == 1
        assert schema[0]["type"] == "function"
        assert schema[0]["function"]["name"] == "echo"
        assert "properties" in schema[0]["function"]["parameters"]
