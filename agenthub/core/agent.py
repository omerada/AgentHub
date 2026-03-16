"""
Core Agent class – the backbone of AgentHub.

Every agent inherits from this base class, which handles:
- LLM communication (OpenAI-compatible / OpenRouter)
- Tool calling loop with step-by-step reasoning
- Conversation memory
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from typing import Any

import httpx

from .memory import Memory
from .tools import Tool, ToolRegistry


@dataclass
class AgentResult:
    """Container for the final output of an agent run."""
    output: str
    steps: list[dict[str, Any]] = field(default_factory=list)
    tokens_used: int = 0


class Agent:
    """Base class for all AgentHub agents."""

    name: str = "BaseAgent"
    description: str = "A generic AI agent."
    model: str = "openai/gpt-4o-mini"
    system_prompt: str = "You are a helpful AI assistant."
    max_steps: int = 10

    def __init__(
        self,
        *,
        api_key: str | None = None,
        base_url: str | None = None,
        model: str | None = None,
        tools: list[Tool] | None = None,
        memory: Memory | None = None,
    ) -> None:
        self.api_key = api_key or os.getenv("OPENROUTER_API_KEY") or os.getenv("OPENAI_API_KEY", "")
        self.base_url = base_url or os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")
        if model:
            self.model = model

        self.registry = ToolRegistry()
        for tool in tools or []:
            self.registry.register(tool)

        self.memory = memory or Memory()
        self._steps: list[dict[str, Any]] = []

    # ── public API ──────────────────────────────────────────────

    def run(self, task: str) -> AgentResult:
        """Execute the agent on a given *task* string."""
        messages = self._build_initial_messages(task)
        total_tokens = 0

        for _ in range(self.max_steps):
            response = self._chat(messages)
            total_tokens += response.get("usage", {}).get("total_tokens", 0)
            choice = response["choices"][0]
            message = choice["message"]
            messages.append(message)

            # If the model wants to call tools, execute them
            tool_calls = message.get("tool_calls")
            if tool_calls:
                for tc in tool_calls:
                    result = self._execute_tool_call(tc)
                    self._steps.append({"tool": tc["function"]["name"], "result": result})
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tc["id"],
                        "content": result,
                    })
                continue

            # No tool calls → the model produced a final answer
            return AgentResult(
                output=message.get("content", ""),
                steps=list(self._steps),
                tokens_used=total_tokens,
            )

        # Reached step limit – return whatever we have
        return AgentResult(
            output=messages[-1].get("content", "[max steps reached]"),
            steps=list(self._steps),
            tokens_used=total_tokens,
        )

    # ── internals ───────────────────────────────────────────────

    def _build_initial_messages(self, task: str) -> list[dict]:
        system = self.system_prompt
        mem_context = self.memory.recall_all()
        if mem_context:
            system += f"\n\n## Relevant Memory\n{mem_context}"
        return [
            {"role": "system", "content": system},
            {"role": "user", "content": task},
        ]

    def _chat(self, messages: list[dict]) -> dict:
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload: dict[str, Any] = {
            "model": self.model,
            "messages": messages,
        }
        tools_schema = self.registry.to_openai_schema()
        if tools_schema:
            payload["tools"] = tools_schema

        with httpx.Client(timeout=120) as client:
            resp = client.post(f"{self.base_url}/chat/completions", headers=headers, json=payload)
            resp.raise_for_status()
            return resp.json()

    def _execute_tool_call(self, tool_call: dict) -> str:
        name = tool_call["function"]["name"]
        try:
            args = json.loads(tool_call["function"]["arguments"])
        except json.JSONDecodeError:
            args = {}
        tool = self.registry.get(name)
        if tool is None:
            return f"Error: tool '{name}' not found."
        try:
            result = tool.execute(**args)
            # Persist noteworthy results to memory
            self.memory.store(f"[{name}] {json.dumps(args)}", str(result)[:500])
            return str(result)
        except Exception as exc:
            return f"Error running tool '{name}': {exc}"
