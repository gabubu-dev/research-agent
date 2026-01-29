# Research Agent

An autonomous research agent that searches across GitHub, Twitter/X, arXiv, and Reddit to compile structured reports on any topic.

## Features

- 🔍 **Multi-source search**: GitHub repos, Twitter discussions, arXiv papers, Reddit posts
- 🤖 **AI synthesis**: Uses Kimi to analyze and synthesize findings
- 📝 **Structured reports**: Generates clean Markdown reports with all findings
- ⚡ **Concurrent collection**: Gathers data from all sources in parallel
- 🔧 **Configurable**: Choose which sources to search

## Installation

```bash
# Clone the repository
git clone https://github.com/gabubu/research-agent.git
cd research-agent

# Install dependencies
pip install -r requirements.txt

# Set up environment variables (optional but recommended)
cp .env.example .env
# Edit .env with your API tokens
```

### Optional: Twitter Setup

For Twitter/X search, install bird CLI:

```bash
pip install bird-cli
bird login  # Authenticate with your Twitter account
```

## Usage

### Basic Usage

```bash
# Research a topic
python research_agent.py "AI agents 2026"

# Look back 30 days
python research_agent.py "machine learning" --days 30

# Custom output directory
python research_agent.py "blockchain" --output ./my-reports
```

### Skip Sources

```bash
# Skip specific sources
python research_agent.py "rust programming" --no-twitter --no-reddit

# GitHub only
python research_agent.py "react components" --no-twitter --no-arxiv --no-reddit
```

### Examples

```bash
# Research latest AI developments
python research_agent.py "large language models" --days 14

# Find trending repos
python research_agent.py "web framework" --days 7

# Academic research
python research_agent.py "quantum computing" --days 30 --no-twitter --no-reddit
```

## API Keys (Optional but Recommended)

### GitHub Token
- Get yours at: https://github.com/settings/tokens
- Increases rate limit from 60 to 5000 requests/hour

### Reddit Credentials
- Get yours at: https://www.reddit.com/prefs/apps
- Allows higher rate limits and authenticated access

### arXiv
- No authentication required! 🎉

## Report Structure

Generated reports include:

1. **Executive Summary** - AI-generated overview
2. **Key Findings** - Major discoveries
3. **Trending Projects** - Top GitHub repositories
4. **Academic Papers** - Recent arXiv publications
5. **Community Discussions** - Twitter & Reddit highlights
6. **Recent Developments** - What's new
7. **Research Trends** - Emerging patterns
8. **Recommendations** - Actionable insights

## Project Structure

```
research-agent/
├── research_agent.py      # Main CLI entry point
├── src/
│   ├── github_client.py   # GitHub API client
│   ├── twitter_client.py  # Twitter/X client
│   ├── arxiv_client.py    # arXiv API client
│   ├── reddit_client.py   # Reddit API client
│   ├── synthesizer.py     # AI synthesis module
│   └── report_generator.py # Markdown report builder
├── reports/               # Generated reports (created on run)
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variables template
└── README.md             # This file
```

## Example Output

```
🔬 Starting research on: AI agents 2026
📅 Looking back 7 days
--------------------------------------------------

📊 Collecting data from sources...
  🔍 Searching GitHub...
  🔍 Searching Twitter...
  🔍 Searching arXiv...
  🔍 Searching Reddit...

🧠 Synthesizing findings...

📝 Generating report...

✅ Report saved to: reports/ai-agents-2026-20260127-143022.md

🎉 Research complete!
```

## Customization

### Adding New Sources

1. Create a new client in `src/`
2. Add async `search()` method
3. Integrate into `ResearchAgent` class

### Modifying Report Format

Edit `src/report_generator.py` to customize:
- Report sections
- Markdown formatting
- Data presentation

## Limitations

- Twitter search requires bird CLI setup
- Reddit has rate limits without authentication
- arXiv search limited by their API
- Kimi synthesis requires internet connection

## License

MIT License - feel free to use and modify!

## Contributing

Pull requests welcome! Areas for improvement:
- Additional data sources (Hacker News, Discord, etc.)
- Better filtering and ranking
- More report formats (PDF, HTML)
- Caching layer for repeated searches
