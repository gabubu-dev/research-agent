#!/usr/bin/env python3
"""Report generator for creating markdown research reports."""

import os
from datetime import datetime
from pathlib import Path
from typing import Dict, List


class ReportGenerator:
    """Generate structured markdown reports from research data."""
    
    def generate(self, research_data: Dict, synthesis: Dict, output_dir: str) -> str:
        """
        Generate a markdown report.
        
        Args:
            research_data: Raw data from all sources
            synthesis: Synthesized analysis
            output_dir: Directory to save the report
            
        Returns:
            Path to the generated report
        """
        # Create output directory
        out_path = Path(output_dir)
        out_path.mkdir(parents=True, exist_ok=True)
        
        # Generate filename
        topic_slug = research_data["topic"].lower().replace(" ", "-").replace("/", "-")[:50]
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        filename = f"{topic_slug}-{timestamp}.md"
        filepath = out_path / filename
        
        # Build report content
        content = self._build_report(research_data, synthesis)
        
        # Write report
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        
        return str(filepath)
    
    def _build_report(self, research_data: Dict, synthesis: Dict) -> str:
        """Build the markdown report content."""
        topic = research_data["topic"]
        timestamp = research_data["timestamp"]
        days = research_data["days_searched"]
        
        report = f"""# Research Report: {topic}

**Generated:** {datetime.fromisoformat(timestamp).strftime("%Y-%m-%d %H:%M:%S")}  
**Search Period:** Last {days} days  
**Sources:** GitHub, Twitter/X, arXiv, Reddit

---

## Executive Summary

{synthesis.get('summary', 'No summary available.')}

---

## Key Findings

"""
        
        # Add key findings
        findings = synthesis.get("key_findings", [])
        if findings:
            for finding in findings:
                report += f"- {finding}\n"
        else:
            report += "_No key findings generated._\n"
        
        report += "\n---\n\n## Trending Projects & Repositories\n\n"
        
        # Add GitHub repositories
        github = research_data.get("github", [])
        trending = synthesis.get("trending_projects", [])
        
        if github and len(github) > 0 and not (len(github) == 1 and "_note" in github[0]):
            report += "### GitHub Repositories\n\n"
            for repo in github[:8]:
                if "_note" in repo:
                    continue
                report += f"#### [{repo.get('name', 'N/A')}]({repo.get('url', '#')})\n\n"
                report += f"- **Stars:** {repo.get('stars', 0):,} | **Forks:** {repo.get('forks', 0):,} | **Language:** {repo.get('language', 'N/A')}\n"
                report += f"- **Description:** {repo.get('description', 'N/A')}\n"
                if repo.get('topics'):
                    report += f"- **Topics:** {', '.join(repo.get('topics', []))}\n"
                report += f"- **Last Updated:** {repo.get('updated_at', 'N/A')[:10]}\n\n"
        else:
            report += "_No GitHub repositories found._\n"
        
        # Add trending projects from synthesis
        if trending:
            report += "### Highlighted Trending Projects\n\n"
            for project in trending:
                report += f"- {project}\n"
            report += "\n"
        
        report += "---\n\n## Recent Academic Papers\n\n"
        
        # Add arXiv papers
        arxiv = research_data.get("arxiv", [])
        if arxiv and len(arxiv) > 0:
            for paper in arxiv[:8]:
                report += f"### {paper.get('title', 'N/A')}\n\n"
                report += f"- **Authors:** {', '.join(paper.get('authors', [])[:5])}{'...' if len(paper.get('authors', [])) > 5 else ''}\n"
                report += f"- **Categories:** {', '.join(paper.get('categories', []))}\n"
                report += f"- **Published:** {paper.get('published', 'N/A')[:10]}\n"
                report += f"- **URL:** [{paper.get('arxiv_id', 'N/A')}]({paper.get('url', '#')})\n"
                if paper.get('pdf_url'):
                    report += f"- **PDF:** [Download]({paper.get('pdf_url')})\n"
                
                summary = paper.get('summary', '')
                if summary:
                    # Truncate long summaries
                    if len(summary) > 500:
                        summary = summary[:500] + "..."
                    report += f"\n**Abstract:** {summary}\n"
                report += "\n"
        else:
            report += "_No recent arXiv papers found._\n\n"
        
        report += "---\n\n## Community Discussions\n\n"
        
        # Add Twitter discussions
        twitter = research_data.get("twitter", [])
        if twitter and len(twitter) > 0:
            report += "### Twitter/X Highlights\n\n"
            for tweet in twitter[:6]:
                if "_note" in tweet:
                    report += f"_{tweet.get('_note')}_\n\n"
                    continue
                report += f"**@{tweet.get('author', 'N/A')}** - {tweet.get('created_at', 'N/A')[:10]}\n\n"
                report += f"> {tweet.get('text', 'N/A')}\n\n"
                report += f"👍 {tweet.get('likes', 0)}  🔄 {tweet.get('retweets', 0)}  💬 {tweet.get('replies', 0)}\n\n"
                report += f"[View Tweet]({tweet.get('url', '#')})\n\n---\n\n"
        else:
            report += "_No Twitter discussions found._\n\n"
        
        # Add Reddit discussions
        reddit = research_data.get("reddit", [])
        important_discussions = synthesis.get("important_discussions", [])
        
        if reddit and len(reddit) > 0:
            report += "### Reddit Discussions\n\n"
            for post in reddit[:6]:
                if "_note" in post:
                    report += f"_{post.get('_note')}_\n\n"
                    continue
                report += f"#### [{post.get('title', 'N/A')}]({post.get('permalink', '#')})\n\n"
                report += f"- **Subreddit:** r/{post.get('subreddit', 'N/A')}\n"
                report += f"- **Author:** u/{post.get('author', 'N/A')}\n"
                report += f"- **Score:** {post.get('score', 0)} | **Comments:** {post.get('num_comments', 0)}\n"
                report += f"- **Posted:** {post.get('created_utc', 'N/A')[:10]}\n"
                
                if post.get('selftext'):
                    text = post.get('selftext', '')
                    if len(text) > 400:
                        text = text[:400] + "..."
                    report += f"\n{text}\n"
                report += "\n---\n\n"
        else:
            report += "_No Reddit discussions found._\n\n"
        
        # Add important discussions from synthesis
        if important_discussions:
            report += "### Key Discussion Themes\n\n"
            for discussion in important_discussions:
                report += f"- {discussion}\n"
            report += "\n"
        
        report += "---\n\n## Recent Developments\n\n"
        
        developments = synthesis.get("recent_developments", [])
        if developments:
            for dev in developments:
                report += f"- {dev}\n"
        else:
            report += "_No specific developments identified._\n"
        
        report += "\n---\n\n## Research Trends\n\n"
        
        trends = synthesis.get("research_trends", [])
        if trends:
            for trend in trends:
                report += f"- {trend}\n"
        else:
            report += "_No specific trends identified._\n"
        
        report += "\n---\n\n## Recommendations\n\n"
        
        recommendations = synthesis.get("recommendations", [])
        if recommendations:
            for rec in recommendations:
                report += f"- {rec}\n"
        else:
            report += "_No recommendations generated._\n"
        
        report += f"""
---

## Methodology

This report was automatically generated by the Research Agent, which searches across:

1. **GitHub** - For open-source projects and repositories
2. **Twitter/X** - For social discussions and community sentiment
3. **arXiv** - For academic papers and research
4. **Reddit** - For community discussions and questions

Data was collected for the last {days} days and synthesized using AI analysis.

---

*Report generated by [Research Agent](https://github.com/gabubu/research-agent)*
"""
        
        return report
