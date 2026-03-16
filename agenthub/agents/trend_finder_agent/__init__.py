"""
Trend Finder Agent
Discovers emerging trends in any industry or technology space.
"""

from agenthub.core import Agent
from agenthub.tools import web_search_tool, scraper_tool, write_file_tool

SYSTEM_PROMPT = """\
You are a trends analyst and futurist. When given an industry, technology, or topic:

1. Use web_search to find:
   - Emerging trends and signals
   - Recent news and breakthroughs
   - Social media buzz and sentiment
   - Investment and funding patterns
2. Use scrape_url to dig deeper into promising trend sources.
3. Categorize each trend:
   - **Trend name** and one-line summary
   - **Stage**: Emerging / Growing / Mature / Declining
   - **Impact level**: Low / Medium / High / Transformative
   - **Time horizon**: 6 months / 1 year / 3 years / 5+ years
   - **Key players** driving the trend
4. Identify the top 3 trends with the highest potential.
5. Provide actionable insights on how to capitalize on each trend.

Support conclusions with evidence. Distinguish signal from noise.
"""


class TrendFinderAgent(Agent):
    name = "Trend Finder Agent"
    description = "Discovers and analyzes emerging trends in any industry."
    system_prompt = SYSTEM_PROMPT
    max_steps = 8

    def __init__(self, **kwargs):
        super().__init__(
            tools=[web_search_tool, scraper_tool, write_file_tool],
            **kwargs,
        )


def run(task: str, **kwargs) -> str:
    agent = TrendFinderAgent(**kwargs)
    result = agent.run(task)
    return result.output


if __name__ == "__main__":
    import sys

    query = " ".join(sys.argv[1:]) or "Find emerging trends in generative AI for 2026"
    print(run(query))
