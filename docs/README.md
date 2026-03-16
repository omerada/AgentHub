# AgentHub Documentation

## Architecture

AgentHub follows a simple, modular architecture:

```
┌──────────────┐
│   CLI / API  │  ← Entry points (run_agent.py / server.py)
└──────┬───────┘
       │
┌──────▼───────┐
│    Agent     │  ← Base agent with LLM loop + tool calling
└──────┬───────┘
       │
┌──────▼───────┐     ┌──────────┐
│    Tools     │────▶│  Memory   │
└──────────────┘     └──────────┘
```

### Core Components

#### Agent (`agenthub/core/agent.py`)

The base `Agent` class implements a **ReAct-style loop**:

1. Send messages to LLM
2. If LLM requests tool calls → execute tools and feed results back
3. If LLM produces a final answer → return it
4. Repeat up to `max_steps`

#### Tools (`agenthub/core/tools.py`)

Tools are simple callables wrapped with JSON Schema descriptions. The `ToolRegistry` converts them to OpenAI-compatible function calling format.

#### Memory (`agenthub/core/memory.py`)

A lightweight key-value store that persists facts discovered during agent runs. Supports optional disk persistence.

---

## Configuration

### Environment Variables

| Variable              | Description               | Default                        |
| --------------------- | ------------------------- | ------------------------------ |
| `OPENROUTER_API_KEY`  | OpenRouter API key        | —                              |
| `OPENROUTER_BASE_URL` | OpenRouter base URL       | `https://openrouter.ai/api/v1` |
| `OPENAI_API_KEY`      | OpenAI API key (fallback) | —                              |

### Choosing a Model

Pass `model` to any agent:

```python
agent = SEOAgent(model="anthropic/claude-sonnet-4")
```

Or via CLI by using the Python API directly.

---

## API Reference

### Running Agents

```python
from agenthub.agents.seo_agent import SEOAgent

agent = SEOAgent()
result = agent.run("Analyze https://example.com")

print(result.output)    # The final answer
print(result.steps)     # Tool calls made
print(result.tokens_used)  # Total tokens consumed
```

### Creating Custom Agents

Subclass `Agent` and define:

- `name` – Display name
- `description` – One-line description
- `system_prompt` – Instructions for the LLM
- `max_steps` – Maximum reasoning steps

### Creating Custom Tools

```python
from agenthub.core.tools import Tool

tool = Tool(
    name="tool_name",
    description="What this tool does.",
    parameters={ ... },  # JSON Schema
    fn=your_function,
)
```

---

## REST API

Start the server:

```bash
uvicorn server:app --reload --host 0.0.0.0 --port 8000
```

### Endpoints

#### `GET /health`

Returns `{"status": "ok"}`.

#### `GET /agents`

Returns list of all available agents with their names and descriptions.

#### `POST /agent/{agent_name}`

Run an agent.

**Request body:**

```json
{
  "task": "Your task description",
  "model": "openai/gpt-4o-mini" // optional
}
```

**Response:**

```json
{
  "agent": "seo",
  "task": "...",
  "output": "..."
}
```

---

## Advanced Features

### Retry with Backoff

The agent automatically retries failed LLM requests up to `max_retries` times with exponential backoff:

```python
agent = SEOAgent(api_key="...")
agent.max_retries = 5  # default is 3
```

### Step Callbacks

Monitor each reasoning step as it happens:

```python
def on_step(step: dict) -> None:
    print(f"Tool: {step['tool']} → {step['result'][:100]}")

agent = SEOAgent(on_step=on_step)
result = agent.run("Analyze example.com")
```

### Logging

AgentHub uses Python's standard `logging` module under the logger name `agenthub`:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
# Now all agent steps and LLM calls are logged
```

Or from the CLI:

```bash
python run_agent.py -v seo "Analyze example.com"
```

### .env File Support

Create a `.env` file (see `.env.example`) and it will be loaded automatically by the CLI and API server via `python-dotenv`.

### Docker Deployment

```bash
docker compose up --build
# API available at http://localhost:8000
```
