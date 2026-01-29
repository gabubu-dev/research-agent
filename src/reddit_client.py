#!/usr/bin/env python3
"""Reddit API client for searching discussions."""

import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional

import aiohttp


class RedditClient:
    """Client for searching Reddit discussions."""
    
    BASE_URL = "https://www.reddit.com"
    OAUTH_URL = "https://oauth.reddit.com"
    
    def __init__(self):
        self.client_id = os.getenv("REDDIT_CLIENT_ID")
        self.client_secret = os.getenv("REDDIT_CLIENT_SECRET")
        self.user_agent = "Research-Agent/1.0 by /u/research_agent"
        self.access_token = None
    
    async def _get_access_token(self) -> str:
        """Get OAuth access token."""
        if self.access_token:
            return self.access_token
        
        if not self.client_id or not self.client_secret:
            # Use public API without auth (limited rate)
            return None
        
        auth = aiohttp.BasicAuth(self.client_id, self.client_secret)
        data = {
            "grant_type": "client_credentials"
        }
        headers = {
            "User-Agent": self.user_agent
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"{self.BASE_URL}/api/v1/access_token",
                auth=auth,
                data=data,
                headers=headers
            ) as resp:
                if resp.status != 200:
                    raise Exception(f"Reddit auth failed: {resp.status}")
                
                token_data = await resp.json()
                self.access_token = token_data.get("access_token")
                return self.access_token
    
    async def search(self, query: str, days: int = 7, limit: int = 15) -> List[Dict]:
        """
        Search Reddit for discussions.
        
        Args:
            query: Search query
            days: Number of days to look back
            limit: Maximum number of results
            
        Returns:
            List of post data
        """
        # Calculate timestamp for date filter
        end_date = datetime.now()
        start_timestamp = int((end_date - timedelta(days=days)).timestamp())
        
        # Try authenticated search first
        try:
            token = await self._get_access_token()
            if token:
                return await self._search_authenticated(query, start_timestamp, limit)
        except Exception as e:
            print(f"  Reddit auth failed, using public API: {e}")
        
        # Fallback to public API
        return await self._search_public(query, limit)
    
    async def _search_authenticated(self, query: str, after_timestamp: int, limit: int) -> List[Dict]:
        """Search using authenticated API."""
        url = f"{self.OAUTH_URL}/search"
        headers = {
            "Authorization": f"bearer {self.access_token}",
            "User-Agent": self.user_agent
        }
        params = {
            "q": query,
            "sort": "new",
            "t": "week" if after_timestamp > int((datetime.now() - timedelta(days=7)).timestamp()) else "month",
            "limit": limit,
            "type": "posts"
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers=headers, params=params) as resp:
                if resp.status != 200:
                    raise Exception(f"Reddit API error: {resp.status}")
                
                data = await resp.json()
                return self._format_posts(data.get("data", {}).get("children", []))
    
    async def _search_public(self, query: str, limit: int) -> List[Dict]:
        """Search using public API (no auth required)."""
        url = f"{self.BASE_URL}/search.json"
        headers = {
            "User-Agent": self.user_agent
        }
        params = {
            "q": query,
            "sort": "new",
            "t": "week",
            "limit": limit
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers=headers, params=params) as resp:
                if resp.status != 200:
                    if resp.status == 429:
                        # Rate limited - return note
                        return [{"_note": "Reddit rate limited. Try again later or set REDDIT_CLIENT_ID and REDDIT_CLIENT_SECRET."}]
                    raise Exception(f"Reddit API error: {resp.status}")
                
                data = await resp.json()
                return self._format_posts(data.get("data", {}).get("children", []))
    
    def _format_posts(self, children: List[Dict]) -> List[Dict]:
        """Format Reddit posts."""
        posts = []
        for child in children:
            data = child.get("data", {})
            
            # Skip if no data
            if not data:
                continue
            
            posts.append({
                "title": data.get("title", ""),
                "selftext": data.get("selftext", ""),
                "subreddit": data.get("subreddit", ""),
                "author": data.get("author", ""),
                "permalink": f"https://reddit.com{data.get('permalink', '')}",
                "url": data.get("url", ""),
                "score": data.get("score", 0),
                "upvotes": data.get("ups", 0),
                "num_comments": data.get("num_comments", 0),
                "created_utc": datetime.fromtimestamp(data.get("created_utc", 0)).isoformat(),
                "is_self": data.get("is_self", False),
                "link_flair_text": data.get("link_flair_text", ""),
                "over_18": data.get("over_18", False)
            })
        
        return posts
