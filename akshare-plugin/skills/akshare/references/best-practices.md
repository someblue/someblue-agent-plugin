# AkShare Best Practices

AkShare-specific patterns for production-grade code. Load this file only when building robust data pipelines — NOT for one-off data fetches.

---

## AkShare-Specific Retry Pattern

Standard retry logic applies, but AkShare has specific failure modes to handle:

```python
import akshare as ak
import time
from typing import Optional
import pandas as pd


def fetch_with_retry(
    func_name: str,
    max_retries: int = 3,
    **kwargs
) -> Optional[pd.DataFrame]:
    """
    Generic AkShare fetch with retry.

    Handles AkShare-specific failure modes:
    - Empty DataFrame (invalid symbol, no data in range)
    - Network errors from upstream sources
    - Rate limiting (exponential backoff)
    """
    func = getattr(ak, func_name)

    for attempt in range(max_retries):
        try:
            df = func(**kwargs)

            # AkShare returns None or empty DF for invalid params
            # without raising — must check explicitly
            if df is None or df.empty:
                raise ValueError(f"{func_name} returned no data for {kwargs}")

            return df

        except Exception as e:
            if attempt < max_retries - 1:
                delay = 2 ** (attempt + 1)  # 2, 4, 8 seconds
                time.sleep(delay)
            else:
                return None

    return None
```

**Key AkShare-specific detail:** Most AkShare functions do NOT raise on invalid input — they return `None` or empty DataFrame. A naive `try/except` alone will miss these silent failures.

---

## Column Name Normalization

AkShare's biggest pain point: Chinese column names that vary across functions and versions.

```python
# Standard mapping for stock_zh_a_hist()
ZH_STOCK_COLUMNS = {
    '日期': 'date',
    '开盘': 'open',
    '收盘': 'close',
    '最高': 'high',
    '最低': 'low',
    '成交量': 'volume',
    '成交额': 'amount',
    '振幅': 'amplitude',
    '涨跌幅': 'change_pct',
    '涨跌额': 'change_amount',
    '换手率': 'turnover_rate',
}

def normalize_columns(df: pd.DataFrame, mapping: dict = None) -> pd.DataFrame:
    """Rename known Chinese columns to English. Unknown columns pass through."""
    mapping = mapping or ZH_STOCK_COLUMNS
    rename = {k: v for k, v in mapping.items() if k in df.columns}
    return df.rename(columns=rename)
```

**Why this matters:** If you access `df['收盘']` and AkShare renames it to `df['close']` in a future version, your code breaks silently (KeyError in a pipeline). Normalizing once after fetch isolates this risk.

---

## Bulk Fetch with Rate Limiting

The critical pattern for fetching data across many symbols:

```python
import time

def fetch_multiple(
    symbols: list[str],
    start_date: str,
    end_date: str,
    delay: float = 1.5,
) -> dict[str, pd.DataFrame]:
    """
    Fetch data for multiple symbols with rate limiting.

    IMPORTANT: Do NOT use ThreadPoolExecutor for AkShare bulk fetches.
    Parallel requests to the same upstream source (Eastmoney/Sina)
    will trigger rate limiting faster than sequential with delays.
    """
    results = {}

    for i, symbol in enumerate(symbols):
        df = fetch_with_retry(
            "stock_zh_a_hist",
            symbol=symbol,
            period="daily",
            start_date=start_date,
            end_date=end_date,
            adjust="qfq",
        )

        if df is not None:
            results[symbol] = df

        # Rate limiting — skip delay after last symbol
        if i < len(symbols) - 1:
            time.sleep(delay)

    return results
```

**Why NOT parallel?** Unlike typical HTTP APIs, AkShare's upstream sources (Eastmoney, Sina) share rate limits across connections. ThreadPoolExecutor with 5 workers hitting Eastmoney simultaneously gets blocked faster than sequential with 1.5s delays. Sequential is actually faster for >20 symbols because you avoid the 60s+ cooldown from getting throttled.

---

## Disk Caching Pattern

For workflows that re-run frequently (notebooks, development iteration):

```python
from pathlib import Path
import hashlib

CACHE_DIR = Path(".akshare_cache")


def fetch_cached(
    func_name: str,
    cache_hours: int = 24,
    **kwargs,
) -> pd.DataFrame:
    """
    Fetch with disk cache. Cache key is derived from function name + params.

    Use cache_hours=0 to force refresh.
    """
    CACHE_DIR.mkdir(exist_ok=True)

    # Deterministic cache key from function + params
    key_str = f"{func_name}:{sorted(kwargs.items())}"
    cache_key = hashlib.md5(key_str.encode()).hexdigest()
    cache_path = CACHE_DIR / f"{cache_key}.parquet"

    # Check cache validity
    if cache_hours > 0 and cache_path.exists():
        import datetime
        age = datetime.datetime.now() - datetime.datetime.fromtimestamp(
            cache_path.stat().st_mtime
        )
        if age.total_seconds() < cache_hours * 3600:
            return pd.read_parquet(cache_path)

    # Fetch fresh
    df = fetch_with_retry(func_name, **kwargs)
    if df is not None:
        df.to_parquet(cache_path, index=False)
    return df
```

**Why parquet over CSV/pickle?** Parquet preserves dtypes (no re-parsing dates/numbers), is smaller on disk, and doesn't have pickle's security issues. For DataFrames this is always the right choice.

---

## Data Validation Checklist

After fetching, validate before processing. These are AkShare-specific checks (not generic data validation):

```python
def validate_akshare_stock_data(df: pd.DataFrame, symbol: str) -> list[str]:
    """
    Returns list of warnings. Empty list = data is clean.
    Specific to stock_zh_a_hist() output.
    """
    warnings = []

    if df is None or df.empty:
        return [f"{symbol}: empty data"]

    # Check for the expected column set (catches version changes)
    expected = {'日期', '开盘', '收盘', '最高', '最低', '成交量'}
    missing = expected - set(df.columns)
    if missing:
        warnings.append(f"{symbol}: missing columns {missing} — AkShare version change?")

    # Zero-volume days > 10% suggests suspended stock or data issue
    if '成交量' in df.columns:
        zero_vol_pct = (df['成交量'] == 0).mean()
        if zero_vol_pct > 0.1:
            warnings.append(
                f"{symbol}: {zero_vol_pct:.0%} zero-volume days — "
                f"stock may have been suspended"
            )

    # Price <= 0 is always an error
    if '收盘' in df.columns and (df['收盘'] <= 0).any():
        warnings.append(f"{symbol}: negative or zero prices detected")

    # >20% single-day change without ST status is suspicious
    # (ST stocks have 5% limit, normal stocks 10%, but new listings can be 44%)
    if '涨跌幅' in df.columns:
        extreme = df['涨跌幅'].abs() > 20
        if extreme.any():
            warnings.append(
                f"{symbol}: {extreme.sum()} days with >20% change — "
                f"verify if new listing or data error"
            )

    return warnings
```

**AkShare-specific insight:** The 20% threshold accounts for Chinese market mechanics — normal stocks have a 10% daily limit (涨跌停), ST stocks 5%, but new listings on their first day and registration-based IPOs (科创板/创业板) can move 44%+. A naive "50% change = error" threshold misses real data issues while catching valid new-listing data.
