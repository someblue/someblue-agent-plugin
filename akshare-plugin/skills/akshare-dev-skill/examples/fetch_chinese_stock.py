#!/usr/bin/env python3
"""
Complete example: Fetch and analyze Chinese A-share stock data.

This example demonstrates:
- Fetching historical data
- Data cleaning and validation
- Technical indicator calculation
- Basic analysis and visualization

Usage:
    python fetch_chinese_stock.py
"""

import sys

try:
    import akshare as ak
    import pandas as pd
    import matplotlib.pyplot as plt
    import numpy as np
except ImportError as e:
    print(f"Missing required package: {e}")
    print("Install with: pip install akshare pandas matplotlib numpy")
    sys.exit(1)


def fetch_stock_data(symbol: str, start_date: str, end_date: str) -> pd.DataFrame:
    """Fetch stock data with error handling."""
    try:
        df = ak.stock_zh_a_hist(
            symbol=symbol,
            period="daily",
            start_date=start_date,
            end_date=end_date,
            adjust="qfq"  # Forward-adjusted
        )

        if df is None or df.empty:
            raise ValueError(f"No data returned for {symbol}")

        print(f"✓ Fetched {len(df)} rows for symbol {symbol}")
        return df

    except Exception as e:
        print(f"✗ Error fetching data: {e}")
        sys.exit(1)


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """Clean and prepare data for analysis."""
    # Convert date to datetime
    df['日期'] = pd.to_datetime(df['日期'])

    # Sort by date
    df = df.sort_values('日期')

    # Check for missing values
    missing = df.isnull().sum()
    if missing.any():
        print("Warning: Missing values detected:")
        print(missing[missing > 0])

    # Remove rows with missing critical values
    df = df.dropna(subset=['开盘', '收盘', '最高', '最低'])

    return df.reset_index(drop=True)


def add_technical_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """Add common technical indicators."""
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

    # RSI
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

    # Daily returns
    df['Return'] = df['收盘'].pct_change()

    return df


def analyze_performance(df: pd.DataFrame, symbol: str) -> None:
    """Analyze stock performance metrics."""
    print(f"\n{'='*60}")
    print(f"Performance Analysis for {symbol}")
    print(f"{'='*60}")

    # Basic stats
    print(f"\nDate Range: {df['日期'].min().date()} to {df['日期'].max().date()}")
    print(f"Trading Days: {len(df)}")

    # Price statistics
    print(f"\nPrice Statistics (¥):")
    print(f"  Current Price: {df['收盘'].iloc[-1]:.2f}")
    print(f"  Highest: {df['最高'].max():.2f}")
    print(f"  Lowest: {df['最低'].min():.2f}")
    print(f"  Average: {df['收盘'].mean():.2f}")

    # Return analysis
    total_return = (df['收盘'].iloc[-1] / df['收盘'].iloc[0] - 1) * 100
    annual_return = df['Return'].mean() * 252 * 100
    volatility = df['Return'].std() * np.sqrt(252) * 100

    print(f"\nReturn Analysis:")
    print(f"  Total Return: {total_return:+.2f}%")
    print(f"  Annualized Return: {annual_return:+.2f}%")
    print(f"  Annualized Volatility: {volatility:.2f}%")

    # Risk metrics
    sharpe_ratio = (annual_return - 3) / volatility  # Assuming 3% risk-free rate
    print(f"  Sharpe Ratio: {sharpe_ratio:.3f}")

    # Maximum drawdown
    cumulative = (1 + df['Return']).cumprod()
    running_max = cumulative.expanding().max()
    drawdown = (cumulative - running_max) / running_max
    max_drawdown = drawdown.min() * 100

    print(f"  Maximum Drawdown: {max_drawdown:.2f}%")

    # Volume statistics
    print(f"\nVolume Statistics:")
    print(f"  Average Daily Volume: {df['成交量'].mean():,.0f}")
    print(f"  Average Daily Turnover: ¥{df['成交额'].mean():,.0f}")

    # Recent indicators
    print(f"\nRecent Technical Indicators:")
    latest = df.iloc[-1]
    print(f"  RSI: {latest['RSI']:.2f}")
    print(f"  MACD: {latest['MACD']:.4f}")
    print(f"  Price vs MA20: {((latest['收盘'] / latest['MA20'] - 1) * 100):+.2f}%")
    print(f"  Price vs MA60: {((latest['收盘'] / latest['MA60'] - 1) * 100):+.2f}%")


