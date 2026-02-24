#!/usr/bin/env python3
"""
List available AkShare functions by category or search keyword.

Usage:
    python list_functions.py --category stock
    python list_functions.py --search macro
    python list_functions.py --all
"""

import argparse
import sys

try:
    import akshare as ak
except ImportError:
    print("Error: akshare not installed")
    print("Install with: pip install akshare")
    sys.exit(1)


def get_all_functions():
    """Get all public AkShare functions."""
    return [func for func in dir(ak) if not func.startswith('_') and callable(getattr(ak, func))]


def categorize_functions():
    """Categorize functions by type."""
    all_funcs = get_all_functions()

    categories = {
        "stock": ["stock_", "equity_"],
        "futures": ["futures_", "option_"],
        "bond": ["bond_"],
        "fund": ["fund_", "etf_"],
        "macro": ["macro_"],
        "currency": ["currency_", "fx_"],
        "commodity": ["spot_", "energy_", "gold_"],
        "index": ["index_"],
        "crypto": ["crypto_", "bitcoin_"],
        "news": ["news_"],
    }

    categorized = {}
    for category, prefixes in categories.items():
        funcs = [f for f in all_funcs if any(f.startswith(p) for p in prefixes)]
        if funcs:
            categorized[category] = sorted(funcs)

    # Uncategorized
    all_categorized = set(func for funcs in categorized.values() for func in funcs)
    uncategorized = sorted(set(all_funcs) - all_categorized)
    if uncategorized:
        categorized["other"] = uncategorized

    return categorized


def search_functions(keyword: str):
    """Search functions by keyword."""
    all_funcs = get_all_functions()
    keyword_lower = keyword.lower()

    matches = [f for f in all_funcs if keyword_lower in f.lower()]
    return sorted(matches)


def print_functions(funcs, show_docstring=False):
    """Print list of functions with optional docstrings."""
    for func_name in funcs:
        print(f"  • {func_name}")

        if show_docstring:
            try:
                func = getattr(ak, func_name)
                doc = func.__doc__
                if doc:
                    # Get first line of docstring
                    first_line = doc.strip().split('\n')[0]
                    print(f"    {first_line}")
            except:
                pass


def main():
    parser = argparse.ArgumentParser(
        description="List and search AkShare functions",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # List stock functions
  python list_functions.py --category stock

  # Search for functions containing "gdp"
  python list_functions.py --search gdp

  # List all functions
  python list_functions.py --all

  # Show with docstrings
  python list_functions.py --category macro --doc
        """
    )

    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--category", choices=["stock", "futures", "bond", "fund",
                                             "macro", "currency", "commodity",
                                             "index", "crypto", "news", "other"],
                      help="List functions by category")
    group.add_argument("--search", help="Search functions by keyword")
    group.add_argument("--all", action="store_true",
                      help="List all available functions")

    parser.add_argument("--doc", action="store_true",
                       help="Show function docstrings")
    parser.add_argument("--count", action="store_true",
                       help="Show only count of functions")

    args = parser.parse_args()

    try:
        version = ak.__version__
        print(f"AkShare version: {version}\n")
    except:
        print("AkShare version: unknown\n")

    if args.all:
        # List all functions by category
        categorized = categorize_functions()

        if args.count:
            total = sum(len(funcs) for funcs in categorized.values())
            print(f"Total functions: {total}")
            for category, funcs in categorized.items():
                print(f"  {category}: {len(funcs)}")
        else:
            for category, funcs in categorized.items():
                print(f"{category.upper()} ({len(funcs)} functions):")
                print_functions(funcs, args.doc)
                print()

    elif args.category:
        # List functions in specific category
        categorized = categorize_functions()

        if args.category not in categorized:
            print(f"No functions found in category: {args.category}")
            sys.exit(1)

        funcs = categorized[args.category]

        if args.count:
            print(f"{args.category}: {len(funcs)} functions")
        else:
            print(f"{args.category.upper()} ({len(funcs)} functions):\n")
            print_functions(funcs, args.doc)

    elif args.search:
        # Search functions by keyword
        matches = search_functions(args.search)

        if not matches:
            print(f"No functions found matching: {args.search}")
            sys.exit(1)

        if args.count:
            print(f"Found {len(matches)} functions matching '{args.search}'")
        else:
            print(f"Functions matching '{args.search}' ({len(matches)} found):\n")
            print_functions(matches, args.doc)


if __name__ == "__main__":
    main()
