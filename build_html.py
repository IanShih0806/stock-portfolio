import json
import os
import datetime

base_dir = os.path.dirname(os.path.abspath(__file__))
tw_tz = datetime.timezone(datetime.timedelta(hours=8))
tw_now_py = datetime.datetime.now(tw_tz)
build_date_str = tw_now_py.strftime('%Y-%m-%d')
build_time_str = tw_now_py.strftime('%H:%M:%S')
with open(os.path.join(base_dir, 'portfolio_data.json'), 'r', encoding='utf-8') as f:
    data = json.load(f)

json_str = json.dumps(data)

summary = data.get('summary', {})
latest_r = data.get('daily_data', [])[-1] if data.get('daily_data') else {}
latest_rank_text = latest_r.get('rank_text', '排名中')
latest_rank_type = latest_r.get('rank_type', 'even')
latest_rank_cls = 'rank-gain' if latest_rank_type == 'gain' else ('rank-loss' if latest_rank_type == 'loss' else '')
latest_rank_icon = '🏆' if latest_rank_type == 'gain' else ('⚠️' if latest_rank_type == 'loss' else '')

def fmt_num(val):
    if val is None: return "0"
    return f"{int(round(float(val))):,}"

# Latest day values from portfolio_data.json
today_profit_val = latest_r.get('daily_change', 0)
today_sign = '+' if today_profit_val >= 0 else '-'
today_profit_str = f"{today_sign}NT$ {fmt_num(abs(today_profit_val))}"
today_profit_cls = "text-pos highlight-gain" if today_profit_val >= 0 else "text-neg"

prev_r = data.get('daily_data', [])[-2] if len(data.get('daily_data', [])) >= 2 else {}
prev_profit_val = prev_r.get('profit', 0)
prev_profit_str = f"NT$ {fmt_num(prev_profit_val)}"
prev_profit_cls = "text-pos" if prev_profit_val >= 0 else "text-neg"

profit_val = latest_r.get('profit', 0)
profit_pct = latest_r.get('profit_pct', 0)
profit_sign = '+' if profit_val >= 0 else '-'
profit_main_str = f"{profit_sign}NT$ {fmt_num(abs(profit_val))} ({profit_sign}{profit_pct:.2f}%)"
profit_main_cls = "text-pos" if profit_val >= 0 else "text-neg"

stock_val = latest_r.get('stock_val', 0)
stock_val_str = f"NT$ {fmt_num(stock_val)}"

avg_3m_div = summary.get('avg_3m_div', 0)
avg_3m_div_str = f"NT$ {fmt_num(avg_3m_div)}"
last_3_months = sorted(summary.get('last_3_months', []))
if last_3_months:
    months_str = '、'.join(str(int(ym.split('-')[1])) for ym in last_3_months) + '月'
    avg_3m_sub_text = f"近 3 次 ({months_str}) 平均每月領息"
else:
    avg_3m_sub_text = "近 3 次平均每月領息"

total_confirmed_div = summary.get('total_confirmed_div', summary.get('dividend_up_to_now', 0))
total_confirmed_div_str = fmt_num(total_confirmed_div)

net_asset = latest_r.get('net_asset', 0)
net_asset_str = f"NT$ {fmt_num(net_asset)}"

def get_etf_metrics(code, p_key, s_key, val_key, chg_key, pct_key, cost_val):
    p = float(latest_r.get(p_key, 0) or 0)
    s = float(latest_r.get(s_key, 0) or 0)
    val = float(latest_r.get(val_key, 0) or 0)
    chg = float(latest_r.get(chg_key, 0) or 0)
    pct = float(latest_r.get(pct_key, 0) or 0)
    pct_share = round((val / stock_val) * 100, 1) if stock_val > 0 else 0
    gain_pct = round(((p - cost_val) / cost_val) * 100, 1) if cost_val > 0 else 0
    chg_sign = '+' if chg >= 0 else ''
    arrow = '▲ ' if chg > 0 else ('▼ ' if chg < 0 else '')
    chg_cls = 'text-pos' if chg >= 0 else 'text-neg'
    gain_cls = 'text-pos' if (p - cost_val) >= 0 else 'text-neg'
    gain_sign = '+' if (p - cost_val) >= 0 else ''
    
    return {
        'badge': f"{pct_share:.1f}%",
        'shares': f"{s:.3f} 張",
        'price': f"{p:.2f} 元",
        'chg_html': f'<span id="chg-{code}" class="{chg_cls}" style="font-size:11px; margin-left:4px;">{arrow}{chg_sign}{chg:.2f} ({chg_sign}{pct:.2f}%)</span>',
        'val': f"NT$ {fmt_num(val)}",
        'gain': f"{cost_val:.2f} 元 ({gain_sign}{gain_pct:.1f}%)",
        'gain_cls': gain_cls
    }

m919 = get_etf_metrics('919', 'p919', 's919', 'val919', 'chg919', 'pct919', 24.26)
m56  = get_etf_metrics('56',  'p56',  's56',  'val56',  'chg56',  'pct56',  37.336)
m929 = get_etf_metrics('929', 'p929', 's929', 'val929', 'chg929', 'pct929', 19.432)
m878 = get_etf_metrics('878', 'p878', 's878', 'val878', 'chg878', 'pct878', 22.418)

