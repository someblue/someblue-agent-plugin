# AkShare Best Practices

Advanced patterns, optimization techniques, and production-ready code for working with AkShare.

## Error Handling and Robustness

### Comprehensive Error Handling Pattern

```python
import akshare as ak
import pandas as pd
from typing import Optional
import time

def fetch_stock_data_robust(
    symbol: str,
    start_date: str,
    end_date: str,
    max_retries: int = 3,
    retry_delay: float = 2.0
) -> Optional[pd.DataFrame]:
    """
    Fetch stock data with comprehensive error handling and retry logic.

    Args:
        symbol: Stock code
        start_date: Start date in YYYYMMDD format
        end_date: End date in YYYYMMDD format
        max_retries: Maximum number of retry attempts
        retry_delay: Delay between retries in seconds

    Returns:
        DataFrame with stock data, or None if all retries failed
    """
    for attempt in range(max_retries):
        try:
            df = ak.stock_zh_a_hist(
                symbol=symbol,
                period="daily",
                start_date=start_date,
                end_date=end_date,
                adjust="qfq"
            )

            # Validate data quality
            if df is None or df.empty:
                raise ValueError(f"No data returned for symbol {symbol}")

            # Check for required columns
            required_columns = ['日期', '开盘', '收盘', '最高', '最低', '成交量']
            missing_cols = [col for col in required_columns if col not in df.columns]
            if missing_cols:
                raise ValueError(f"Missing columns: {missing_cols}")

            return df

        except Exception as e:
            print(f"Attempt {attempt + 1}/{max_retries} failed: {str(e)}")

            if attempt < max_retries - 1:
                print(f"Retrying in {retry_delay} seconds...")
                time.sleep(retry_delay)
                retry_delay *= 2  # Exponential backoff
            else:
                print(f"All retries exhausted for symbol {symbol}")
                return None

    return None
```

### Input Validation

```python
import re
from datetime import datetime

def validate_stock_symbol(symbol: str, market: str = "A-share") -> bool:
    """Validate stock symbol format."""
    if market == "A-share":
        # Chinese A-share: 6 digits
        return bool(re.match(r'^\d{6}$', symbol))
    elif market == "US":
        # US stock: 1-5 uppercase letters
        return bool(re.match(r'^[A-Z]{1,5}$', symbol.upper()))
    return False

def validate_date_format(date_str: str) -> bool:
    """Validate date is in YYYYMMDD format."""
    try:
        datetime.strptime(date_str, "%Y%m%d")
        return True
    except ValueError:
        return False

def validate_date_range(start_date: str, end_date: str) -> bool:
    """Validate that start_date is before end_date."""
    if not (validate_date_format(start_date) and validate_date_format(end_date)):
        return False

    start = datetime.strptime(start_date, "%Y%m%d")
    end = datetime.strptime(end_date, "%Y%m%d")
    return start <= end

# Usage
if not validate_stock_symbol("000001"):
    raise ValueError("Invalid stock symbol")

if not validate_date_range("20200101", "20231231"):
    raise ValueError("Invalid date range")
```

## Performance Optimization

### Data Caching Strategy

