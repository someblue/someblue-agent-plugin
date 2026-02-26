---
name: sub2api-stat
description: "Query Sub2API account usage and quota status. Use when the user asks to check account usage, view quota utilization, monitor rate limits, check API account status, query sub2api stats, or needs to know how much capacity remains on Claude/Gemini/Antigravity accounts behind the Sub2API proxy. Trigger phrases: sub2api, account usage, quota, check usage, account status, utilization, rate limit, 查看用量, 账号状态, 配额."
---

# Sub2API Account Usage Query

## Invocation

The query script is bundled at `scripts/check_usage.py`. Run via `uv run` (pure stdlib, no dependencies):

```bash
# Env vars required — NEVER hardcode the admin key
export SUB2API_BASE_URL=<your-sub2api-server-url>
export SUB2API_API_KEY=<your-admin-api-key>

# Query single account
uv run scripts/check_usage.py --account-id 2

# Query all accounts
uv run scripts/check_usage.py --all

# JSON output for downstream processing
uv run scripts/check_usage.py --account-id 2 --json

# Override URL/key via flags (prefer env vars)
uv run scripts/check_usage.py --account-id 2 --base-url <URL> --api-key <KEY>
```

### Example Output

```
============================================================
 Account #2 | my-claude-account | [claude] | (active)
============================================================
  Updated: 2025-06-15T10:23:45Z
  5-Hour Window            23.4%   reset: 3h42m
                            reqs=127  tokens=1243891  cost=$2.4100
  7-Day Window        !    52.1%   reset: 5d02h
                            reqs=3842  tokens=48291034  cost=$93.2100
  7-Day Sonnet             18.7%   reset: 5d02h
                            reqs=891  tokens=12034521  cost=$21.0500
  Gemini Shared RPD        45.0%   reset: 13h17m
                            reqs=450  tokens=0  cost=$0.0000
  Antigravity Quota
    model-a                  30%   reset: 2025-06-16T00:00:00Z
    model-b                  85%   reset: 2025-06-16T00:00:00Z
```

Indicators: `!!` = >=80% (critical), `!` = 50-79% (warning), blank = <50% (normal).

## Interpreting Results

- **`five_hour` vs `seven_day` are independent windows.** Low 5h + high 7d means short-term capacity exists but the account is exhausted long-term. Always check both.
- **`seven_day_sonnet` is a separate quota** from `seven_day`. Sonnet can be exhausted while Opus/Haiku capacity remains.
- **Gemini minute quotas are self-resolving** — RPM resets in <60s, almost never the real blocker. Focus on daily RPD.
- **Antigravity has per-model quotas.** One model at 90% while others are at 10% means that specific model is the bottleneck — check ALL models.
- **`resets_at` determines the action**: <15 minutes → wait; hours/days → switch to another account.

## NEVER Do This

- **NEVER hardcode `SUB2API_API_KEY` in commands, scripts, or skill files.** The `admin-` prefixed key has full admin access to all accounts.
- **NEVER assume account IDs are sequential or start from 1.** Use `--all` first to discover valid IDs.
- **NEVER poll usage in a tight loop.** At most once per minute — hammering the admin API risks destabilizing the proxy.
- **NEVER report utilization without reset time.** "82% utilized" alone is incomplete — "82% utilized, resets in 3h" enables the user to act.

## Fallback: Direct API Call

If `uv` is unavailable:

```bash
# Single account usage
curl -s -H "x-api-key: $SUB2API_API_KEY" \
  "$SUB2API_BASE_URL/api/v1/admin/accounts/<ID>/usage" | python3 -m json.tool

# List all accounts (paginated, increment page=2,3... if >100)
curl -s -H "x-api-key: $SUB2API_API_KEY" \
  "$SUB2API_BASE_URL/api/v1/admin/accounts?page=1&pageSize=100" | python3 -m json.tool
```

Error codes: 401 = bad API key, 404 = account ID doesn't exist, connection refused = check `SUB2API_BASE_URL`.