html_content = f'''<!DOCTYPE html>
<html lang="zh-TW">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>存股儀表板</title>
  <script>
    // 0ms instant cache restore from previous visit
    (function() {{
      try {{
        const raw = localStorage.getItem('portfolio_last_live_state');
        if (raw) {{
          window.__PRELOADED_LIVE = JSON.parse(raw);
        }}
      }} catch(e) {{}}
    }})();
  </script>
  <style>
    :root {{
      --bg: #0f172a;
      --card-bg: #1e293b;
      --card-border: #334155;
      --text: #f8fafc;
      --text-muted: #94a3b8;
      --primary: #38bdf8;
      --accent: #818cf8;
      --tw-red: #f87171;       /* 台股紅：獲利、上漲 */
      --tw-red-bold: #ef4444;
      --tw-green: #34d399;     /* 台股綠：虧損、下跌 */
      --tw-green-bold: #10b981;
      --warning: #fbbf24;
      --c-919: #38bdf8;
      --c-56: #fb923c;
      --c-929: #a78bfa;
      --c-878: #38bdf8;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif; }}
    body {{ background-color: var(--bg); color: var(--text); padding: 24px; min-height: 100vh; }}
    .container {{ max-width: 1400px; margin: 0 auto; display: flex; flex-direction: column; gap: 24px; }}
    
    /* Header */
    .header {{
      background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
      border: 1px solid var(--card-border);
      border-radius: 16px;
      padding: 24px 32px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 16px;
      box-shadow: 0 4px 20px rgba(0,0,0,0.3);
    }}
    .header-title h1 {{ font-size: 26px; font-weight: 700; color: #fff; display: flex; align-items: center; gap: 10px; }}
    .header-title p {{ color: var(--text-muted); font-size: 14px; margin-top: 6px; }}
    .header-actions {{ display: flex; gap: 10px; align-items: center; flex-wrap: wrap; }}
    .badge {{
      display: inline-flex;
      align-items: center;
      gap: 6px;
      background: rgba(56, 189, 248, 0.15);
      color: var(--primary);
      border: 1px solid rgba(56, 189, 248, 0.3);
      padding: 6px 14px;
      border-radius: 9999px;
      font-size: 13px;
      font-weight: 600;
    }}
    .badge-live {{
      background: rgba(239, 68, 68, 0.15);
      color: var(--tw-red);
      border-color: rgba(239, 68, 68, 0.3);
    }}
    .pulse-dot {{
      width: 8px;
      height: 8px;
      background: var(--tw-red);
      border-radius: 50%;
      display: inline-block;
      box-shadow: 0 0 8px var(--tw-red);
      animation: pulse 2s infinite;
    }}
    @keyframes pulse {{
      0% {{ transform: scale(0.95); box-shadow: 0 0 0 0 rgba(239, 68, 68, 0.7); }}
      70% {{ transform: scale(1); box-shadow: 0 0 0 6px rgba(239, 68, 68, 0); }}
      100% {{ transform: scale(0.95); box-shadow: 0 0 0 0 rgba(239, 68, 68, 0); }}
    }}
    .btn {{
      background: var(--card-bg);
      border: 1px solid var(--card-border);
      color: var(--text);
      padding: 8px 16px;
      border-radius: 8px;
      cursor: pointer;
      font-size: 13px;
      font-weight: 500;
      transition: all 0.2s;
      display: inline-flex;
      align-items: center;
      gap: 6px;
    }}
    .btn:hover {{ background: #334155; border-color: var(--primary); color: #fff; }}
    .btn-primary {{ background: #0284c7; border-color: #0284c7; color: #fff; }}
    .btn-primary:hover {{ background: #0369a1; }}

    /* KPI Cards (4 精準大卡片) */
    .kpi-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
      gap: 16px;
    }}
    .kpi-card {{
      background: var(--card-bg);
      border: 1px solid var(--card-border);
      border-radius: 14px;
      padding: 22px 24px;
      display: flex;
      flex-direction: column;
      gap: 8px;
      position: relative;
      overflow: hidden;
      cursor: pointer;
      transition: transform 0.15s, border-color 0.15s, box-shadow 0.15s;
    }}
    .kpi-card:hover {{
      transform: translateY(-2px);
      border-color: var(--primary);
      box-shadow: 0 8px 24px rgba(0,0,0,0.3);
    }}
    .kpi-card::before {{
      content: "";
      position: absolute;
      top: 0; left: 0; right: 0; height: 4px;
      background: var(--card-border);
    }}
    .kpi-card.c-today::before {{ background: var(--tw-red-bold); }}
    .kpi-card.c-profit::before {{ background: var(--tw-red-bold); }}
    .kpi-card.c-amber::before {{ background: var(--warning); }}
    .kpi-card.c-purple::before {{ background: #818cf8; }}
    
    .kpi-label {{ font-size: 14px; color: var(--text-muted); font-weight: 500; display: flex; justify-content: space-between; align-items: center; }}
    .kpi-value {{ font-size: 26px; font-weight: 700; color: #fff; letter-spacing: -0.5px; }}
    .kpi-sub {{ font-size: 13px; display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }}
    
    /* 台股色彩類別：紅獲利綠虧損 */
    .text-pos {{ color: var(--tw-red) !important; }}
    .text-neg {{ color: var(--tw-green) !important; }}
    .highlight-gain {{ color: #f87171 !important; font-size: 27px; font-weight: 800; }}

    /* 歷史排名標籤 */
    .rank-badge {{
      display: inline-flex;
      align-items: center;
      gap: 4px;
      font-size: 11px;
      font-weight: 700;
      padding: 2px 7px;
      border-radius: 6px;
      line-height: 1.4;
    }}
    .rank-gain {{
      background: rgba(239, 68, 68, 0.2);
      color: #f87171;
      border: 1px solid rgba(239, 68, 68, 0.4);
    }}
    .rank-loss {{
      background: rgba(34, 197, 94, 0.2);
      color: #4ade80;
      border: 1px solid rgba(34, 197, 94, 0.4);
    }}

    /* ETF Grid */
    .etf-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
      gap: 16px;
    }}
    .etf-card {{
      background: var(--card-bg);
      border: 1px solid var(--card-border);
      border-radius: 14px;
      padding: 18px;
      display: flex;
      flex-direction: column;
      gap: 12px;
    }}
    .etf-header {{ display: flex; justify-content: space-between; align-items: flex-start; }}
    .etf-code {{ font-size: 18px; font-weight: 700; color: #fff; }}
    .etf-name {{ font-size: 12px; color: var(--text-muted); }}
    .etf-badge {{
      font-size: 12px;
      padding: 3px 8px;
      border-radius: 6px;
      font-weight: 600;
    }}
    .b-919 {{ background: rgba(56, 189, 248, 0.2); color: var(--c-919); }}
    .b-56 {{ background: rgba(251, 146, 60, 0.2); color: var(--c-56); }}
    .b-929 {{ background: rgba(167, 139, 250, 0.2); color: var(--c-929); }}
    .b-878 {{ background: rgba(56, 189, 248, 0.2); color: var(--c-878); }}
    .etf-metrics {{ display: grid; grid-template-columns: 1fr 1fr; gap: 8px; font-size: 13px; }}
    .etf-metric-item {{ display: flex; flex-direction: column; }}
    .etf-metric-label {{ color: var(--text-muted); font-size: 11px; }}
    .etf-metric-val {{ font-weight: 600; color: #e2e8f0; }}

    /* Main Chart Section */
    .chart-section {{
      background: var(--card-bg);
      border: 1px solid var(--card-border);
      border-radius: 16px;
      padding: 24px;
      display: flex;
      flex-direction: column;
      gap: 20px;
    }}
    .chart-controls {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 12px;
    }}
    .pill-group {{
      display: flex;
      background: #0f172a;
      padding: 4px;
      border-radius: 10px;
      border: 1px solid var(--card-border);
      gap: 2px;
      flex-wrap: wrap;
    }}
    .pill {{
      background: transparent;
      border: none;
      color: var(--text-muted);
      padding: 6px 14px;
      border-radius: 7px;
      cursor: pointer;
      font-size: 13px;
      font-weight: 500;
      transition: all 0.2s;
    }}
    .pill.active {{
      background: #334155;
      color: #fff;
      font-weight: 600;
      box-shadow: 0 1px 3px rgba(0,0,0,0.3);
    }}
    .pill.highlight {{
      color: var(--tw-red);
    }}
    .pill.highlight.active {{
      background: #7f1d1d;
      color: #fca5a5;
      border: 1px solid #b91c1c;
    }}
    .chart-wrapper {{
      width: 100%;
      height: 480px;
      position: relative;
    }}
    canvas {{
      width: 100% !important;
      height: 100% !important;
      display: block;
    }}

    /* Tooltip */
    #chart-tooltip, #div-chart-tooltip {{
      position: absolute;
      background: rgba(15, 23, 42, 0.95);
      border: 1px solid var(--card-border);
      border-radius: 10px;
      padding: 12px 16px;
      pointer-events: none;
      display: none;
      font-size: 12px;
      box-shadow: 0 10px 25px rgba(0,0,0,0.5);
      z-index: 10;
      backdrop-filter: blur(4px);
      min-width: 250px;
    }}
    .div-chart-box {{
      background: #0f172a;
      border: 1px solid var(--card-border);
      border-radius: 14px;
      padding: 18px 20px;
      display: flex;
      flex-direction: column;
      gap: 14px;
    }}
    .div-chart-wrapper {{
      width: 100%;
      height: 380px;
      position: relative;
    }}
    .div-sub-controls {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 10px;
      min-height: 32px;
    }}
    .etf-dot {{
      display: inline-block;
      width: 8px;
      height: 8px;
      border-radius: 50%;
      margin-right: 5px;
      vertical-align: middle;
    }}
    .div-legend {{
      display: flex;
      align-items: center;
      gap: 14px;
      flex-wrap: wrap;
      font-size: 12px;
      color: var(--text-muted);
    }}
    .div-legend-item {{
      display: inline-flex;
      align-items: center;
      gap: 6px;
    }}
    .tt-date {{ font-weight: 700; color: #fff; margin-bottom: 8px; border-bottom: 1px solid #334155; padding-bottom: 4px; }}
    .tt-row {{ display: flex; justify-content: space-between; margin-bottom: 4px; }}
    .tt-label {{ color: var(--text-muted); }}
    .tt-val {{ font-weight: 600; }}

    /* Table Section */
    .table-section {{
      background: var(--card-bg);
      border: 1px solid var(--card-border);
      border-radius: 16px;
      padding: 24px;
      display: flex;
      flex-direction: column;
      gap: 16px;
    }}
    .table-header {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 12px;
    }}
    .search-input {{
      background: #0f172a;
      border: 1px solid var(--card-border);
      color: #fff;
      padding: 8px 14px;
      border-radius: 8px;
      font-size: 13px;
      outline: none;
      min-width: 220px;
    }}
    .search-input:focus {{ border-color: var(--primary); }}
    .table-container {{
      overflow-x: auto;
      max-height: 520px;
      border: 1px solid var(--card-border);
      border-radius: 10px;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 13px;
      text-align: right;
    }}
    thead th {{
      background: #0f172a;
      color: var(--text-muted);
      font-weight: 600;
      padding: 12px 14px;
      position: sticky;
      top: 0;
      border-bottom: 1px solid var(--card-border);
      white-space: nowrap;
      cursor: pointer;
      user-select: none;
      transition: color 0.15s, background 0.15s;
    }}
    thead th:hover {{
      color: #fff;
      background: #1e293b;
    }}
    thead th .sort-icon {{
      font-size: 11px;
      margin-left: 4px;
      color: #64748b;
    }}
    thead th.sorted {{
      color: var(--primary);
    }}
    thead th.sorted .sort-icon {{
      color: var(--primary);
    }}
    tbody tr {{ border-bottom: 1px solid rgba(51, 65, 85, 0.5); transition: background 0.15s; }}
    tbody tr:hover {{ background: rgba(51, 65, 85, 0.4); }}
    tbody td {{
      padding: 10px 14px;
      color: #e2e8f0;
      white-space: nowrap;
    }}
    .th-left, .td-left {{ text-align: left; }}

    /* List Table for Monthly Dividends */
    .monthly-table thead th {{
      cursor: default;
    }}
    .monthly-table thead th:hover {{
      color: var(--text-muted);
      background: #0f172a;
    }}

    .footer {{
      text-align: center;
      color: var(--text-muted);
      font-size: 12px;
      padding: 16px 0;
    }}
  </style>
</head>
<body>
  <div class="container">
    <!-- Header -->
    <div class="header">
      <div class="header-title">
        <h1>📊 存股儀表板</h1>
      </div>
      <div class="header-actions">
        <span class="badge badge-live" id="live-badge"><span class="pulse-dot"></span> 上次同步 <span id="sync-time-str">{build_time_str}</span></span>
        <button class="btn" id="btn-sync" onclick="syncLiveSheet(true)">🔄 立即同步</button>
      </div>
    </div>

    <!-- KPI Summary Grid (4 大核心看板) -->
    <div class="kpi-grid">
      <!-- 1. 今日獲利 (單日損益) + 下方小字：前日獲利變化 & 歷史排名 -->
      <div class="kpi-card c-today" onclick="setMode('daily_change')">
        <div class="kpi-label">
          <span>今日獲利 (單日損益)</span>
          <span class="rank-badge {latest_rank_cls}" id="today-rank-badge">{latest_rank_icon} {latest_rank_text}</span>
        </div>
        <div class="kpi-value {today_profit_cls}" id="kpi-today-profit">{today_profit_str}</div>
        <div class="kpi-sub" id="kpi-today-sub">
          <span style="color:var(--text-muted);">前日獲利變化：</span>
          <span class="{prev_profit_cls}" style="font-weight:600;" id="kpi-prev-val">{prev_profit_str}</span>
        </div>
      </div>

      <!-- 2. 持股獲利 (主要大字顯示獲利金額與%，下方小字為持股總市值) -->
      <div class="kpi-card c-profit" onclick="setMode('profit')">
        <div class="kpi-label">
          <span>持股獲利 (未實現損益)</span>
          <span>🎯 點選看走勢</span>
        </div>
        <div class="kpi-value {profit_main_cls}" id="kpi-profit-main">{profit_main_str}</div>
        <div class="kpi-sub" id="kpi-stock-sub">
          <span style="color:var(--text-muted);">持股總市值：</span>
          <span style="font-weight:600; color:var(--primary);" id="kpi-stock-val">{stock_val_str}</span>
        </div>
      </div>

      <!-- 3. 近 3 個月平均領息金額 -->
      <div class="kpi-card c-amber" onclick="scrollToMonthly()">
        <div class="kpi-label">
          <span>近 3 次平均月領息</span>
          <span>💵 穩定現金流</span>
        </div>
        <div class="kpi-value text-pos" id="kpi-3m-div">{avg_3m_div_str}</div>
        <div class="kpi-sub" style="color:var(--text-muted);" id="kpi-3m-sub">
          <span>{avg_3m_sub_text}</span>
        </div>
      </div>

      <!-- 4. 淨總資產 (試算表資產總值) -->
      <div class="kpi-card c-purple" onclick="setMode('net_asset')">
        <div class="kpi-label">
          <span>淨總資產</span>
          <span>🏦 試算表資產總值</span>
        </div>
        <div class="kpi-value" id="kpi-net-asset">{net_asset_str}</div>
        <div class="kpi-sub" style="color:var(--text-muted);">
          <span>含剩餘本金+房貸-質押借款</span>
        </div>
      </div>
    </div>

    <!-- ETF Position Status (含今日漲跌金額與%數) -->
    <div class="etf-grid">
      <div class="etf-card">
        <div class="etf-header">
          <div>
            <div class="etf-code">00919 群益台灣精選高息</div>
            <div class="etf-name">佔比第一大核心持股</div>
          </div>
          <span class="etf-badge b-919" id="badge-919">{m919['badge']}</span>
        </div>
        <div class="etf-metrics">
          <div class="etf-metric-item">
            <span class="etf-metric-label">持股張數</span>
            <span class="etf-metric-val" id="shares-919">{m919['shares']}</span>
          </div>
          <div class="etf-metric-item">
            <span class="etf-metric-label">最新股價 (今日漲跌)</span>
            <span class="etf-metric-val" id="price-box-919">
              <span id="price-919">{m919['price']}</span>
              {m919['chg_html']}
            </span>
          </div>
          <div class="etf-metric-item">
            <span class="etf-metric-label">當前市值</span>
            <span class="etf-metric-val" id="val-919">{m919['val']}</span>
          </div>
          <div class="etf-metric-item">
            <span class="etf-metric-label">平均成本 / 獲利</span>
            <span class="etf-metric-val {m919['gain_cls']}" id="gain-919">{m919['gain']}</span>
          </div>
        </div>
      </div>

      <div class="etf-card">
        <div class="etf-header">
          <div>
            <div class="etf-code">0056 元大高股息</div>
            <div class="etf-name">穩健長青老牌高股息</div>
          </div>
          <span class="etf-badge b-56" id="badge-56">{m56['badge']}</span>
        </div>
        <div class="etf-metrics">
          <div class="etf-metric-item">
            <span class="etf-metric-label">持股張數</span>
            <span class="etf-metric-val" id="shares-56">{m56['shares']}</span>
          </div>
          <div class="etf-metric-item">
            <span class="etf-metric-label">最新股價 (今日漲跌)</span>
            <span class="etf-metric-val" id="price-box-56">
              <span id="price-56">{m56['price']}</span>
              {m56['chg_html']}
            </span>
          </div>
          <div class="etf-metric-item">
            <span class="etf-metric-label">當前市值</span>
            <span class="etf-metric-val" id="val-56">{m56['val']}</span>
          </div>
          <div class="etf-metric-item">
            <span class="etf-metric-label">平均成本 / 獲利</span>
            <span class="etf-metric-val {m56['gain_cls']}" id="gain-56">{m56['gain']}</span>
          </div>
        </div>
      </div>

      <div class="etf-card">
        <div class="etf-header">
          <div>
            <div class="etf-code">00929 復華台灣科技優息</div>
            <div class="etf-name">科技月配息主力</div>
          </div>
          <span class="etf-badge b-929" id="badge-929">{m929['badge']}</span>
        </div>
        <div class="etf-metrics">
          <div class="etf-metric-item">
            <span class="etf-metric-label">持股張數</span>
            <span class="etf-metric-val" id="shares-929">{m929['shares']}</span>
          </div>
          <div class="etf-metric-item">
            <span class="etf-metric-label">最新股價 (今日漲跌)</span>
            <span class="etf-metric-val" id="price-box-929">
              <span id="price-929">{m929['price']}</span>
              {m929['chg_html']}
            </span>
          </div>
          <div class="etf-metric-item">
            <span class="etf-metric-label">當前市值</span>
            <span class="etf-metric-val" id="val-929">{m929['val']}</span>
          </div>
          <div class="etf-metric-item">
            <span class="etf-metric-label">平均成本 / 獲利</span>
            <span class="etf-metric-val {m929['gain_cls']}" id="gain-929">{m929['gain']}</span>
          </div>
        </div>
      </div>

      <div class="etf-card">
        <div class="etf-header">
          <div>
            <div class="etf-code">00878 國泰永續高股息</div>
            <div class="etf-name">國民 ESG 高股息</div>
          </div>
          <span class="etf-badge b-878" id="badge-878">{m878['badge']}</span>
        </div>
        <div class="etf-metrics">
          <div class="etf-metric-item">
            <span class="etf-metric-label">持股張數</span>
            <span class="etf-metric-val" id="shares-878">{m878['shares']}</span>
          </div>
          <div class="etf-metric-item">
            <span class="etf-metric-label">最新股價 (今日漲跌)</span>
            <span class="etf-metric-val" id="price-box-878">
              <span id="price-878">{m878['price']}</span>
              {m878['chg_html']}
            </span>
          </div>
          <div class="etf-metric-item">
            <span class="etf-metric-label">當前市值</span>
            <span class="etf-metric-val" id="val-878">{m878['val']}</span>
          </div>
          <div class="etf-metric-item">
            <span class="etf-metric-label">平均成本 / 獲利</span>
            <span class="etf-metric-val {m878['gain_cls']}" id="gain-878">{m878['gain']}</span>
          </div>
        </div>
      </div>
    </div>

    <!-- Chart Section -->
    <div class="chart-section">
      <div class="chart-controls">
        <div class="pill-group" id="mode-pills">
          <button class="pill" id="btn-stock-val" onclick="setMode('stock_val')">📈 持股總市值</button>
          <button class="pill highlight active" id="btn-profit" onclick="setMode('profit')">🎯 持股獲利變化 (損益)</button>
          <button class="pill highlight" id="btn-profit-with-div" onclick="setMode('profit_with_div')">🎁 含息總獲利</button>
          <button class="pill" id="btn-stock-with-div" onclick="setMode('stock_val_with_div')">💰 含息總價值</button>
          <button class="pill" id="btn-net-asset" onclick="setMode('net_asset')">🏦 淨總資產</button>
          <button class="pill" id="btn-daily-change" onclick="setMode('daily_change')">📊 每日漲跌額</button>
          <button class="pill" id="btn-stacked" onclick="setMode('stacked')">🥧 各 ETF 堆疊</button>
        </div>
        <div class="pill-group" id="range-pills">
          <button class="pill" onclick="setRange('1m')">1個月</button>
          <button class="pill" onclick="setRange('3m')">3個月</button>
          <button class="pill" onclick="setRange('6m')">6個月</button>
          <button class="pill" onclick="setRange('1y')">1年</button>
          <button class="pill" onclick="setRange('2025')">2025年</button>
          <button class="pill" onclick="setRange('2026')">2026年</button>
          <button class="pill active" onclick="setRange('all')">全部 (All)</button>
        </div>
      </div>

      <div class="chart-wrapper">
        <canvas id="mainChart"></canvas>
        <div id="chart-tooltip"></div>
      </div>
    </div>

    <!-- Daily Historical Table (支援點選表頭排序 & 歷史排名顯示) -->
    <div class="table-section">
      <div class="table-header">
        <div>
          <h2>📅 每日持股明細歷史紀錄</h2>
          <p style="color:var(--text-muted);font-size:13px;margin-top:4px;">點選任何「欄位表頭」即可自訂由大到小或由小到大排序；重新整理自動還原依最新日期排序</p>
        </div>
        <div style="display:flex; gap:10px; align-items:center;">
          <button class="btn" onclick="resetSort()">🔄 還原日期排序</button>
          <input type="text" id="searchInput" class="search-input" placeholder="🔍 搜尋日期 (例如: 2026-11 或 2025-05)" oninput="filterTable()">
        </div>
      </div>

      <div class="table-container">
        <table>
          <thead>
            <tr>
              <th class="th-left sorted" id="th-date" onclick="sortTable('date')">日期 <span class="sort-icon" id="icon-date">▼</span></th>
              <th id="th-rank_num" onclick="sortTable('rank_num')">歷史漲跌排名 <span class="sort-icon" id="icon-rank_num">↕</span></th>
              <th id="th-daily_change" onclick="sortTable('daily_change')">當日增減 (今日獲利 NT$) <span class="sort-icon" id="icon-daily_change">↕</span></th>
              <th id="th-profit" onclick="sortTable('profit')" style="color:var(--tw-red);">持股獲利 (NT$) <span class="sort-icon" id="icon-profit">↕</span></th>
              <th id="th-profit_pct" onclick="sortTable('profit_pct')" style="color:var(--tw-red);">獲利變化% <span class="sort-icon" id="icon-profit_pct">↕</span></th>
              <th id="th-stock_val" onclick="sortTable('stock_val')">持股總市值 (NT$) <span class="sort-icon" id="icon-stock_val">↕</span></th>
              <th id="th-profit_with_div" onclick="sortTable('profit_with_div')" style="color:var(--tw-red);">含息總獲利 (NT$) <span class="sort-icon" id="icon-profit_with_div">↕</span></th>
              <th id="th-cum_div" onclick="sortTable('cum_div')">累計已領息 (NT$) <span class="sort-icon" id="icon-cum_div">↕</span></th>
              <th id="th-val919" onclick="sortTable('val919')" style="color:var(--c-919);">00919 (張/價/值) <span class="sort-icon" id="icon-val919">↕</span></th>
              <th id="th-val56" onclick="sortTable('val56')" style="color:var(--c-56);">0056 (張/價/值) <span class="sort-icon" id="icon-val56">↕</span></th>
              <th id="th-val929" onclick="sortTable('val929')" style="color:var(--c-929);">00929 (張/價/值) <span class="sort-icon" id="icon-val929">↕</span></th>
              <th id="th-val878" onclick="sortTable('val878')" style="color:var(--c-878);">00878 (張/價/值) <span class="sort-icon" id="icon-val878">↕</span></th>
            </tr>
          </thead>
          <tbody id="tableBody">
            <!-- Dynamic rows -->
          </tbody>
        </table>
      </div>
      <div style="display:flex; justify-content:space-between; align-items:center; color:var(--text-muted); font-size:12px;">
        <span id="tableCount">顯示 0 / 0 筆</span>
        <span>提示：點擊任一欄位表頭可自訂升降冪排序</span>
      </div>
    </div>

    <!-- Monthly Dividends List Section (最新在最上面列表呈現 + 趨勢圖) -->
    <div class="table-section" id="monthly-section">
      <div class="table-header">
        <div>
          <h2>💵 歷月領息與被動現金流紀錄 (依月份最新排序)</h2>
          <p style="color:var(--text-muted);font-size:13px;margin-top:4px;">最新月份領息在最上方 · 統計各月份實際入帳股息、每檔 ETF 配發單價與領取金額</p>
        </div>
        <div style="font-size:14px; font-weight:700; color:var(--tw-red);">
          累計已確認總股息：NT$ {total_confirmed_div_str} 元
        </div>
      </div>

      <!-- Dividend Trend Chart -->
      <div class="div-chart-box">
        <div class="chart-controls">
          <div class="pill-group" id="div-mode-pills">
            <button class="pill highlight active" id="btn-div-ma3" onclick="setDivMode('ma3_trend')">🔥 近3個月平均趨勢</button>
            <button class="pill" id="btn-div-monthly" onclick="setDivMode('monthly_total')">📊 每月總領息趨勢</button>
            <button class="pill" id="btn-div-dps" onclick="setDivMode('etf_dps')">🪙 各檔股息數字趨勢 (元)</button>
            <button class="pill" id="btn-div-amount" onclick="setDivMode('etf_amount')">💰 各檔領取金額趨勢</button>
            <button class="pill" id="btn-div-cum" onclick="setDivMode('cum_div')">📈 累計領息趨勢</button>
          </div>
          <div class="pill-group" id="div-range-pills">
            <button class="pill" onclick="setDivRange('6m', this)">近6個月</button>
            <button class="pill" onclick="setDivRange('1y', this)">近1年</button>
            <button class="pill" onclick="setDivRange('2025', this)">2025年</button>
            <button class="pill" onclick="setDivRange('2026', this)">2026年</button>
            <button class="pill active" onclick="setDivRange('all', this)">全部 (All)</button>
          </div>
        </div>

        <div class="div-sub-controls">
          <div class="pill-group" id="div-etf-pills" style="display:none; background:#1e293b;">
            <button class="pill active" id="btn-etf-all" onclick="setDivEtf('all')">全部 4 檔比較</button>
            <button class="pill" id="btn-etf-00919" onclick="setDivEtf('00919')"><span class="etf-dot" style="background:#38bdf8;"></span>00919</button>
            <button class="pill" id="btn-etf-0056" onclick="setDivEtf('0056')"><span class="etf-dot" style="background:#fb923c;"></span>0056</button>
            <button class="pill" id="btn-etf-00929" onclick="setDivEtf('00929')"><span class="etf-dot" style="background:#a78bfa;"></span>00929</button>
            <button class="pill" id="btn-etf-00878" onclick="setDivEtf('00878')"><span class="etf-dot" style="background:#2dd4bf;"></span>00878</button>
          </div>
          <div class="div-legend" id="div-chart-legend"></div>
        </div>

        <div class="div-chart-wrapper">
          <canvas id="divChart"></canvas>
          <div id="div-chart-tooltip"></div>
        </div>
      </div>
      
      <div class="table-container">
        <table class="monthly-table">
          <thead>
            <tr>
              <th class="th-left">領息月份</th>
              <th style="color:var(--tw-red);">當月總股息 (NT$)</th>
              <th style="color:var(--c-919);">00919 配息明細</th>
              <th style="color:var(--c-56);">0056 配息明細</th>
              <th style="color:var(--c-929);">00929 配息明細</th>
              <th style="color:var(--c-878);">00878 配息明細</th>
              <th>當期累計已領股息 (NT$)</th>
            </tr>
          </thead>
          <tbody id="monthlyTableBody">
            <!-- Dynamic monthly rows -->
          </tbody>
        </table>
      </div>
    </div>

    <div class="footer">
      本儀表板根據您的 Google 試算表存股紀錄表動態計算 · 包含 00929、00919、00878、0056 之真實每日歷史交易數據與每月張數變化
    </div>
  </div>

  <script>
    const PORTFOLIO_DATA = {json_str};
    let allRecords = PORTFOLIO_DATA.daily_data;
    const monthlyRecords = PORTFOLIO_DATA.monthly_records;
    const summary = PORTFOLIO_DATA.summary || {{}};
    const COST_PRINCIPAL = summary.cost || 14066887.0;
    
    let currentMode = 'profit';
    let currentRange = 'all';
    let filteredRecords = [...allRecords];
    
    // Table sorting state
    let sortKey = 'date';
    let sortAsc = false; // default date descending

    function fmt(n) {{
      return Math.round(n || 0).toLocaleString('en-US');
    }}

    function scrollToMonthly() {{
      document.getElementById('monthly-section').scrollIntoView({{ behavior: 'smooth' }});
    }}

    function setMode(mode) {{
      currentMode = mode;
      document.querySelectorAll('#mode-pills .pill').forEach(btn => btn.classList.remove('active'));
      
      const btnMap = {{
        'stock_val': 'btn-stock-val',
        'profit': 'btn-profit',
        'profit_with_div': 'btn-profit-with-div',
        'stock_val_with_div': 'btn-stock-with-div',
        'net_asset': 'btn-net-asset',
        'daily_change': 'btn-daily-change',
        'stacked': 'btn-stacked'
      }};
      const targetBtn = document.getElementById(btnMap[mode]);
      if (targetBtn) targetBtn.classList.add('active');

      drawChart();
    }}

    function setRange(range) {{
      currentRange = range;
      document.querySelectorAll('#range-pills .pill').forEach(btn => btn.classList.remove('active'));
      event.target.classList.add('active');
      
      const total = allRecords.length;
      if (range === '1m') {{
        filteredRecords = allRecords.slice(Math.max(0, total - 22));
      }} else if (range === '3m') {{
        filteredRecords = allRecords.slice(Math.max(0, total - 65));
      }} else if (range === '6m') {{
        filteredRecords = allRecords.slice(Math.max(0, total - 130));
      }} else if (range === '1y') {{
        filteredRecords = allRecords.slice(Math.max(0, total - 250));
      }} else if (range === '2025') {{
        filteredRecords = allRecords.filter(r => r.date.startsWith('2025'));
      }} else if (range === '2026') {{
        filteredRecords = allRecords.filter(r => r.date.startsWith('2026'));
      }} else {{
        filteredRecords = [...allRecords];
      }}
      drawChart();
    }}

    // Canvas Chart Rendering (紅漲綠跌)
    const canvas = document.getElementById('mainChart');
    const ctx = canvas.getContext('2d');
    const tooltip = document.getElementById('chart-tooltip');

    let hitAreas = [];

    function setupCanvasDPI() {{
      const rect = canvas.getBoundingClientRect();
      const dpr = window.devicePixelRatio || 1;
      canvas.width = rect.width * dpr;
      canvas.height = rect.height * dpr;
      ctx.scale(dpr, dpr);
    }}

    function drawChart() {{
      setupCanvasDPI();
      const rect = canvas.getBoundingClientRect();
      const W = rect.width;
      const H = rect.height;
      
      ctx.clearRect(0, 0, W, H);
      hitAreas = [];

      if (!filteredRecords.length) return;

      const padLeft = 100;
      const padRight = 70;
      const padTop = 30;
      const padBottom = 40;
      const plotW = W - padLeft - padRight;
      const plotH = H - padTop - padBottom;

      let yValues = [];
      if (currentMode === 'stock_val') {{
        yValues = filteredRecords.map(r => r.stock_val);
      }} else if (currentMode === 'profit') {{
        yValues = filteredRecords.map(r => r.profit);
      }} else if (currentMode === 'profit_with_div') {{
        yValues = filteredRecords.map(r => r.profit_with_div);
      }} else if (currentMode === 'stock_val_with_div') {{
        yValues = filteredRecords.map(r => r.stock_val_with_div);
      }} else if (currentMode === 'net_asset') {{
        yValues = filteredRecords.map(r => r.net_asset);
      }} else if (currentMode === 'daily_change') {{
        yValues = filteredRecords.map(r => r.daily_change);
      }} else if (currentMode === 'stacked') {{
        yValues = filteredRecords.map(r => r.stock_val);
      }}

      let minY = Math.min(...yValues);
      let maxY = Math.max(...yValues);

      if (currentMode === 'daily_change') {{
        const absMax = Math.max(Math.abs(minY), Math.abs(maxY)) * 1.15 || 100000;
        minY = -absMax;
        maxY = absMax;
      }} else if (currentMode === 'profit' || currentMode === 'profit_with_div') {{
        if (minY > 0) minY = 0;
        const range = maxY - minY || 1;
        minY = minY - range * 0.08;
        maxY = maxY + range * 0.08;
      }} else {{
        const range = maxY - minY || 1;
        minY = Math.max(0, minY - range * 0.1);
        maxY = maxY + range * 0.1;
      }}

      // Grid Lines & Y Axis Labels
      ctx.strokeStyle = '#334155';
      ctx.lineWidth = 1;
      ctx.fillStyle = '#94a3b8';
      ctx.font = '11px sans-serif';
      ctx.textAlign = 'right';

      const gridSteps = 5;
      for (let i = 0; i <= gridSteps; i++) {{
        const yVal = minY + (maxY - minY) * (i / gridSteps);
        const yPos = padTop + plotH - (plotH * (i / gridSteps));

        ctx.beginPath();
        ctx.moveTo(padLeft, yPos);
        ctx.lineTo(W - padRight, yPos);
        ctx.stroke();

        let label = '';
        if (Math.abs(yVal) >= 10000000) {{
          label = (yVal / 10000).toFixed(0) + ' 萬';
        }} else if (Math.abs(yVal) >= 10000) {{
          label = (yVal / 10000).toFixed(0) + ' 萬';
        }} else {{
          label = Math.round(yVal).toString();
        }}
        ctx.fillText(label, padLeft - 10, yPos + 4);

        if (currentMode === 'profit' || currentMode === 'profit_with_div') {{
          const pctVal = ((yVal / COST_PRINCIPAL) * 100).toFixed(1) + '%';
          ctx.textAlign = 'left';
          ctx.fillStyle = yVal >= 0 ? '#f87171' : '#34d399';
          ctx.fillText((yVal >= 0 ? '+' : '') + pctVal, W - padRight + 10, yPos + 4);
          ctx.fillStyle = '#94a3b8';
          ctx.textAlign = 'right';
        }}
      }}

      // Zero Baseline
      if ((currentMode === 'profit' || currentMode === 'profit_with_div' || currentMode === 'daily_change') && minY <= 0 && maxY >= 0) {{
        const zeroY = padTop + plotH - (plotH * (-minY / (maxY - minY)));
        ctx.save();
        ctx.strokeStyle = '#94a3b8';
        ctx.lineWidth = 1.5;
        ctx.setLineDash([4, 4]);
        ctx.beginPath();
        ctx.moveTo(padLeft, zeroY);
        ctx.lineTo(W - padRight, zeroY);
        ctx.stroke();
        ctx.fillStyle = '#cbd5e1';
        ctx.textAlign = 'right';
        ctx.font = 'bold 11px sans-serif';
        ctx.fillText('0 損益兩平線', padLeft - 10, zeroY + 4);
        ctx.restore();
      }}

      // Draw X Axis dates
      ctx.textAlign = 'center';
      const xSteps = Math.min(6, filteredRecords.length);
      for (let i = 0; i < xSteps; i++) {{
        const idx = Math.floor(i * (filteredRecords.length - 1) / (xSteps - 1));
        const r = filteredRecords[idx];
        const xPos = padLeft + (idx / (filteredRecords.length - 1)) * plotW;
        ctx.fillText(r.date.substring(5), xPos, H - 12);
      }}

      // Plot series (紅漲綠跌)
      if (currentMode === 'daily_change') {{
        const barW = Math.max(2, (plotW / filteredRecords.length) * 0.7);
        const zeroY = padTop + plotH - (plotH * (-minY / (maxY - minY)));

        filteredRecords.forEach((r, idx) => {{
          const x = padLeft + (idx / (filteredRecords.length - 1)) * plotW;
          const y = padTop + plotH - (plotH * ((r.daily_change - minY) / (maxY - minY)));
          const h = zeroY - y;

          ctx.fillStyle = r.daily_change >= 0 ? '#ef4444' : '#22c55e';
          if (h >= 0) {{
            ctx.fillRect(x - barW/2, y, barW, h);
          }} else {{
            ctx.fillRect(x - barW/2, zeroY, barW, -h);
          }}
          hitAreas.push({{ x, y, r, idx }});
        }});
      }} else if (currentMode === 'stacked') {{
        const colors = ['#38bdf8', '#a78bfa', '#fb923c', '#0284c7'];
        const n = filteredRecords.length;
        const stackVals = filteredRecords.map(r => [
          r.val878,
          r.val878 + r.val929,
          r.val878 + r.val929 + r.val56,
          r.val878 + r.val929 + r.val56 + r.val919
        ]);

        for (let layer = 3; layer >= 0; layer--) {{
          ctx.beginPath();
          filteredRecords.forEach((r, idx) => {{
            const x = padLeft + (idx / (n - 1)) * plotW;
            const val = stackVals[idx][layer];
            const y = padTop + plotH - (plotH * ((val - minY) / (maxY - minY)));
            if (idx === 0) ctx.moveTo(x, y);
            else ctx.lineTo(x, y);
          }});
          ctx.lineTo(padLeft + plotW, padTop + plotH);
          ctx.lineTo(padLeft, padTop + plotH);
          ctx.closePath();
          ctx.fillStyle = colors[layer] + 'cc';
          ctx.fill();
        }}

        filteredRecords.forEach((r, idx) => {{
          const x = padLeft + (idx / (n - 1)) * plotW;
          const y = padTop + plotH - (plotH * ((r.stock_val - minY) / (maxY - minY)));
          hitAreas.push({{ x, y, r, idx }});
        }});
      }} else {{
        let mainColor = '#38bdf8';
        if (currentMode === 'profit') mainColor = '#f87171'; // 台股紅
        if (currentMode === 'profit_with_div') mainColor = '#ef4444';
        if (currentMode === 'stock_val_with_div') mainColor = '#38bdf8';
        if (currentMode === 'net_asset') mainColor = '#818cf8';

        const grad = ctx.createLinearGradient(0, padTop, 0, padTop + plotH);
        grad.addColorStop(0, mainColor + '77');
        grad.addColorStop(1, mainColor + '08');

        ctx.beginPath();
        filteredRecords.forEach((r, idx) => {{
          const val = yValues[idx];
          const x = padLeft + (idx / (filteredRecords.length - 1)) * plotW;
          const y = padTop + plotH - (plotH * ((val - minY) / (maxY - minY)));
          if (idx === 0) ctx.moveTo(x, y);
          else ctx.lineTo(x, y);
          hitAreas.push({{ x, y, r, idx }});
        }});
        ctx.strokeStyle = mainColor;
        ctx.lineWidth = 2.8;
        ctx.stroke();

        ctx.lineTo(padLeft + plotW, padTop + plotH);
        ctx.lineTo(padLeft, padTop + plotH);
        ctx.closePath();
        ctx.fillStyle = grad;
        ctx.fill();
      }}
    }}

    // Mouse Move Tooltip Handler (含排名與漲跌)
    canvas.addEventListener('mousemove', (e) => {{
      const rect = canvas.getBoundingClientRect();
      const mouseX = e.clientX - rect.left;
      const mouseY = e.clientY - rect.top;

      if (!hitAreas.length) return;

      let closest = hitAreas[0];
      let minDx = Math.abs(mouseX - closest.x);
      for (let pt of hitAreas) {{
        const dx = Math.abs(mouseX - pt.x);
        if (dx < minDx) {{
          minDx = dx;
          closest = pt;
        }}
      }}

      if (minDx < 30) {{
        const r = closest.r;
        tooltip.style.display = 'block';
        tooltip.style.left = Math.min(rect.width - 260, Math.max(10, closest.x + 15)) + 'px';
        tooltip.style.top = Math.max(10, Math.min(rect.height - 230, closest.y - 50)) + 'px';

        const changeClass = r.daily_change >= 0 ? 'text-pos' : 'text-neg';
        const changeSign = r.daily_change >= 0 ? '+' : '';
        const profitClass = r.profit >= 0 ? 'text-pos' : 'text-neg';
        const profitSign = r.profit >= 0 ? '+' : '';

        const rankBadge = r.rank_type === 'gain' 
          ? `<span class="rank-badge rank-gain">🏆 ${{r.rank_text}}</span>`
          : (r.rank_type === 'loss' ? `<span class="rank-badge rank-loss">⚠️ ${{r.rank_text}}</span>` : '');

        tooltip.innerHTML = `
          <div class="tt-date" style="display:flex; justify-content:space-between; align-items:center;">
            <span>📅 ${{r.date}}</span>
            ${{rankBadge}}
          </div>
          <div class="tt-row">
            <span class="tt-label">⚡ 今日獲利(增減):</span>
            <span class="tt-val ${{changeClass}}">${{changeSign}}NT$ ${{fmt(r.daily_change)}} (${{changeSign}}${{r.daily_change_pct}}%)</span>
          </div>
          <div class="tt-row">
            <span class="tt-label">🎯 持股累積獲利:</span>
            <span class="tt-val ${{profitClass}}">${{profitSign}}NT$ ${{fmt(r.profit)}} (${{profitSign}}${{r.profit_pct}}%)</span>
          </div>
          <div class="tt-row">
            <span class="tt-label">🎁 含息總獲利:</span>
            <span class="tt-val text-pos">+NT$ ${{fmt(r.profit_with_div)}} (+${{r.profit_with_div_pct}}%)</span>
          </div>
          <div class="tt-row">
            <span class="tt-label">📈 持股總市值:</span>
            <span class="tt-val" style="color:var(--primary)">NT$ ${{fmt(r.stock_val)}}</span>
          </div>
          <div class="tt-row">
            <span class="tt-label">💰 累計已領息:</span>
            <span class="tt-val" style="color:var(--primary)">NT$ ${{fmt(r.cum_div)}}</span>
          </div>
          <div style="border-top:1px solid #334155; margin:6px 0; padding-top:4px;">
            <div class="tt-row" style="color:var(--c-919)"><span class="tt-label">00919:</span><span>${{r.s919}}張 @ ${{r.p919}} = NT$ ${{fmt(r.val919)}}</span></div>
            <div class="tt-row" style="color:var(--c-56)"><span class="tt-label">0056:</span><span>${{r.s56}}張 @ ${{r.p56}} = NT$ ${{fmt(r.val56)}}</span></div>
            <div class="tt-row" style="color:var(--c-929)"><span class="tt-label">00929:</span><span>${{r.s929}}張 @ ${{r.p929}} = NT$ ${{fmt(r.val929)}}</span></div>
            <div class="tt-row" style="color:var(--c-878)"><span class="tt-label">00878:</span><span>${{r.s878}}張 @ ${{r.p878}} = NT$ ${{fmt(r.val878)}}</span></div>
          </div>
        `;
      }} else {{
        tooltip.style.display = 'none';
      }}
    }});

    canvas.addEventListener('mouseleave', () => {{
      tooltip.style.display = 'none';
    }});

    window.addEventListener('resize', () => {{
      drawChart();
      drawDivChart();
    }});

    // Table Sorting Functionality
    function sortTable(key) {{
      if (sortKey === key) {{
        sortAsc = !sortAsc;
      }} else {{
        sortKey = key;
        sortAsc = (key === 'date') ? false : false; // default desc for numbers
      }}

      // Update Header Icons
      document.querySelectorAll('thead th').forEach(th => {{
        th.classList.remove('sorted');
        const icon = th.querySelector('.sort-icon');
        if (icon) icon.innerText = '↕';
      }});

      const currTh = document.getElementById('th-' + key);
      const currIcon = document.getElementById('icon-' + key);
      if (currTh) currTh.classList.add('sorted');
      if (currIcon) currIcon.innerText = sortAsc ? '▲' : '▼';

      applySortAndRender();
    }}

    function resetSort() {{
      sortKey = 'date';
      sortAsc = false;
      document.querySelectorAll('thead th').forEach(th => {{
        th.classList.remove('sorted');
        const icon = th.querySelector('.sort-icon');
        if (icon) icon.innerText = '↕';
      }});
      const thDate = document.getElementById('th-date');
      const iconDate = document.getElementById('icon-date');
      if (thDate) thDate.classList.add('sorted');
      if (iconDate) iconDate.innerText = '▼';

      document.getElementById('searchInput').value = '';
      applySortAndRender();
    }}

    function applySortAndRender() {{
      const q = document.getElementById('searchInput').value.trim().toLowerCase();
      let records = q ? allRecords.filter(r => r.date.toLowerCase().includes(q)) : [...allRecords];

      records.sort((a, b) => {{
        let vA = a[sortKey];
        let vB = b[sortKey];
        if (sortKey === 'rank_num') {{
          // Special sort for rank: gains first (1..N), then even, then losses (1..N)
          vA = a.daily_change;
          vB = b.daily_change;
        }}
        if (typeof vA === 'string') {{
          return sortAsc ? vA.localeCompare(vB) : vB.localeCompare(vA);
        }} else {{
          return sortAsc ? (vA - vB) : (vB - vA);
        }}
      }});

      renderTable(records);
    }}

    // Populate Daily Historical Table (含歷史漲跌排名)
    function renderTable(records) {{
      const tb = document.getElementById('tableBody');
      tb.innerHTML = '';

      records.forEach(r => {{
        const tr = document.createElement('tr');
        const changeClass = r.daily_change >= 0 ? 'text-pos' : 'text-neg';
        const changeSign = r.daily_change >= 0 ? '+' : '';
        const profitClass = r.profit >= 0 ? 'text-pos' : 'text-neg';
        const profitSign = r.profit >= 0 ? '+' : '';

        const rankBadge = r.rank_type === 'gain' 
          ? `<span class="rank-badge rank-gain">🏆 ${{r.rank_text}}</span>`
          : (r.rank_type === 'loss' ? `<span class="rank-badge rank-loss">⚠️ ${{r.rank_text}}</span>` : `<span style="color:var(--text-muted);">-</span>`);

        tr.innerHTML = `
          <td class="td-left" style="font-weight:600;">${{r.date}}</td>
          <td style="text-align:center;">${{rankBadge}}</td>
          <td class="${{changeClass}}" style="font-weight:700;">${{changeSign}}NT$ ${{fmt(r.daily_change)}}</td>
          <td class="${{profitClass}}" style="font-weight:700;">${{profitSign}}NT$ ${{fmt(r.profit)}}</td>
          <td class="${{profitClass}}">${{profitSign}}${{r.profit_pct}}%</td>
          <td style="font-weight:600; color:var(--primary);">NT$ ${{fmt(r.stock_val)}}</td>
          <td class="text-pos" style="font-weight:600;">+NT$ ${{fmt(r.profit_with_div)}}</td>
          <td style="color:var(--primary);">${{fmt(r.cum_div)}}</td>
          <td style="color:var(--c-919);">${{r.s919}}張 / ${{r.p919}} / NT$ ${{fmt(r.val919)}}</td>
          <td style="color:var(--c-56);">${{r.s56}}張 / ${{r.p56}} / NT$ ${{fmt(r.val56)}}</td>
          <td style="color:var(--c-929);">${{r.s929}}張 / ${{r.p929}} / NT$ ${{fmt(r.val929)}}</td>
          <td style="color:var(--c-878);">${{r.s878}}張 / ${{r.p878}} / NT$ ${{fmt(r.val878)}}</td>
        `;
        tb.appendChild(tr);
      }});

      document.getElementById('tableCount').innerText = `顯示 ${{records.length}} / ${{allRecords.length}} 筆紀錄`;
    }}

    function filterTable() {{
      applySortAndRender();
    }}

    // Populate Monthly Dividend Table (列表方式，最新在最上方)
    function renderMonthlyTable() {{
      const tb = document.getElementById('monthlyTableBody');
      tb.innerHTML = '';

      // Compute cumulative dividends forward (oldest to newest)
      const sortedAsc = [...monthlyRecords].sort((a, b) => a.ym.localeCompare(b.ym));
      const cumMap = {{}};
      let runningCum = 0;
      sortedAsc.forEach(m => {{
        runningCum += m.total_div;
        cumMap[m.ym] = runningCum;
      }});

      // Sort descending by ym (最新在最上面)
      const sortedM = [...monthlyRecords].sort((a, b) => b.ym.localeCompare(a.ym));
      
      sortedM.forEach(m => {{
        const tr = document.createElement('tr');
        
        const d919 = m['00919_div'] ? `${{m['00919_div']}}元 (${{m['00919_shares']}}張 = NT$ ${{fmt(m['00919_div']*m['00919_shares']*1000)}})` : '-';
        const d56  = m['0056_div']  ? `${{m['0056_div']}}元 (${{m['0056_shares']}}張 = NT$ ${{fmt(m['0056_div']*m['0056_shares']*1000)}})` : '-';
        const d929 = m['00929_div'] ? `${{m['00929_div']}}元 (${{m['00929_shares']}}張 = NT$ ${{fmt(m['00929_div']*m['00929_shares']*1000)}})` : '-';
        const d878 = m['00878_div'] ? `${{m['00878_div']}}元 (${{m['00878_shares']}}張 = NT$ ${{fmt(m['00878_div']*m['00878_shares']*1000)}})` : '-';

        tr.innerHTML = `
          <td class="td-left" style="font-weight:700; color:var(--primary); font-size:14px;">${{m.ym}}</td>
          <td class="text-pos" style="font-weight:800; font-size:14px;">+NT$ ${{fmt(m.total_div)}}</td>
          <td style="color:var(--c-919);">${{d919}}</td>
          <td style="color:var(--c-56);">${{d56}}</td>
          <td style="color:var(--c-929);">${{d929}}</td>
          <td style="color:var(--c-878);">${{d878}}</td>
          <td style="font-weight:600; color:var(--text);">${{fmt(cumMap[m.ym])}}</td>
        `;
        tb.appendChild(tr);
      }});
    }}

    // ===== Monthly Dividend Trend Chart =====
    const divCanvas = document.getElementById('divChart');
    const divCtx = divCanvas.getContext('2d');
    const divTooltip = document.getElementById('div-chart-tooltip');

    let divMode = 'ma3_trend';
    let divRange = 'all';
    let divEtf = 'all';
    let divHitAreas = [];

    const DIV_ETF_CONFIG = [
      {{ code: '00919', label: '00919 群益台灣精選高息', color: '#38bdf8' }},
      {{ code: '0056',  label: '0056 元大高股息',       color: '#fb923c' }},
      {{ code: '00929', label: '00929 復華台灣科技優息', color: '#a78bfa' }},
      {{ code: '00878', label: '00878 國泰永續高股息',   color: '#2dd4bf' }}
    ];

    // Precompute enriched chronological monthly series (cumulative & strict 3M rolling window & per-ETF NT$)
    const enrichedMonthly = (() => {{
      const asc = [...monthlyRecords].sort((a, b) => a.ym.localeCompare(b.ym));
      let cum = 0;
      const result = asc.map((m, idx) => {{
        cum += m.total_div;
        const winStart = Math.max(0, idx - 2);
        const winItems = asc.slice(winStart, idx + 1);
        const sumWin = winItems.reduce((acc, x) => acc + x.total_div, 0);
        const ma3 = Math.round(sumWin / winItems.length);
        const hasFullMa3 = idx >= 2;

        let ma3ShortLabel = m.ym;
        let ma3TitleLabel = m.ym;
        if (hasFullMa3) {{
          const m1 = winItems[0].ym.split('-');
          const m2 = winItems[1].ym.split('-');
          const m3 = winItems[2].ym.split('-');
          const y1 = m1[0].slice(2), n1 = parseInt(m1[1], 10);
          const n2 = parseInt(m2[1], 10);
          const n3 = parseInt(m3[1], 10);
          ma3ShortLabel = `${{y1}}/${{n1}}-${{n3}}`;
          if (m1[0] === m3[0]) {{
            ma3TitleLabel = `${{m1[0]}}年 ${{n1}}、${{n2}}、${{n3}}月平均`;
          }} else {{
            const parts = winItems.map((x, k) => {{
              const p = x.ym.split('-');
              const mn = parseInt(p[1], 10);
              return (k === 0 || p[0] !== winItems[k - 1].ym.split('-')[0]) ? `${{p[0]}}/${{mn}}` : `${{mn}}`;
            }});
            ma3TitleLabel = `${{parts.join('、')}}月平均`;
          }}
        }}

        return {{
          ...m,
          cum_div: cum,
          ma3: ma3,
          ma3_sum: Math.round(sumWin),
          has_full_ma3: hasFullMa3,
          ma3_items: winItems,
          ma3_short_label: ma3ShortLabel,
          ma3_title_label: ma3TitleLabel,
          ma3_prev_diff: null,
          ma3_prev_pct: null,
          amt_00919: Math.round((m['00919_div'] || 0) * (m['00919_shares'] || 0) * 1000),
          amt_0056:  Math.round((m['0056_div']  || 0) * (m['0056_shares']  || 0) * 1000),
          amt_00929: Math.round((m['00929_div'] || 0) * (m['00929_shares'] || 0) * 1000),
          amt_00878: Math.round((m['00878_div'] || 0) * (m['00878_shares'] || 0) * 1000),
        }};
      }});

      for (let i = 3; i < result.length; i++) {{
        const prev = result[i - 1].ma3;
        if (prev > 0) {{
          result[i].ma3_prev_diff = result[i].ma3 - prev;
          result[i].ma3_prev_pct = ((result[i].ma3 - prev) / prev) * 100;
        }}
      }}
      return result;
    }})();

    function getFilteredMonthly() {{
      const base = divMode === 'ma3_trend'
        ? enrichedMonthly.filter(m => m.has_full_ma3)
        : enrichedMonthly;
      const total = base.length;
      if (divRange === '6m') return base.slice(Math.max(0, total - 6));
      if (divRange === '1y') return base.slice(Math.max(0, total - 12));
      if (divRange === '2025') return base.filter(m => m.ym.startsWith('2025'));
      if (divRange === '2026') return base.filter(m => m.ym.startsWith('2026'));
      return [...base];
    }}

    function setDivMode(mode) {{
      divMode = mode;
      document.querySelectorAll('#div-mode-pills .pill').forEach(b => b.classList.remove('active'));
      const map = {{
        'ma3_trend': 'btn-div-ma3',
        'monthly_total': 'btn-div-monthly',
        'etf_dps': 'btn-div-dps',
        'etf_amount': 'btn-div-amount',
        'cum_div': 'btn-div-cum'
      }};
      const btn = document.getElementById(map[mode]);
      if (btn) btn.classList.add('active');

      const etfBar = document.getElementById('div-etf-pills');
      if (etfBar) {{
        etfBar.style.display = (mode === 'etf_dps' || mode === 'etf_amount') ? 'flex' : 'none';
      }}
      drawDivChart();
    }}

    function setDivRange(range, el) {{
      divRange = range;
      document.querySelectorAll('#div-range-pills .pill').forEach(b => b.classList.remove('active'));
      if (el) el.classList.add('active');
      drawDivChart();
    }}

    function setDivEtf(code) {{
      divEtf = code;
      document.querySelectorAll('#div-etf-pills .pill').forEach(b => b.classList.remove('active'));
      const btn = document.getElementById('btn-etf-' + code);
      if (btn) btn.classList.add('active');
      drawDivChart();
    }}

    function updateDivLegend() {{
      const leg = document.getElementById('div-chart-legend');
      if (!leg) return;
      if (divMode === 'ma3_trend') {{
        leg.innerHTML = `
          <span class="div-legend-item"><span style="display:inline-block;width:14px;height:3px;background:#f87171;"></span>連續 3 個月平均領息趨勢（涵蓋完整季配息週期，消除單月高低起伏 · 例：9·10·11月 → 10·11·12月 → 11·12·1月）</span>
        `;
      }} else if (divMode === 'monthly_total') {{
        leg.innerHTML = `
          <span class="div-legend-item"><span style="display:inline-block;width:12px;height:10px;border-radius:2px;background:#f87171;"></span>當月領息總額</span>
          <span class="div-legend-item"><span style="display:inline-block;width:16px;height:2px;background:#fbbf24;"></span>近 3 個月移動平均趨勢線</span>
        `;
      }} else if (divMode === 'cum_div') {{
        leg.innerHTML = `
          <span class="div-legend-item"><span style="display:inline-block;width:14px;height:3px;background:#f87171;"></span>累計已確認領息總額 (NT$)</span>
        `;
      }} else {{
        const unitNote = divMode === 'etf_dps' ? '每檔配息單價 (元/股 · 僅連接實際配息月份)' : '每檔單次領取股息金額 (NT$ · 僅連接實際配息月份)';
        leg.innerHTML = `<span style="color:var(--text-muted);">${{unitNote}}</span>`;
      }}
    }}

    function setupDivCanvasDPI() {{
      const rect = divCanvas.getBoundingClientRect();
      const dpr = window.devicePixelRatio || 1;
      divCanvas.width = rect.width * dpr;
      divCanvas.height = rect.height * dpr;
      divCtx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }}

    function drawDivChart() {{
      if (!divCanvas) return;
      updateDivLegend();
      setupDivCanvasDPI();

      const rect = divCanvas.getBoundingClientRect();
      const W = rect.width;
      const H = rect.height;
      divCtx.clearRect(0, 0, W, H);
      divHitAreas = [];

      const items = getFilteredMonthly();
      if (!items.length) return;

      const padLeft = 78;
      const padRight = 56;
      const padTop = 34;
      const padBottom = 42;
      const plotW = W - padLeft - padRight;
      const plotH = H - padTop - padBottom;
      const n = items.length;
      const xForIdx = (idx) => n === 1 ? (padLeft + plotW / 2) : (padLeft + (idx / (n - 1)) * plotW);

      // Determine Y bounds
      let maxY = 0;
      if (divMode === 'ma3_trend') {{
        maxY = Math.max(...items.map(m => m.ma3)) * 1.16;
      }} else if (divMode === 'monthly_total') {{
        maxY = Math.max(...items.map(m => Math.max(m.total_div, m.ma3))) * 1.15;
      }} else if (divMode === 'cum_div') {{
        maxY = Math.max(...items.map(m => m.cum_div)) * 1.1;
      }} else if (divMode === 'etf_dps') {{
        const codes = divEtf === 'all' ? DIV_ETF_CONFIG.map(e => e.code) : [divEtf];
        items.forEach(m => codes.forEach(c => {{
          const v = m[c + '_div'] || 0;
          if (v > maxY) maxY = v;
        }}));
        maxY = Math.max(maxY * 1.18, 0.2);
      }} else if (divMode === 'etf_amount') {{
        const codes = divEtf === 'all' ? DIV_ETF_CONFIG.map(e => e.code) : [divEtf];
        items.forEach(m => codes.forEach(c => {{
          const v = m['amt_' + c] || 0;
          if (v > maxY) maxY = v;
        }}));
        maxY = Math.max(maxY * 1.18, 10000);
      }}
      const minY = 0;
      const yForVal = (val) => padTop + plotH - (plotH * ((val - minY) / (maxY - minY || 1)));

      // Grid & Y Axis labels
      divCtx.strokeStyle = '#1e293b';
      divCtx.lineWidth = 1;
      divCtx.fillStyle = '#94a3b8';
      divCtx.font = '11px sans-serif';
      divCtx.textAlign = 'right';

      const gridSteps = 5;
      for (let i = 0; i <= gridSteps; i++) {{
        const yVal = minY + (maxY - minY) * (i / gridSteps);
        const yPos = padTop + plotH - (plotH * (i / gridSteps));

        divCtx.beginPath();
        divCtx.moveTo(padLeft, yPos);
        divCtx.lineTo(W - padRight, yPos);
        divCtx.stroke();

        let label = '';
        if (divMode === 'etf_dps') {{
          label = yVal.toFixed(2) + ' 元';
        }} else if (yVal >= 10000) {{
          label = (yVal / 10000).toFixed(yVal >= 100000 ? 0 : 1) + ' 萬';
        }} else {{
          label = Math.round(yVal).toLocaleString('en-US');
        }}
        divCtx.fillText(label, padLeft - 10, yPos + 4);
      }}

      // X Axis labels
      divCtx.textAlign = 'center';
      divCtx.fillStyle = '#94a3b8';
      const xLabelText = (m) => divMode === 'ma3_trend' ? m.ma3_short_label : m.ym;
      const maxXLabels = Math.min(n, Math.max(4, Math.floor(plotW / 76)));
      const stepX = n <= maxXLabels ? 1 : Math.ceil((n - 1) / (maxXLabels - 1));
      for (let i = 0; i < n; i += stepX) {{
        divCtx.fillText(xLabelText(items[i]), xForIdx(i), H - 14);
      }}
      if (n > 1 && ((n - 1) % stepX !== 0)) {{
        const lastX = xForIdx(n - 1);
        const prevShownIdx = Math.floor((n - 1) / stepX) * stepX;
        if (lastX - xForIdx(prevShownIdx) > 54) {{
          divCtx.fillText(xLabelText(items[n - 1]), lastX, H - 14);
        }}
      }}

      // Plot according to mode
      if (divMode === 'ma3_trend') {{
        const mainColor = '#f87171';
        const grad = divCtx.createLinearGradient(0, padTop, 0, padTop + plotH);
        grad.addColorStop(0, 'rgba(248, 113, 113, 0.45)');
        grad.addColorStop(1, 'rgba(248, 113, 113, 0.03)');

        // Area fill
        if (n > 1) {{
          divCtx.beginPath();
          items.forEach((m, idx) => {{
            const x = xForIdx(idx);
            const y = yForVal(m.ma3);
            if (idx === 0) divCtx.moveTo(x, y);
            else divCtx.lineTo(x, y);
          }});
          divCtx.lineTo(xForIdx(n - 1), padTop + plotH);
          divCtx.lineTo(xForIdx(0), padTop + plotH);
          divCtx.closePath();
          divCtx.fillStyle = grad;
          divCtx.fill();
        }}

        // Main smooth stroke
        divCtx.beginPath();
        items.forEach((m, idx) => {{
          const x = xForIdx(idx);
          const y = yForVal(m.ma3);
          if (idx === 0) divCtx.moveTo(x, y);
          else divCtx.lineTo(x, y);
          divHitAreas.push({{ x, y, m, idx }});
        }});
        divCtx.strokeStyle = mainColor;
        divCtx.lineWidth = 3;
        divCtx.stroke();

        // Dots & crisp value labels
        items.forEach((m, idx) => {{
          const x = xForIdx(idx);
          const y = yForVal(m.ma3);
          const isLast = idx === n - 1;

          divCtx.beginPath();
          divCtx.arc(x, y, isLast ? 5.2 : 3.8, 0, Math.PI * 2);
          divCtx.fillStyle = isLast ? '#fbbf24' : '#fca5a5';
          divCtx.fill();
          divCtx.lineWidth = 1.6;
          divCtx.strokeStyle = '#0f172a';
          divCtx.stroke();

          // Show value labels without crowding (always show latest point + spaced points)
          const showLabel = n <= 12 || isLast || idx === 0 || (idx % 3 === 0 && (n - 1 - idx) >= 2);
          if (showLabel) {{
            divCtx.fillStyle = isLast ? '#fbbf24' : '#e2e8f0';
            divCtx.font = isLast ? 'bold 12px sans-serif' : 'bold 10px sans-serif';
            divCtx.textAlign = 'center';
            divCtx.fillText((m.ma3 / 10000).toFixed(1) + '萬', x, y - 10);
          }}
        }});

      }} else if (divMode === 'monthly_total') {{
        const barW = Math.min(34, Math.max(8, (plotW / Math.max(n, 1)) * 0.56));
        items.forEach((m, idx) => {{
          const x = xForIdx(idx);
          const y = yForVal(m.total_div);
          const h = (padTop + plotH) - y;

          const grad = divCtx.createLinearGradient(0, y, 0, padTop + plotH);
          grad.addColorStop(0, '#f87171');
          grad.addColorStop(1, 'rgba(239, 68, 68, 0.28)');
          divCtx.fillStyle = grad;

          // Rounded top bar
          const r = Math.min(4, barW / 2, h);
          divCtx.beginPath();
          divCtx.moveTo(x - barW / 2, padTop + plotH);
          divCtx.lineTo(x - barW / 2, y + r);
          divCtx.quadraticCurveTo(x - barW / 2, y, x - barW / 2 + r, y);
          divCtx.lineTo(x + barW / 2 - r, y);
          divCtx.quadraticCurveTo(x + barW / 2, y, x + barW / 2, y + r);
          divCtx.lineTo(x + barW / 2, padTop + plotH);
          divCtx.closePath();
          divCtx.fill();

          if (n <= 15) {{
            divCtx.fillStyle = '#fca5a5';
            divCtx.font = 'bold 10px sans-serif';
            divCtx.textAlign = 'center';
            divCtx.fillText((m.total_div / 10000).toFixed(1) + '萬', x, y - 6);
          }}

          divHitAreas.push({{ x, y, m, idx }});
        }});

        // Overlay 3-Month Moving Average trend line
        divCtx.save();
        divCtx.beginPath();
        items.forEach((m, idx) => {{
          const x = xForIdx(idx);
          const y = yForVal(m.ma3);
          if (idx === 0) divCtx.moveTo(x, y);
          else divCtx.lineTo(x, y);
        }});
        divCtx.strokeStyle = '#fbbf24';
        divCtx.lineWidth = 2.5;
        divCtx.stroke();

        items.forEach((m, idx) => {{
          const x = xForIdx(idx);
          const y = yForVal(m.ma3);
          divCtx.beginPath();
          divCtx.arc(x, y, 3, 0, Math.PI * 2);
          divCtx.fillStyle = '#fbbf24';
          divCtx.fill();
        }});
        divCtx.restore();

      }} else if (divMode === 'cum_div') {{
        const mainColor = '#f87171';
        const grad = divCtx.createLinearGradient(0, padTop, 0, padTop + plotH);
        grad.addColorStop(0, mainColor + '77');
        grad.addColorStop(1, mainColor + '08');

        divCtx.beginPath();
        items.forEach((m, idx) => {{
          const x = xForIdx(idx);
          const y = yForVal(m.cum_div);
          if (idx === 0) divCtx.moveTo(x, y);
          else divCtx.lineTo(x, y);
          divHitAreas.push({{ x, y, m, idx }});
        }});
        divCtx.strokeStyle = mainColor;
        divCtx.lineWidth = 2.8;
        divCtx.stroke();

        divCtx.lineTo(xForIdx(n - 1), padTop + plotH);
        divCtx.lineTo(xForIdx(0), padTop + plotH);
        divCtx.closePath();
        divCtx.fillStyle = grad;
        divCtx.fill();

        // Dots
        items.forEach((m, idx) => {{
          const x = xForIdx(idx);
          const y = yForVal(m.cum_div);
          divCtx.beginPath();
          divCtx.arc(x, y, 3.2, 0, Math.PI * 2);
          divCtx.fillStyle = '#fca5a5';
          divCtx.fill();
        }});

      }} else {{
        // etf_dps or etf_amount
        const activeEtfs = divEtf === 'all'
          ? DIV_ETF_CONFIG
          : DIV_ETF_CONFIG.filter(e => e.code === divEtf);

        // Register hit area for every month X column
        items.forEach((m, idx) => {{
          const x = xForIdx(idx);
          let refY = padTop + plotH / 2;
          if (activeEtfs.length === 1) {{
            const c = activeEtfs[0].code;
            const v = divMode === 'etf_dps' ? (m[c + '_div'] || 0) : (m['amt_' + c] || 0);
            if (v > 0) refY = yForVal(v);
          }}
          divHitAreas.push({{ x, y: refY, m, idx }});
        }});

        const endLabels = [];
        activeEtfs.forEach(etf => {{
          const pts = [];
          items.forEach((m, idx) => {{
            const val = divMode === 'etf_dps' ? (m[etf.code + '_div'] || 0) : (m['amt_' + etf.code] || 0);
            if (val > 0) {{
              pts.push({{ x: xForIdx(idx), y: yForVal(val), val, ym: m.ym }});
            }}
          }});
          if (!pts.length) return;

          // If single ETF focused, draw glowing area under its curve
          if (activeEtfs.length === 1 && pts.length > 1) {{
            const grad = divCtx.createLinearGradient(0, padTop, 0, padTop + plotH);
            grad.addColorStop(0, etf.color + '55');
            grad.addColorStop(1, etf.color + '05');
            divCtx.beginPath();
            pts.forEach((pt, i) => {{
              if (i === 0) divCtx.moveTo(pt.x, pt.y);
              else divCtx.lineTo(pt.x, pt.y);
            }});
            divCtx.lineTo(pts[pts.length - 1].x, padTop + plotH);
            divCtx.lineTo(pts[0].x, padTop + plotH);
            divCtx.closePath();
            divCtx.fillStyle = grad;
            divCtx.fill();
          }}

          // Connecting line
          divCtx.beginPath();
          pts.forEach((pt, i) => {{
            if (i === 0) divCtx.moveTo(pt.x, pt.y);
            else divCtx.lineTo(pt.x, pt.y);
          }});
          divCtx.strokeStyle = etf.color;
          divCtx.lineWidth = activeEtfs.length === 1 ? 3 : 2.4;
          divCtx.stroke();

          // Dots & labels
          pts.forEach((pt, i) => {{
            divCtx.beginPath();
            divCtx.arc(pt.x, pt.y, activeEtfs.length === 1 ? 4.5 : 3.8, 0, Math.PI * 2);
            divCtx.fillStyle = etf.color;
            divCtx.fill();
            divCtx.lineWidth = 1.5;
            divCtx.strokeStyle = '#0f172a';
            divCtx.stroke();

            if (activeEtfs.length === 1) {{
              // Label every point when viewing single ETF (skip crowded ones if >16 points)
              const showLabel = pts.length <= 16 || i % 2 === 0 || i === pts.length - 1;
              if (showLabel) {{
                divCtx.fillStyle = '#f8fafc';
                divCtx.font = 'bold 11px sans-serif';
                divCtx.textAlign = 'center';
                const txt = divMode === 'etf_dps'
                  ? Number(pt.val.toFixed(3)) + '元'
                  : (pt.val / 10000).toFixed(1) + '萬';
                divCtx.fillText(txt, pt.x, pt.y - 10);
              }}
            }} else if (i === pts.length - 1) {{
              endLabels.push({{ code: etf.code, color: etf.color, x: pt.x + 8, y: pt.y + 4 }});
            }}
          }});
        }});

        // De-overlap right-edge labels when comparing all 4 ETFs
        if (endLabels.length > 1) {{
          endLabels.sort((a, b) => a.y - b.y);
          for (let i = 1; i < endLabels.length; i++) {{
            if (Math.abs(endLabels[i].x - endLabels[i - 1].x) < 42 && (endLabels[i].y - endLabels[i - 1].y) < 14) {{
              endLabels[i].y = endLabels[i - 1].y + 14;
            }}
          }}
        }}
        endLabels.forEach(lb => {{
          divCtx.fillStyle = lb.color;
          divCtx.font = 'bold 11px sans-serif';
          divCtx.textAlign = 'left';
          divCtx.fillText(lb.code, lb.x, lb.y);
        }});
      }}
    }}

    // Hover Tooltip for Dividend Trend Chart
    divCanvas.addEventListener('mousemove', (e) => {{
      const rect = divCanvas.getBoundingClientRect();
      const mouseX = e.clientX - rect.left;
      if (!divHitAreas.length) return;

      let closest = divHitAreas[0];
      let minDx = Math.abs(mouseX - closest.x);
      for (let pt of divHitAreas) {{
        const dx = Math.abs(mouseX - pt.x);
        if (dx < minDx) {{
          minDx = dx;
          closest = pt;
        }}
      }}

      if (minDx < 36) {{
        const m = closest.m;
        divTooltip.style.display = 'block';
        const tipW = 275;
        const leftPos = (closest.x + 18 + tipW > rect.width) ? Math.max(10, closest.x - tipW - 14) : (closest.x + 16);
        divTooltip.style.left = leftPos + 'px';
        divTooltip.style.top = Math.max(10, Math.min(rect.height - 220, closest.y - 40)) + 'px';

        if (divMode === 'ma3_trend') {{
          let diffHtml = '';
          if (m.ma3_prev_diff !== null) {{
            const dCls = m.ma3_prev_diff >= 0 ? 'text-pos' : 'text-neg';
            const dSign = m.ma3_prev_diff >= 0 ? '+' : '-';
            diffHtml = `
              <div class="tt-row">
                <span class="tt-label">📊 較前一期變化:</span>
                <span class="tt-val ${{dCls}}">${{dSign}}NT$ ${{fmt(Math.abs(m.ma3_prev_diff))}} (${{dSign}}${{Math.abs(m.ma3_prev_pct).toFixed(2)}}%)</span>
              </div>
            `;
          }}
          const monthBreakdown = (m.ma3_items || []).map(x => `
            <div class="tt-row">
              <span class="tt-label">• ${{x.ym}} 領息:</span>
              <span class="tt-val" style="color:#e2e8f0;">NT$ ${{fmt(x.total_div)}}</span>
            </div>
          `).join('');

          divTooltip.innerHTML = `
            <div class="tt-date">🔥 ${{m.ma3_title_label}}</div>
            <div class="tt-row">
              <span class="tt-label">💰 3個月平均月領息:</span>
              <span class="tt-val text-pos" style="font-size:13px;">NT$ ${{fmt(m.ma3)}}</span>
            </div>
            ${{diffHtml}}
            <div class="tt-row">
              <span class="tt-label">💵 3個月領息合計:</span>
              <span class="tt-val" style="color:var(--primary);">NT$ ${{fmt(m.ma3_sum)}}</span>
            </div>
            <div style="border-top:1px solid #334155; margin:6px 0; padding-top:5px;">
              ${{monthBreakdown}}
            </div>
          `;
        }} else {{
          let etfRows = '';
          DIV_ETF_CONFIG.forEach(etf => {{
            const dps = m[etf.code + '_div'] || 0;
            const amt = m['amt_' + etf.code] || 0;
            const sh = m[etf.code + '_shares'] || 0;
            if (dps > 0) {{
              etfRows += `
                <div class="tt-row" style="color:${{etf.color}};">
                  <span class="tt-label" style="color:${{etf.color}};">● ${{etf.code}} (${{dps}}元 × ${{sh}}張):</span>
                  <span class="tt-val">NT$ ${{fmt(amt)}}</span>
                </div>
              `;
            }}
          }});

          divTooltip.innerHTML = `
            <div class="tt-date">📅 ${{m.ym}} 配息明細</div>
            <div class="tt-row">
              <span class="tt-label">💵 當月總領息:</span>
              <span class="tt-val text-pos">+NT$ ${{fmt(m.total_div)}}</span>
            </div>
            <div class="tt-row">
              <span class="tt-label">📈 近3個月移動平均:</span>
              <span class="tt-val" style="color:#fbbf24;">NT$ ${{fmt(m.ma3)}}</span>
            </div>
            <div class="tt-row">
              <span class="tt-label">🏆 當期累計已領息:</span>
              <span class="tt-val" style="color:var(--primary);">NT$ ${{fmt(m.cum_div)}}</span>
            </div>
            <div style="border-top:1px solid #334155; margin:6px 0; padding-top:5px;">
              ${{etfRows || '<div class="tt-row"><span class="tt-label">當月無配息紀錄</span></div>'}}
            </div>
          `;
        }}
      }} else {{
        divTooltip.style.display = 'none';
      }}
    }});

    divCanvas.addEventListener('mouseleave', () => {{
      divTooltip.style.display = 'none';
    }});

    // Export CSV (含排名)
    function exportCSV() {{
      let csv = '日期,歷史漲跌排名,持股獲利(NT$),獲利率(%),當日市值增減(今日獲利),持股總市值,含息總獲利(NT$),累計股息,含息總價值,淨總資產,00919張數,00919價格,00919市值,0056張數,0056價格,0056市值,00929張數,00929價格,00929市值,00878張數,00878價格,00878市值\\n';
      allRecords.forEach(r => {{
        csv += `${{r.date}},"${{r.rank_text}}",${{r.profit}},${{r.profit_pct}},${{r.daily_change}},${{r.stock_val}},${{r.profit_with_div}},${{r.cum_div}},${{r.stock_val_with_div}},${{r.net_asset}},${{r.s919}},${{r.p919}},${{r.val919}},${{r.s56}},${{r.p56}},${{r.val56}},${{r.s929}},${{r.p929}},${{r.val929}},${{r.s878}},${{r.p878}},${{r.val878}}\\n`;
      }});
      const blob = new Blob([csv], {{ type: 'text/csv;charset=utf-8;' }});
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `存股每日資產與獲利變化_${{allRecords[0].date}}_至_${{allRecords[allRecords.length-1].date}}.csv`;
      a.click();
    }}

    // Helper for rendering ETF price & change badge
    function updateEtfCard(code, p, s, val, chg, totalStockVal) {{
      if (!p || !s) return;
      const pEl = document.getElementById('price-' + code);
      const valEl = document.getElementById('val-' + code);
      const badgeEl = document.getElementById('badge-' + code);
      const chgEl = document.getElementById('chg-' + code);

      if (pEl) pEl.innerText = (typeof p === 'number' ? p.toFixed(2) : p) + ' 元';
      if (valEl) valEl.innerText = 'NT$ ' + fmt(val);
      if (badgeEl && totalStockVal) badgeEl.innerText = ((val / totalStockVal) * 100).toFixed(1) + '%';
      
      if (chgEl && chg !== undefined) {{
        const numChg = parseFloat(chg);
        const sign = numChg >= 0 ? '+' : '';
        const prevP = p - numChg;
        const pct = prevP > 0 ? ((numChg / prevP) * 100).toFixed(2) : '0.00';
        const arrow = numChg > 0 ? '▲ ' : (numChg < 0 ? '▼ ' : '');
        const cls = numChg >= 0 ? 'text-pos' : 'text-neg';
        chgEl.className = cls;
        chgEl.innerText = `${{arrow}}${{sign}}${{numChg.toFixed(2)}} (${{sign}}${{pct}}%)`;
      }}
    }}

    const BUILD_DATE_STR = "{build_date_str}";
    const BUILD_TIME_STR = "{build_time_str}";
    const BUILD_TS = `${{BUILD_DATE_STR}} ${{BUILD_TIME_STR}}`;

    // Helper: get current Taipei Date object & formatted strings
    function getTwNow() {{
      const now = new Date();
      const tw = new Date(now.toLocaleString('en-US', {{ timeZone: 'Asia/Taipei' }}));
      const y = tw.getFullYear();
      const m = String(tw.getMonth() + 1).padStart(2, '0');
      const d = String(tw.getDate()).padStart(2, '0');
      const hh = String(tw.getHours()).padStart(2, '0');
      const mm = String(tw.getMinutes()).padStart(2, '0');
      const ss = String(tw.getSeconds()).padStart(2, '0');
      return {{
        tw,
        day: tw.getDay(), // 0=Sun, 6=Sat
        mins: tw.getHours() * 60 + tw.getMinutes(),
        dateStr: `${{y}}-${{m}}-${{d}}`,
        timeStr: `${{hh}}:${{mm}}:${{ss}}`
      }};
    }}

    // Check if current time is Taiwan stock trading hours: Mon-Fri 09:00 ~ 13:40 (Asia/Taipei)
    function isTwMarketHours() {{
      const {{ day, mins }} = getTwNow();
      if (day === 0 || day === 6) return false;
      return mins >= (9 * 60) && mins <= (13 * 60 + 40);
    }}

    // Get the most recent completed trading day's post-close cutoff ("YYYY-MM-DD 13:40:00")
    function getLatestCloseCutoff() {{
      const {{ tw, day, mins }} = getTwNow();
      const target = new Date(tw.getTime());
      if (day === 6) {{
        target.setDate(target.getDate() - 1); // Saturday -> Friday
      }} else if (day === 0) {{
        target.setDate(target.getDate() - 2); // Sunday -> Friday
      }} else if (mins < 13 * 60 + 40) {{
        target.setDate(target.getDate() - (day === 1 ? 3 : 1)); // Before 13:40 -> previous trading day
      }}
      const y = target.getFullYear();
      const m = String(target.getMonth() + 1).padStart(2, '0');
      const d = String(target.getDate()).padStart(2, '0');
      return `${{y}}-${{m}}-${{d}} 13:40:00`;
    }}

    // Check if effective last sync is older than the latest trading day's 13:40 close
    function needsCatchUpSync() {{
      const cached = window.__PRELOADED_LIVE;
      const effectiveTs = (cached && cached.syncDate && cached.syncTime)
        ? `${{cached.syncDate}} ${{cached.syncTime}}`
        : BUILD_TS;
      return effectiveTs < getLatestCloseCutoff();
    }}

    function updateSyncBadge(timeStr, dateStr) {{
      const badge = document.getElementById('live-badge');
      if (!badge) return;
      const t = timeStr || BUILD_TIME_STR;
      const d = dateStr || BUILD_DATE_STR;
      const {{ dateStr: todayStr }} = getTwNow();
      const displayTime = (d && d !== todayStr) ? `${{d.slice(5)}} ${{t}}` : t;
      if (isTwMarketHours()) {{
        badge.innerHTML = `<span class="pulse-dot"></span> 上次同步 ${{displayTime}}`;
      }} else {{
        badge.innerHTML = `<span style="display:inline-block;width:8px;height:8px;border-radius:50%;background:#64748b;"></span> 已收盤 · 上次同步 ${{displayTime}}`;
      }}
    }}

    // Function to apply full live snapshot instantly (0ms)
    function applyLiveValues(data) {{
      if (!data) return;
      if (data.todayProfit !== undefined) {{
        const sign = data.todayProfit >= 0 ? '+' : '-';
        const el = document.getElementById('kpi-today-profit');
        if (el) {{
          el.innerText = `${{sign}}NT$ ${{fmt(Math.abs(data.todayProfit))}}`;
          el.className = 'kpi-value ' + (data.todayProfit >= 0 ? 'text-pos highlight-gain' : 'text-neg');
        }}
      }}
      if (data.prevProfit !== undefined) {{
        const el = document.getElementById('kpi-prev-val');
        if (el) {{
          el.innerText = `NT$ ${{fmt(data.prevProfit)}}`;
          el.className = data.prevProfit >= 0 ? 'text-pos' : 'text-neg';
        }}
      }}
      if (data.profit !== undefined) {{
        const el = document.getElementById('kpi-profit-main');
        if (el) {{
          const sign = data.profit >= 0 ? '+' : '-';
          const pct = data.profitPct !== undefined ? data.profitPct.toFixed(2) : '0.00';
          el.innerText = `${{sign}}NT$ ${{fmt(Math.abs(data.profit))}} (${{sign}}${{pct}}%)`;
          el.className = 'kpi-value ' + (data.profit >= 0 ? 'text-pos' : 'text-neg');
        }}
      }}
      if (data.stockVal !== undefined) {{
        const el = document.getElementById('kpi-stock-val');
        if (el) el.innerText = 'NT$ ' + fmt(data.stockVal);
      }}
      if (data.netAsset !== undefined) {{
        const el = document.getElementById('kpi-net-asset');
        if (el) el.innerText = 'NT$ ' + fmt(data.netAsset);
      }}
      if (data.rankText && data.rankType) {{
        const rankBadgeEl = document.getElementById('today-rank-badge');
        if (rankBadgeEl) {{
          rankBadgeEl.className = 'rank-badge ' + (data.rankType === 'gain' ? 'rank-gain' : (data.rankType === 'loss' ? 'rank-loss' : ''));
          const icon = data.rankType === 'gain' ? '🏆 ' : (data.rankType === 'loss' ? '⚠️ ' : '');
          rankBadgeEl.innerText = `${{icon}}${{data.rankText}}`;
        }}
      }}
      if (data.syncTime) {{
        updateSyncBadge(data.syncTime, data.syncDate);
      }}
      if (data.etfs && data.stockVal) {{
        ['919', '56', '929', '878'].forEach(code => {{
          const item = data.etfs[code];
          if (item) updateEtfCard(code, item.p, item.s, item.val, item.chg, data.stockVal);
        }});
      }}
    }}

    // Check preloaded cache right away (0ms!) — only use if newer than or equal to static HTML build
    if (window.__PRELOADED_LIVE) {{
      const cached = window.__PRELOADED_LIVE;
      const cachedTs = (cached.syncDate && cached.syncTime) ? `${{cached.syncDate}} ${{cached.syncTime}}` : '';
      if (cachedTs >= BUILD_TS) {{
        applyLiveValues(cached);
      }} else {{
        window.__PRELOADED_LIVE = null;
      }}
    }}

    // Live Client-Side Sync via Google Sheets JSONP (Every 5 mins)
    const SHEET_ID = '1f60MjtB1ghxHLCYQjZgtmPGzYgm7E18fJP-K1lAViIM';

    window.handleGoogleSheetLiveResponse = function(response) {{
      try {{
        const rows = response.table.rows;
        const liveCost = rows[1]?.c[1]?.v || COST_PRINCIPAL;
        const liveStockVal = rows[1]?.c[2]?.v;
        const liveProfit = rows[1]?.c[3]?.v;
        const liveProfitPct = (rows[1]?.c[4]?.v || 0) * 100;
        const livePrevProfit = rows[1]?.c[11]?.v;
        const liveNetAsset = rows[1]?.c[12]?.v;
        const liveTodayProfit = rows[3]?.c[11]?.v;

        // ETF live prices & changes
        const p929 = rows[4]?.c[1]?.v, s929 = rows[4]?.c[3]?.v, val929 = rows[4]?.c[4]?.v, chg929 = rows[4]?.c[9]?.v;
        const p919 = rows[5]?.c[1]?.v, s919 = rows[5]?.c[3]?.v, val919 = rows[5]?.c[4]?.v, chg919 = rows[5]?.c[9]?.v;
        const p878 = rows[6]?.c[1]?.v, s878 = rows[6]?.c[3]?.v, val878 = rows[6]?.c[4]?.v, chg878 = rows[6]?.c[9]?.v;
        const p56  = rows[7]?.c[1]?.v, s56  = rows[7]?.c[3]?.v, val56  = rows[7]?.c[4]?.v, chg56  = rows[7]?.c[9]?.v;

        if (liveStockVal && liveProfit !== undefined) {{
          // Helper for computing rank dynamically based on allRecords
          function getLiveRank(val, record) {{
            if (val > 0) {{
              let count = 0;
              for (let i = 0; i < allRecords.length; i++) {{
                if (allRecords[i] !== record && allRecords[i].daily_change > val) count++;
              }}
              const rk = count + 1;
              return {{ type: 'gain', num: rk, text: `獲利第 ${{rk}} 名` }};
            }} else if (val < 0) {{
              let count = 0;
              for (let i = 0; i < allRecords.length; i++) {{
                if (allRecords[i] !== record && allRecords[i].daily_change < val) count++;
              }}
              const rk = count + 1;
              return {{ type: 'loss', num: rk, text: `虧損第 ${{rk}} 名` }};
            }}
            return {{ type: 'even', num: 0, text: '持平' }};
          }}

          // Update latest record in array and redraw chart
          const lastR = allRecords[allRecords.length - 1];
          let currentRankText = '', currentRankType = '';
          if (lastR) {{
            lastR.stock_val = liveStockVal;
            lastR.profit = liveProfit;
            lastR.profit_pct = parseFloat(liveProfitPct.toFixed(2));
            if (liveTodayProfit !== undefined) {{
              lastR.daily_change = liveTodayProfit;
              const rkInfo = getLiveRank(liveTodayProfit, lastR);
              lastR.rank_type = rkInfo.type;
              lastR.rank_num = rkInfo.num;
              lastR.rank_text = rkInfo.text;
              currentRankText = rkInfo.text;
              currentRankType = rkInfo.type;
            }}
            if (liveNetAsset) lastR.net_asset = liveNetAsset;
            drawChart();
            applySortAndRender();
          }}

          const {{ dateStr, timeStr }} = getTwNow();

          const snapshot = {{
            todayProfit: liveTodayProfit,
            prevProfit: livePrevProfit,
            profit: liveProfit,
            profitPct: liveProfitPct,
            stockVal: liveStockVal,
            netAsset: liveNetAsset,
            rankText: currentRankText || (lastR ? lastR.rank_text : ''),
            rankType: currentRankType || (lastR ? lastR.rank_type : ''),
            syncDate: dateStr,
            syncTime: timeStr,
            etfs: {{
              '919': {{ p: p919, s: s919, val: val919, chg: chg919 }},
              '56':  {{ p: p56,  s: s56,  val: val56,  chg: chg56 }},
              '929': {{ p: p929, s: s929, val: val929, chg: chg929 }},
              '878': {{ p: p878, s: s878, val: val878, chg: chg878 }}
            }}
          }};

          // Apply and save snapshot so subsequent page opens have 0 delay
          window.__PRELOADED_LIVE = snapshot;
          applyLiveValues(snapshot);
          try {{
            localStorage.setItem('portfolio_last_live_state', JSON.stringify(snapshot));
          }} catch(e) {{}}
        }}
      }} catch (err) {{
        console.warn('Live sheet parse error:', err);
      }}
    }};

    function syncLiveSheet(manual) {{
      const oldScript = document.getElementById('gviz-sync-script');
      if (oldScript) oldScript.remove();

      if (manual) {{
        document.getElementById('btn-sync').innerText = '⏳ 同步中...';
        setTimeout(() => {{ document.getElementById('btn-sync').innerText = '🔄 立即同步'; }}, 1200);
      }}

      const script = document.createElement('script');
      script.id = 'gviz-sync-script';
      script.src = `https://docs.google.com/spreadsheets/d/${{SHEET_ID}}/gviz/tq?tqx=responseHandler:handleGoogleSheetLiveResponse&_=${{Date.now()}}`;
      document.body.appendChild(script);
    }}

    // Init Page
    drawChart();
    applySortAndRender();
    renderMonthlyTable();
    drawDivChart();
    if (!window.__PRELOADED_LIVE || !window.__PRELOADED_LIVE.syncTime) {{
      updateSyncBadge(BUILD_TIME_STR, BUILD_DATE_STR);
    }}

    // Auto-sync during TWSE trading hours (Mon-Fri 09:00 ~ 13:40),
    // OR do 1 catch-up sync if last sync was before the latest trading day's 13:40 close!
    if (isTwMarketHours() || needsCatchUpSync()) {{
      syncLiveSheet(false);
    }}
    setInterval(() => {{
      if (isTwMarketHours() || needsCatchUpSync()) {{
        syncLiveSheet(false);
      }} else {{
        const cached = window.__PRELOADED_LIVE;
        updateSyncBadge(cached?.syncTime || BUILD_TIME_STR, cached?.syncDate || BUILD_DATE_STR);
      }}
    }}, 5 * 60 * 1000);
  </script>
</body>
</html>
'''

output_path = os.path.join(base_dir, 'index.html')
with open(output_path, 'w', encoding='utf-8') as f:
    f.write(html_content)

print('Generated index.html with all requested enhancements successfully!')
