"""
AgentHub API Server – Expose all agents via a REST API.

Run:
    uvicorn server:app --reload

Endpoints:
    POST /agent/{agent_name}  – Run an agent with a task
    GET  /agents              – List available agents
    GET  /health              – Health check
"""

from __future__ import annotations

import importlib
from typing import Any

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(
    title="AgentHub API",
    description="A collection of plug-and-play AI agents that automate real tasks.",
    version="0.1.0",
)

AGENT_MAP: dict[str, str] = {
    "seo": "agenthub.agents.seo_agent",
    "startup": "agenthub.agents.startup_idea_agent",
    "twitter": "agenthub.agents.twitter_agent",
    "market": "agenthub.agents.market_research_agent",
    "code_review": "agenthub.agents.code_review_agent",
    "blog": "agenthub.agents.blog_writer_agent",
    "leads": "agenthub.agents.lead_generation_agent",
    "trends": "agenthub.agents.trend_finder_agent",
    "competitor": "agenthub.agents.competitor_analyzer_agent",
    "launch": "agenthub.agents.product_launch_agent",
}


class AgentRequest(BaseModel):
    task: str
    model: str | None = None


class AgentResponse(BaseModel):
    agent: str
    task: str
    output: str


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/agents")
def list_agents() -> dict[str, Any]:
    agents = []
    for key, module_path in AGENT_MAP.items():
        mod = importlib.import_module(module_path)
        agent_cls = _get_agent_class(mod)
        agents.append({
            "key": key,
            "name": agent_cls.name if agent_cls else key,
            "description": agent_cls.description if agent_cls else "",
        })
    return {"agents": agents}


@app.post("/agent/{agent_name}", response_model=AgentResponse)
def run_agent(agent_name: str, req: AgentRequest) -> AgentResponse:
    if agent_name not in AGENT_MAP:
        raise HTTPException(status_code=404, detail=f"Agent '{agent_name}' not found.")

    mod = importlib.import_module(AGENT_MAP[agent_name])
    kwargs = {}
    if req.model:
        kwargs["model"] = req.model

    output = mod.run(req.task, **kwargs)
    return AgentResponse(agent=agent_name, task=req.task, output=output)


def _get_agent_class(mod: Any) -> Any:
    """Return the first Agent subclass defined in a module."""
    from agenthub.core import Agent

    for attr_name in dir(mod):
        attr = getattr(mod, attr_name)
        if isinstance(attr, type) and issubclass(attr, Agent) and attr is not Agent:
            return attr
    return None
