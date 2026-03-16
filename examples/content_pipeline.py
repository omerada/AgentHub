"""
Example: Content Marketing Pipeline

Creates a full content marketing strategy:
1. Research trends → 2. Write blog post → 3. Create Twitter threads
"""

from agenthub.agents.trend_finder_agent import TrendFinderAgent
from agenthub.agents.blog_writer_agent import BlogWriterAgent
from agenthub.agents.twitter_agent import TwitterContentAgent


def run_content_pipeline(topic: str = "AI agents in business") -> None:
    print("=" * 60)
    print(f"📝 Content Marketing Pipeline – Topic: {topic}")
    print("=" * 60)

    # Step 1: Research
    print("\n🔍 Researching trends...")
    trends = TrendFinderAgent().run(f"Find trending angles on: {topic}")
    print(f"   Found insights in {len(trends.steps)} steps\n")

    # Step 2: Blog
    print("✍️  Writing blog post...")
    blog = BlogWriterAgent().run(
        f"Write a blog post about '{topic}'. Use these trends:\n{trends.output[:1500]}"
    )
    print(blog.output[:300], "...\n")

    # Step 3: Twitter
    print("🐦 Creating Twitter content...")
    tweets = TwitterContentAgent().run(
        f"Create Twitter content promoting this blog post:\n{blog.output[:1500]}"
    )
    print(tweets.output)

    print("\n✅ Content pipeline complete!")


if __name__ == "__main__":
    import sys

    topic = " ".join(sys.argv[1:]) or "AI agents in business"
    run_content_pipeline(topic)
