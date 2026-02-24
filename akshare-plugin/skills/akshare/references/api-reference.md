# AkShare API Reference

Function catalog organized by asset class. For common functions and the decision tree, see SKILL.md first — this file is for discovering less common or niche functions.

---

## Stock Market Data

### Chinese A-Share Market

#### stock_zh_a_hist()

Historical OHLCV for Chinese A-shares.

| Parameter | Type | Description |
|-----------|------|-------------|
| `symbol` | str | 6-digit stock code, no prefix (e.g., `"000001"`) |
| `period` | str | `"daily"`, `"weekly"`, `"monthly"` |
| `start_date` | str | `"YYYYMMDD"` format |
| `end_date` | str | `"YYYYMMDD"` format |
| `adjust` | str | `"qfq"` (forward), `"hfq"` (backward), `""` (none) |

Returns: `日期`, `开盘`, `收盘`, `最高`, `最低`, `成交量`, `成交额`, `振幅`, `涨跌幅`, `涨跌额`, `换手率`

#### stock_zh_a_spot_em()

Real-time quotes for ALL A-shares in one call. No parameters.

Returns: `代码`, `名称`, `最新价`, `涨跌幅`, `涨跌额`, `成交量`, `成交额`, `市盈率`, `市净率`, and more.

**Note:** Returns 5000+ rows. Call once, filter by `代码` column.

#### stock_individual_info_em(symbol)

Comprehensive info for a single stock. Returns company profile, financial metrics, market data.

#### stock_zh_a_daily(date)

All stocks' trading data for a single date. Parameter: `date` in `"YYYYMMDD"` format.

### US Stock Market

#### stock_us_hist()

| Parameter | Type | Description |
|-----------|------|-------------|
| `symbol` | str | Ticker symbol (e.g., `"AAPL"`) |
| `period` | str | `"daily"`, `"weekly"`, `"monthly"` |
| `start_date` | str | `"YYYYMMDD"` format |
| `end_date` | str | `"YYYYMMDD"` format |
| `adjust` | str | `""` (default) |

Returns English columns: `date`, `open`, `high`, `low`, `close`, `volume`

#### stock_us_spot_em()

Real-time quotes for US stocks. No parameters. Filter by `代码` column for specific tickers.

---

## Market Indices

#### stock_zh_index_daily(symbol)

Chinese market indices. **Symbol requires `sh`/`sz` prefix** (unlike stock functions).

| Symbol | Index |
|--------|-------|
| `"sh000001"` | Shanghai Composite (上证综指) |
| `"sz399001"` | Shenzhen Component (深证成指) |
| `"sz399006"` | ChiNext (创业板指) |
| `"sh000300"` | CSI 300 (沪深300) |

#### index_us_stock_sina()

US indices (S&P 500, Nasdaq, Dow Jones). No parameters.

---

## Futures and Options

#### futures_main_sina(symbol, start_date, end_date)

Main contract data for Chinese commodity futures from Sina.

Common symbols: `"CU0"` (copper), `"AU0"` (gold), `"AG0"` (silver), `"RB0"` (rebar), `"I0"` (iron ore), `"SC0"` (crude oil)

#### futures_zh_spot(symbol)

Real-time futures quotes for a specific contract.

#### option_sina_cffex_hs300_list()

Available CSI 300 options contracts. No parameters.

---

## Bonds and Fixed Income

#### bond_zh_us_rate()

China-US government bond rate comparison (historical). No parameters.

#### bond_china_yield(date)

Chinese government bond yield curve for a given date. Parameter: `"YYYYMMDD"`.

---

## Economic Indicators

### Chinese Macro

| Function | Data | Frequency |
|----------|------|-----------|
| `macro_china_gdp()` | GDP + growth rate + components | Quarterly |
| `macro_china_cpi()` | Consumer Price Index | Monthly |
| `macro_china_ppi()` | Producer Price Index | Monthly |
| `macro_china_pmi()` | Manufacturing + Non-manufacturing PMI | Monthly |
| `macro_china_fx_gold()` | Forex reserves + gold reserves | Monthly |

### Global Macro

| Function | Data |
|----------|------|
| `macro_usa_gdp()` | US GDP (quarterly) |
| `macro_usa_cpi()` | US CPI (monthly) |
| `macro_euro_gdp()` | Eurozone GDP (quarterly) |

---

## Currencies and FX

#### currency_pair_quote(symbol)

Real-time exchange rate. Examples: `"USDCNY"`, `"EURUSD"`.

#### currency_hist(symbol, period, start_date, end_date)

Historical exchange rates.

---

## Commodities

#### spot_goods_price(symbol)

Spot commodity prices. Examples: `"gold"`, `"silver"`.

#### energy_oil_hist(symbol)

Historical crude oil prices. Examples: `"WTI"`, `"Brent"`.

---

## Funds

#### fund_open_fund_info_em(symbol, indicator)

Mutual fund NAV history. `indicator` options: `"单位净值走势"`, `"累计净值走势"`.

#### fund_etf_spot_em()

Real-time ETF quotes. No parameters.

---

## Financial Reports

See [`financial-reports.md`](financial-reports.md) for the complete PDF download workflow.

Key function: `stock_zh_a_disclosure_report_cninfo(symbol, market, category, start_date, end_date)`

Category values: `"年报"`, `"半年报"`, `"一季报"`, `"三季报"`, `"业绩预告"`, `"权益分派"`, `"董事会"`, `"监事会"`, `"股东大会"`, `"日常经营"`, `"中介报告"`

---

## Function Discovery

Use the helper script to search for functions not listed here:

```bash
python ${CLAUDE_PLUGIN_ROOT}/skills/akshare/scripts/list_functions.py --search <keyword>
python ${CLAUDE_PLUGIN_ROOT}/skills/akshare/scripts/list_functions.py --category stock
python ${CLAUDE_PLUGIN_ROOT}/skills/akshare/scripts/list_functions.py --all --count
```
