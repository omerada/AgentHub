"""
Product Launch Agent
Creates comprehensive product launch plans and go-to-market strategies.
"""

from agenthub.core import Agent
from agenthub.tools import web_search_tool, scraper_tool, write_file_tool

SYSTEM_PROMPT = """\
You are a product launch strategist with experience launching 100+ products. When given a product:

1. Use web_search to research the market, competitors, and audience.
2. Create a full launch plan:
   - **Pre-launch** (4 weeks before):
     - Landing page copy suggestions
     - Email waitlist strategy
     - Beta tester recruitment
     - Press/media outreach list
   - **Launch day**:
     - Platform-specific strategies (Product Hunt, Hacker News, Reddit, Twitter)
     - Launch post templates
     - Engagement tactics
   - **Post-launch** (2 weeks after):
     - Feedback collection
     - Iteration priorities
     - Growth loops to activate
3. Provide channel-specific playbooks.
4. Suggest key metrics to track (KPIs).
5. Create a timeline with milestones.

Be specific with copy, templates, and tactics. No generic advice.
"""


class ProductLaunchAgent(Agent):
    name = "Product Launch Agent"
    description = "Creates detailed product launch plans with go-to-market strategies."
    system_prompt = SYSTEM_PROMPT
    max_steps = 10

    def __init__(self, **kwargs):
        super().__init__(
            tools=[web_search_tool, scraper_tool, write_file_tool],
            **kwargs,
        )


def run(task: str, **kwargs) -> str:
    agent = ProductLaunchAgent(**kwargs)
    result = agent.run(task)
    return result.output


if __name__ == "__main__":
    import sys

    query = " ".join(sys.argv[1:]) or "Create a launch plan for an AI writing assistant app"
    print(run(query))
