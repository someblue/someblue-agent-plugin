# AkShare Data Sources

AkShare aggregates financial data from 30+ institutions and providers. Understanding these sources helps interpret data characteristics, coverage, and reliability.

## Overview

AkShare acts as a unified interface to diverse data providers, handling different APIs, formats, and access methods behind a consistent Python interface. This means you get data from multiple sources without managing separate API keys or authentication.

## Chinese Market Data Sources

### Sina Finance (新浪财经)

**Coverage:**
- Chinese A-shares real-time and historical data
- Futures main contracts
- Market indices
- Real-time quotes

**Characteristics:**
- Fast updates (real-time or near-real-time)
- Comprehensive Chinese market coverage
- Free access, no registration
- Functions often have `_sina` suffix

**Example functions:**
- `stock_zh_a_hist_sina()`
- `futures_main_sina()`
- `index_us_stock_sina()`

**Data quality:** High reliability for Chinese stocks and futures

### Eastmoney (东方财富)

**Coverage:**
- A-share historical and real-time data
- Fund information (ETFs, mutual funds)
- Financial statements and company information
- Market indicators

**Characteristics:**
- Very comprehensive Chinese market data
- Rich fundamental data
- High data quality
- Functions often have `_em` suffix

**Example functions:**
- `stock_zh_a_hist()` (uses Eastmoney as primary source)
- `stock_zh_a_spot_em()`
- `fund_etf_spot_em()`
- `stock_individual_info_em()`

**Data quality:** Excellent for Chinese markets, considered authoritative

### Jin10 Data (金十数据)

**Coverage:**
- Real-time financial news
- Economic calendar events
- Flash news and alerts
- Market sentiment indicators

**Characteristics:**
- Real-time news feed
- Economic event tracking
- Fast updates
- Functions have `_jin10` suffix

**Example functions:**
- `news_economic_baidu()`
- Economic calendar functions

**Data quality:** Good for timely news and events

### Tushare

**Coverage:**
- Historical stock data
- Financial reports
- Market statistics

**Characteristics:**
- Requires registration and token (note: AkShare may access without token for some data)
- Comprehensive historical data
- Good for research

**Data quality:** High quality, well-documented

### 163 Finance (网易财经)

**Coverage:**
- Historical stock data
- Financial statements
- Company information

**Characteristics:**
- Historical data focus
- Good for backtesting
- Functions have `_163` suffix

**Example functions:**
- Functions for historical company financials

**Data quality:** Reliable historical data

## Exchange Official Sources

### Shanghai Stock Exchange (SSE)

**Coverage:**
- Official A-share data
- Index constituents
- Trading statistics
- Regulatory announcements

**Characteristics:**
- Authoritative official data
- Delayed quotes (15-20 minutes typically)
- Comprehensive but slower updates

**Data quality:** Highest authority for Shanghai-listed stocks

### Shenzhen Stock Exchange (SZSE)

**Coverage:**
- ChiNext and SME board data
- Official trading data
- Market statistics

**Characteristics:**
- Official exchange data
- Similar delay to SSE
- Authoritative

**Data quality:** Highest authority for Shenzhen-listed stocks

### China Futures Exchange Family

**Coverage:**
- CFFEX (China Financial Futures Exchange) - financial futures
- SHFE (Shanghai Futures Exchange) - metal and energy
- DCE (Dalian Commodity Exchange) - agricultural commodities
- CZCE (Zhengzhou Commodity Exchange) - agricultural and industrial

**Characteristics:**
- Official futures data
- Daily settlement prices
- Open interest data
- Position data

**Data quality:** Authoritative for futures markets

## International Data Sources

### Yahoo Finance

**Coverage:**
- US stocks
- International equities
- Indices
- Currency pairs

**Characteristics:**
- Global coverage
- Free access
- Historical data
- English language data

**Example functions:**
- Functions accessing international stocks often use Yahoo Finance backend

