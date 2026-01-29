#!/usr/bin/env python3
"""GitHub API client for searching repositories."""

import asyncio
import os
from typing import Dict, List, Optional

import aiohttp


class GitHubClient:
    """Client for searching GitHub repositories."""
    
    BASE_URL = "https://api.github.com"
    
    def __init__(self, token: Optional[str] = None):
        self.token = token or os.getenv("GITHUB_TOKEN")
        self.headers = {
            "Accept": "application/vnd.github.v3+json",
            "User-Agent": "Research-Agent/1.0"
        }
        if self.token:
            self.headers["Authorization"] = f"token {self.token}"
    
    async def search_repos(self, query: str, per_page: int = 10) -> List[Dict]:
        """
        Search GitHub repositories by query.
        
        Args:
            query: Search query
            per_page: Number of results to return
            
        Returns:
            List of repository data
        """
        search_query = f"{query} sort:updated"
        url = f"{self.BASE_URL}/search/repositories"
        params = {
            "q": search_query,
            "sort": "updated",
            "order": "desc",
            "per_page": per_page
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers=self.headers, params=params) as resp:
                if resp.status != 200:
                    error_text = await resp.text()
                    raise Exception(f"GitHub API error: {resp.status} - {error_text}")
                
                data = await resp.json()
                repos = data.get("items", [])
                
                # Format results
                formatted = []
                for repo in repos:
                    formatted.append({
                        "name": repo["full_name"],
                        "description": repo["description"] or "No description",
                        "url": repo["html_url"],
                        "stars": repo["stargazers_count"],
                        "forks": repo["forks_count"],
                        "language": repo["language"],
                        "updated_at": repo["updated_at"],
                        "created_at": repo["created_at"],
                        "topics": repo.get("topics", []),
                        "open_issues": repo["open_issues_count"]
                    })
                
                return formatted
    
    async def get_trending(self, language: Optional[str] = None, since: str = "daily") -> List[Dict]:
        """
        Get trending repositories.
        
        Args:
            language: Filter by programming language
            since: daily, weekly, or monthly
            
        Returns:
            List of trending repositories
        """
        # GitHub doesn't have a direct trending API, so we use search with date filter
        date_filter = {
            "daily": "created:>2024-01-01",  # Placeholder, will be calculated
            "weekly": "created:>2024-01-01",
            "monthly": "created:>2024-01-01"
        }
        
        query = f"stars:>100 {date_filter.get(since, '')}"
        if language:
            query += f" language:{language}"
        
        return await self.search_repos(query, per_page=10)
