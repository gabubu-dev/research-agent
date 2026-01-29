#!/usr/bin/env python3
"""
Research Agent - Autonomous research across GitHub, Twitter, arXiv, and Reddit
"""

import argparse
import asyncio
import json
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

from dotenv import load_dotenv

from src.github_client import GitHubClient
from src.twitter_client import TwitterClient
from src.arxiv_client import ArXivClient
from src.reddit_client import RedditClient
from src.synthesizer import Synthesizer
from src.report_generator import ReportGenerator

load_dotenv()


class ResearchAgent:
    """Main research agent orchestrating data collection and report generation."""
    
    def __init__(self):
        self.github = GitHubClient()
        self.twitter = TwitterClient()
        self.arxiv = ArXivClient()
        self.reddit = RedditClient()
        self.synthesizer = Synthesizer()
        self.report_gen = ReportGenerator()
        
    async def research(self, topic: str, days: int = 7, output_dir: str = "reports") -> str:
        """
        Execute full research pipeline on a topic.
        
        Args:
            topic: Research topic/query
            days: How many days back to search
            output_dir: Directory to save reports
            
        Returns:
            Path to generated report
        """
        print(f"🔬 Starting research on: {topic}")
        print(f"📅 Looking back {days} days")
        print("-" * 50)
        
        # Collect data from all sources concurrently
        print("\n📊 Collecting data from sources...")
        
        results = await asyncio.gather(
            self._search_github(topic),
            self._search_twitter(topic, days),
            self._search_arxiv(topic, days),
            self._search_reddit(topic, days),
            return_exceptions=True
        )
        
        # Unpack results
        github_data, twitter_data, arxiv_data, reddit_data = results
        
        # Handle exceptions
        for name, data in [("GitHub", github_data), ("Twitter", twitter_data), 
                          ("arXiv", arxiv_data), ("Reddit", reddit_data)]:
            if isinstance(data, Exception):
                print(f"⚠️  {name} search failed: {data}")
        
        # Compile research data
        research_data = {
            "topic": topic,
            "timestamp": datetime.now().isoformat(),
            "days_searched": days,
            "github": github_data if not isinstance(github_data, Exception) else [],
            "twitter": twitter_data if not isinstance(twitter_data, Exception) else [],
            "arxiv": arxiv_data if not isinstance(arxiv_data, Exception) else [],
            "reddit": reddit_data if not isinstance(reddit_data, Exception) else []
        }
        
        print("\n🧠 Synthesizing findings...")
        synthesis = await self.synthesizer.synthesize(research_data)
        
        print("\n📝 Generating report...")
        report_path = self.report_gen.generate(research_data, synthesis, output_dir)
        
        print(f"\n✅ Report saved to: {report_path}")
        return report_path
    
    async def _search_github(self, topic: str) -> List[Dict]:
        """Search GitHub repositories."""
        print("  🔍 Searching GitHub...")
        return await self.github.search_repos(topic)
    
    async def _search_twitter(self, topic: str, days: int) -> List[Dict]:
        """Search Twitter discussions."""
        print("  🔍 Searching Twitter...")
        return await self.twitter.search(topic, days)
    
    async def _search_arxiv(self, topic: str, days: int) -> List[Dict]:
        """Search arXiv papers."""
        print("  🔍 Searching arXiv...")
        return await self.arxiv.search(topic, days)
    
    async def _search_reddit(self, topic: str, days: int) -> List[Dict]:
        """Search Reddit discussions."""
        print("  🔍 Searching Reddit...")
        return await self.reddit.search(topic, days)


def main():
    parser = argparse.ArgumentParser(
        description="Autonomous Research Agent - Research any topic across multiple sources"
    )
    parser.add_argument(
        "topic",
        help="Research topic or query"
    )
    parser.add_argument(
        "-d", "--days",
        type=int,
        default=7,
        help="Number of days to look back (default: 7)"
    )
    parser.add_argument(
        "-o", "--output",
        default="reports",
        help="Output directory for reports (default: reports)"
    )
    parser.add_argument(
        "--no-github",
        action="store_true",
        help="Skip GitHub search"
    )
    parser.add_argument(
        "--no-twitter",
        action="store_true",
        help="Skip Twitter search"
    )
    parser.add_argument(
        "--no-arxiv",
        action="store_true",
        help="Skip arXiv search"
    )
    parser.add_argument(
        "--no-reddit",
        action="store_true",
        help="Skip Reddit search"
    )
    
    args = parser.parse_args()
    
    agent = ResearchAgent()
    
    try:
        report_path = asyncio.run(agent.research(args.topic, args.days, args.output))
        print(f"\n🎉 Research complete!")
    except KeyboardInterrupt:
        print("\n\n⚠️  Research interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
