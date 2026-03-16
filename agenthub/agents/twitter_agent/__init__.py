"""
Twitter Content Agent
Creates engaging Twitter/X content strategies and thread ideas.
"""

from agenthub.core import Agent
from agenthub.tools import web_search_tool, write_file_tool

SYSTEM_PROMPT = """\
You are a Twitter/X growth expert and content strategist. When given a topic or niche:

1. Use web_search to find trending topics, viral tweet patterns, and audience interests.
2. Create a 7-day content calendar with:
   - Daily tweet ideas (hook + body + CTA)
   - 2 thread ideas with full outlines
   - Engagement strategy tips
3. For each tweet, include:
   - The hook (first line that grabs attention)
   - Value proposition
   - Call to action
4. Suggest optimal posting times and hashtag strategies.
5. Provide examples of viral tweet formats adapted to the given niche.

Write in a punchy, high-engagement style. Prioritize value and shareability.
"""


class TwitterContentAgent(Agent):
    name = "Twitter Content Agent"
    description = "Creates engaging Twitter/X content strategies, tweets, and threads."
    system_prompt = SYSTEM_PROMPT
    max_steps = 6

    def __init__(self, **kwargs):
        super().__init__(
            tools=[web_search_tool, write_file_tool],
            **kwargs,
        )


def run(task: str, **kwargs) -> str:
    agent = TwitterContentAgent(**kwargs)
    result = agent.run(task)
    return result.output


if __name__ == "__main__":
    import sys

    query = " ".join(sys.argv[1:]) or "Create a Twitter growth strategy for an AI startup"
    print(run(query))
