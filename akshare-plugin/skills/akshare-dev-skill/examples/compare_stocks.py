#!/usr/bin/env python3
"""
Example: Compare multiple stocks side by side.

Demonstrates:
- Fetching data for multiple stocks
- Performance comparison
- Correlation analysis
- Comparative visualization

Usage:
    python compare_stocks.py
"""

import sys

try:
    import akshare as ak
    import pandas as pd
    import matplotlib.pyplot as plt
    import numpy as np
    import seaborn as sns
except ImportError as e:
    print(f"Missing required package: {e}")
    print("Install with: pip install akshare pandas matplotlib numpy seaborn")
    sys.exit(1)


def fetch_multiple_stocks(symbols: list, start_date: str, end_date: str) -> dict:
    """Fetch data for multiple stocks."""
    data = {}

    for symbol in symbols:
        try:
            print(f"Fetching {symbol}...")
            df = ak.stock_zh_a_hist(
                symbol=symbol,
                period="daily",
                start_date=start_date,
                end_date=end_date,
                adjust="qfq"
            )

            if df is not None and not df.empty:
                df['日期'] = pd.to_datetime(df['日期'])
                df = df.sort_values('日期')
                df['return'] = df['收盘'].pct_change()
                data[symbol] = df
                print(f"  ✓ {len(df)} rows")
            else:
                print(f"  ✗ No data")

        except Exception as e:
            print(f"  ✗ Error: {e}")

    return data


def create_returns_dataframe(stocks_data: dict) -> pd.DataFrame:
    """Create DataFrame with returns for all stocks."""
    returns_dict = {}

    for symbol, df in stocks_data.items():
        returns_dict[symbol] = df.set_index('日期')['return']

    returns_df = pd.DataFrame(returns_dict)
    return returns_df.dropna()


def calculate_comparison_metrics(stocks_data: dict) -> pd.DataFrame:
    """Calculate comparison metrics for all stocks."""
    metrics = []

    for symbol, df in stocks_data.items():
        # Performance
        total_return = (df['收盘'].iloc[-1] / df['收盘'].iloc[0] - 1) * 100
        annual_return = df['return'].mean() * 252 * 100
        volatility = df['return'].std() * np.sqrt(252) * 100

        # Risk-adjusted
        sharpe = (annual_return - 3) / volatility if volatility > 0 else 0

        # Drawdown
        cumulative = (1 + df['return']).cumprod()
        running_max = cumulative.expanding().max()
        drawdown = (cumulative - running_max) / running_max
        max_dd = drawdown.min() * 100

        # Current stats
        current_price = df['收盘'].iloc[-1]
        avg_volume = df['成交量'].mean()

        metrics.append({
            'Symbol': symbol,
            'Current Price': f'¥{current_price:.2f}',
            'Total Return (%)': f'{total_return:+.2f}',
            'Annual Return (%)': f'{annual_return:+.2f}',
            'Volatility (%)': f'{volatility:.2f}',
            'Sharpe Ratio': f'{sharpe:.3f}',
            'Max Drawdown (%)': f'{max_dd:.2f}',
            'Avg Volume': f'{avg_volume:,.0f}'
        })

    return pd.DataFrame(metrics)


