"""
Centralized agent registry – single source of truth for all available agents.

Used by both the CLI runner and the API server so the agent list is never duplicated.
"""

from __future__ import annotations

import importlib
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class AgentInfo:
    key: str
    module: str
    display_name: str
    description: str


# ── Registered agents ─────────────────────────────────────────────
AGENTS: list[AgentInfo] = [
    AgentInfo("seo",        "agenthub.agents.seo_agent",                "SEO Website Analyzer",    "Full website SEO audit with actionable recommendations"),
    AgentInfo("startup",    "agenthub.agents.startup_idea_agent",       "Startup Idea Generator",  "Generates and validates startup ideas with market analysis"),
    AgentInfo("twitter",    "agenthub.agents.twitter_agent",            "Twitter Content Agent",   "Creates content calendars, tweets, and thread strategies"),
    AgentInfo("market",     "agenthub.agents.market_research_agent",    "Market Research Agent",   "In-depth market analysis with SWOT and competitive landscape"),
    AgentInfo("code_review","agenthub.agents.code_review_agent",        "Code Review Agent",       "Reviews code for bugs, security issues, and best practices"),
    AgentInfo("blog",       "agenthub.agents.blog_writer_agent",        "Blog Writer Agent",       "SEO-optimized, publication-ready blog posts"),
    AgentInfo("leads",      "agenthub.agents.lead_generation_agent",    "Lead Generation Agent",   "Finds and qualifies B2B leads with outreach suggestions"),
    AgentInfo("trends",     "agenthub.agents.trend_finder_agent",       "Trend Finder Agent",      "Discovers emerging trends with impact analysis"),
    AgentInfo("competitor", "agenthub.agents.competitor_analyzer_agent", "Competitor Analyzer",     "Deep competitive analysis with feature comparison"),
    AgentInfo("launch",     "agenthub.agents.product_launch_agent",     "Product Launch Agent",    "Complete launch plans with go-to-market strategies"),
]

AGENT_MAP: dict[str, AgentInfo] = {a.key: a for a in AGENTS}


def get_agent_module(key: str) -> Any:
    """Dynamically import and return an agent module by its key."""
    info = AGENT_MAP.get(key)
    if info is None:
        raise KeyError(f"Unknown agent: '{key}'. Available: {list(AGENT_MAP.keys())}")
    return importlib.import_module(info.module)


def list_agent_keys() -> list[str]:
    return list(AGENT_MAP.keys())
