#!/usr/bin/env python3
"""arXiv API client for searching academic papers."""

import xml.etree.ElementTree as ET
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from urllib.parse import quote

import aiohttp


class ArXivClient:
    """Client for searching arXiv papers."""
    
    BASE_URL = "http://export.arxiv.org/api/query"
    
    async def search(self, query: str, days: int = 7, max_results: int = 10) -> List[Dict]:
        """
        Search arXiv for papers.
        
        Args:
            query: Search query
            days: Number of days to look back
            max_results: Maximum number of results
            
        Returns:
            List of paper data
        """
        # Calculate date range
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        # Build search query with date filter
        # arXiv uses submittedDate format
        date_filter = f"submittedDate:[{start_date.strftime('%Y%m%d')}0000 TO {end_date.strftime('%Y%m%d')}2359]"
        full_query = f"({query}) AND {date_filter}"
        
        params = {
            "search_query": full_query,
            "start": 0,
            "max_results": max_results,
            "sortBy": "submittedDate",
            "sortOrder": "descending"
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.get(self.BASE_URL, params=params) as resp:
                if resp.status != 200:
                    raise Exception(f"arXiv API error: {resp.status}")
                
                xml_data = await resp.text()
                return self._parse_feed(xml_data)
    
    def _parse_feed(self, xml_data: str) -> List[Dict]:
        """Parse arXiv Atom feed."""
        try:
            root = ET.fromstring(xml_data)
        except ET.ParseError as e:
            raise Exception(f"Failed to parse arXiv XML: {e}")
        
        # Define namespaces
        ns = {
            "atom": "http://www.w3.org/2005/Atom",
            "arxiv": "http://arxiv.org/schemas/atom"
        }
        
        papers = []
        for entry in root.findall("atom:entry", ns):
            # Skip if this is the feed metadata entry
            if entry.find("atom:title", ns) is None:
                continue
            
            title = entry.find("atom:title", ns)
            summary = entry.find("atom:summary", ns)
            published = entry.find("atom:published", ns)
            updated = entry.find("atom:updated", ns)
            id_elem = entry.find("atom:id", ns)
            
            # Get authors
            authors = []
            for author in entry.findall("atom:author", ns):
                name = author.find("atom:name", ns)
                if name is not None:
                    authors.append(name.text)
            
            # Get categories
            categories = []
            for cat in entry.findall("atom:category", ns):
                term = cat.get("term")
                if term:
                    categories.append(term)
            
            # Get arXiv ID from URL
            arxiv_id = ""
            if id_elem is not None:
                arxiv_id = id_elem.text.split("/")[-1] if "/" in id_elem.text else id_elem.text
            
            # Get PDF link
            pdf_url = ""
            for link in entry.findall("atom:link", ns):
                if link.get("title") == "pdf":
                    pdf_url = link.get("href", "")
                    break
            
            papers.append({
                "title": self._clean_text(title.text) if title is not None else "",
                "summary": self._clean_text(summary.text) if summary is not None else "",
                "authors": authors,
                "published": published.text if published is not None else "",
                "updated": updated.text if updated is not None else "",
                "arxiv_id": arxiv_id,
                "categories": categories,
                "url": id_elem.text if id_elem is not None else "",
                "pdf_url": pdf_url
            })
        
        return papers
    
    def _clean_text(self, text: str) -> str:
        """Clean up text from XML."""
        if not text:
            return ""
        # Remove extra whitespace
        return " ".join(text.split())
