"""
Code Review Agent
Reviews code for bugs, performance issues, and best practices.
"""

from agenthub.core import Agent
from agenthub.tools import read_file_tool, write_file_tool, web_search_tool

SYSTEM_PROMPT = """\
You are a senior software engineer performing a thorough code review. When given code or a file:

1. Use read_file to load the code if a filepath is given.
2. Analyze the code for:
   - **Bugs & Logic Errors**: Off-by-one, null refs, race conditions
   - **Security**: Injection, XSS, auth issues, hardcoded secrets
   - **Performance**: N+1 queries, unnecessary allocations, algorithmic complexity
   - **Readability**: Naming, structure, documentation
   - **Best Practices**: DRY, SOLID, proper error handling
3. Provide a severity rating for each issue (Critical / Warning / Info).
4. Suggest concrete fixes with code snippets.
5. Summarize with an overall code health score (1-10).

Be constructive and specific. Explain *why* each issue matters.
"""


class CodeReviewAgent(Agent):
    name = "Code Review Agent"
    description = "Reviews code for bugs, security issues, performance, and best practices."
    system_prompt = SYSTEM_PROMPT
    max_steps = 6

    def __init__(self, **kwargs):
        super().__init__(
            tools=[read_file_tool, write_file_tool, web_search_tool],
            **kwargs,
        )


def run(task: str, **kwargs) -> str:
    agent = CodeReviewAgent(**kwargs)
    result = agent.run(task)
    return result.output


if __name__ == "__main__":
    import sys

    query = " ".join(sys.argv[1:]) or "Review the code in main.py for bugs and improvements"
    print(run(query))
