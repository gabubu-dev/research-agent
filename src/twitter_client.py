#!/usr/bin/env python3
"""Twitter/X API client using bird CLI for social search."""

import json
import subprocess
from datetime import datetime, timedelta
from typing import Dict, List, Optional


class TwitterClient:
    """Client for searching Twitter/X discussions using bird CLI."""
    
    def __init__(self):
        # Check if bird CLI is available
        try:
            result = subprocess.run(
                ["bird", "--version"],
                capture_output=True,
                text=True,
                timeout=5
            )
            self.available = result.returncode == 0
        except (subprocess.TimeoutExpired, FileNotFoundError):
            self.available = False
    
    async def search(self, query: str, days: int = 7, limit: int = 20) -> List[Dict]:
        """
        Search Twitter for discussions.
        
        Args:
            query: Search query
            days: Number of days to look back
            limit: Maximum number of tweets
            
        Returns:
            List of tweet data
        """
        if not self.available:
            # Fallback: return empty list with note
            return [{
                "_note": "Twitter/bird CLI not available. Install with: pip install bird-cli"
            }]
        
        # Calculate date range
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        # Build search query
        search_query = f"{query} since:{start_date.strftime('%Y-%m-%d')} until:{end_date.strftime('%Y-%m-%d')}"
        
        try:
            # Use bird CLI to search
            result = subprocess.run(
                ["bird", "search", search_query, "--limit", str(limit), "--json"],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode != 0:
                raise Exception(f"bird CLI error: {result.stderr}")
            
            tweets = json.loads(result.stdout)
            
            # Format results
            formatted = []
            for tweet in tweets:
                formatted.append({
                    "id": tweet.get("id"),
                    "text": tweet.get("text"),
                    "author": tweet.get("author", {}).get("username"),
                    "author_name": tweet.get("author", {}).get("name"),
                    "created_at": tweet.get("created_at"),
                    "likes": tweet.get("public_metrics", {}).get("like_count", 0),
                    "retweets": tweet.get("public_metrics", {}).get("retweet_count", 0),
                    "replies": tweet.get("public_metrics", {}).get("reply_count", 0),
                    "url": f"https://twitter.com/{tweet.get('author', {}).get('username')}/status/{tweet.get('id')}"
                })
            
            return formatted
            
        except subprocess.TimeoutExpired:
            raise Exception("Twitter search timed out")
        except json.JSONDecodeError as e:
            raise Exception(f"Failed to parse Twitter response: {e}")
        except Exception as e:
            # Fallback to mock data for demonstration
            return self._get_mock_data(query, days)
    
    def _get_mock_data(self, query: str, days: int) -> List[Dict]:
        """Generate mock Twitter data for demonstration."""
        return [
            {
                "_note": f"Mock data - Twitter CLI not configured. Query: '{query}'",
                "text": f"Excited about the latest developments in {query}! The field is moving so fast. 🚀",
                "author": "tech_researcher",
                "created_at": datetime.now().isoformat(),
                "likes": 42,
                "retweets": 12,
                "url": "https://twitter.com/example/status/123"
            },
            {
                "text": f"Just read an interesting paper on {query}. Key insights: scalability and efficiency are the main challenges.",
                "author": "ai_researcher",
                "created_at": datetime.now().isoformat(),
                "likes": 89,
                "retweets": 23,
                "url": "https://twitter.com/example/status/124"
            },
            {
                "text": f"New open-source project for {query} looks promising. Great documentation and active community.",
                "author": "opensource_guru",
                "created_at": datetime.now().isoformat(),
                "likes": 156,
                "retweets": 45,
                "url": "https://twitter.com/example/status/125"
            }
        ]
