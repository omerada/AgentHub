"""
API caller tool – make HTTP requests to external APIs.
"""

from __future__ import annotations

import json

import httpx

from agenthub.core.tools import Tool


def call_api(
    url: str,
    method: str = "GET",
    headers: dict | None = None,
    body: str | None = None,
) -> str:
    """Make an HTTP request and return the response body (truncated to 8 000 chars)."""
    headers = headers or {}
    with httpx.Client(timeout=30, follow_redirects=True) as client:
        if method.upper() == "GET":
            resp = client.get(url, headers=headers)
        elif method.upper() == "POST":
            resp = client.post(url, headers=headers, content=body)
        else:
            resp = client.request(method.upper(), url, headers=headers, content=body)
        resp.raise_for_status()

    text = resp.text[:8000]
    # Try to pretty-print JSON responses
    try:
        data = json.loads(text)
        return json.dumps(data, indent=2, ensure_ascii=False)[:8000]
    except json.JSONDecodeError:
        return text


api_caller_tool = Tool(
    name="call_api",
    description="Make an HTTP request (GET/POST) to an external API and return the response.",
    parameters={
        "type": "object",
        "properties": {
            "url": {"type": "string", "description": "The full URL to call."},
            "method": {"type": "string", "description": "HTTP method (GET or POST). Default GET."},
            "headers": {
                "type": "object",
                "description": "Optional HTTP headers as key-value pairs.",
            },
            "body": {"type": "string", "description": "Optional request body (for POST)."},
        },
        "required": ["url"],
    },
    fn=call_api,
)