def plot_comparison(stocks_data: dict, symbols: list) -> None:
    """Create comparison visualization."""
    fig = plt.figure(figsize=(16, 12))
    gs = fig.add_gridspec(3, 2, hspace=0.3, wspace=0.3)

    # 1. Normalized price comparison
    ax1 = fig.add_subplot(gs[0, :])
    for symbol, df in stocks_data.items():
        normalized = df['收盘'] / df['收盘'].iloc[0] * 100
        ax1.plot(df['日期'], normalized, label=symbol, linewidth=2)
    ax1.set_ylabel('Normalized Price (Base=100)', fontsize=11)
    ax1.set_title('Price Performance Comparison (Normalized)', fontsize=13, fontweight='bold')
    ax1.legend()
    ax1.grid(True, alpha=0.3)

    # 2. Cumulative returns
    ax2 = fig.add_subplot(gs[1, 0])
    for symbol, df in stocks_data.items():
        cumulative = (1 + df['return']).cumprod() * 100
        ax2.plot(df['日期'], cumulative, label=symbol, linewidth=2)
    ax2.set_ylabel('Cumulative Return (%)', fontsize=11)
    ax2.set_title('Cumulative Returns', fontsize=12, fontweight='bold')
    ax2.legend()
    ax2.grid(True, alpha=0.3)

    # 3. Volatility comparison (rolling 20-day)
    ax3 = fig.add_subplot(gs[1, 1])
    for symbol, df in stocks_data.items():
        rolling_vol = df['return'].rolling(20).std() * np.sqrt(252) * 100
        ax3.plot(df['日期'], rolling_vol, label=symbol, alpha=0.7)
    ax3.set_ylabel('Volatility (20-day)', fontsize=11)
    ax3.set_title('Rolling Volatility', fontsize=12, fontweight='bold')
    ax3.legend()
    ax3.grid(True, alpha=0.3)

    # 4. Return distribution
    ax4 = fig.add_subplot(gs[2, 0])
    returns_data = [df['return'].dropna() * 100 for df in stocks_data.values()]
    ax4.boxplot(returns_data, labels=symbols)
    ax4.set_ylabel('Daily Return (%)', fontsize=11)
    ax4.set_title('Return Distribution', fontsize=12, fontweight='bold')
    ax4.grid(True, alpha=0.3, axis='y')

    # 5. Correlation heatmap
    ax5 = fig.add_subplot(gs[2, 1])
    returns_df = create_returns_dataframe(stocks_data)
    corr_matrix = returns_df.corr()
    sns.heatmap(corr_matrix, annot=True, fmt='.3f', cmap='coolwarm',
               center=0, square=True, ax=ax5, cbar_kws={'label': 'Correlation'})
    ax5.set_title('Return Correlation Matrix', fontsize=12, fontweight='bold')

    plt.savefig('stock_comparison.png', dpi=300, bbox_inches='tight')
    print("\n✓ Comparison chart saved to stock_comparison.png")


def analyze_correlation(stocks_data: dict) -> None:
    """Analyze correlation between stocks."""
    print(f"\n{'='*60}")
    print("Correlation Analysis")
    print(f"{'='*60}")

    returns_df = create_returns_dataframe(stocks_data)
    corr_matrix = returns_df.corr()

    print("\nReturn Correlation Matrix:")
    print(corr_matrix.to_string())

    # Find most and least correlated pairs
    correlations = []
    symbols = list(stocks_data.keys())
    for i, sym1 in enumerate(symbols):
        for sym2 in symbols[i+1:]:
            corr = corr_matrix.loc[sym1, sym2]
            correlations.append((sym1, sym2, corr))

    correlations.sort(key=lambda x: abs(x[2]), reverse=True)

    print("\nMost Correlated Pairs:")
    for sym1, sym2, corr in correlations[:3]:
        print(f"  {sym1} - {sym2}: {corr:.3f}")

    print("\nLeast Correlated Pairs:")
    for sym1, sym2, corr in correlations[-3:]:
        print(f"  {sym1} - {sym2}: {corr:.3f}")


def main():
    # Configuration - select stocks from different sectors
    SYMBOLS = {
        "000001": "Ping An Bank (Finance)",
        "600519": "Kweichow Moutai (Consumer)",
        "000858": "Wuliangye (Consumer)",
        "601318": "Ping An Insurance (Finance)",
        "600036": "China Merchants Bank (Finance)"
    }

    START_DATE = "20220101"
    END_DATE = "20231231"

    print("Multi-Stock Comparison Analysis")
    print("=" * 60)

    # Display stock selection
    print("\nAnalyzing the following stocks:")
    for symbol, name in SYMBOLS.items():
        print(f"  {symbol}: {name}")

    # Fetch data
    print(f"\n[1/4] Fetching data...")
    stocks_data = fetch_multiple_stocks(list(SYMBOLS.keys()), START_DATE, END_DATE)

    if len(stocks_data) < 2:
        print("\n✗ Need at least 2 stocks for comparison")
        sys.exit(1)

    print(f"\n✓ Successfully fetched data for {len(stocks_data)} stocks")

    # Calculate metrics
    print("\n[2/4] Calculating comparison metrics...")
    metrics_df = calculate_comparison_metrics(stocks_data)

    print("\nComparison Table:")
    print(metrics_df.to_string(index=False))

    # Analyze correlation
    print("\n[3/4] Analyzing correlations...")
    analyze_correlation(stocks_data)

    # Create visualization
    print("\n[4/4] Creating comparison charts...")
    plot_comparison(stocks_data, list(stocks_data.keys()))

    print("\n" + "=" * 60)
    print("Comparison analysis complete!")
    print("=" * 60)


if __name__ == "__main__":
    main()
