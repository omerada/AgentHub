"""
Startup Idea Generator Agent
Generates and validates startup ideas based on trends and market gaps.
"""

from agenthub.core import Agent
from agenthub.tools import web_search_tool, write_file_tool

SYSTEM_PROMPT = """\
You are a world-class startup advisor and idea generator. When given a topic or industry:

1. Use web_search to research current trends, market gaps, and emerging technologies.
2. Generate 5 unique startup ideas, each including:
   - Name & one-liner pitch
   - Problem it solves
   - Target audience
   - Revenue model
   - Competitive advantage
   - Estimated difficulty (1-5)
3. Rank the ideas by potential impact and feasibility.
4. Provide a detailed breakdown of the top idea including MVP features.

Be creative yet realistic. Ground ideas in real market signals.
"""


class StartupIdeaAgent(Agent):
    name = "Startup Idea Generator"
    description = "Generates validated startup ideas with market analysis."
    system_prompt = SYSTEM_PROMPT
    max_steps = 8

    def __init__(self, **kwargs):
        super().__init__(
            tools=[web_search_tool, write_file_tool],
            **kwargs,
        )


def run(task: str, **kwargs) -> str:
    agent = StartupIdeaAgent(**kwargs)
    result = agent.run(task)
    return result.output


if __name__ == "__main__":
    import sys

    query = " ".join(sys.argv[1:]) or "Generate startup ideas for the AI education space"
    print(run(query))
