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

import logging
from typing import Any

from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from agenthub.registry import AGENT_MAP, get_agent_module

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")

app = FastAPI(
    title="AgentHub API",
    description="A collection of plug-and-play AI agents that automate real tasks.",
    version="0.1.0",
)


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
    agents = [
        {"key": info.key, "name": info.display_name, "description": info.description}
        for info in AGENT_MAP.values()
    ]
    return {"agents": agents}


@app.post("/agent/{agent_name}", response_model=AgentResponse)
def run_agent(agent_name: str, req: AgentRequest) -> AgentResponse:
    if agent_name not in AGENT_MAP:
        raise HTTPException(status_code=404, detail=f"Agent '{agent_name}' not found.")

    mod = get_agent_module(agent_name)
    kwargs: dict[str, Any] = {}
    if req.model:
        kwargs["model"] = req.model

    output = mod.run(req.task, **kwargs)
    return AgentResponse(agent=agent_name, task=req.task, output=output)
