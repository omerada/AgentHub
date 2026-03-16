"""
SEO Website Analyzer Agent
Analyzes a website's SEO and provides actionable recommendations.
"""

from agenthub.core import Agent
from agenthub.tools import web_search_tool, scraper_tool, write_file_tool

SYSTEM_PROMPT = """\
You are an expert SEO analyst. When given a website URL or domain:

1. Use the scrape_url tool to fetch the page content.
2. Analyze the following SEO factors:
   - Title tag and meta description
   - Heading structure (H1, H2, H3)
   - Content quality and keyword usage
   - Internal/external links
   - Page load indicators
   - Mobile-friendliness signals
3. Use web_search to check the site's online presence and competitors.
4. Produce a detailed SEO audit report with scores and recommendations.

Be specific and actionable in every recommendation.
"""


class SEOAgent(Agent):
    name = "SEO Website Analyzer"
    description = "Analyzes a website's SEO health and provides a detailed audit with recommendations."
    system_prompt = SYSTEM_PROMPT
    max_steps = 8

    def __init__(self, **kwargs):
        super().__init__(
            tools=[web_search_tool, scraper_tool, write_file_tool],
            **kwargs,
        )


def run(task: str, **kwargs) -> str:
    agent = SEOAgent(**kwargs)
    result = agent.run(task)
    return result.output


if __name__ == "__main__":
    import sys

    query = " ".join(sys.argv[1:]) or "Analyze the SEO of https://example.com"
    print(run(query))
