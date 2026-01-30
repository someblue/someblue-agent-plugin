---
name: AkShare Development
description: This skill should be used when the user asks to "get stock data", "fetch financial data", "retrieve market data", "analyze stock trends", "get historical prices", "fetch commodity data", "get economic indicators", "use AkShare", "fetch A-share data", "get futures data", or mentions any financial data retrieval tasks using Python.
version: 0.1.0
---

# AkShare Development Skill

## Overview

AkShare is an elegant Python library for retrieving financial market data with minimal code. It provides a unified interface to access data from 30+ financial institutions, covering stocks, futures, bonds, options, currencies, and economic indicators across Chinese and international markets.

**Key characteristics:**
- Simple API: Single function calls retrieve comprehensive datasets
- Wide coverage: Chinese markets (Shanghai, Shenzhen, Beijing exchanges) and US equities
- Pandas integration: Returns DataFrames for immediate analysis
- Free and open-source: No API keys or authentication required for most data sources

## When to Use AkShare

Use AkShare when tasks involve:
- Fetching historical or real-time stock prices
- Retrieving Chinese A-share market data
- Accessing US equity information
- Getting futures and options data
- Retrieving economic indicators (GDP, inflation, etc.)
- Analyzing financial market trends with Python
- Building data analysis or backtesting workflows

AkShare is particularly strong for Chinese financial markets where it aggregates data from local providers like Sina Finance, Eastmoney, and Jin10.

## Installation and Setup

### Standard Installation

```python
# Install via pip
pip install akshare --upgrade

# For China users (faster mirror)
pip install akshare -i http://mirrors.aliyun.com/pypi/simple/ --upgrade
```

**Requirements:**
- Python 3.9+ (64-bit required)
- pandas (automatically installed as dependency)
- No API keys or authentication needed

### Verification

```python
import akshare as ak
print(ak.__version__)
```

## Core API Patterns

AkShare follows consistent naming and usage patterns across all functions.

### Function Naming Convention

Functions follow the pattern: `{asset_class}_{region}_{data_type}_{detail}`

Examples:
- `stock_zh_a_hist()` - Chinese A-share historical data
- `stock_us_hist()` - US stock historical data
- `futures_main_sina()` - Futures main contract data from Sina
- `bond_zh_us_rate()` - China-US bond rate comparison

### Common Parameters

Most functions accept similar parameters:

- `symbol`: Stock code or identifier (e.g., "000001" for Chinese, "AAPL" for US)
- `period`: Time granularity ("daily", "weekly", "monthly")
- `start_date`: Start date in "YYYYMMDD" format
- `end_date`: End date in "YYYYMMDD" format
- `adjust`: Price adjustment ("qfq" forward-adjusted, "hfq" backward-adjusted, "" unadjusted)

### Return Format

All functions return pandas DataFrames with descriptive column names (usually in Chinese for Chinese data sources, English for international sources).

## Common Usage Patterns

### Pattern 1: Fetch Historical Stock Data

```python
import akshare as ak

# Chinese A-share stock (Ping An Bank - 000001)
df = ak.stock_zh_a_hist(
    symbol="000001",
    period="daily",
    start_date="20200101",
    end_date="20231231",
    adjust="qfq"  # Forward-adjusted for splits/dividends
)

# US stock (Apple)
df_us = ak.stock_us_hist(
    symbol="AAPL",
    period="daily",
    start_date="20200101",
    end_date="20231231"
)
```

### Pattern 2: Get Real-Time Quotes

```python
# Real-time A-share quotes
realtime = ak.stock_zh_a_spot_em()  # All A-shares

# Specific stock real-time data
stock_info = ak.stock_individual_info_em(symbol="000001")
```

### Pattern 3: Retrieve Economic Indicators

```python
# GDP data
gdp = ak.macro_china_gdp()

# CPI (inflation)
cpi = ak.macro_china_cpi()

# Interest rates
rates = ak.bond_zh_us_rate()
```

### Pattern 4: Data Analysis Workflow

```python
import akshare as ak
import pandas as pd

# 1. Fetch data
df = ak.stock_zh_a_hist(symbol="000001", period="daily",
                        start_date="20200101", end_date="20231231")

# 2. Process with pandas
df['日期'] = pd.to_datetime(df['日期'])
df = df.set_index('日期')

# 3. Calculate indicators
df['MA20'] = df['收盘'].rolling(window=20).mean()
df['MA60'] = df['收盘'].rolling(window=60).mean()

# 4. Analyze or visualize
returns = df['收盘'].pct_change()
```

## Working with Helper Scripts

The skill includes utility scripts in `scripts/` directory for common operations:

### scripts/fetch_stock.py

Fetch stock data with validation and error handling. Use when repeatedly fetching data with consistent parameters.

