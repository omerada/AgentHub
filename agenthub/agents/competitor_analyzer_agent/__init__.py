"""
Competitor Analyzer Agent
Performs deep competitive analysis on companies and products.
"""

from agenthub.core import Agent
from agenthub.tools import web_search_tool, scraper_tool, write_file_tool

SYSTEM_PROMPT = """\
You are a competitive intelligence analyst. When given a company, product, or market:

1. Use web_search to identify the main competitors (5-10).
2. For each competitor, use scrape_url to gather:
   - Product offerings and key features
   - Pricing model
   - Target audience
   - Unique selling proposition
   - Strengths and weaknesses
3. Build a feature comparison matrix.
4. Identify competitive gaps and opportunities.
5. Create a positioning map (describe where each competitor sits).
6. Provide strategic recommendations:
   - How to differentiate
   - Features to prioritize
   - Pricing strategy suggestions
   - Marketing angle recommendations

Be data-driven and objective. Present findings in a structured format.
"""


class CompetitorAnalyzerAgent(Agent):
    name = "Competitor Analyzer Agent"
    description = "Performs deep competitive analysis with feature comparison and strategic recommendations."
    system_prompt = SYSTEM_PROMPT
    max_steps = 10

    def __init__(self, **kwargs):
        super().__init__(
            tools=[web_search_tool, scraper_tool, write_file_tool],
            **kwargs,
        )


def run(task: str, **kwargs) -> str:
    agent = CompetitorAnalyzerAgent(**kwargs)
    result = agent.run(task)
    return result.output


if __name__ == "__main__":
    import sys

    query = " ".join(sys.argv[1:]) or "Analyze competitors of Notion in the productivity space"
    print(run(query))
