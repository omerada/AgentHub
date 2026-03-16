#!/usr/bin/env python3
"""
AgentHub CLI – Run any agent from the command line.

Usage:
    python run_agent.py <agent_name> "Your task description"

Examples:
    python run_agent.py seo "Analyze the SEO of https://example.com"
    python run_agent.py startup "Generate AI education startup ideas"
    python run_agent.py twitter "Create content strategy for a SaaS brand"
    python run_agent.py market "Research the EV market in Europe"
    python run_agent.py code_review "Review the code in main.py"
    python run_agent.py blog "Write about the future of AI agents"
    python run_agent.py leads "Find leads for an AI customer support tool"
    python run_agent.py trends "Find emerging AI trends for 2026"
    python run_agent.py competitor "Analyze Notion competitors"
    python run_agent.py launch "Create a launch plan for an AI writing app"
"""

from __future__ import annotations

import sys

AGENT_MAP = {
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


def main() -> None:
    if len(sys.argv) < 3:
        print(__doc__)
        print("Available agents:", ", ".join(AGENT_MAP.keys()))
        sys.exit(1)

    agent_key = sys.argv[1].lower()
    task = " ".join(sys.argv[2:])

    if agent_key not in AGENT_MAP:
        print(f"Unknown agent: '{agent_key}'")
        print("Available agents:", ", ".join(AGENT_MAP.keys()))
        sys.exit(1)

    # Dynamic import
    import importlib
    module = importlib.import_module(AGENT_MAP[agent_key])

    print(f"🤖 Running {agent_key} agent...")
    print(f"📝 Task: {task}\n")
    print("─" * 60)

    output = module.run(task)
    print(output)


if __name__ == "__main__":
    main()
