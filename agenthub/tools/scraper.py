"""
Web scraper tool – fetch a URL and extract the visible text content.
"""

from __future__ import annotations

import re

import httpx

from agenthub.core.tools import Tool


def scrape_url(url: str, max_length: int = 8000) -> str:
    """Fetch *url* and return the visible text (stripped of HTML tags)."""
    headers = {"User-Agent": "Mozilla/5.0 (AgentHub/0.1)"}
    with httpx.Client(timeout=20, follow_redirects=True) as client:
        resp = client.get(url, headers=headers)
        resp.raise_for_status()
        html = resp.text

    # Strip script / style blocks, then tags
    text = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", html, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text[:max_length]


scraper_tool = Tool(
    name="scrape_url",
    description="Fetch a webpage URL and return its visible text content.",
    parameters={
        "type": "object",
        "properties": {
            "url": {"type": "string", "description": "The URL to scrape."},
            "max_length": {"type": "integer", "description": "Max chars to return (default 8000)."},
        },
        "required": ["url"],
    },
    fn=scrape_url,
)