```bash
python ${CLAUDE_PLUGIN_ROOT}/skills/akshare-dev-skill/scripts/fetch_stock.py \
    --symbol 000001 \
    --start-date 20200101 \
    --end-date 20231231 \
    --output data.csv
```

### scripts/validate_symbol.py

Validate stock symbols before making API calls. Prevents errors from invalid symbols.

```bash
python ${CLAUDE_PLUGIN_ROOT}/skills/akshare-dev-skill/scripts/validate_symbol.py 000001
```

### scripts/list_functions.py

Query available AkShare functions by category or keyword. Useful for discovering relevant functions.

```bash
python ${CLAUDE_PLUGIN_ROOT}/skills/akshare-dev-skill/scripts/list_functions.py --category stock
```

## Important Considerations

### Data Accuracy and Disclaimer

All data from AkShare is for **academic research purposes only**. Do not use for actual investment decisions without independent verification. Data accuracy depends on upstream sources.

### Rate Limiting

While AkShare doesn't require API keys, underlying data sources may have rate limits. Implement delays when fetching large amounts of data:

```python
import time

for symbol in symbol_list:
    df = ak.stock_zh_a_hist(symbol=symbol, period="daily")
    time.sleep(1)  # 1-second delay between requests
```

### Date Format Requirements

Always use "YYYYMMDD" string format for dates (e.g., "20231231"), not datetime objects.

### Column Names and Chinese Text

Chinese data sources return DataFrames with Chinese column names (日期, 开盘, 收盘, etc.). Either:
- Work with Chinese column names directly
- Rename columns for clarity: `df.columns = ['date', 'open', 'close', ...]`

### Error Handling

AkShare may raise exceptions for invalid symbols or network issues. Always implement try-except blocks:

```python
try:
    df = ak.stock_zh_a_hist(symbol="000001", period="daily")
except Exception as e:
    print(f"Error fetching data: {e}")
```

## Additional Resources

### Reference Files

For comprehensive information, consult these reference files:

- **`references/api-reference.md`** - Complete API documentation organized by asset class (stocks, futures, bonds, economic indicators)
- **`references/data-sources.md`** - Detailed information about the 30+ data providers AkShare integrates, their coverage, and characteristics
- **`references/best-practices.md`** - Advanced patterns including error handling, caching strategies, data validation, and performance optimization

### Example Files

Working code examples demonstrating real-world usage:

- **`examples/fetch_chinese_stock.py`** - Complete example of fetching and analyzing Chinese A-share data
- **`examples/fetch_us_stock.py`** - US equity data retrieval and processing
- **`examples/compare_stocks.py`** - Multi-stock comparison analysis
- **`examples/economic_indicators.py`** - Retrieving and visualizing economic data

### Official Documentation

- AkShare documentation: https://akshare.akfamily.xyz/
- GitHub repository: https://github.com/akfamily/akshare
- API updates and announcements in repository

## Workflow Recommendations

When helping users with AkShare tasks:

1. **Understand requirements**: Clarify what financial data is needed (asset class, time range, market)
2. **Check installation**: Verify Python 3.9+ and AkShare are installed
3. **Identify function**: Use function naming patterns or `list_functions.py` to find appropriate function
4. **Validate inputs**: Check symbol format and date ranges before making calls
5. **Fetch data**: Call AkShare function with appropriate parameters
6. **Handle errors**: Implement try-except for robust operation
7. **Process data**: Use pandas for any required transformations
8. **Output results**: Save to CSV, create visualizations, or return processed data

## Quick Reference

### Most Common Functions

**Chinese Stocks:**
- `stock_zh_a_hist()` - Historical OHLCV data
- `stock_zh_a_spot_em()` - Real-time quotes for all A-shares
- `stock_individual_info_em()` - Individual stock information

**US Stocks:**
- `stock_us_hist()` - Historical data for US equities
- `stock_us_spot_em()` - Real-time US stock quotes

**Economic Data:**
- `macro_china_gdp()` - China GDP
- `macro_china_cpi()` - China CPI (inflation)
- `bond_zh_us_rate()` - Bond rates

**Market Indices:**
- `stock_zh_index_daily()` - Chinese index data (SSE, SZSE)
- `index_us_stock_sina()` - US indices (S&P 500, Nasdaq, Dow)

### Data Adjustment Types

- `"qfq"` - Forward-adjusted (前复权): Adjusts historical prices forward from splits/dividends
- `"hfq"` - Backward-adjusted (后复权): Adjusts historical prices backward
- `""` - Unadjusted: Raw prices without adjustment

### Time Periods

- `"daily"` - Daily data (most common)
- `"weekly"` - Weekly aggregated data
- `"monthly"` - Monthly aggregated data

---

**Note:** This skill focuses on practical usage patterns and common operations. For comprehensive API details and advanced techniques, refer to the reference files listed above.
