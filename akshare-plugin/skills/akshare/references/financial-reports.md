# Financial Report PDF Download

Retrieve financial report announcements and download original PDF filings for A-share companies via AkShare + CNINFO.

**This is a two-step process** — AkShare gives you the report metadata, but the actual PDF requires a separate CNINFO API call.

---

## Complete Workflow

### Step 1: Query Report Announcements via AkShare

```python
import akshare as ak

df = ak.stock_zh_a_disclosure_report_cninfo(
    symbol="688981",          # Stock code (e.g. SMIC)
    market="沪深京",           # Market scope
    category="年报",           # Report type filter
    start_date="20240101",    # YYYYMMDD
    end_date="20260101"
)
# Returns DataFrame: 代码, 简称, 公告标题, 公告时间, 公告链接
```

### Step 2: Extract `orgId` from AkShare Results

The `公告链接` column returns a CNINFO **web page** URL, NOT a direct PDF link. Extract `orgId` from it:

```python
from urllib.parse import urlparse, parse_qs

link = df.iloc[0]["公告链接"]
# e.g. http://www.cninfo.com.cn/new/disclosure/detail?stockCode=688981&announcementId=...&orgId=gshk0000981&...
org_id = parse_qs(urlparse(link).query)["orgId"][0]
# "gshk0000981"
```

**Why `orgId` matters:** The CNINFO API requires `stock` parameter in `"code,orgId"` format. Passing only the stock code returns zero results for many stocks, especially SSE STAR Market (科创板, 688xxx).

### Step 3: Get PDF Download URL via CNINFO API

```python
import requests

resp = requests.post(
    "http://www.cninfo.com.cn/new/hisAnnouncement/query",
    data={
        "stock": f"688981,{org_id}",       # code,orgId
        "category": "category_ndbg_szsh",   # annual report
        "pageNum": 1,
        "pageSize": 30,
        "column": "szse",
        "tabName": "fulltext",
        "sortName": "",
        "sortType": "",
        "isHLtitle": "true",
    },
    headers={
        "User-Agent": "Mozilla/5.0",
        "Referer": "http://www.cninfo.com.cn/",
    },
    timeout=30,
)
announcements = resp.json()["announcements"]
```

### Step 4: Download the PDF

```python
adjunct_url = announcements[0]["adjunctUrl"]
pdf_url = f"http://static.cninfo.com.cn/{adjunct_url}"

pdf_resp = requests.get(
    pdf_url,
    headers={
        "User-Agent": "Mozilla/5.0",
        "Referer": "http://www.cninfo.com.cn/",
    },
    timeout=120,
)
with open("report.pdf", "wb") as f:
    f.write(pdf_resp.content)
```

---

## Parameter Reference

### stock_zh_a_disclosure_report_cninfo()

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `symbol` | str | Yes | Stock code without prefix (e.g. `"688981"`) |
| `market` | str | No | `"沪深京"` (default), `"港股"`, `"三板"`, `"基金"`, `"债券"`, `"监管"`, `"预披露"` |
| `keyword` | str | No | Free-text keyword filter |
| `category` | str | No | Report type (see below) |
| `start_date` | str | No | `"YYYYMMDD"` format |
| `end_date` | str | No | `"YYYYMMDD"` format |

**Category values:**

| Value | Description |
|-------|------------|
| `年报` | Annual report |
| `半年报` | Semi-annual report |
| `一季报` | Q1 report |
| `三季报` | Q3 report |
| `业绩预告` | Earnings forecast |
| `权益分派` | Dividend distribution |
| `董事会` | Board of directors |
| `监事会` | Supervisory board |
| `股东大会` | Shareholder meeting |
| `日常经营` | Daily operations |
| `中介报告` | Intermediary report |

Returns: `代码`, `简称`, `公告标题`, `公告时间`, `公告链接`

### CNINFO hisAnnouncement/query API

| Parameter | Type | Description |
|-----------|------|-------------|
| `stock` | str | `"code,orgId"` format — MUST include orgId |
| `category` | str | CNINFO internal category code |
| `pageNum` | int | 1-based page number |
| `pageSize` | int | Results per page |
| `column` | str | `"szse"` works for most queries |
| `tabName` | str | Always `"fulltext"` |

**CNINFO category code mapping:**

| Code | Report Type |
|------|-------------|
| `category_ndbg_szsh` | Annual report (年报) |
| `category_bndbg_szsh` | Semi-annual report (半年报) |
| `category_yjdbg_szsh` | Q1 report (一季报) |
| `category_sjdbg_szsh` | Q3 report (三季报) |

**Key response fields in `announcements[]`:**

