# AkShare API Reference

This comprehensive reference documents AkShare's API organized by asset class and data category.

## Table of Contents

- [Stock Market Data](#stock-market-data)
- [Futures and Options](#futures-and-options)
- [Bonds and Fixed Income](#bonds-and-fixed-income)
- [Economic Indicators](#economic-indicators)
- [Currencies and FX](#currencies-and-fx)
- [Commodities](#commodities)
- [Funds](#funds)
- [Market Indices](#market-indices)

## Stock Market Data

### Chinese A-Share Market

#### stock_zh_a_hist()

Retrieve historical OHLCV (Open, High, Low, Close, Volume) data for Chinese A-shares.

**Parameters:**
- `symbol` (str): Stock code without market prefix (e.g., "000001" for Ping An Bank)
- `period` (str): Time granularity - "daily", "weekly", "monthly"
- `start_date` (str): Start date in "YYYYMMDD" format (e.g., "20200101")
- `end_date` (str): End date in "YYYYMMDD" format
- `adjust` (str): Price adjustment type
  - `"qfq"` - Forward-adjusted (前复权)
  - `"hfq"` - Backward-adjusted (后复权)
  - `""` - Unadjusted (default)

**Returns:** DataFrame with columns:
- 日期 (Date)
- 开盘 (Open)
- 收盘 (Close)
- 最高 (High)
- 最低 (Low)
- 成交量 (Volume)
- 成交额 (Turnover)
- 振幅 (Amplitude)
- 涨跌幅 (Change %)
- 涨跌额 (Change Amount)
- 换手率 (Turnover Rate)

**Example:**
```python
import akshare as ak

df = ak.stock_zh_a_hist(
    symbol="000001",
    period="daily",
    start_date="20200101",
    end_date="20231231",
    adjust="qfq"
)
```

#### stock_zh_a_spot_em()

Get real-time quotes for all Chinese A-share stocks.

**Parameters:** None

**Returns:** DataFrame with current quotes for all A-shares including:
- 代码 (Code)
- 名称 (Name)
- 最新价 (Latest Price)
- 涨跌幅 (Change %)
- 涨跌额 (Change Amount)
- 成交量 (Volume)
- 成交额 (Turnover)
- 市盈率 (PE Ratio)
- 市净率 (PB Ratio)

**Example:**
```python
df = ak.stock_zh_a_spot_em()
# Filter for specific stocks
ping_an = df[df['代码'] == '000001']
```

#### stock_individual_info_em()

Get comprehensive information for a specific stock.

**Parameters:**
- `symbol` (str): Stock code (e.g., "000001")

**Returns:** DataFrame with detailed stock information including company profile, financial metrics, and market data.

**Example:**
```python
info = ak.stock_individual_info_em(symbol="000001")
```

#### stock_zh_a_daily()

Retrieve daily trading data for all A-shares on a specific date.

**Parameters:**
- `date` (str): Date in "YYYYMMDD" format

**Returns:** DataFrame with all stocks' trading data for the specified date.

**Example:**
```python
df = ak.stock_zh_a_daily(date="20231231")
```

### US Stock Market

#### stock_us_hist()

Historical data for US equities.

**Parameters:**
- `symbol` (str): Stock ticker (e.g., "AAPL", "TSLA", "MSFT")
- `period` (str): "daily", "weekly", "monthly"
- `start_date` (str): "YYYYMMDD" format
- `end_date` (str): "YYYYMMDD" format
- `adjust` (str): "" (default, unadjusted) or adjustment type

**Returns:** DataFrame with English column names:
- date
- open
- high
- low
- close
- volume

**Example:**
```python
df = ak.stock_us_hist(
    symbol="AAPL",
    period="daily",
    start_date="20200101",
    end_date="20231231"
)
```

#### stock_us_spot_em()

Real-time quotes for US stocks.

**Parameters:** None

**Returns:** DataFrame with current US stock quotes.

**Example:**
```python
df = ak.stock_us_spot_em()
faang = df[df['代码'].isin(['AAPL', 'AMZN', 'NFLX', 'GOOGL', 'META'])]
```

## Futures and Options

### Futures Data

#### futures_main_sina()

Main contract data for Chinese commodity futures.

**Parameters:**
- `symbol` (str): Futures code (e.g., "CU0" for copper, "AU0" for gold)
- `start_date` (str): "YYYYMMDD"
- `end_date` (str): "YYYYMMDD"

**Returns:** DataFrame with futures OHLCV data.

**Example:**
```python
# Copper futures
copper = ak.futures_main_sina(symbol="CU0", start_date="20200101", end_date="20231231")
```

#### futures_zh_spot()

Real-time futures quotes.

**Parameters:**
- `symbol` (str): Futures contract code

**Returns:** DataFrame with current futures data.

#### option_sina_cffex_hs300_list()

List of available options contracts.

**Parameters:** None

**Returns:** DataFrame with options contract information.

## Bonds and Fixed Income

#### bond_zh_us_rate()

Compare Chinese and US government bond rates.

**Parameters:** None

**Returns:** DataFrame with historical bond rate comparison.

**Example:**
```python
rates = ak.bond_zh_us_rate()
```

#### bond_china_yield()

Chinese government bond yield curve.

**Parameters:**
- `date` (str): Date in "YYYYMMDD" format

**Returns:** DataFrame with yield curve data.

## Economic Indicators

### Chinese Economic Data

#### macro_china_gdp()

China GDP data (quarterly).

**Parameters:** None

**Returns:** DataFrame with quarterly GDP figures, growth rates, and components.

**Example:**
```python
gdp = ak.macro_china_gdp()
```

#### macro_china_cpi()

China Consumer Price Index (CPI) - inflation indicator.

**Parameters:** None

**Returns:** DataFrame with monthly CPI data.

**Example:**
```python
cpi = ak.macro_china_cpi()
```

#### macro_china_ppi()

China Producer Price Index (PPI).

**Parameters:** None

**Returns:** DataFrame with monthly PPI data.

#### macro_china_pmi()

China Purchasing Managers' Index.

**Parameters:** None

**Returns:** DataFrame with manufacturing and services PMI.

**Example:**
```python
pmi = ak.macro_china_pmi()
```

#### macro_china_fx_gold()

China foreign exchange reserves and gold reserves.

**Parameters:** None

**Returns:** DataFrame with monthly reserves data.

### Global Economic Data

#### macro_usa_gdp()

US GDP data.

**Parameters:** None

**Returns:** DataFrame with US quarterly GDP.

#### macro_usa_cpi()

US Consumer Price Index.

**Parameters:** None

**Returns:** DataFrame with US monthly CPI.

#### macro_euro_gdp()

Eurozone GDP data.

**Parameters:** None

**Returns:** DataFrame with Eurozone quarterly GDP.

## Currencies and FX

#### currency_pair_quote()

Real-time currency pair quotes.

**Parameters:**
- `symbol` (str): Currency pair (e.g., "USDCNY", "EURUSD")

**Returns:** DataFrame with current exchange rate and changes.

**Example:**
```python
usdcny = ak.currency_pair_quote(symbol="USDCNY")
```

#### currency_hist()

Historical currency exchange rates.

**Parameters:**
- `symbol` (str): Currency pair
- `period` (str): Time period
- `start_date` (str): "YYYYMMDD"
- `end_date` (str): "YYYYMMDD"

**Returns:** DataFrame with historical exchange rates.

## Commodities

#### spot_goods_price()

Spot commodity prices (oil, gold, silver, etc.).

**Parameters:**
- `symbol` (str): Commodity code

**Returns:** DataFrame with spot price data.

**Example:**
```python
# Gold spot price
gold = ak.spot_goods_price(symbol="gold")
```

#### energy_oil_hist()

Historical crude oil prices.

**Parameters:**
- `symbol` (str): Oil type (e.g., "WTI", "Brent")

**Returns:** DataFrame with oil price history.

**Example:**
```python
wti = ak.energy_oil_hist(symbol="WTI")
```

## Funds

### Public Funds

#### fund_open_fund_info_em()

Public fund (mutual fund) information.

**Parameters:**
- `symbol` (str): Fund code
- `indicator` (str): Type of data ("单位净值走势", "累计净值走势", etc.)

**Returns:** DataFrame with fund NAV (Net Asset Value) history.

**Example:**
```python
fund = ak.fund_open_fund_info_em(symbol="000001", indicator="单位净值走势")
```

#### fund_etf_spot_em()

Real-time ETF quotes.

**Parameters:** None

**Returns:** DataFrame with current ETF data.

### Private Funds

#### fund_private_info()

Private fund information.

**Parameters:** None

**Returns:** DataFrame with private fund data.

## Market Indices

#### stock_zh_index_daily()

Chinese market indices (Shanghai Composite, Shenzhen Component, etc.).

**Parameters:**
- `symbol` (str): Index code (e.g., "sh000001" for Shanghai Composite)

**Returns:** DataFrame with daily index OHLCV.

**Example:**
```python
# Shanghai Composite Index
sse = ak.stock_zh_index_daily(symbol="sh000001")
```

#### index_us_stock_sina()

US market indices (S&P 500, Nasdaq, Dow Jones).

**Parameters:** None

**Returns:** DataFrame with US indices data.

**Example:**
```python
us_indices = ak.index_us_stock_sina()
```

## Function Discovery

To explore available functions, use Python introspection:

```python
import akshare as ak

# List all functions
all_functions = [func for func in dir(ak) if not func.startswith('_')]

# Filter by keyword
stock_functions = [func for func in all_functions if 'stock' in func]
macro_functions = [func for func in all_functions if 'macro' in func]

# Get function help
help(ak.stock_zh_a_hist)
```

Or use the provided utility script:

```bash
python ${CLAUDE_PLUGIN_ROOT}/skills/akshare-dev-skill/scripts/list_functions.py --category stock
```

## Common Parameter Patterns

### Date Formats

Always use string format "YYYYMMDD":
- ✅ Correct: `"20231231"`
- ❌ Wrong: `"2023-12-31"`, `datetime(2023, 12, 31)`

### Symbol Formats

**Chinese stocks:**
- A-shares: Just the 6-digit code (e.g., "000001", "600000")
- No market prefix needed (SH/SZ determined automatically)

**US stocks:**
- Use ticker symbol (e.g., "AAPL", "TSLA", "MSFT")
- Case-insensitive but uppercase preferred

**Futures:**
- Main contract: Add "0" suffix (e.g., "CU0" for copper)
- Specific contract: Use full code (e.g., "CU2401")

### Period Options

Standard across most functions:
- `"daily"` - Daily data (most common)
- `"weekly"` - Weekly aggregation
- `"monthly"` - Monthly aggregation

### Adjustment Types (adjust parameter)

For stock price data:
- `"qfq"` (前复权) - Forward-adjusted: Adjusts past prices based on current price
- `"hfq"` (后复权) - Backward-adjusted: Adjusts current price based on original
- `""` (default) - Unadjusted: Raw historical prices

**When to use adjustments:**
- Use `"qfq"` for technical analysis and trend analysis
- Use `""` for historical price verification
- Generally prefer `"qfq"` unless specific reason for unadjusted

## Return Data Characteristics

### DataFrame Structure

All functions return pandas DataFrames with:
- Consistent column naming (Chinese for Chinese sources, English for international)
- Datetime-compatible date columns (often as strings, convert with `pd.to_datetime()`)
- Numeric columns for prices and volumes
- String columns for codes and names

### Data Quality Notes

- Data accuracy depends on upstream sources
- Some functions may have missing data for certain date ranges
- Always check for NaN values: `df.isnull().sum()`
- Historical data availability varies by function

### Performance Considerations

- First call may be slower (data fetching from source)
- No built-in caching; implement manually if needed
- Large date ranges may take longer
- Consider rate limiting for bulk operations

## Error Handling

Common errors and solutions:

**Invalid symbol:**
```python
# Error: Returns empty DataFrame or raises exception
# Solution: Validate symbol first with validate_symbol.py script
```

**Network errors:**
```python
# Error: Requests timeout, connection issues
# Solution: Implement retries with exponential backoff
try:
    df = ak.stock_zh_a_hist(symbol="000001")
except Exception as e:
    print(f"Network error: {e}")
    # Retry logic
```

**Date format errors:**
```python
# Error: Incorrect date format
# Solution: Always use "YYYYMMDD" string format
start_date = "20200101"  # Correct
```

## Best Practices

1. **Always validate inputs** before API calls
2. **Implement error handling** with try-except blocks
3. **Add delays** between bulk requests (1-2 seconds)
4. **Cache results** if fetching same data repeatedly
5. **Convert date columns** to datetime for analysis: `pd.to_datetime(df['日期'])`
6. **Check for missing data** after fetching
7. **Use appropriate adjustment** type for stock prices
8. **Document data sources** when using in research

## Version-Specific Notes

AkShare is actively maintained with frequent updates. Function signatures and return formats may change between versions. Always:
- Check current version: `ak.__version__`
- Refer to official docs for latest changes
- Test code after upgrading AkShare

## Additional Resources

- Official documentation: https://akshare.akfamily.xyz/
- GitHub repository: https://github.com/akfamily/akshare
- Data dictionaries: Available in official docs for each function
- Community support: GitHub issues and discussions
