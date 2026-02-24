#!/usr/bin/env python3
"""
Validate stock symbols before making AkShare API calls.

Usage:
    python validate_symbol.py 000001
    python validate_symbol.py AAPL --market US
"""

import argparse
import sys
import re


def validate_a_share_symbol(symbol: str) -> tuple[bool, str]:
    """
    Validate Chinese A-share stock symbol.

    Returns:
        (is_valid, message)
    """
    if not symbol.isdigit():
        return False, "A-share symbols must contain only digits"

    if len(symbol) != 6:
        return False, f"A-share symbols must be exactly 6 digits (got {len(symbol)})"

    # Check market prefix (first digit)
    first_digit = symbol[0]
    if first_digit == '0':
        market = "Shenzhen (SZSE)"
    elif first_digit == '3':
        market = "Shenzhen ChiNext"
    elif first_digit == '6':
        market = "Shanghai (SSE)"
    elif first_digit == '8':
        market = "Beijing (BSE)"
    else:
        return False, f"Invalid market prefix: {first_digit} (expected 0, 3, 6, or 8)"

    return True, f"Valid A-share symbol ({market})"


def validate_us_symbol(symbol: str) -> tuple[bool, str]:
    """
    Validate US stock ticker symbol.

    Returns:
        (is_valid, message)
    """
    if not symbol.isalpha():
        return False, "US symbols must contain only letters"

    if not (1 <= len(symbol) <= 5):
        return False, f"US symbols must be 1-5 characters (got {len(symbol)})"

    if not symbol.isupper():
        return False, "US symbols should be uppercase (use {symbol.upper()})"

    return True, "Valid US stock symbol"


def validate_futures_symbol(symbol: str) -> tuple[bool, str]:
    """
    Validate futures contract symbol.

    Returns:
        (is_valid, message)
    """
    # Pattern: Letters followed by optional digits (e.g., CU0, CU2401)
    if not re.match(r'^[A-Z]+\d*$', symbol):
        return False, "Futures symbols must be uppercase letters followed by optional digits"

    # Main contract (ends with 0) or specific contract (4-digit date)
    if symbol[-1] == '0':
        return True, "Valid futures main contract symbol"
    elif symbol[-4:].isdigit():
        return True, "Valid futures specific contract symbol"
    else:
        return False, "Futures symbols should end with 0 (main contract) or 4-digit date"


def main():
    parser = argparse.ArgumentParser(
        description="Validate stock symbols for AkShare API calls",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Validate Chinese A-share symbol
  python validate_symbol.py 000001

  # Validate US stock symbol
  python validate_symbol.py AAPL --market US

  # Validate futures symbol
  python validate_symbol.py CU0 --market futures

  # Validate multiple symbols
  python validate_symbol.py 000001 600000 000002
        """
    )

    parser.add_argument("symbols", nargs="+", help="Stock symbol(s) to validate")
    parser.add_argument("--market", default="A-share",
                       choices=["A-share", "US", "futures"],
                       help="Market type (default: A-share)")

    args = parser.parse_args()

    all_valid = True

    for symbol in args.symbols:
        print(f"\nValidating: {symbol} ({args.market} market)")

        if args.market == "A-share":
            is_valid, message = validate_a_share_symbol(symbol)
        elif args.market == "US":
            is_valid, message = validate_us_symbol(symbol)
        elif args.market == "futures":
            is_valid, message = validate_futures_symbol(symbol)
        else:
            print(f"✗ Unsupported market: {args.market}")
            all_valid = False
            continue

        if is_valid:
            print(f"✓ {message}")
        else:
            print(f"✗ Invalid: {message}")
            all_valid = False

    sys.exit(0 if all_valid else 1)


if __name__ == "__main__":
    main()
