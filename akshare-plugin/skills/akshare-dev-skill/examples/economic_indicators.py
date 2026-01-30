#!/usr/bin/env python3
"""
Example: Retrieve and visualize economic indicators.

Demonstrates:
- Fetching macroeconomic data
- Multiple indicator comparison
- Time series visualization
- Economic analysis

Usage:
    python economic_indicators.py
"""

import sys

try:
    import akshare as ak
    import pandas as pd
    import matplotlib.pyplot as plt
except ImportError as e:
    print(f"Missing required package: {e}")
    print("Install with: pip install akshare pandas matplotlib")
    sys.exit(1)


def fetch_gdp() -> pd.DataFrame:
    """Fetch China GDP data."""
    try:
        df = ak.macro_china_gdp()
        print("✓ GDP data fetched")
        return df
    except Exception as e:
        print(f"✗ Error fetching GDP: {e}")
        return None


def fetch_cpi() -> pd.DataFrame:
    """Fetch China CPI (inflation) data."""
    try:
        df = ak.macro_china_cpi()
        print("✓ CPI data fetched")
        return df
    except Exception as e:
        print(f"✗ Error fetching CPI: {e}")
        return None


def fetch_ppi() -> pd.DataFrame:
    """Fetch China PPI data."""
    try:
        df = ak.macro_china_ppi()
        print("✓ PPI data fetched")
        return df
    except Exception as e:
        print(f"✗ Error fetching PPI: {e}")
        return None


def fetch_pmi() -> pd.DataFrame:
    """Fetch China PMI data."""
    try:
        df = ak.macro_china_pmi()
        print("✓ PMI data fetched")
        return df
    except Exception as e:
        print(f"✗ Error fetching PMI: {e}")
        return None


def analyze_gdp(df: pd.DataFrame) -> None:
    """Analyze GDP data."""
    print(f"\n{'='*60}")
    print("GDP Analysis")
    print(f"{'='*60}")

    # Recent data
    recent = df.tail(8)  # Last 2 years (quarterly data)

    print("\nRecent GDP Data:")
    print(recent.to_string(index=False))

    # Growth analysis
    if '国内生产总值-绝对值' in df.columns:
        latest_gdp = df['国内生产总值-绝对值'].iloc[-1]
        prev_year_gdp = df['国内生产总值-绝对值'].iloc[-5] if len(df) >= 5 else None

        print(f"\nLatest GDP: ¥{latest_gdp:,.0f} billion")

        if prev_year_gdp:
            yoy_growth = (latest_gdp / prev_year_gdp - 1) * 100
            print(f"Year-over-Year Growth: {yoy_growth:+.2f}%")


def analyze_inflation(cpi_df: pd.DataFrame, ppi_df: pd.DataFrame) -> None:
    """Analyze CPI and PPI inflation data."""
    print(f"\n{'='*60}")
    print("Inflation Analysis")
    print(f"{'='*60}")

    # Recent CPI
    print("\nRecent CPI Data (Last 12 months):")
    print(cpi_df.tail(12).to_string(index=False))

    # Recent PPI
    print("\nRecent PPI Data (Last 12 months):")
    print(ppi_df.tail(12).to_string(index=False))

    # Latest values
    if '全国-同比' in cpi_df.columns:
        latest_cpi = cpi_df['全国-同比'].iloc[-1]
        print(f"\nLatest CPI (YoY): {latest_cpi:+.2f}%")

    if '当月' in ppi_df.columns:
        latest_ppi = ppi_df['当月'].iloc[-1]
        print(f"Latest PPI (YoY): {latest_ppi:+.2f}%")


def analyze_pmi(df: pd.DataFrame) -> None:
    """Analyze PMI data."""
    print(f"\n{'='*60}")
    print("PMI Analysis")
    print(f"{'='*60}")

    print("\nRecent PMI Data (Last 12 months):")
    print(df.tail(12).to_string(index=False))

    if '制造业-指数' in df.columns:
        latest_mfg = df['制造业-指数'].iloc[-1]
        print(f"\nLatest Manufacturing PMI: {latest_mfg:.1f}")

        if latest_mfg > 50:
            print("  → Expansion (above 50)")
        elif latest_mfg < 50:
            print("  → Contraction (below 50)")
        else:
            print("  → Neutral (at 50)")

    if '非制造业-指数' in df.columns:
        latest_nonmfg = df['非制造业-指数'].iloc[-1]
        print(f"Latest Non-Manufacturing PMI: {latest_nonmfg:.1f}")

        if latest_nonmfg > 50:
            print("  → Expansion (above 50)")
        elif latest_nonmfg < 50:
            print("  → Contraction (below 50)")
        else:
            print("  → Neutral (at 50)")


