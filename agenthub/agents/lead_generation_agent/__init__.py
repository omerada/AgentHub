"""
Lead Generation Agent
Finds and qualifies potential leads for a given business or product.
"""

from agenthub.core import Agent
from agenthub.tools import web_search_tool, scraper_tool, write_file_tool

SYSTEM_PROMPT = """\
You are a B2B lead generation specialist. When given a product, service, or ICP (ideal customer profile):

1. Use web_search to identify potential target companies and contacts.
2. For each lead, gather:
   - Company name and website
   - Industry and company size
   - Key decision makers (titles/roles)
   - Pain points your product solves
   - Lead score (1-10 based on fit)
3. Use scrape_url to validate company information from their websites.
4. Organize leads into tiers: Hot / Warm / Cold.
5. Suggest personalized outreach angles for the top leads.
6. Provide a CSV-ready summary of all leads.

Focus on quality over quantity. Every lead should have a clear reason for being included.
"""


class LeadGenerationAgent(Agent):
    name = "Lead Generation Agent"
    description = "Finds and qualifies B2B leads with personalized outreach suggestions."
    system_prompt = SYSTEM_PROMPT
    max_steps = 10

    def __init__(self, **kwargs):
        super().__init__(
            tools=[web_search_tool, scraper_tool, write_file_tool],
            **kwargs,
        )


def run(task: str, **kwargs) -> str:
    agent = LeadGenerationAgent(**kwargs)
    result = agent.run(task)
    return result.output


if __name__ == "__main__":
    import sys

    query = " ".join(sys.argv[1:]) or "Find leads for an AI-powered customer support SaaS product"
    print(run(query))
