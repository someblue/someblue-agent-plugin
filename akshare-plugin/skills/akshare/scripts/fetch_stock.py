#!/usr/bin/env python3
"""
Fetch stock data with validation and error handling.

Usage:
    python fetch_stock.py --symbol 000001 --start-date 20200101 --end-date 20231231 --output data.csv
"""

import argparse
import sys
from typing import Optional
import time

try:
    import akshare as ak
    import pandas as pd
except ImportError as e:
    print(f"Error: Required package not installed: {e}")
    print("Install with: pip install akshare pandas")
    sys.exit(1)


def validate_symbol(symbol: str, market: str = "A-share") -> bool:
    """Validate stock symbol format."""
    if market == "A-share":
        return len(symbol) == 6 and symbol.isdigit()
    elif market == "US":
        return 1 <= len(symbol) <= 5 and symbol.isalpha()
    return False


def validate_date(date_str: str) -> bool:
    """Validate date format (YYYYMMDD)."""
    if len(date_str) != 8 or not date_str.isdigit():
        return False

    year = int(date_str[:4])
    month = int(date_str[4:6])
    day = int(date_str[6:8])

    if year < 1990 or year > 2100:
        return False
    if month < 1 or month > 12:
        return False
    if day < 1 or day > 31:
        return False

    return True


def fetch_stock_data(
    symbol: str,
    start_date: str,
    end_date: str,
    market: str = "A-share",
    adjust: str = "qfq",
    max_retries: int = 3
) -> Optional[pd.DataFrame]:
    """
    Fetch stock data with retry logic.

    Args:
        symbol: Stock code
        start_date: Start date in YYYYMMDD format
        end_date: End date in YYYYMMDD format
        market: Market type ("A-share" or "US")
        adjust: Adjustment type ("qfq", "hfq", or "")
        max_retries: Maximum retry attempts

    Returns:
        DataFrame with stock data or None on failure
    """
    for attempt in range(max_retries):
        try:
            if market == "A-share":
                df = ak.stock_zh_a_hist(
                    symbol=symbol,
                    period="daily",
                    start_date=start_date,
                    end_date=end_date,
                    adjust=adjust
                )
            elif market == "US":
                df = ak.stock_us_hist(
                    symbol=symbol,
                    period="daily",
                    start_date=start_date,
                    end_date=end_date
                )
            else:
                raise ValueError(f"Unsupported market: {market}")

            if df is None or df.empty:
                raise ValueError(f"No data returned for {symbol}")

            print(f"✓ Successfully fetched {len(df)} rows for {symbol}")
            return df

        except Exception as e:
            print(f"Attempt {attempt + 1}/{max_retries} failed: {e}")

            if attempt < max_retries - 1:
                delay = 2 * (attempt + 1)
                print(f"Retrying in {delay} seconds...")
                time.sleep(delay)
            else:
                print(f"✗ All retries failed for {symbol}")
                return None

    return None


def main():
    parser = argparse.ArgumentParser(
        description="Fetch stock data using AkShare",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Fetch Chinese A-share data
  python fetch_stock.py --symbol 000001 --start-date 20200101 --end-date 20231231

  # Fetch US stock data
  python fetch_stock.py --symbol AAPL --market US --start-date 20200101 --end-date 20231231

  # Save to CSV file
  python fetch_stock.py --symbol 000001 --start-date 20200101 --end-date 20231231 --output data.csv

  # Fetch unadjusted data
  python fetch_stock.py --symbol 000001 --start-date 20200101 --end-date 20231231 --adjust ""
        """
    )

    parser.add_argument("--symbol", required=True, help="Stock symbol/code")
    parser.add_argument("--start-date", required=True, help="Start date (YYYYMMDD)")
    parser.add_argument("--end-date", required=True, help="End date (YYYYMMDD)")
    parser.add_argument("--market", default="A-share", choices=["A-share", "US"],
                       help="Market type (default: A-share)")
    parser.add_argument("--adjust", default="qfq", choices=["qfq", "hfq", ""],
                       help="Price adjustment type (default: qfq)")
    parser.add_argument("--output", help="Output CSV file path")
    parser.add_argument("--retries", type=int, default=3,
                       help="Maximum retry attempts (default: 3)")

    args = parser.parse_args()

    # Validate inputs
    if not validate_symbol(args.symbol, args.market):
        print(f"Error: Invalid symbol format for {args.market} market: {args.symbol}")
        sys.exit(1)

    if not validate_date(args.start_date):
        print(f"Error: Invalid start date format: {args.start_date} (expected YYYYMMDD)")
        sys.exit(1)

    if not validate_date(args.end_date):
        print(f"Error: Invalid end date format: {args.end_date} (expected YYYYMMDD)")
        sys.exit(1)

    if int(args.start_date) > int(args.end_date):
        print("Error: Start date must be before end date")
        sys.exit(1)

    # Fetch data
    print(f"Fetching {args.market} data for {args.symbol}...")
    print(f"Date range: {args.start_date} to {args.end_date}")
    print(f"Adjustment: {args.adjust if args.adjust else 'none'}")

    df = fetch_stock_data(
        symbol=args.symbol,
        start_date=args.start_date,
        end_date=args.end_date,
        market=args.market,
        adjust=args.adjust,
        max_retries=args.retries
    )

    if df is None:
        sys.exit(1)

    # Display summary
    print("\nData Summary:")
    print(f"  Rows: {len(df)}")
    print(f"  Columns: {len(df.columns)}")
    print(f"  Date range: {df.iloc[0, 0]} to {df.iloc[-1, 0]}")
    print(f"  Column names: {', '.join(df.columns.tolist())}")

    # Save to file if requested
    if args.output:
        try:
            df.to_csv(args.output, index=False, encoding='utf-8-sig')
            print(f"\n✓ Data saved to {args.output}")
        except Exception as e:
            print(f"\n✗ Error saving file: {e}")
            sys.exit(1)
    else:
        # Display first few rows
        print("\nFirst 5 rows:")
        print(df.head())


if __name__ == "__main__":
    main()
