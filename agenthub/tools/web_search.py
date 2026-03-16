"""
Web search tool – uses DuckDuckGo HTML to perform quick searches.
No API key required.
"""

from __future__ import annotations

import re
from urllib.parse import quote_plus

import httpx

from agenthub.core.tools import Tool


def web_search(query: str, max_results: int = 5) -> str:
    """Search the web via DuckDuckGo and return a summary of results."""
    url = f"https://html.duckduckgo.com/html/?q={quote_plus(query)}"
    headers = {"User-Agent": "Mozilla/5.0 (AgentHub/0.1)"}
    with httpx.Client(timeout=15, follow_redirects=True) as client:
        resp = client.get(url, headers=headers)
        resp.raise_for_status()
        html = resp.text

    # Extract result snippets with a simple regex
    results: list[str] = []
    for match in re.finditer(
        r'<a rel="nofollow" class="result__a" href="([^"]+)"[^>]*>(.*?)</a>.*?'
        r'<a class="result__snippet"[^>]*>(.*?)</a>',
        html,
        re.DOTALL,
    ):
        link, title, snippet = match.group(1), match.group(2), match.group(3)
        title = re.sub(r"<.*?>", "", title).strip()
        snippet = re.sub(r"<.*?>", "", snippet).strip()
        results.append(f"- [{title}]({link})\n  {snippet}")
        if len(results) >= max_results:
            break

    return "\n\n".join(results) if results else "No results found."


web_search_tool = Tool(
    name="web_search",
    description="Search the web for information. Returns titles, links and snippets.",
    parameters={
        "type": "object",
        "properties": {
            "query": {"type": "string", "description": "The search query."},
            "max_results": {"type": "integer", "description": "Max results to return (default 5)."},
        },
        "required": ["query"],
    },
    fn=web_search,
)
