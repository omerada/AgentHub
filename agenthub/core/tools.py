"""
Tool abstraction – every tool is a simple callable with a JSON-schema description.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable


@dataclass
class Tool:
    """Lightweight wrapper that exposes a function as an LLM-callable tool."""

    name: str
    description: str
    parameters: dict[str, Any]  # JSON Schema for the function parameters
    fn: Callable[..., Any] | None = None

    def __repr__(self) -> str:
        return f"<Tool name={self.name!r}>"

    def execute(self, **kwargs: Any) -> Any:
        if self.fn is None:
            raise RuntimeError(f"Tool '{self.name}' has no callable attached.")
        return self.fn(**kwargs)


class ToolRegistry:
    """Container for a set of tools available to an agent."""

    def __init__(self) -> None:
        self._tools: dict[str, Tool] = {}

    def register(self, tool: Tool) -> None:
        self._tools[tool.name] = tool

    def get(self, name: str) -> Tool | None:
        return self._tools.get(name)

    def to_openai_schema(self) -> list[dict]:
        """Return the OpenAI-compatible ``tools`` array."""
        return [
            {
                "type": "function",
                "function": {
                    "name": t.name,
                    "description": t.description,
                    "parameters": t.parameters,
                },
            }
            for t in self._tools.values()
        ]