```python
import os
import pickle
from pathlib import Path
from datetime import datetime, timedelta

class AkShareCache:
    """Cache AkShare data to disk to avoid repeated API calls."""

    def __init__(self, cache_dir: str = ".akshare_cache"):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(exist_ok=True)

    def _get_cache_path(self, key: str) -> Path:
        """Generate cache file path for a given key."""
        return self.cache_dir / f"{key}.pkl"

    def _is_cache_valid(self, cache_path: Path, max_age_hours: int = 24) -> bool:
        """Check if cache file exists and is not too old."""
        if not cache_path.exists():
            return False

        file_time = datetime.fromtimestamp(cache_path.stat().st_mtime)
        age = datetime.now() - file_time
        return age < timedelta(hours=max_age_hours)

    def get(self, key: str, max_age_hours: int = 24) -> Optional[pd.DataFrame]:
        """Retrieve data from cache if valid."""
        cache_path = self._get_cache_path(key)

        if self._is_cache_valid(cache_path, max_age_hours):
            try:
                with open(cache_path, 'rb') as f:
                    return pickle.load(f)
            except Exception as e:
                print(f"Cache read error: {e}")
                return None

        return None

    def set(self, key: str, data: pd.DataFrame) -> None:
        """Store data in cache."""
        cache_path = self._get_cache_path(key)
        try:
            with open(cache_path, 'wb') as f:
                pickle.dump(data, f)
        except Exception as e:
            print(f"Cache write error: {e}")

    def clear(self) -> None:
        """Clear all cache files."""
        for cache_file in self.cache_dir.glob("*.pkl"):
            cache_file.unlink()

# Usage
cache = AkShareCache()

def fetch_with_cache(symbol: str, start_date: str, end_date: str) -> pd.DataFrame:
    """Fetch stock data with caching."""
    cache_key = f"stock_{symbol}_{start_date}_{end_date}"

    # Try cache first
    cached_data = cache.get(cache_key, max_age_hours=24)
    if cached_data is not None:
        print(f"Using cached data for {symbol}")
        return cached_data

    # Fetch fresh data
    print(f"Fetching fresh data for {symbol}")
    df = ak.stock_zh_a_hist(
        symbol=symbol,
        period="daily",
        start_date=start_date,
        end_date=end_date,
        adjust="qfq"
    )

    # Cache the result
    cache.set(cache_key, df)
    return df
```

### Bulk Data Fetching with Rate Limiting

```python
import time
from typing import List, Dict
from concurrent.futures import ThreadPoolExecutor, as_completed

def fetch_multiple_stocks(
    symbols: List[str],
    start_date: str,
    end_date: str,
    delay: float = 1.0,
    max_workers: int = 5
) -> Dict[str, pd.DataFrame]:
    """
    Fetch data for multiple stocks with rate limiting.

    Args:
        symbols: List of stock codes
        start_date: Start date in YYYYMMDD
        end_date: End date in YYYYMMDD
        delay: Delay between requests in seconds
        max_workers: Maximum concurrent requests

    Returns:
        Dictionary mapping symbol to DataFrame
    """
    results = {}

    def fetch_single(symbol: str) -> tuple:
        """Fetch data for a single symbol."""
        try:
            df = ak.stock_zh_a_hist(
                symbol=symbol,
                period="daily",
                start_date=start_date,
                end_date=end_date,
                adjust="qfq"
            )
            time.sleep(delay)  # Rate limiting
            return symbol, df
        except Exception as e:
            print(f"Error fetching {symbol}: {e}")
            return symbol, None

    # Use ThreadPoolExecutor for parallel fetching with limits
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        future_to_symbol = {
            executor.submit(fetch_single, symbol): symbol
            for symbol in symbols
        }

        for future in as_completed(future_to_symbol):
            symbol, df = future.result()
            if df is not None:
                results[symbol] = df
                print(f"✓ Fetched {symbol}: {len(df)} rows")
            else:
                print(f"✗ Failed {symbol}")

    return results

# Usage
symbols = ["000001", "000002", "600000", "600519"]
data = fetch_multiple_stocks(symbols, "20230101", "20231231", delay=1.5)
```

## Data Quality and Validation

### Comprehensive Data Validation

```python
def validate_stock_data(df: pd.DataFrame, symbol: str) -> bool:
    """
    Validate stock data quality and detect anomalies.

    Returns:
        True if data passes validation, False otherwise
    """
    if df is None or df.empty:
        print(f"❌ {symbol}: Empty data")
        return False

    # Check for missing values
    missing_pct = df.isnull().sum() / len(df) * 100
    critical_columns = ['日期', '开盘', '收盘', '最高', '最低']

    for col in critical_columns:
        if col in df.columns and missing_pct[col] > 5:
            print(f"⚠️  {symbol}: {col} has {missing_pct[col]:.1f}% missing values")

    # Check for duplicate dates
    if '日期' in df.columns:
        duplicates = df['日期'].duplicated().sum()
        if duplicates > 0:
            print(f"❌ {symbol}: {duplicates} duplicate dates found")
            return False

    # Check for price anomalies
    if '收盘' in df.columns:
        prices = df['收盘']

        # Zero or negative prices
        if (prices <= 0).any():
            print(f"❌ {symbol}: Invalid prices (<=0) detected")
            return False

        # Extreme price changes (>50% in one day - possible data error)
        pct_change = prices.pct_change().abs()
        extreme_changes = pct_change[pct_change > 0.5]
        if not extreme_changes.empty:
            print(f"⚠️  {symbol}: Extreme price changes detected on {len(extreme_changes)} days")

    # Check for volume anomalies
    if '成交量' in df.columns:
        volumes = df['成交量']

        # Zero volume (possible data issue or suspended trading)
        zero_vol_pct = (volumes == 0).sum() / len(volumes) * 100
        if zero_vol_pct > 10:
            print(f"⚠️  {symbol}: {zero_vol_pct:.1f}% days have zero volume")

    print(f"✓ {symbol}: Data validation passed")
    return True

# Usage
df = ak.stock_zh_a_hist(symbol="000001", period="daily", start_date="20230101", end_date="20231231")
if validate_stock_data(df, "000001"):
    # Proceed with analysis
    pass
```

