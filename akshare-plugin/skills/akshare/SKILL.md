---
name: akshare
description: "Retrieve and analyze financial market data using the AkShare Python library. Use when the user asks to fetch stock data, get historical prices, retrieve market data, analyze stock trends, get economic indicators, fetch A-share data, get futures data, download financial report PDFs, use AkShare, or perform any financial data retrieval tasks with Python. Covers Chinese A-shares, US equities, futures, bonds, commodities, and macroeconomic indicators."
---

# AkShare Financial Data Skill

## Thinking Framework

Before writing any AkShare code, ask yourself:

- **What market?** Chinese A-share vs US vs futures vs macro — determines function family
- **What granularity?** Real-time snapshot vs historical time series — determines `_spot_` vs `_hist` function
- **What data source?** Eastmoney (`_em`) is default and most reliable for Chinese data; Sina (`_sina`) for fastest real-time; official exchange for authoritative delayed data
- **Adjustment needed?** For price comparison across time use `qfq`; for historical price verification use `""`; NEVER use `hfq` for cross-stock comparison (distorts relative pricing)
- **Will this hit rate limits?** Single fetch is fine; loops over symbols MUST have `time.sleep(1)` minimum

## Function Selection Decision Tree

| User Intent | Function | Key Parameters |
|-------------|----------|---------------|
| Chinese stock historical OHLCV | `stock_zh_a_hist()` | `symbol="000001"`, `period="daily"`, `adjust="qfq"` |
| Chinese stock real-time (all) | `stock_zh_a_spot_em()` | None — returns all A-shares |
| Chinese stock individual info | `stock_individual_info_em()` | `symbol="000001"` |
| US stock historical | `stock_us_hist()` | `symbol="AAPL"`, `period="daily"` |
| US stock real-time (all) | `stock_us_spot_em()` | None |
| Chinese index (SSE, SZSE) | `stock_zh_index_daily()` | `symbol="sh000001"` (note: needs `sh`/`sz` prefix) |
| US indices (S&P, Nasdaq, Dow) | `index_us_stock_sina()` | None |
| Futures main contract | `futures_main_sina()` | `symbol="CU0"` (letter code + `0`) |
| China-US bond rates | `bond_zh_us_rate()` | None |
| GDP / CPI / PPI / PMI | `macro_china_gdp()` / `_cpi()` / `_ppi()` / `_pmi()` | None |
| US macro (GDP, CPI) | `macro_usa_gdp()` / `macro_usa_cpi()` | None |
| Financial report PDF download | See workflow below | **MANDATORY**: Read `references/financial-reports.md` |

### Function Naming Pattern

`{asset}_{region}_{data_type}_{source}` — examples:
- `stock_zh_a_hist` = stock + China + A-share + historical
- `stock_us_spot_em` = stock + US + real-time + Eastmoney
- `macro_china_gdp` = macro + China + GDP

### Symbol Format Rules

| Market | Format | Example | Note |
|--------|--------|---------|------|
| Chinese A-share | 6 digits | `"000001"` | No market prefix — auto-detected |
| US equity | Ticker | `"AAPL"` | Uppercase preferred |
| Chinese index | Prefix + code | `"sh000001"` | `sh` for Shanghai, `sz` for Shenzhen |
| Futures main | Letters + `0` | `"CU0"` | Specific contract: `"CU2401"` |

## NEVER Do This

- **NEVER pass `datetime` objects** as date parameters. AkShare requires `"YYYYMMDD"` strings. `datetime(2023,1,1)` will silently fail or raise cryptic errors. Always: `"20230101"`.
- **NEVER fetch in a loop without delays.** Upstream sources (especially Eastmoney) will throttle or block your IP. Minimum `time.sleep(1)` between requests; for bulk operations use `time.sleep(1.5)`.
- **NEVER use `hfq` (backward-adjusted) for cross-stock price comparison.** It inflates historical prices differently per stock, making comparisons meaningless. Use `qfq` (forward-adjusted) or unadjusted `""`.
- **NEVER assume column names are stable across AkShare versions.** AkShare frequently renames columns between releases. Always verify `df.columns` after fetching and before accessing specific column names.
- **NEVER assume column names are English for Chinese data.** Chinese market functions return Chinese column names: `日期`, `开盘`, `收盘`, `最高`, `最低`, `成交量`, `成交额`, `振幅`, `涨跌幅`, `涨跌额`, `换手率`. US functions return English names: `date`, `open`, `close`, `high`, `low`, `volume`.
- **NEVER trust data for investment decisions.** All AkShare data is for academic research only. Data accuracy depends on upstream providers.
- **NEVER call `stock_zh_a_spot_em()` in a loop** — it returns ALL A-shares in one call. Call it once, then filter by `代码` column.
- **NEVER skip validation on the returned DataFrame.** AkShare returns `None` or empty DataFrame for invalid symbols without raising exceptions. Always check `if df is None or df.empty` before processing.