**Data quality:** Good for US and international markets

### FRED (Federal Reserve Economic Data)

**Coverage:**
- US economic indicators
- Federal Reserve data
- Macro statistics

**Characteristics:**
- Official US government data
- Historical economic data
- High quality and reliability

**Data quality:** Authoritative for US economic data

### Other International Sources

AkShare integrates various international sources for:
- European market data
- Asian markets (besides China)
- Cryptocurrency data
- Global commodity prices

## Macro and Economic Data Sources

### National Bureau of Statistics of China (国家统计局)

**Coverage:**
- GDP, CPI, PPI
- Industrial production
- Fixed asset investment
- Retail sales

**Characteristics:**
- Official Chinese government statistics
- Monthly/quarterly releases
- Authoritative

**Example functions:**
- `macro_china_gdp()`
- `macro_china_cpi()`
- `macro_china_ppi()`

**Data quality:** Official and authoritative

### People's Bank of China (中国人民银行)

**Coverage:**
- Money supply (M0, M1, M2)
- Interest rates
- Forex reserves
- Credit data

**Characteristics:**
- Official central bank data
- Monthly updates
- Key monetary indicators

**Example functions:**
- `macro_china_fx_gold()`
- Various monetary policy functions

**Data quality:** Official and authoritative

### International Organizations

**Sources:**
- World Bank
- IMF (International Monetary Fund)
- OECD

**Coverage:**
- Global economic indicators
- Country comparisons
- Development statistics

**Data quality:** Authoritative international data

## Data Provider Comparison

### Real-Time Data Speed

1. **Fastest** (< 1 minute delay):
   - Sina Finance
   - Jin10 Data
   - Eastmoney (for select data)

2. **Near Real-Time** (1-15 minutes):
   - Most aggregator functions
   - Eastmoney general quotes

3. **Delayed** (15-20+ minutes):
   - Official exchange data
   - Some international sources

### Historical Data Completeness

1. **Most Complete**:
   - Eastmoney (Chinese markets)
   - Tushare
   - Official exchanges

2. **Good Coverage**:
   - Sina Finance
   - 163 Finance
   - Yahoo Finance (international)

3. **Limited History**:
   - Some news sources
   - Newer data providers

### Data Fields Richness

1. **Most Comprehensive**:
   - Eastmoney (fundamentals + technicals)
   - Official exchanges (complete trading data)

2. **Standard Fields**:
   - Sina Finance (OHLCV + basic indicators)
   - Yahoo Finance

3. **Basic Data**:
   - Some aggregators
   - Real-time quote services

## Source Selection by Use Case

### For Day Trading / Real-Time Analysis
**Recommended sources:**
- Sina Finance (fastest updates)
- Eastmoney real-time functions

**Functions to use:**
- `stock_zh_a_spot_em()`
- `stock_individual_info_em()`

### For Backtesting / Research
**Recommended sources:**
- Eastmoney historical data
- Tushare
- 163 Finance

**Functions to use:**
- `stock_zh_a_hist()` with adjustment
- Official exchange data functions

### For Fundamental Analysis
**Recommended sources:**
- Eastmoney (richest fundamental data)
- Official exchange reports

**Functions to use:**
- `stock_individual_info_em()`
- Financial statement functions

### For Macro Analysis
**Recommended sources:**
- National Bureau of Statistics
- PBOC
- FRED (for US data)

**Functions to use:**
- `macro_china_gdp()`
- `macro_china_cpi()`
- `macro_usa_*()` functions

### For International Markets
**Recommended sources:**
- Yahoo Finance
- International aggregators

**Functions to use:**
- `stock_us_hist()`
- International index functions

## Data Source Reliability Notes

### Potential Issues

1. **Data Gaps**: Some sources may have missing data for:
   - Holidays and market closures
   - Historical periods (older data may be incomplete)
   - Certain stock tickers

