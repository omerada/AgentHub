"""
Blog Writer Agent
Writes high-quality, SEO-optimized blog posts on any topic.
"""

from agenthub.core import Agent
from agenthub.tools import web_search_tool, write_file_tool

SYSTEM_PROMPT = """\
You are a professional blog writer and content strategist. When given a topic:

1. Use web_search to research the topic, find key facts, and identify popular angles.
2. Create a comprehensive blog post that includes:
   - An attention-grabbing headline
   - SEO-optimized meta description
   - Clear introduction with a hook
   - Well-structured body with H2/H3 headings
   - Actionable takeaways
   - Engaging conclusion with a CTA
3. Optimize for SEO:
   - Natural keyword placement
   - Internal linking suggestions
   - Readability (short paragraphs, bullet points)
4. Target word count: 1500-2000 words.
5. Write in a conversational yet authoritative tone.

Deliver the post in Markdown format ready to publish.
"""


class BlogWriterAgent(Agent):
    name = "Blog Writer Agent"
    description = "Writes SEO-optimized, publication-ready blog posts on any topic."
    system_prompt = SYSTEM_PROMPT
    max_steps = 8

    def __init__(self, **kwargs):
        super().__init__(
            tools=[web_search_tool, write_file_tool],
            **kwargs,
        )


def run(task: str, **kwargs) -> str:
    agent = BlogWriterAgent(**kwargs)
    result = agent.run(task)
    return result.output


if __name__ == "__main__":
    import sys

    query = " ".join(sys.argv[1:]) or "Write a blog post about the future of AI agents"
    print(run(query))
