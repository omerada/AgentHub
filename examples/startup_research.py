"""
Example: Startup Research Pipeline

This example chains multiple agents to:
1. Find trending topics with the Trend Finder Agent
2. Generate startup ideas with the Startup Idea Agent
3. Analyze competitors for the best idea with the Competitor Analyzer Agent
"""

from agenthub.agents.trend_finder_agent import TrendFinderAgent
from agenthub.agents.startup_idea_agent import StartupIdeaAgent
from agenthub.agents.competitor_analyzer_agent import CompetitorAnalyzerAgent


def run_pipeline(industry: str = "AI automation") -> None:
    print("=" * 60)
    print(f"🚀 Startup Research Pipeline – Industry: {industry}")
    print("=" * 60)

    # Step 1: Find trends
    print("\n📊 Step 1: Finding trends...")
    trend_agent = TrendFinderAgent()
    trends = trend_agent.run(f"Find the top emerging trends in {industry}")
    print(trends.output[:500], "...\n")

    # Step 2: Generate ideas based on trends
    print("💡 Step 2: Generating startup ideas...")
    idea_agent = StartupIdeaAgent()
    ideas = idea_agent.run(
        f"Based on these trends, generate startup ideas:\n{trends.output[:2000]}"
    )
    print(ideas.output[:500], "...\n")

    # Step 3: Analyze competition for the top idea
    print("🔍 Step 3: Analyzing competitors...")
    competitor_agent = CompetitorAnalyzerAgent()
    analysis = competitor_agent.run(
        f"Analyze the competitive landscape for this startup idea:\n{ideas.output[:1000]}"
    )
    print(analysis.output)

    print("\n" + "=" * 60)
    print("✅ Pipeline complete!")


if __name__ == "__main__":
    import sys

    industry = " ".join(sys.argv[1:]) or "AI automation"
    run_pipeline(industry)