## Data Source Selection

Before choosing a function suffix, understand the trade-offs:

| Source (suffix) | Speed | Coverage | Best For |
|----------------|-------|----------|----------|
| Eastmoney (`_em`) | Medium | Richest fundamental + technical | Default choice for Chinese market — most complete |
| Sina (`_sina`) | Fastest | Good OHLCV, less fundamental | Intraday / real-time needs, futures data |
| Official exchange | Slowest (15-20min delay) | Authoritative | Regulatory compliance, official verification |

**Default to `_em` functions unless you have a specific reason not to.**

## Price Adjustment Guide

| Adjust | Chinese Name | When to Use |
|--------|-------------|-------------|
| `"qfq"` | 前复权 | Technical analysis, trend analysis, cross-time comparison — **the safe default** |
| `"hfq"` | 后复权 | Total return calculation for a single stock only |
| `""` | 不复权 | Verifying historical actual transaction prices |

## Reference Loading Guide

### Task: Fetch stock / economic data (common case)

This SKILL.md body contains everything needed. **Do NOT load** any reference files for routine data fetching.

### Task: Download financial report PDFs

**MANDATORY — READ ENTIRE FILE**: Before proceeding, you MUST read [`references/financial-reports.md`](references/financial-reports.md) completely. It contains the two-step CNINFO workflow (AkShare query → CNINFO API → PDF download) including `orgId` extraction — a process that is NOT obvious from the AkShare API alone.

**Do NOT load** `api-reference.md`, `data-sources.md`, or `best-practices.md` for this task.

### Task: Discover which function to use for a niche data type

Read [`references/api-reference.md`](references/api-reference.md) for the comprehensive function catalog organized by asset class.

Or use the helper script:
```bash
python ${CLAUDE_PLUGIN_ROOT}/skills/akshare/scripts/list_functions.py --search <keyword>
```

**Do NOT load** `data-sources.md` or `best-practices.md` for this task.

### Task: Understand data provider differences or debug data quality

Read [`references/data-sources.md`](references/data-sources.md) for provider comparison, rate limiting details, and reliability notes.

### Task: Production-grade code with caching, bulk fetching, or monitoring

Read [`references/best-practices.md`](references/best-practices.md) for caching patterns, bulk data fetching with rate limiting, data validation, and logging.

## Helper Scripts

| Script | Purpose | When to Use |
|--------|---------|-------------|
| `scripts/fetch_stock.py` | Fetch stock data with validation and retry | Repeated fetches with consistent params |
| `scripts/validate_symbol.py` | Validate symbol format before API call | Before making API calls with user-provided symbols |
| `scripts/list_functions.py` | Query available AkShare functions by category/keyword | Discovering which function to use |

Usage:
```bash
python ${CLAUDE_PLUGIN_ROOT}/skills/akshare/scripts/fetch_stock.py --symbol 000001 --start-date 20200101 --end-date 20231231 --output data.csv
python ${CLAUDE_PLUGIN_ROOT}/skills/akshare/scripts/validate_symbol.py 000001
python ${CLAUDE_PLUGIN_ROOT}/skills/akshare/scripts/list_functions.py --category stock
```

## Quick Reference: Column Name Mapping

Chinese data column names for `stock_zh_a_hist()`:

| Chinese | English | Type |
|---------|---------|------|
| 日期 | date | str (convert with `pd.to_datetime`) |
| 开盘 | open | float |
| 收盘 | close | float |
| 最高 | high | float |
| 最低 | low | float |
| 成交量 | volume | int |
| 成交额 | amount | float |
| 振幅 | amplitude (%) | float |
| 涨跌幅 | change_pct (%) | float |
| 涨跌额 | change_amount | float |
| 换手率 | turnover_rate (%) | float |

## Common Pitfalls That Waste Debug Time

1. **Index functions need prefix, stock functions don't**: `stock_zh_a_hist(symbol="000001")` but `stock_zh_index_daily(symbol="sh000001")`. Missing the `sh`/`sz` prefix on index calls returns empty data with no error.

2. **Date column is string, not datetime**: AkShare returns `日期` as string. Pandas operations on dates require explicit `pd.to_datetime(df['日期'])` conversion first.

3. **AkShare version breaks**: The library updates frequently and functions get renamed or parameters change. Pin your version in production (`akshare==x.y.z`) or always test after `pip install --upgrade`.

4. **`stock_zh_a_spot_em()` is expensive**: Returns 5000+ rows (all A-shares). Cache the result if you need to look up multiple stocks from the same snapshot.

5. **Financial report PDF download is a two-step process**: `stock_zh_a_disclosure_report_cninfo()` returns a web page URL, NOT a direct PDF link. You must call the CNINFO `hisAnnouncement/query` API separately to get `adjunctUrl`. See `references/financial-reports.md`.
