"""Tests for the Agent base class."""

from __future__ import annotations

import json
from unittest.mock import MagicMock, patch

from agenthub.core.agent import Agent, AgentResult
from agenthub.core.tools import Tool


def _make_chat_response(content: str, tool_calls: list | None = None) -> dict:
    """Helper to build a mock LLM response."""
    message: dict = {"role": "assistant", "content": content}
    if tool_calls:
        message["tool_calls"] = tool_calls
        message["content"] = None
    return {
        "choices": [{"message": message}],
        "usage": {"total_tokens": 42},
    }


class TestAgentResult:
    def test_defaults(self) -> None:
        r = AgentResult(output="hello")
        assert r.output == "hello"
        assert r.steps == []
        assert r.tokens_used == 0


class TestAgent:
    def test_repr(self) -> None:
        agent = Agent(api_key="test")
        assert "BaseAgent" in repr(agent)

    @patch.object(Agent, "_chat")
    def test_simple_run(self, mock_chat: MagicMock) -> None:
        mock_chat.return_value = _make_chat_response("Answer: 42")
        agent = Agent(api_key="test")
        result = agent.run("What is the meaning of life?")

        assert result.output == "Answer: 42"
        assert result.tokens_used == 42
        assert result.steps == []
        mock_chat.assert_called_once()

    @patch.object(Agent, "_chat")
    def test_tool_call_then_answer(self, mock_chat: MagicMock) -> None:
        echo_tool = Tool(
            name="echo",
            description="Echo",
            parameters={"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]},
            fn=lambda text: f"Echo: {text}",
        )

        tool_call_response = _make_chat_response(
            "",
            tool_calls=[{
                "id": "call_1",
                "function": {"name": "echo", "arguments": json.dumps({"text": "ping"})},
            }],
        )
        final_response = _make_chat_response("Got echo result")

        mock_chat.side_effect = [tool_call_response, final_response]

        agent = Agent(api_key="test", tools=[echo_tool])
        result = agent.run("Test tool call")

        assert result.output == "Got echo result"
        assert len(result.steps) == 1
        assert result.steps[0]["tool"] == "echo"
        assert "Echo: ping" in result.steps[0]["result"]

    @patch.object(Agent, "_chat")
    def test_max_steps_reached(self, mock_chat: MagicMock) -> None:
        """Agent should return gracefully when max_steps is reached."""
        tool_response = _make_chat_response(
            "",
            tool_calls=[{
                "id": "call_1",
                "function": {"name": "missing_tool", "arguments": "{}"},
            }],
        )
        mock_chat.return_value = tool_response

        agent = Agent(api_key="test")
        agent.max_steps = 2
        result = agent.run("infinite loop task")

        assert result.tokens_used > 0

    @patch.object(Agent, "_chat")
    def test_steps_reset_between_runs(self, mock_chat: MagicMock) -> None:
        mock_chat.return_value = _make_chat_response("done")
        agent = Agent(api_key="test")

        r1 = agent.run("first run")
        r2 = agent.run("second run")

        assert r1.steps == []
        assert r2.steps == []

    @patch.object(Agent, "_chat")
    def test_on_step_callback(self, mock_chat: MagicMock) -> None:
        echo_tool = Tool(
            name="echo", description="Echo",
            parameters={"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]},
            fn=lambda text: f"Echo: {text}",
        )

        tool_call_response = _make_chat_response(
            "",
            tool_calls=[{
                "id": "call_1",
                "function": {"name": "echo", "arguments": json.dumps({"text": "hi"})},
            }],
        )
        final_response = _make_chat_response("done")
        mock_chat.side_effect = [tool_call_response, final_response]

        callback_log: list[dict] = []
        agent = Agent(api_key="test", tools=[echo_tool], on_step=callback_log.append)
        agent.run("test callback")

        assert len(callback_log) == 1
        assert callback_log[0]["tool"] == "echo"