### Handling Missing Data

```python
def clean_stock_data(df: pd.DataFrame, method: str = "interpolate") -> pd.DataFrame:
    """
    Clean stock data by handling missing values.

    Args:
        df: Raw stock DataFrame
        method: Method for handling missing values
            - "interpolate": Linear interpolation
            - "forward": Forward fill
            - "drop": Drop rows with missing values

    Returns:
        Cleaned DataFrame
    """
    df_clean = df.copy()

    # Convert date column to datetime
    if '日期' in df_clean.columns:
        df_clean['日期'] = pd.to_datetime(df_clean['日期'])
        df_clean = df_clean.sort_values('日期')
        df_clean = df_clean.set_index('日期')

    # Handle missing values
    if method == "interpolate":
        # Linear interpolation for price columns
        price_cols = ['开盘', '收盘', '最高', '最低']
        for col in price_cols:
            if col in df_clean.columns:
                df_clean[col] = df_clean[col].interpolate(method='linear')

    elif method == "forward":
        # Forward fill (use previous value)
        df_clean = df_clean.fillna(method='ffill')

    elif method == "drop":
        # Drop rows with any missing values
        df_clean = df_clean.dropna()

    return df_clean.reset_index()
```

## Advanced Analysis Patterns

### Technical Indicators

```python
def add_technical_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """Add common technical indicators to stock data."""
    df = df.copy()

    # Ensure data is sorted by date
    if '日期' in df.columns:
        df['日期'] = pd.to_datetime(df['日期'])
        df = df.sort_values('日期')

    # Moving Averages
    df['MA5'] = df['收盘'].rolling(window=5).mean()
    df['MA10'] = df['收盘'].rolling(window=10).mean()
    df['MA20'] = df['收盘'].rolling(window=20).mean()
    df['MA60'] = df['收盘'].rolling(window=60).mean()

    # Exponential Moving Averages
    df['EMA12'] = df['收盘'].ewm(span=12, adjust=False).mean()
    df['EMA26'] = df['收盘'].ewm(span=26, adjust=False).mean()

    # MACD
    df['MACD'] = df['EMA12'] - df['EMA26']
    df['Signal'] = df['MACD'].ewm(span=9, adjust=False).mean()
    df['MACD_Hist'] = df['MACD'] - df['Signal']

    # RSI (Relative Strength Index)
    delta = df['收盘'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
    rs = gain / loss
    df['RSI'] = 100 - (100 / (1 + rs))

    # Bollinger Bands
    df['BB_Middle'] = df['收盘'].rolling(window=20).mean()
    bb_std = df['收盘'].rolling(window=20).std()
    df['BB_Upper'] = df['BB_Middle'] + (bb_std * 2)
    df['BB_Lower'] = df['BB_Middle'] - (bb_std * 2)

    # Volume indicators
    df['Volume_MA5'] = df['成交量'].rolling(window=5).mean()
    df['Volume_Ratio'] = df['成交量'] / df['Volume_MA5']

    # Daily returns
    df['Return'] = df['收盘'].pct_change()
    df['Log_Return'] = np.log(df['收盘'] / df['收盘'].shift(1))

    return df

# Usage
df = ak.stock_zh_a_hist(symbol="000001", period="daily", start_date="20230101", end_date="20231231")
df_with_indicators = add_technical_indicators(df)
```

### Portfolio Analysis

