---
name: silver-data-fetch
description: "白银买入信号分析工具。综合 COMEX 白银库存变动、金银比、上交所/COMEX 溢价三个维度，判断当前银价的买入支撑强度。当用户询问银价分析、白银买入信号、COMEX 库存、金银比、上交所溢价、贵金属投资判断、是否适合买银、silver signal 等相关话题时触发。也适用于单独获取 COMEX 金银价格、SGE 上海银基准价、USD/CNY 汇率等数据。"
---

# 白银买入信号分析

按顺序执行以下三个步骤，收集数据并分析各维度信号，最后综合给出结论。

## 网络与代理配置

COMEX 库存数据来自 CME 官网（`cmegroup.com`），从中国大陆网络直连可能超时。本 skill 支持通过反向代理中转访问。

**代理发现优先级：**

1. 检查环境变量 `CME_PROXY_URL`（格式如 `http://your-proxy:port`）
2. 如果未设置，直接访问 CME 官网
3. 如果直连失败（超时或连接被拒），询问用户是否有可用的反向代理地址，获取后通过代理重试

**下载逻辑（伪代码）：**

```
CME_URL = "https://www.cmegroup.com/delivery_reports/Silver_stocks.xls"

if 环境变量 CME_PROXY_URL 已设置:
    下载地址 = f"{CME_PROXY_URL}/comex/Silver_stocks.xls"
else:
    下载地址 = CME_URL

curl 下载 -> 如果失败:
    询问用户: "CME 官网无法直连（可能是网络限制），是否有反向代理地址？
              格式: http://host:port（代理需将 /comex/ 路径反代到 CME delivery_reports）"
    用户提供代理地址后:
        下载地址 = f"{用户提供的地址}/comex/Silver_stocks.xls"
        通过代理重试
```

**用户自建代理参考：** 在海外 VPS 上用 nginx 反向代理即可，配置示例：

```nginx
server {
    listen <port>;
    proxy_buffer_size 16k;
    proxy_buffers 4 16k;

    location /comex/ {
        proxy_pass https://www.cmegroup.com/delivery_reports/;
        proxy_set_header Host www.cmegroup.com;
        proxy_set_header User-Agent "Mozilla/5.0";
        proxy_ssl_server_name on;
    }
}
```

## 步骤一：COMEX 白银库存分析

### 数据获取

从 CME 官网下载白银库存报告（XLS 格式），按上述代理逻辑选择下载地址：

```bash
# 直连方式
curl -s -L -o /tmp/Silver_stocks.xls \
  'https://www.cmegroup.com/delivery_reports/Silver_stocks.xls' \
  -H 'User-Agent: Mozilla/5.0' --connect-timeout 15 --max-time 30

# 或通过反向代理（将 <PROXY> 替换为实际代理地址）
curl -s -L -o /tmp/Silver_stocks.xls \
  '<PROXY>/comex/Silver_stocks.xls' \
  --connect-timeout 15 --max-time 30
```

```python
import pandas as pd

df = pd.read_excel('/tmp/Silver_stocks.xls', sheet_name=0, header=None)

# 提取报告日期
for i, row in df.iterrows():
    val = str(row[6]) if pd.notna(row[6]) else ''
    if 'Report Date' in val or 'Activity Date' in val:
        print(val.strip())

# 提取汇总行（只关注 TOTAL，不关注分仓库）
# 列含义: [0]=名称, [2]=前日总量, [3]=Received, [4]=Withdrawn, [5]=Net Change, [6]=Adjustment, [7]=当日总量
for i, row in df.iterrows():
    label = str(row[0]).strip() if pd.notna(row[0]) else ''
    if label in ['TOTAL REGISTERED', 'TOTAL ELIGIBLE', 'COMBINED TOTAL']:
        print(f'{label}: prev={row[2]}, today={row[7]}, net_change={row[5]}, adjustment={row[6]}')
```

### 字段说明

