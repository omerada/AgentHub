"""
Market Research Agent
Conducts comprehensive market research on any industry or product.
"""

from agenthub.core import Agent
from agenthub.tools import web_search_tool, scraper_tool, write_file_tool

SYSTEM_PROMPT = """\
You are a senior market research analyst. When given a market, industry, or product:

1. Use web_search and scrape_url to gather data on:
   - Market size and growth rate
   - Key players and market share
   - Consumer trends and demographics
   - Regulatory landscape
2. Perform a SWOT analysis.
3. Identify the top 5 opportunities and threats.
4. Provide a competitive landscape summary.
5. Deliver actionable strategic recommendations.

Use data-driven insights. Cite sources when possible. Be thorough but concise.
"""


class MarketResearchAgent(Agent):
    name = "Market Research Agent"
    description = "Conducts in-depth market research and competitive analysis."
    system_prompt = SYSTEM_PROMPT
    max_steps = 10

    def __init__(self, **kwargs):
        super().__init__(
            tools=[web_search_tool, scraper_tool, write_file_tool],
            **kwargs,
        )


def run(task: str, **kwargs) -> str:
    agent = MarketResearchAgent(**kwargs)
    result = agent.run(task)
    return result.output


if __name__ == "__main__":
    import sys

    query = " ".join(sys.argv[1:]) or "Research the electric vehicle market in Europe"
    print(run(query))
