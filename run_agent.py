#!/usr/bin/env python3
"""
AgentHub CLI – Run any agent from the command line.

Usage:
    python run_agent.py <agent_name> "Your task description"
    python run_agent.py --list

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

import logging
import sys

from dotenv import load_dotenv

load_dotenv()

from agenthub.registry import AGENT_MAP, get_agent_module


def _print_agents() -> None:
    print("\nAvailable agents:\n")
    for info in AGENT_MAP.values():
        print(f"  {info.key:<14} {info.display_name} – {info.description}")
    print()


def main() -> None:
    if len(sys.argv) >= 2 and sys.argv[1] in ("--list", "-l"):
        _print_agents()
        return

    if len(sys.argv) < 3:
        print(__doc__)
        _print_agents()
        sys.exit(1)

    agent_key = sys.argv[1].lower()
    task = " ".join(sys.argv[2:])

    if agent_key == "--verbose" or agent_key == "-v":
        logging.basicConfig(level=logging.DEBUG, format="%(levelname)s %(name)s: %(message)s")
        agent_key = sys.argv[2].lower()
        task = " ".join(sys.argv[3:])
    else:
        logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")

    if agent_key not in AGENT_MAP:
        print(f"Unknown agent: '{agent_key}'")
        _print_agents()
        sys.exit(1)

    module = get_agent_module(agent_key)

    info = AGENT_MAP[agent_key]
    print(f"🤖 Running {info.display_name}...")
    print(f"📝 Task: {task}\n")
    print("─" * 60)

    output = module.run(task)
    print(output)


if __name__ == "__main__":
    main()