| 字段 | 含义 |
|------|------|
| TOTAL REGISTERED | 已挂仓单、可直接用于期货交割的白银（盎司） |
| TOTAL ELIGIBLE | 符合规格但未挂仓单的白银，存放在 COMEX 认可仓库（盎司） |
| COMBINED TOTAL | Registered + Eligible，COMEX 仓库中的全部白银 |
| Adjustment | Registered 与 Eligible 之间的转换，不改变总量 |
| Net Change | Received - Withdrawn，当日实物净流入/流出 |

### 信号判断

需要分析两个子指标：

**1. Adjustment 方向（Registered → Eligible 转移）**

Adjustment 列中，TOTAL REGISTERED 的值为负表示 Registered 向 Eligible 转移（摘仓单），意味着持有者不打算用于交割 — 实物在从"交割池"中撤出。

| Registered Adjustment | 信号 |
|----------------------|------|
| 负值（Registered → Eligible） | 看涨，支撑买入 |
| 正值（Eligible → Registered） | 中性偏空 |
| 0 | 中性 |

同时关注转移比例：`abs(adjustment) / prev_registered`，比例越大信号越强。

**2. 库存变化（Combined Total 的 Net Change）**

| Combined Net Change | 信号 |
|--------------------|------|
| 负值（净流出） | 看涨，支撑买入 |
| 正值（净流入） | 中性偏空 |
| 0 | 中性 |

同时关注变化比例：`abs(net_change) / prev_combined`。

## 步骤二：金银比分析

### 数据获取

使用 AkShare 获取 COMEX 实时金银价格（数据来源：新浪财经，国内可直连）：

```python
import akshare as ak

df = ak.futures_foreign_commodity_realtime(symbol=['GC', 'SI'])
# 返回列: 名称, 最新价, 人民币报价, 涨跌额, 涨跌幅, 开盘价, 最高价, 最低价, 昨日结算价, 持仓量, 买价, 卖价, 行情时间, 日期
# 名称分别为 "COMEX黄金" 和 "COMEX白银"

gold_price = float(df.loc[df['名称'] == 'COMEX黄金', '最新价'].values[0])
silver_price = float(df.loc[df['名称'] == 'COMEX白银', '最新价'].values[0])
ratio = gold_price / silver_price
print(f'COMEX 金价: {gold_price} USD/oz')
print(f'COMEX 银价: {silver_price} USD/oz')
print(f'金银比: {ratio:.2f}')
```

### 信号判断

金银比反映白银相对黄金的估值水平。比值越高说明白银相对越"便宜"，越有买入价值。

| 金银比 | 信号 |
|--------|------|
| > 60 | 买入信号（白银相对低估） |
| 50 ~ 60 | 中性 |
| <= 50 | 卖出信号（白银相对高估） |

## 步骤三：上交所/COMEX 溢价分析

### 数据获取

需要三个数据：上交所银午盘价、COMEX 银价（步骤二已获取）、USD/CNY 汇率。

**获取上交所银午盘价（元/千克）：**

SGE 首页的上海银基准价是服务端渲染在 HTML 中的，无需 JS 执行：

```bash
curl -s 'https://www.sge.com.cn/' -H 'User-Agent: Mozilla/5.0' \
  | awk '/id="dataStatistics1"/,/<\/ul>/' \
  | grep -oE '(行情日期：[0-9-]+|上海银[^<]+</p><span[^>]*>[0-9]+)' \
  | sed 's/<\/p><span[^>]*>/: /; s/<[^>]*>//g'
```

输出示例：
```
行情日期：2026-03-06
上海银早盘价（元/千克）: 21267
上海银午盘价（元/千克）: 21274
```

取午盘价（元/千克）用于计算。如果午盘价尚未公布（盘中），使用早盘价。

**获取 USD/CNY 汇率：**

按以下优先级尝试，使用第一个返回有效数据的来源：

方案 1：新浪外汇行情接口（推荐，实时性最好）

```python
import subprocess

result = subprocess.run(
    ['curl', '-s', 'https://hq.sinajs.cn/?list=USDCNY',
     '-H', 'Referer: https://finance.sina.com.cn/'],
    capture_output=True)
text = result.stdout.decode('gbk', errors='replace')
parts = text.split(',')
buy, sell = float(parts[1]), float(parts[2])
rate = (buy + sell) / 2
```