```python
import numpy as np

def calculate_portfolio_metrics(
    returns: pd.DataFrame,
    weights: Dict[str, float],
    risk_free_rate: float = 0.03
) -> Dict[str, float]:
    """
    Calculate portfolio performance metrics.

    Args:
        returns: DataFrame with returns for each asset (columns = symbols)
        weights: Dictionary of portfolio weights {symbol: weight}
        risk_free_rate: Annual risk-free rate for Sharpe calculation

    Returns:
        Dictionary of portfolio metrics
    """
    # Ensure weights sum to 1
    total_weight = sum(weights.values())
    weights = {k: v/total_weight for k, v in weights.items()}

    # Calculate portfolio returns
    portfolio_returns = sum(returns[symbol] * weight
                           for symbol, weight in weights.items())

    # Metrics
    total_return = (1 + portfolio_returns).prod() - 1
    annual_return = portfolio_returns.mean() * 252  # 252 trading days
    annual_volatility = portfolio_returns.std() * np.sqrt(252)
    sharpe_ratio = (annual_return - risk_free_rate) / annual_volatility

    # Maximum drawdown
    cumulative = (1 + portfolio_returns).cumprod()
    running_max = cumulative.expanding().max()
    drawdown = (cumulative - running_max) / running_max
    max_drawdown = drawdown.min()

    return {
        'total_return': total_return,
        'annual_return': annual_return,
        'annual_volatility': annual_volatility,
        'sharpe_ratio': sharpe_ratio,
        'max_drawdown': max_drawdown
    }
```

## Integration Patterns

### Integration with Matplotlib for Visualization

```python
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

def plot_stock_analysis(df: pd.DataFrame, symbol: str) -> None:
    """Create comprehensive stock analysis visualization."""
    fig, axes = plt.subplots(3, 1, figsize=(15, 12), sharex=True)

    # Convert date to datetime if needed
    if '日期' in df.columns:
        df['日期'] = pd.to_datetime(df['日期'])

    # Price and moving averages
    ax1 = axes[0]
    ax1.plot(df['日期'], df['收盘'], label='Close Price', linewidth=2)
    ax1.plot(df['日期'], df['MA20'], label='MA20', alpha=0.7)
    ax1.plot(df['日期'], df['MA60'], label='MA60', alpha=0.7)
    ax1.set_ylabel('Price (¥)')
    ax1.set_title(f'{symbol} Stock Analysis')
    ax1.legend()
    ax1.grid(True, alpha=0.3)

    # Volume
    ax2 = axes[1]
    ax2.bar(df['日期'], df['成交量'], alpha=0.6, label='Volume')
    ax2.set_ylabel('Volume')
    ax2.legend()
    ax2.grid(True, alpha=0.3)

    # MACD
    ax3 = axes[2]
    ax3.plot(df['日期'], df['MACD'], label='MACD', linewidth=2)
    ax3.plot(df['日期'], df['Signal'], label='Signal', linewidth=2)
    ax3.bar(df['日期'], df['MACD_Hist'], label='Histogram', alpha=0.3)
    ax3.axhline(y=0, color='black', linestyle='-', linewidth=0.5)
    ax3.set_ylabel('MACD')
    ax3.set_xlabel('Date')
    ax3.legend()
    ax3.grid(True, alpha=0.3)

    # Format x-axis
    ax3.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
    ax3.xaxis.set_major_locator(mdates.MonthLocator(interval=2))
    plt.xticks(rotation=45)

    plt.tight_layout()
    plt.savefig(f'{symbol}_analysis.png', dpi=300, bbox_inches='tight')
    plt.close()
```

### Pandas Integration Tips

```python
def create_analysis_dataframe(symbols: List[str], date: str) -> pd.DataFrame:
    """
    Create a comprehensive analysis DataFrame for multiple stocks.

    Returns DataFrame with columns:
    - Symbol
    - Current Price
    - Change %
    - Volume
    - PE Ratio
    - Market Cap
    """
    data = []

    for symbol in symbols:
        try:
            # Get stock info
            info = ak.stock_individual_info_em(symbol=symbol)
            realtime = ak.stock_zh_a_spot_em()
            stock_data = realtime[realtime['代码'] == symbol].iloc[0]

            data.append({
                'Symbol': symbol,
                'Name': stock_data['名称'],
                'Price': stock_data['最新价'],
                'Change%': stock_data['涨跌幅'],
                'Volume': stock_data['成交量'],
                'Amount': stock_data['成交额'],
                'PE_Ratio': stock_data['市盈率'],
                'PB_Ratio': stock_data['市净率']
            })
        except Exception as e:
            print(f"Error processing {symbol}: {e}")

    return pd.DataFrame(data)
```

