# AkShare Plugin for Claude Code

A Claude Code plugin that teaches agents how to use AkShare, an elegant Python library for retrieving financial market data.

## Overview

This plugin provides comprehensive knowledge about AkShare through a specialized skill. When agents need to fetch financial data (stocks, futures, bonds, economic indicators), this skill provides guidance on using AkShare's simple yet powerful API.

## Features

- **Comprehensive AkShare knowledge**: Installation, API patterns, data sources
- **Stock market focus**: Examples for Chinese A-shares and US equities
- **Helper utilities**: Python scripts for common operations
- **Best practices**: Proper usage patterns and limitations

## Installation

### Using Claude Code

```bash
# Clone or copy this plugin to your Claude Code plugins directory
cp -r akshare-plugin ~/.claude/plugins/

# Or run Claude Code with the plugin directory
cc --plugin-dir /path/to/akshare-plugin
```

### Prerequisites

The skill teaches agents to use AkShare, which requires:
- Python 3.9+ (64-bit)
- pip for package installation

## What This Plugin Provides

### Skills

**akshare-dev-skill**: Activates automatically when agents work on financial data tasks. Provides:
- When and how to use AkShare
- Installation and setup procedures
- API reference for common operations
- Stock data retrieval examples
- Integration with pandas and data analysis workflows
- Helper scripts for common patterns

## Usage

Once installed, the skill activates automatically when you ask Claude Code to:
- Fetch stock market data
- Analyze financial trends
- Retrieve economic indicators
- Work with commodity or futures data
- Process financial datasets with Python

Example queries:
- "Get historical stock data for Apple from 2020 to 2024"
- "Fetch Chinese A-share data for 000001"
- "Analyze stock market trends using Python"
- "Retrieve US equity data for the past year"

## Structure

```
akshare-plugin/
├── .claude-plugin/
│   └── plugin.json          # Plugin manifest
└── skills/
    └── akshare-dev-skill/   # Main skill
        ├── SKILL.md         # Core skill content
        ├── scripts/         # Helper utilities
        ├── references/      # Detailed API docs
        └── examples/        # Working code examples
```

## License

MIT

## Disclaimer

AkShare data is for academic research purposes only and should not be considered investment advice. Always verify data accuracy and comply with data provider terms of service.