| Field | Description |
|-------|-------------|
| `announcementTitle` | Report title (may contain `<em>` tags — strip them) |
| `adjunctUrl` | PDF relative path — prepend `http://static.cninfo.com.cn/` |
| `adjunctSize` | File size in KB |
| `announcementTime` | Unix timestamp (milliseconds) |
| `orgId` | Company organization ID |
| `secCode` | Stock code |
| `secName` | Stock short name |

---

## Ready-to-Use Download Function

```python
import akshare as ak
import requests
from urllib.parse import urlparse, parse_qs


def download_annual_report(
    symbol: str,
    year: str = "",
    output_path: str = "",
) -> str:
    """
    Download the latest annual report PDF for an A-share stock.

    Args:
        symbol: Stock code (e.g. "688981", "000001")
        year: Target year (e.g. "2024"). Empty for latest available.
        output_path: Output path. Auto-generated if empty.

    Returns:
        Path to downloaded PDF.
    """
    # 1. Query via AkShare
    df = ak.stock_zh_a_disclosure_report_cninfo(
        symbol=symbol,
        market="沪深京",
        category="年报",
        start_date="20200101",
        end_date="20261231",
    )
    if df.empty:
        raise ValueError(f"No annual reports found for {symbol}")

    # 2. Filter by year if specified
    if year:
        mask = df["公告标题"].str.contains(f"{year}年年度报告", na=False)
        filtered = df[mask]
        if filtered.empty:
            raise ValueError(f"No {year} annual report for {symbol}")
        row = filtered.iloc[0]
    else:
        # Skip summaries ("摘要") — get full report
        full = df[~df["公告标题"].str.contains("摘要", na=False)]
        row = full.iloc[0] if not full.empty else df.iloc[0]

    # 3. Extract orgId
    link = row["公告链接"]
    org_id = parse_qs(urlparse(link).query).get("orgId", [""])[0]

    # 4. Query CNINFO for PDF URL
    stock_param = f"{symbol},{org_id}" if org_id else symbol
    resp = requests.post(
        "http://www.cninfo.com.cn/new/hisAnnouncement/query",
        data={
            "stock": stock_param,
            "category": "category_ndbg_szsh",
            "pageNum": 1,
            "pageSize": 30,
            "column": "szse",
            "tabName": "fulltext",
            "sortName": "",
            "sortType": "",
            "isHLtitle": "true",
        },
        headers={
            "User-Agent": "Mozilla/5.0",
            "Referer": "http://www.cninfo.com.cn/",
        },
        timeout=30,
    )
    resp.raise_for_status()
    announcements = resp.json().get("announcements") or []

    # 5. Match target report
    target_title = row["公告标题"]
    adjunct_url = ""
    for ann in announcements:
        title = ann.get("announcementTitle", "").replace("<em>", "").replace("</em>", "")
        if target_title in title or title in target_title:
            adjunct_url = ann["adjunctUrl"]
            break

    if not adjunct_url:
        raise ValueError(
            f"PDF URL not found for '{target_title}'. "
            f"CNINFO returned {len(announcements)} announcements."
        )

    # 6. Download PDF
    pdf_url = f"http://static.cninfo.com.cn/{adjunct_url}"
    pdf_resp = requests.get(
        pdf_url,
        headers={
            "User-Agent": "Mozilla/5.0",
            "Referer": "http://www.cninfo.com.cn/",
        },
        timeout=120,
    )
    pdf_resp.raise_for_status()

    if not output_path:
        stock_name = row["简称"]
        report_year = year or "latest"
        output_path = f"{stock_name}_{symbol}_{report_year}_annual_report.pdf"

    with open(output_path, "wb") as f:
        f.write(pdf_resp.content)

    size_mb = len(pdf_resp.content) / 1024 / 1024
    print(f"Downloaded: {output_path} ({size_mb:.1f} MB)")
    return output_path
```

---

## Troubleshooting

### CNINFO API returns zero results

**Cause:** Missing or wrong `orgId` in `stock` parameter.
**Fix:** Always extract `orgId` from AkShare result link first. Pass as `"code,orgId"`.

### PDF download returns HTML instead of PDF

**Cause:** Missing `Referer` header or bad URL.
**Fix:** Always set `Referer: http://www.cninfo.com.cn/`. Verify `adjunctUrl` starts with `finalpage/`.

### AkShare returns empty DataFrame

**Cause:** Date range too narrow, or no reports published in period.
**Fix:** Annual reports are published in March-April of the following year. Widen range accordingly.

### Matching the right report title

Annual report titles follow patterns:
- `{公司简称}{年份}年年度报告` — Full annual report (**this is the main filing**)
- `{公司简称}{年份}年年度报告摘要` — Summary version (shorter, less useful)
- `港股公告：{年份}年报` — Hong Kong filing (dual-listed companies)

**Always prefer the full report (without "摘要") unless user explicitly requests the summary.**