def plot_indicators(gdp_df, cpi_df, ppi_df, pmi_df) -> None:
    """Create comprehensive economic indicators visualization."""
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))

    # GDP Growth
    ax1 = axes[0, 0]
    if gdp_df is not None and '季度' in gdp_df.columns and '国内生产总值-同比增长' in gdp_df.columns:
        recent_gdp = gdp_df.tail(20)  # Last 5 years
        ax1.plot(recent_gdp['季度'], recent_gdp['国内生产总值-同比增长'],
                marker='o', linewidth=2, markersize=6, color='blue')
        ax1.axhline(y=0, color='red', linestyle='--', alpha=0.5)
        ax1.set_xlabel('Quarter', fontsize=11)
        ax1.set_ylabel('YoY Growth (%)', fontsize=11)
        ax1.set_title('China GDP Growth Rate', fontsize=12, fontweight='bold')
        ax1.grid(True, alpha=0.3)
        plt.setp(ax1.xaxis.get_majorticklabels(), rotation=45, ha='right')

    # CPI vs PPI
    ax2 = axes[0, 1]
    if cpi_df is not None and ppi_df is not None:
        recent_cpi = cpi_df.tail(24)  # Last 2 years
        recent_ppi = ppi_df.tail(24)

        if '月份' in recent_cpi.columns and '全国-同比' in recent_cpi.columns:
            ax2.plot(recent_cpi['月份'], recent_cpi['全国-同比'],
                    label='CPI', marker='o', linewidth=2, markersize=4)

        if '月份' in recent_ppi.columns and '当月' in recent_ppi.columns:
            ax2.plot(recent_ppi['月份'], recent_ppi['当月'],
                    label='PPI', marker='s', linewidth=2, markersize=4)

        ax2.axhline(y=0, color='black', linestyle='-', alpha=0.3)
        ax2.axhline(y=2, color='red', linestyle='--', alpha=0.3, label='2% Target')
        ax2.set_xlabel('Month', fontsize=11)
        ax2.set_ylabel('YoY Change (%)', fontsize=11)
        ax2.set_title('CPI vs PPI Inflation', fontsize=12, fontweight='bold')
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        plt.setp(ax2.xaxis.get_majorticklabels(), rotation=45, ha='right')

    # PMI
    ax3 = axes[1, 0]
    if pmi_df is not None:
        recent_pmi = pmi_df.tail(24)  # Last 2 years

        if '月份' in recent_pmi.columns and '制造业-指数' in recent_pmi.columns:
            ax3.plot(recent_pmi['月份'], recent_pmi['制造业-指数'],
                    label='Manufacturing', marker='o', linewidth=2, markersize=4)

        if '月份' in recent_pmi.columns and '非制造业-指数' in recent_pmi.columns:
            ax3.plot(recent_pmi['月份'], recent_pmi['非制造业-指数'],
                    label='Non-Manufacturing', marker='s', linewidth=2, markersize=4)

        ax3.axhline(y=50, color='red', linestyle='--', alpha=0.5, label='50 Threshold')
        ax3.fill_between(recent_pmi['月份'], 50, 60, alpha=0.1, color='green', label='Expansion')
        ax3.fill_between(recent_pmi['月份'], 40, 50, alpha=0.1, color='red', label='Contraction')
        ax3.set_xlabel('Month', fontsize=11)
        ax3.set_ylabel('PMI Index', fontsize=11)
        ax3.set_title('China PMI', fontsize=12, fontweight='bold')
        ax3.legend()
        ax3.grid(True, alpha=0.3)
        plt.setp(ax3.xaxis.get_majorticklabels(), rotation=45, ha='right')

    # Summary text
    ax4 = axes[1, 1]
    ax4.axis('off')

    summary_text = "Economic Indicators Summary\n\n"

    if gdp_df is not None and '国内生产总值-同比增长' in gdp_df.columns:
        latest_gdp_growth = gdp_df['国内生产总值-同比增长'].iloc[-1]
        summary_text += f"GDP Growth (latest): {latest_gdp_growth:+.1f}%\n"

    if cpi_df is not None and '全国-同比' in cpi_df.columns:
        latest_cpi = cpi_df['全国-同比'].iloc[-1]
        summary_text += f"CPI Inflation (latest): {latest_cpi:+.1f}%\n"

    if ppi_df is not None and '当月' in ppi_df.columns:
        latest_ppi = ppi_df['当月'].iloc[-1]
        summary_text += f"PPI Inflation (latest): {latest_ppi:+.1f}%\n"

    if pmi_df is not None and '制造业-指数' in pmi_df.columns:
        latest_pmi = pmi_df['制造业-指数'].iloc[-1]
        summary_text += f"Manufacturing PMI (latest): {latest_pmi:.1f}\n"

    ax4.text(0.1, 0.5, summary_text, fontsize=14, verticalalignment='center',
            family='monospace', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.3))

    plt.tight_layout()
    plt.savefig('economic_indicators.png', dpi=300, bbox_inches='tight')
    print("\n✓ Economic indicators chart saved to economic_indicators.png")


def main():
    print("China Economic Indicators Analysis")
    print("=" * 60)

    # Fetch data
    print("\n[1/3] Fetching economic data...")
    gdp_df = fetch_gdp()
    cpi_df = fetch_cpi()
    ppi_df = fetch_ppi()
    pmi_df = fetch_pmi()

    # Analyze data
    print("\n[2/3] Analyzing indicators...")

    if gdp_df is not None:
        analyze_gdp(gdp_df)

    if cpi_df is not None and ppi_df is not None:
        analyze_inflation(cpi_df, ppi_df)

    if pmi_df is not None:
        analyze_pmi(pmi_df)

    # Create visualization
    print("\n[3/3] Creating visualization...")
    plot_indicators(gdp_df, cpi_df, ppi_df, pmi_df)

    print("\n" + "=" * 60)
    print("Economic analysis complete!")
    print("=" * 60)


if __name__ == "__main__":
    main()