## Production Deployment Patterns

### Logging and Monitoring

```python
import logging
from datetime import datetime

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('akshare_app.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

def fetch_with_logging(symbol: str, start_date: str, end_date: str) -> Optional[pd.DataFrame]:
    """Fetch stock data with comprehensive logging."""
    logger.info(f"Fetching data for {symbol}: {start_date} to {end_date}")

    start_time = datetime.now()

    try:
        df = ak.stock_zh_a_hist(
            symbol=symbol,
            period="daily",
            start_date=start_date,
            end_date=end_date,
            adjust="qfq"
        )

        elapsed = (datetime.now() - start_time).total_seconds()
        logger.info(f"Successfully fetched {len(df)} rows for {symbol} in {elapsed:.2f}s")

        return df

    except Exception as e:
        elapsed = (datetime.now() - start_time).total_seconds()
        logger.error(f"Failed to fetch {symbol} after {elapsed:.2f}s: {str(e)}")
        return None
```

### Configuration Management

```python
from dataclasses import dataclass
from typing import List
import json

@dataclass
class AkShareConfig:
    """Configuration for AkShare operations."""
    cache_enabled: bool = True
    cache_dir: str = ".akshare_cache"
    max_retries: int = 3
    retry_delay: float = 2.0
    rate_limit_delay: float = 1.0
    max_workers: int = 5
    log_level: str = "INFO"

    @classmethod
    def from_json(cls, path: str) -> 'AkShareConfig':
        """Load configuration from JSON file."""
        with open(path, 'r') as f:
            data = json.load(f)
        return cls(**data)

    def to_json(self, path: str) -> None:
        """Save configuration to JSON file."""
        with open(path, 'w') as f:
            json.dump(self.__dict__, f, indent=2)

# Usage
config = AkShareConfig(
    cache_enabled=True,
    max_retries=5,
    rate_limit_delay=1.5
)
config.to_json('akshare_config.json')
```

## Common Pitfalls and Solutions

### Pitfall 1: Not Handling Chinese Characters

**Problem:** Column names are in Chinese, causing issues in some environments.

**Solution:**
```python
# Rename columns to English
column_mapping = {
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
    '换手率': 'turnover_rate'
}

df = df.rename(columns=column_mapping)
```

### Pitfall 2: Date Format Issues

**Problem:** Passing datetime objects instead of strings.

**Solution:**
```python
from datetime import datetime

# Wrong
start_date = datetime(2023, 1, 1)  # ❌

# Correct
start_date = "20230101"  # ✅

# Or convert
start_date = datetime(2023, 1, 1).strftime("%Y%m%d")  # ✅
```

### Pitfall 3: Not Respecting Rate Limits

**Problem:** Making too many requests too quickly.

**Solution:**
```python
import time

for symbol in symbol_list:
    df = ak.stock_zh_a_hist(symbol=symbol)
    time.sleep(1)  # Always add delay for bulk operations
```

### Pitfall 4: Ignoring Data Quality

**Problem:** Using data without validation.

**Solution:**
```python
# Always validate data
df = ak.stock_zh_a_hist(symbol="000001")

# Check for issues
assert not df.empty, "No data returned"
assert not df['收盘'].isnull().all(), "All prices are null"
assert (df['收盘'] > 0).all(), "Invalid prices detected"
```

## Summary Checklist

When working with AkShare in production:

- ✅ Implement comprehensive error handling
- ✅ Add retry logic with exponential backoff
- ✅ Validate all inputs before API calls
- ✅ Use caching to reduce API calls
- ✅ Respect rate limits (add delays)
- ✅ Validate data quality after fetching
- ✅ Handle missing data appropriately
- ✅ Use logging for debugging and monitoring
- ✅ Implement configuration management
- ✅ Add proper type hints
- ✅ Write unit tests for critical functions
- ✅ Document data sources and assumptions

Following these best practices ensures robust, maintainable, and production-ready AkShare applications.