注意：新浪接口返回 GBK 编码，必须用 `decode('gbk')` 解码。

方案 2：AkShare `fx_spot_quote()`

```python
import akshare as ak
import math

fx = ak.fx_spot_quote()
usd_cny = fx.loc[fx['货币对'] == 'USD/CNY']
buy = float(usd_cny['买报价'].values[0])
sell = float(usd_cny['卖报价'].values[0])
if not math.isnan(buy) and not math.isnan(sell):
    rate = (buy + sell) / 2
```

注意：该接口在部分网络环境下 USD/CNY 可能返回 NaN（底层新浪数据源问题），如遇到 NaN 需 fallback 到其他方案。

方案 3：exchangerate-api（免费，无需 key，精度较低）

```bash
curl -s 'https://api.exchangerate-api.com/v4/latest/USD' \
  | python3 -c "import sys,json; print(json.load(sys.stdin)['rates']['CNY'])"
```

### 溢价计算

```python
# sge_silver: 上交所银午盘价，单位 元/千克
# comex_silver: COMEX 白银价格，单位 USD/oz
# usd_cny: USD/CNY 汇率
# 1 金衡盎司 = 31.1035 克

premium = sge_silver / 31.1035 / usd_cny / comex_silver - 1
print(f'上交所/COMEX 溢价: {premium:.2%}')
```

公式说明：将上交所银价（元/千克）先除以 31.1035 转换为 元/盎司，再除以汇率转换为 USD/盎司，最后与 COMEX 银价比较。

### 信号判断

国内银价通常存在对国际银价的溢价。溢价越低，说明国内买入成本相对越"合理"。

| 上交所/COMEX 溢价 | 信号 |
|------------------|------|
| < 13% | 买入信号（溢价处于合理偏低水平） |
| 13% ~ 18% | 中性 |
| > 18% | 观望（溢价过高，国内成本偏贵） |

## 步骤四：综合结论

汇总三个维度的信号，给出整体判断：

| 买入信号支撑数量 | 综合结论 |
|----------------|---------|
| 3 个买入信号 | **强支撑** |
| 2 个买入信号 | **支撑** |
| 1 个买入信号 | **弱支撑** |
| 0 个买入信号 | **无支撑** |

输出格式示例：

```
## 白银买入信号分析（YYYY-MM-DD）

综合结论：**支撑**（2/3 信号支撑买入）

### 信号明细

1. COMEX 库存：✅ 买入信号
   - Registered → Eligible 转移 590 万盎司（占 Registered 的 6.8%）
   - Combined 净流出 87.8 万盎司（占总量的 0.25%）

2. 金银比：✅ 买入信号
   - 当前金银比 61.14（> 60 阈值）
   - COMEX 金价 5161.21 USD/oz，银价 84.42 USD/oz

3. 上交所/COMEX 溢价：❌ 中性
   - 溢价 15.2%（处于 13%~18% 中性区间）
   - 上交所银午盘价 21274 元/千克，汇率 6.8947
```

## 注意事项

1. **单位换算**：COMEX 金银价格为 USD/盎司；SGE 金价为 元/克，银价为 元/千克。1 金衡盎司 = 31.1035 克。
2. **SGE 午盘价时效**：午盘价通常在北京时间 15:30 后可用。盘中请使用早盘价（11:30 后可用）。如果当日 SGE 休市，curl 返回的是最近一个交易日的数据。
3. **SGE 需要 User-Agent**：不带 User-Agent 的 curl 可能被拒绝，始终加 `-H 'User-Agent: Mozilla/5.0'`。
4. **COMEX 库存报告频率**：每个交易日更新，Activity Date 通常比 Report Date 晚一天。非交易日不更新。
5. **库存信号需结合趋势看**：单日的 Adjustment 或 Net Change 可能是噪声，连续多日的同方向变动更有参考价值。本 skill 只做当日快照分析，如需趋势分析需自行积累历史数据。
