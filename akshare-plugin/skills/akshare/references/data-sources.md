# AkShare Data Sources

Decision-focused reference for choosing the right data source. Load this file when debugging data quality issues or when needing to understand provider differences.

---

## Provider Comparison Matrix

### Speed Ranking

| Tier | Provider | Typical Delay | Function Suffix |
|------|----------|--------------|-----------------|
| Fastest | Sina Finance (新浪财经) | < 1 min | `_sina` |
| Fast | Eastmoney (东方财富) | 1-5 min | `_em` |
| Delayed | Official exchanges (SSE/SZSE) | 15-20 min | varies |

### Data Richness Ranking

| Tier | Provider | Strength |
|------|----------|----------|
| Most complete | Eastmoney | Fundamentals + technicals + company info + real-time |
| Standard | Sina Finance | OHLCV + basic indicators, excellent for futures |
| Standard | Yahoo Finance | International markets, good historical depth |
| Authoritative | Official exchanges | Definitive trading data, regulatory filings |

### Historical Data Completeness

| Tier | Provider |
|------|----------|
| Most complete | Eastmoney, Tushare, official exchanges |
| Good | Sina Finance, 163 Finance (网易财经), Yahoo Finance |
| Limited | News sources, newer providers |

---

## Source Selection by Use Case

| Use Case | Recommended Source | Functions |
|----------|-------------------|-----------|
| Day trading / real-time | Sina (fastest) or Eastmoney | `stock_zh_a_spot_em()`, `stock_individual_info_em()` |
| Backtesting / research | Eastmoney historical | `stock_zh_a_hist()` with `adjust="qfq"` |
| Fundamental analysis | Eastmoney (richest data) | `stock_individual_info_em()`, financial statement functions |
| Macro analysis (China) | National Bureau of Statistics, PBOC | `macro_china_gdp()`, `macro_china_cpi()` |
| Macro analysis (US) | FRED | `macro_usa_gdp()`, `macro_usa_cpi()` |
| International equities | Yahoo Finance backend | `stock_us_hist()`, international index functions |
| Regulatory compliance | Official exchange data | Direct exchange functions |

---

## Rate Limiting by Provider

This is critical knowledge for bulk operations — getting throttled wastes hours of debug time.

| Provider | Tolerance | Recommended Delay | Notes |
|----------|-----------|-------------------|-------|
| Sina Finance | Lenient | 1s between requests | Rarely blocks for reasonable use |
| Eastmoney | Moderate | 1.5-2s between requests | Will throttle intensive scraping; cache results |
| Official exchanges | Restrictive | 2-3s between requests | Daily/EOD data usually unrestricted; real-time may block |
| CNINFO (financial reports) | Moderate | 1s between requests | Requires `Referer` header; see `financial-reports.md` |

**Rule of thumb:** If fetching data for more than 10 symbols in a loop, always implement caching to avoid re-fetching on retry.

---

## Provider-Specific Gotchas

### Eastmoney (`_em`) — Most Used

- Primary source for `stock_zh_a_hist()` — this is the function you'll use 80% of the time
- Returns Chinese column names (`日期`, `收盘`, etc.)
- Data is very complete with few gaps
- `stock_zh_a_spot_em()` returns ALL A-shares (~5000 rows) in one call — never put it in a loop

### Sina Finance (`_sina`)

- Best for futures data (`futures_main_sina()`)
- Fastest real-time updates
- Less fundamental data than Eastmoney
- Functions with `_sina` suffix

### Official Exchanges (SSE/SZSE)

- 15-20 minute delay on quotes — do NOT use for anything resembling real-time
- Authoritative for end-of-day analysis and regulatory work
- Slower to fetch, sometimes less user-friendly column formats

### 163 Finance (网易财经)

- Historical data focus, good for backtesting
- Functions with `_163` suffix
- Less actively maintained in AkShare compared to Eastmoney functions

### Yahoo Finance

- Backend for most international/US equity functions
- English column names
- Free access, no registration
- Occasionally flaky — implement retry logic for US data

---

## Data Quality: What Can Go Wrong

### Data Gaps

- **Holidays and market closures**: Missing rows (not `NaN`, just absent dates). Don't assume every business day has data.
- **Historical coverage varies**: Some functions only have data from 2010+; older data may be incomplete.
- **Suspended stocks**: Volume = 0, prices unchanged. These aren't errors.

### Discrepancies Between Sources

- **Adjusted prices differ by method**: Eastmoney and Sina may calculate `qfq` slightly differently. For research requiring consistency, always use a single source.
- **Real-time quotes have different update frequencies**: Sina < 1 min, Eastmoney ~1-5 min, official exchange 15-20 min. Comparing across sources at the same timestamp gives different values.
- **Economic indicators get revised**: GDP/CPI figures change after initial release. AkShare returns the latest revised value, not the as-reported value.

### When AkShare Functions Break

AkShare wraps upstream APIs. When a source changes their API:
1. The function may return empty DataFrame or raise an exception
2. Fix: `pip install akshare --upgrade` — the AkShare team patches quickly
3. If still broken after upgrade: check GitHub issues, try alternative function for same data
4. Functions with `_em` suffix are most actively maintained; `_163` functions break more often
