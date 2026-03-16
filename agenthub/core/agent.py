"""
Core Agent class – the backbone of AgentHub.

Every agent inherits from this base class, which handles:
- LLM communication (OpenAI-compatible / OpenRouter)
- Tool calling loop with step-by-step reasoning
- Conversation memory
- Automatic retry with exponential backoff
- Structured logging
"""

from __future__ import annotations

import json
import logging
import os
import time
from dataclasses import dataclass, field
from typing import Any, Callable

import httpx

from .memory import Memory
from .tools import Tool, ToolRegistry

logger = logging.getLogger("agenthub")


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
    max_retries: int = 3

    def __init__(
        self,
        *,
        api_key: str | None = None,
        base_url: str | None = None,
        model: str | None = None,
        tools: list[Tool] | None = None,
        memory: Memory | None = None,
        on_step: Callable[[dict[str, Any]], None] | None = None,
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
        self._on_step = on_step

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__} name={self.name!r} model={self.model!r}>"

    # ── public API ──────────────────────────────────────────────

    def run(self, task: str) -> AgentResult:
        """Execute the agent on a given *task* string."""
        logger.info("[%s] Starting task: %s", self.name, task[:120])
        self._steps = []  # Reset steps for each run
        messages = self._build_initial_messages(task)
        total_tokens = 0

        for step_num in range(self.max_steps):
            logger.debug("[%s] Step %d/%d", self.name, step_num + 1, self.max_steps)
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
                    step = {"tool": tc["function"]["name"], "result": result}
                    self._steps.append(step)
                    if self._on_step:
                        self._on_step(step)
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tc["id"],
                        "content": result,
                    })
                continue

            # No tool calls → the model produced a final answer
            logger.info("[%s] Completed in %d steps (%d tokens)", self.name, step_num + 1, total_tokens)
            return AgentResult(
                output=message.get("content", ""),
                steps=list(self._steps),
                tokens_used=total_tokens,
            )

        # Reached step limit – return whatever we have
        logger.warning("[%s] Reached max steps (%d)", self.name, self.max_steps)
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
        """Call the LLM with automatic retry and exponential backoff."""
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

        last_exc: Exception | None = None
        for attempt in range(1, self.max_retries + 1):
            try:
                with httpx.Client(timeout=120) as client:
                    resp = client.post(
                        f"{self.base_url}/chat/completions",
                        headers=headers,
                        json=payload,
                    )
                    resp.raise_for_status()
                    return resp.json()
            except (httpx.HTTPStatusError, httpx.TransportError) as exc:
                last_exc = exc
                if attempt < self.max_retries:
                    wait = 2 ** attempt
                    logger.warning(
                        "[%s] LLM request failed (attempt %d/%d): %s – retrying in %ds",
                        self.name, attempt, self.max_retries, exc, wait,
                    )
                    time.sleep(wait)
        raise RuntimeError(f"LLM request failed after {self.max_retries} attempts: {last_exc}")

    def _execute_tool_call(self, tool_call: dict) -> str:
        name = tool_call["function"]["name"]
        try:
            args = json.loads(tool_call["function"]["arguments"])
        except json.JSONDecodeError:
            args = {}
        tool = self.registry.get(name)
        if tool is None:
            logger.error("[%s] Tool not found: %s", self.name, name)
            return f"Error: tool '{name}' not found."
        try:
            logger.debug("[%s] Calling tool %s(%s)", self.name, name, args)
            result = tool.execute(**args)
            # Persist noteworthy results to memory
            self.memory.store(f"[{name}] {json.dumps(args)}", str(result)[:500])
            return str(result)
        except Exception as exc:
            logger.error("[%s] Tool '%s' raised: %s", self.name, name, exc)
            return f"Error running tool '{name}': {exc}"
