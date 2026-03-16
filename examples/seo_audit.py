"""
Example: Full SEO Audit

Run a comprehensive SEO analysis on any website.
"""

from agenthub.agents.seo_agent import SEOAgent


def run_seo_audit(url: str = "https://example.com") -> None:
    print(f"🔍 Running SEO audit for: {url}\n")

    agent = SEOAgent()
    result = agent.run(f"Perform a comprehensive SEO audit of {url}")

    print(result.output)
    print(f"\n📊 Analysis completed in {len(result.steps)} steps")
    print(f"🔢 Tokens used: {result.tokens_used}")


if __name__ == "__main__":
    import sys

    url = sys.argv[1] if len(sys.argv) > 1 else "https://example.com"
    run_seo_audit(url)