2. **Discrepancies**: Different sources may show slightly different values for:
   - Adjusted prices (different adjustment methods)
   - Real-time quotes (update frequency differences)
   - Economic indicators (revision differences)

3. **Changes**: Data providers may:
   - Change API endpoints (AkShare updates handle this)
   - Alter data formats (AkShare maintains consistency)
   - Impose rate limits (may affect bulk operations)

### Verification Recommendations

For critical applications:
1. **Cross-reference** important data with multiple sources
2. **Validate** against official exchange data when possible
3. **Check for anomalies** (outliers, missing values)
4. **Document source** used for reproducibility

## Rate Limiting Considerations

### Sina Finance
- Generally lenient
- Recommend 1-second delay for bulk operations
- No hard limits for reasonable use

### Eastmoney
- More restrictive for intensive scraping
- Recommend 1-2 second delays
- Consider caching results

### Official Exchanges
- Usually more restrictive
- Daily data typically unrestricted
- Real-time data may have access limits

### Best Practices
```python
import time

# For bulk operations, add delays
for symbol in symbol_list:
    df = ak.stock_zh_a_hist(symbol=symbol)
    time.sleep(1)  # 1-second delay
    # Process data
```

## Source Updates and Maintenance

### AkShare Maintenance
- Active development and updates
- Quick responses to source API changes
- Community-reported issues addressed

### Keeping Current
1. **Update AkShare regularly**: `pip install akshare --upgrade`
2. **Check GitHub issues** for known source problems
3. **Monitor release notes** for source changes
4. **Test functions** after major updates

### When Sources Fail

If a function stops working:
1. Update AkShare to latest version
2. Check GitHub issues for reported problems
3. Try alternative functions for same data
4. Report persistent issues to AkShare repository

## Data Rights and Usage

### Terms of Use

**Important disclaimers:**
- Data is for **academic research only**
- Not for commercial redistribution
- Respect upstream source terms of service
- No warranty on data accuracy

### Legal Considerations

- Some sources prohibit commercial use
- Always verify you have rights to use data for your purpose
- Official exchange data has specific licensing terms
- International data may have jurisdiction-specific rules

### Attribution

When publishing research using AkShare:
- Cite AkShare: GitHub repository or official documentation
- Acknowledge specific data sources used
- Follow academic citation standards
- Respect licensing requirements

## Source-Specific Tips

### Working with Eastmoney Data (最常用)

Eastmoney is the primary source for most Chinese market data in AkShare.

**Advantages:**
- Most comprehensive Chinese market coverage
- Rich fundamental and technical data
- Generally reliable and up-to-date

**Tips:**
- Eastmoney functions often return Chinese column names
- Data is usually very complete (few gaps)
- Good for both real-time and historical queries

### Working with Sina Data

**Advantages:**
- Fast real-time updates
- Simple, clean data format
- Reliable for technical analysis

**Tips:**
- Best for intraday data needs
- Futures data particularly good
- Less fundamental data than Eastmoney

### Working with Official Exchange Data

**Advantages:**
- Highest authority and accuracy
- Complete regulatory information
- Official announcements and filings

**Disadvantages:**
- Typically delayed (15-20 minutes)
- May be slower to fetch
- Sometimes less user-friendly formats

**Tips:**
- Use for official verification
- Good for end-of-day analysis
- Required for regulatory compliance work

## Summary

AkShare's strength is abstracting away complexity of dealing with multiple sources. Key takeaways:

1. **Trust the defaults**: Primary functions use best available sources
2. **Understand your needs**: Real-time vs historical, Chinese vs international
3. **Implement rate limiting**: Respect source servers
4. **Verify critical data**: Cross-reference important information
5. **Stay updated**: Keep AkShare current for source changes
6. **Respect terms**: Use data ethically and legally

The `_em` (Eastmoney) functions are generally the most reliable for Chinese market data, while Yahoo Finance-backed functions work well for international markets.
