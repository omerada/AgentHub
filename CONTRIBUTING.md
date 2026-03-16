# Contributing to AgentHub

Thanks for your interest in contributing! 🎉

## How to Contribute

### Adding a New Agent

1. Create a folder: `agenthub/agents/your_agent/`
2. Add an `__init__.py` with:
   - A class inheriting from `Agent`
   - A `run(task, **kwargs)` function
   - A `SYSTEM_PROMPT` with clear instructions
3. Register your agent in `run_agent.py` and `server.py`
4. Test it manually
5. Submit a PR

### Agent Template

```python
from agenthub.core import Agent
from agenthub.tools import web_search_tool

SYSTEM_PROMPT = """You are an expert at ..."""

class MyAgent(Agent):
    name = "My Agent"
    description = "One-line description."
    system_prompt = SYSTEM_PROMPT
    max_steps = 8

    def __init__(self, **kwargs):
        super().__init__(tools=[web_search_tool], **kwargs)

def run(task: str, **kwargs) -> str:
    return MyAgent(**kwargs).run(task).output

if __name__ == "__main__":
    import sys
    print(run(" ".join(sys.argv[1:]) or "default task"))
```

### Adding a New Tool

1. Create a file in `agenthub/tools/`
2. Define a function and wrap it in a `Tool` object
3. Export it from `agenthub/tools/__init__.py`

### Code Style

- We use **Ruff** for linting and formatting
- Run `ruff check .` and `ruff format .` before submitting
- Follow existing patterns in the codebase

### Pull Request Process

1. Fork the repo and create a feature branch
2. Make your changes
3. Ensure tests pass: `pytest tests/ -v`
4. Ensure code passes linting: `ruff check .`
5. Write a clear PR description
6. Submit!

## Reporting Issues

Please open a GitHub issue with:

- A clear description of the problem
- Steps to reproduce
- Expected vs actual behavior
- Your Python version and OS