def plot_analysis(df: pd.DataFrame, symbol: str) -> None:
    """Create visualization of stock analysis."""
    fig, axes = plt.subplots(4, 1, figsize=(15, 14), sharex=True)

    # Price and Moving Averages
    ax1 = axes[0]
    ax1.plot(df['日期'], df['收盘'], label='Close Price', linewidth=2, color='black')
    ax1.plot(df['日期'], df['MA5'], label='MA5', alpha=0.7)
    ax1.plot(df['日期'], df['MA20'], label='MA20', alpha=0.7)
    ax1.plot(df['日期'], df['MA60'], label='MA60', alpha=0.7)
    ax1.fill_between(df['日期'], df['BB_Lower'], df['BB_Upper'], alpha=0.1, label='Bollinger Bands')
    ax1.set_ylabel('Price (¥)', fontsize=11)
    ax1.set_title(f'{symbol} Stock Analysis', fontsize=14, fontweight='bold')
    ax1.legend(loc='upper left')
    ax1.grid(True, alpha=0.3)

    # Volume
    ax2 = axes[1]
    colors = ['red' if ret > 0 else 'green' for ret in df['Return']]
    ax2.bar(df['日期'], df['成交量'], alpha=0.6, color=colors)
    ax2.plot(df['日期'], df['成交量'].rolling(20).mean(), color='blue',
            linewidth=2, label='MA20 Volume')
    ax2.set_ylabel('Volume', fontsize=11)
    ax2.legend()
    ax2.grid(True, alpha=0.3)

    # MACD
    ax3 = axes[2]
    ax3.plot(df['日期'], df['MACD'], label='MACD', linewidth=2)
    ax3.plot(df['日期'], df['Signal'], label='Signal', linewidth=2)
    colors = ['red' if h > 0 else 'green' for h in df['MACD_Hist']]
    ax3.bar(df['日期'], df['MACD_Hist'], alpha=0.3, color=colors, label='Histogram')
    ax3.axhline(y=0, color='black', linestyle='-', linewidth=0.5)
    ax3.set_ylabel('MACD', fontsize=11)
    ax3.legend()
    ax3.grid(True, alpha=0.3)

    # RSI
    ax4 = axes[3]
    ax4.plot(df['日期'], df['RSI'], linewidth=2, color='purple')
    ax4.axhline(y=70, color='red', linestyle='--', alpha=0.5, label='Overbought (70)')
    ax4.axhline(y=30, color='green', linestyle='--', alpha=0.5, label='Oversold (30)')
    ax4.fill_between(df['日期'], 30, 70, alpha=0.1, color='gray')
    ax4.set_ylabel('RSI', fontsize=11)
    ax4.set_xlabel('Date', fontsize=11)
    ax4.set_ylim(0, 100)
    ax4.legend()
    ax4.grid(True, alpha=0.3)

    plt.tight_layout()

    # Save figure
    filename = f'{symbol}_analysis.png'
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    print(f"\n✓ Chart saved to {filename}")


def main():
    # Configuration
    SYMBOL = "000001"  # Ping An Bank
    START_DATE = "20220101"
    END_DATE = "20231231"

    print("Chinese A-Share Stock Analysis Example")
    print("=" * 60)

    # Step 1: Fetch data
    print("\n[1/5] Fetching stock data...")
    df = fetch_stock_data(SYMBOL, START_DATE, END_DATE)

    # Step 2: Clean data
    print("\n[2/5] Cleaning data...")
    df = clean_data(df)

    # Step 3: Add technical indicators
    print("\n[3/5] Calculating technical indicators...")
    df = add_technical_indicators(df)

    # Step 4: Analyze performance
    print("\n[4/5] Analyzing performance...")
    analyze_performance(df, SYMBOL)

    # Step 5: Create visualization
    print("\n[5/5] Creating visualization...")
    plot_analysis(df, SYMBOL)

    # Save processed data
    output_file = f'{SYMBOL}_data.csv'
    df.to_csv(output_file, index=False, encoding='utf-8-sig')
    print(f"✓ Data saved to {output_file}")

    print("\n" + "=" * 60)
    print("Analysis complete!")
    print("=" * 60)


if __name__ == "__main__":
    main()
