#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""
Sub2API Account Usage Checker

Query account usage data from the Sub2API admin API.

Usage examples:
    # Query a single account (env vars for auth)
    export SUB2API_BASE_URL=http://localhost:8080
    export SUB2API_API_KEY=admin-xxxx...
    uv run check_usage.py --account-id 2

    # Query all accounts
    uv run check_usage.py --all

    # Output raw JSON
    uv run check_usage.py --account-id 2 --json

    # Explicit base URL and API key
    uv run check_usage.py --account-id 2 \
        --base-url http://10.199.206.220:8080 \
        --api-key admin-xxxx...
"""

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class APIError(Exception):
    def __init__(self, code, message):
        self.code = code
        self.message = message
        super().__init__(message)


def api_request(url, api_key):
    """Send a GET request with admin API key authentication."""
    req = Request(url)
    req.add_header("x-api-key", api_key)
    req.add_header("Accept", "application/json")
    try:
        with urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode())
    except HTTPError as e:
        body = e.read().decode()
        if e.code == 401:
            raise APIError(401, "Authentication failed: invalid API key")
        elif e.code == 404:
            try:
                data = json.loads(body)
                msg = data.get("message", "Not found")
            except (json.JSONDecodeError, KeyError):
                msg = "Not found"
            raise APIError(404, msg)
        else:
            raise APIError(e.code, f"HTTP {e.code} - {body}")
    except URLError as e:
        raise APIError(0, f"Failed to connect - {e.reason}")


def get_usage(base_url, api_key, account_id):
    """Fetch usage data for a single account."""
    url = f"{base_url}/api/v1/admin/accounts/{account_id}/usage"
    return api_request(url, api_key)


def list_accounts(base_url, api_key):
    """List all accounts via admin API (handles pagination)."""
    accounts = []
    page = 1
    page_size = 100
    while True:
        url = f"{base_url}/api/v1/admin/accounts?page={page}&pageSize={page_size}"
        resp = api_request(url, api_key)
        data = resp.get("data", {})
        items = data.get("items", [])
        accounts.extend(items)
        total_pages = data.get("pages", 1)
        if page >= total_pages:
            break
        page += 1
    return accounts


def format_utilization(value):
    """Format utilization percentage with color indicator."""
    if value is None:
        return "-"
    pct = float(value)
    if pct >= 80:
        indicator = "!!"
    elif pct >= 50:
        indicator = "! "
    else:
        indicator = "  "
    return f"{indicator}{pct:6.1f}%"


def format_reset_time(resets_at):
    """Format reset time as human-readable relative time."""
    if not resets_at:
        return "-"
    try:
        reset_dt = datetime.fromisoformat(resets_at.replace("Z", "+00:00"))
        now = datetime.now(timezone.utc)
        delta = reset_dt - now
        total_seconds = int(delta.total_seconds())
        if total_seconds <= 0:
            return "now"
        hours, remainder = divmod(total_seconds, 3600)
        minutes, _ = divmod(remainder, 60)
        if hours > 0:
            return f"{hours}h{minutes:02d}m"
        return f"{minutes}m"
    except (ValueError, TypeError):
        return str(resets_at)


def print_usage_progress(label, progress, indent="  "):
    """Print a single usage progress entry."""
    if progress is None:
        return
    util = format_utilization(progress.get("utilization"))
    reset = format_reset_time(progress.get("resets_at"))
    print(f"{indent}{label:<20s} {util}   reset: {reset}")

    stats = progress.get("window_stats")
    if stats:
        reqs = stats.get("requests", 0)
        tokens = stats.get("tokens", 0)
        cost = stats.get("cost", 0)
        print(f"{indent}  {'':20s} reqs={reqs}  tokens={tokens}  cost=${cost:.4f}")


def print_antigravity_quota(quota, indent="  "):
    """Print Antigravity model quota entries."""
    if not quota:
        return
    print(f"{indent}{'Antigravity Quota':<20s}")
    for model, info in sorted(quota.items()):
        util = info.get("utilization", 0)
        reset = info.get("reset_time", "-")
        print(f"{indent}  {model:<18s} {util:6d}%   reset: {reset}")


def print_account_usage(account_id, usage_data, account_info=None):
    """Print formatted usage data for one account."""
    data = usage_data.get("data", usage_data)

    # Header
    header_parts = [f"Account #{account_id}"]
    if account_info:
        name = account_info.get("name", "")
        platform = account_info.get("platform", "")
        status = account_info.get("status", "")
        if name:
            header_parts.append(name)
        if platform:
            header_parts.append(f"[{platform}]")
        if status:
            header_parts.append(f"({status})")
    header = " | ".join(header_parts)
    print(f"\n{'=' * 60}")
    print(f" {header}")
    print(f"{'=' * 60}")

    updated = data.get("updated_at")
    if updated:
        print(f"  Updated: {updated}")

    # Claude usage windows
    print_usage_progress("5-Hour Window", data.get("five_hour"))
    print_usage_progress("7-Day Window", data.get("seven_day"))
    print_usage_progress("7-Day Sonnet", data.get("seven_day_sonnet"))

    # Gemini quotas
    print_usage_progress("Gemini Shared RPD", data.get("gemini_shared_daily"))
    print_usage_progress("Gemini Pro RPD", data.get("gemini_pro_daily"))
    print_usage_progress("Gemini Flash RPD", data.get("gemini_flash_daily"))
    print_usage_progress("Gemini Shared RPM", data.get("gemini_shared_minute"))
    print_usage_progress("Gemini Pro RPM", data.get("gemini_pro_minute"))
    print_usage_progress("Gemini Flash RPM", data.get("gemini_flash_minute"))

    # Antigravity
    print_antigravity_quota(data.get("antigravity_quota"))


def main():
    parser = argparse.ArgumentParser(
        description="Query Sub2API account usage data",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="Environment variables:\n"
               "  SUB2API_BASE_URL   Base URL of the Sub2API server\n"
               "  SUB2API_API_KEY    Admin API key for authentication",
    )
    parser.add_argument(
        "--base-url",
        default=os.environ.get("SUB2API_BASE_URL"),
        help="Sub2API server base URL (default: $SUB2API_BASE_URL)",
    )
    parser.add_argument(
        "--api-key",
        default=os.environ.get("SUB2API_API_KEY"),
        help="Admin API key (default: $SUB2API_API_KEY)",
    )
    parser.add_argument(
        "--account-id",
        type=int,
        help="Account ID to query",
    )
    parser.add_argument(
        "--all",
        action="store_true",
        dest="query_all",
        help="Query usage for all accounts",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        dest="json_output",
        help="Output raw JSON response",
    )
    args = parser.parse_args()

    # Validate required parameters
    if not args.api_key:
        print("Error: API key is required. Use --api-key or set SUB2API_API_KEY", file=sys.stderr)
        sys.exit(1)
    if not args.base_url:
        print("Error: Base URL is required. Use --base-url or set SUB2API_BASE_URL", file=sys.stderr)
        sys.exit(1)
    if not args.account_id and not args.query_all:
        print("Error: Specify --account-id <id> or --all", file=sys.stderr)
        sys.exit(1)

    base_url = args.base_url.rstrip("/")

    try:
        if args.query_all:
            _run_all(base_url, args.api_key, args.json_output)
        else:
            _run_single(base_url, args.api_key, args.account_id, args.json_output)
    except APIError as e:
        print(f"Error: {e.message}", file=sys.stderr)
        sys.exit(1)


def _run_single(base_url, api_key, account_id, json_output):
    """Query usage for a single account."""
    usage = get_usage(base_url, api_key, account_id)
    if json_output:
        print(json.dumps(usage, indent=2, ensure_ascii=False))
    else:
        print_account_usage(account_id, usage)


def _run_all(base_url, api_key, json_output):
    """Query usage for all accounts, skipping individual failures."""
    accounts = list_accounts(base_url, api_key)
    if not accounts:
        print("No accounts found.")
        return

    if json_output:
        results = []
        for acct in accounts:
            aid = acct["id"]
            try:
                usage = get_usage(base_url, api_key, aid)
                results.append({
                    "account_id": aid,
                    "account_name": acct.get("name", ""),
                    "platform": acct.get("platform", ""),
                    "usage": usage.get("data", usage),
                })
            except APIError as e:
                results.append({
                    "account_id": aid,
                    "account_name": acct.get("name", ""),
                    "platform": acct.get("platform", ""),
                    "error": e.message,
                })
        print(json.dumps(results, indent=2, ensure_ascii=False))
    else:
        print(f"Found {len(accounts)} account(s)")
        for acct in accounts:
            aid = acct["id"]
            try:
                usage = get_usage(base_url, api_key, aid)
                print_account_usage(aid, usage, account_info=acct)
            except APIError as e:
                print(f"\n  Account #{aid} ({acct.get('name', '')}): Error - {e.message}",
                      file=sys.stderr)


if __name__ == "__main__":
    main()
