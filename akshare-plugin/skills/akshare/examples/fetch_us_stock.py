#!/usr/bin/env python3
"""
Example: Fetch and analyze US stock data.

Demonstrates:
- US stock data retrieval
- English-language data handling
- Performance comparison
- Simple visualization

Usage:
    python fetch_us_stock.py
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


def fetch_us_stock(symbol: str, start_date: str, end_date: str) -> pd.DataFrame:
    """Fetch US stock data."""
    try:
        df = ak.stock_us_hist(
            symbol=symbol,
            period="daily",
            start_date=start_date,
            end_date=end_date
        )

        if df is None or df.empty:
            raise ValueError(f"No data returned for {symbol}")

        print(f"✓ Fetched {len(df)} rows for {symbol}")
        return df

    except Exception as e:
        print(f"✗ Error fetching {symbol}: {e}")
        return None


def add_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """Add basic technical indicators."""
    df = df.copy()

    # Moving averages
    df['MA20'] = df['close'].rolling(window=20).mean()
    df['MA50'] = df['close'].rolling(window=50).mean()
    df['MA200'] = df['close'].rolling(window=200).mean()

    # Daily returns
    df['return'] = df['close'].pct_change()

    # Volatility (20-day rolling)
    df['volatility'] = df['return'].rolling(window=20).std() * np.sqrt(252)

    return df


def analyze_stock(df: pd.DataFrame, symbol: str) -> dict:
    """Calculate performance metrics."""
    metrics = {}

    # Price performance
    metrics['total_return'] = (df['close'].iloc[-1] / df['close'].iloc[0] - 1) * 100
    metrics['current_price'] = df['close'].iloc[-1]
    metrics['high'] = df['high'].max()
    metrics['low'] = df['low'].min()

    # Returns
    metrics['avg_daily_return'] = df['return'].mean() * 100
    metrics['annual_return'] = df['return'].mean() * 252 * 100
    metrics['volatility'] = df['return'].std() * np.sqrt(252) * 100

    # Risk-adjusted metrics
    sharpe = (metrics['annual_return'] - 3) / metrics['volatility']
    metrics['sharpe_ratio'] = sharpe

    # Maximum drawdown
    cumulative = (1 + df['return']).cumprod()
    running_max = cumulative.expanding().max()
    drawdown = (cumulative - running_max) / running_max
    metrics['max_drawdown'] = drawdown.min() * 100

    # Volume
    metrics['avg_volume'] = df['volume'].mean()

    return metrics


def print_analysis(symbol: str, metrics: dict) -> None:
    """Print analysis results."""
    print(f"\n{'='*60}")
    print(f"Analysis for {symbol}")
    print(f"{'='*60}")

    print(f"\nPrice:")
    print(f"  Current: ${metrics['current_price']:.2f}")
    print(f"  High: ${metrics['high']:.2f}")
    print(f"  Low: ${metrics['low']:.2f}")

    print(f"\nReturns:")
    print(f"  Total Return: {metrics['total_return']:+.2f}%")
    print(f"  Annualized Return: {metrics['annual_return']:+.2f}%")
    print(f"  Daily Avg Return: {metrics['avg_daily_return']:+.3f}%")

    print(f"\nRisk Metrics:")
    print(f"  Annualized Volatility: {metrics['volatility']:.2f}%")
    print(f"  Sharpe Ratio: {metrics['sharpe_ratio']:.3f}")
    print(f"  Maximum Drawdown: {metrics['max_drawdown']:.2f}%")

    print(f"\nVolume:")
    print(f"  Average Daily Volume: {metrics['avg_volume']:,.0f}")


def plot_stock(df: pd.DataFrame, symbol: str) -> None:
    """Create visualization."""
    fig, axes = plt.subplots(2, 1, figsize=(14, 10), sharex=True)

    # Price chart
    ax1 = axes[0]
    ax1.plot(df['date'], df['close'], label='Close Price', linewidth=2, color='black')
    ax1.plot(df['date'], df['MA20'], label='MA20', alpha=0.7)
    ax1.plot(df['date'], df['MA50'], label='MA50', alpha=0.7)
    ax1.plot(df['date'], df['MA200'], label='MA200', alpha=0.7)
    ax1.set_ylabel('Price ($)', fontsize=11)
    ax1.set_title(f'{symbol} Stock Analysis', fontsize=14, fontweight='bold')
    ax1.legend(loc='upper left')
    ax1.grid(True, alpha=0.3)

    # Volume chart
    ax2 = axes[1]
    colors = ['green' if ret > 0 else 'red' for ret in df['return']]
    ax2.bar(df['date'], df['volume'], alpha=0.6, color=colors)
    ax2.set_ylabel('Volume', fontsize=11)
    ax2.set_xlabel('Date', fontsize=11)
    ax2.grid(True, alpha=0.3)

    plt.tight_layout()

    filename = f'{symbol}_chart.png'
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    print(f"\n✓ Chart saved to {filename}")


def compare_stocks(stocks_data: dict) -> None:
    """Compare multiple stocks performance."""
    print(f"\n{'='*60}")
    print("Stock Comparison")
    print(f"{'='*60}")

    comparison = []
    for symbol, data in stocks_data.items():
        metrics = analyze_stock(data['df'], symbol)
        comparison.append({
            'Symbol': symbol,
            'Return': metrics['total_return'],
            'Volatility': metrics['volatility'],
            'Sharpe': metrics['sharpe_ratio'],
            'Max DD': metrics['max_drawdown']
        })

    df_comp = pd.DataFrame(comparison)
    df_comp = df_comp.sort_values('Return', ascending=False)

    print("\n" + df_comp.to_string(index=False))

    # Find best performers
    best_return = df_comp.iloc[0]['Symbol']
    best_sharpe = df_comp.loc[df_comp['Sharpe'].idxmax()]['Symbol']
    lowest_vol = df_comp.loc[df_comp['Volatility'].idxmin()]['Symbol']

    print(f"\nBest Performers:")
    print(f"  Highest Return: {best_return}")
    print(f"  Best Sharpe Ratio: {best_sharpe}")
    print(f"  Lowest Volatility: {lowest_vol}")


def main():
    # Configuration - major US tech stocks
    SYMBOLS = ["AAPL", "MSFT", "GOOGL"]
    START_DATE = "20220101"
    END_DATE = "20231231"

    print("US Stock Analysis Example")
    print("=" * 60)

    stocks_data = {}

    # Fetch and analyze each stock
    for symbol in SYMBOLS:
        print(f"\n[Processing {symbol}]")

        # Fetch data
        df = fetch_us_stock(symbol, START_DATE, END_DATE)
        if df is None:
            continue

        # Add indicators
        df['date'] = pd.to_datetime(df['date'])
        df = df.sort_values('date')
        df = add_indicators(df)

        # Store data
        stocks_data[symbol] = {'df': df}

        # Analyze and print
        metrics = analyze_stock(df, symbol)
        print_analysis(symbol, metrics)

        # Create chart
        plot_stock(df, symbol)

    # Compare stocks
    if len(stocks_data) > 1:
        compare_stocks(stocks_data)

    print("\n" + "=" * 60)
    print("Analysis complete!")
    print("=" * 60)


if __name__ == "__main__":
    main()
