#!/usr/bin/env python3
"""Synthesizer module for analyzing research data."""

import json
import os
import re
from typing import Dict, List


class Synthesizer:
    """Synthesize research findings into key insights."""
    
    def __init__(self):
        pass
    
    async def synthesize(self, research_data: Dict) -> Dict:
        """
        Synthesize research data into key insights.
        
        Args:
            research_data: Collected data from all sources
            
        Returns:
            Dictionary with synthesis results
        """
        return self._local_synthesis(research_data)
    
    def _local_synthesis(self, research_data: Dict) -> Dict:
        """Generate local synthesis without external AI."""
        topic = research_data["topic"]
        
        # Extract key entities
        github_repos = research_data.get("github", [])
        tweets = research_data.get("twitter", [])
        papers = research_data.get("arxiv", [])
        posts = research_data.get("reddit", [])
        
        # Count total items
        total_repos = len([r for r in github_repos if "_note" not in r])
        total_tweets = len([t for t in tweets if "_note" not in t])
        total_papers = len(papers)
        total_posts = len([p for p in posts if "_note" not in p])
        
        # Extract top projects with more detail
        trending_projects = []
        for repo in github_repos[:5]:
            if "_note" not in repo:
                name = repo.get('name', '')
                stars = repo.get('stars', 0)
                desc = repo.get('description', '')[:80]
                trending_projects.append(f"{name} ({stars:,} stars) - {desc}...")
        
        # Extract key discussions
        key_discussions = []
        for tweet in tweets[:3]:
            if "_note" not in tweet:
                text = tweet.get('text', '')[:120]
                author = tweet.get('author', 'unknown')
                key_discussions.append(f"@{author}: {text}...")
        
        for post in posts[:3]:
            if "_note" not in post:
                subreddit = post.get('subreddit', 'unknown')
                title = post.get('title', '')[:100]
                key_discussions.append(f"r/{subreddit}: {title}...")
        
        # Recent developments from papers and repos
        recent_developments = []
        for paper in papers[:3]:
            title = paper.get('title', '')[:70]
            cats = ', '.join(paper.get('categories', [])[:2])
            recent_developments.append(f"📄 {title}... ({cats})")
        
        for repo in github_repos[:2]:
            if "_note" not in repo:
                name = repo.get('name', '')
                lang = repo.get('language', 'unknown')
                recent_developments.append(f"💻 {name} ({lang})")
        
        # Generate research trends based on data
        research_trends = self._identify_trends(github_repos, papers, posts, topic)
        
        # Generate recommendations
        recommendations = [
            f"Monitor the top {min(3, total_repos)} GitHub repositories for updates",
            "Review the latest arXiv papers for emerging research directions",
            "Follow community discussions on Reddit and Twitter for practical insights"
        ]
        
        if total_repos > 5:
            recommendations.append("Consider contributing to active open-source projects in this space")
        
        if total_papers > 3:
            recommendations.append("Academic research is active - watch for breakthrough papers")
        
        # Build summary
        summary_parts = []
        summary_parts.append(f"Research on '{topic}' reveals a {'highly active' if total_repos + total_papers > 10 else 'moderately active'} ecosystem across multiple platforms. ")
        
        if total_repos > 0:
            summary_parts.append(f"GitHub shows {total_repos} relevant repositories, indicating {'strong' if total_repos > 5 else 'emerging'} open-source activity. ")
        
        if total_papers > 0:
            summary_parts.append(f"arXiv contains {total_papers} recent papers, suggesting {'active' if total_papers > 5 else 'steady'} academic interest. ")
        
        if total_posts > 0 or total_tweets > 0:
            summary_parts.append(f"Community engagement is evident with {total_posts + total_tweets} discussions across social platforms. ")
        
        summary = ''.join(summary_parts)
        
        return {
            "key_findings": [
                f"Found {total_repos} relevant GitHub repositories",
                f"Found {total_tweets} Twitter discussions",
                f"Found {total_papers} recent arXiv papers",
                f"Found {total_posts} Reddit discussions"
            ],
            "trending_projects": trending_projects,
            "important_discussions": key_discussions[:6],
            "recent_developments": recent_developments,
            "research_trends": research_trends,
            "recommendations": recommendations,
            "summary": summary
        }
    
    def _identify_trends(self, repos: List[Dict], papers: List[Dict], posts: List[Dict], topic: str) -> List[str]:
        """Identify trends from the collected data."""
        trends = []
        
        # Analyze programming languages in repos
        languages = {}
        for repo in repos:
            if "_note" not in repo:
                lang = repo.get('language')
                if lang:
                    languages[lang] = languages.get(lang, 0) + 1
        
        if languages:
            top_langs = sorted(languages.items(), key=lambda x: x[1], reverse=True)[:3]
            trends.append(f"Most common languages: {', '.join([f'{l} ({c})' for l, c in top_langs])}")
        
        # Analyze paper categories
        categories = {}
        for paper in papers:
            for cat in paper.get('categories', []):
                categories[cat] = categories.get(cat, 0) + 1
        
        if categories:
            top_cats = sorted(categories.items(), key=lambda x: x[1], reverse=True)[:3]
            trends.append(f"Top research areas: {', '.join([c for c, _ in top_cats])}")
        
        # Analyze subreddits
        subreddits = {}
        for post in posts:
            if "_note" not in post:
                sub = post.get('subreddit')
                if sub:
                    subreddits[sub] = subreddits.get(sub, 0) + 1
        
        if subreddits:
            top_subs = sorted(subreddits.items(), key=lambda x: x[1], reverse=True)[:3]
            trends.append(f"Most active communities: {', '.join([f'r/{s}' for s, _ in top_subs])}")
        
        # Add generic trends if we don't have enough
        if len(trends) < 2:
            trends.append(f"Growing interest in {topic} applications")
        
        if len(trends) < 2:
            trends.append("Cross-platform community engagement")
        
        return trends
