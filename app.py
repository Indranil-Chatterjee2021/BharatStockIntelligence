import streamlit as st
import requests
import json
import time
import math
import os

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Bharat Agentic Stock Intelligence",
    page_icon="🇮🇳",
    layout="wide",
    initial_sidebar_state="expanded",
)
# Read .env (optional) and expose keys if present so app can auto-configure
env_path = os.path.join(os.path.dirname(__file__), ".env")
_env = {}
if os.path.exists(env_path):
    try:
        with open(env_path, "r", encoding="utf-8") as f:
            for ln in f:
                ln = ln.strip()
                if not ln or ln.startswith("#"):
                    continue
                if "=" in ln:
                    k, v = ln.split("=", 1)
                    _env[k.strip()] = v.strip().strip('"').strip("'")
    except Exception:
        _env = {}

# env keys (support alternate name for GEMINI)
google_key_env = _env.get("GOOGLE_API_KEY", "") or _env.get("GEMINI_API_KEY", "")
anthropic_key_env = _env.get("ANTHROPIC_API_KEY", "")
auto_keys_present = bool(google_key_env or anthropic_key_env)
if auto_keys_present:
    # auto-load keys from .env and skip sidebar UI
    if google_key_env:
        is_google = True
        google_key = google_key_env
        anthropic_key = ""
    else:
        is_google = False
        anthropic_key = anthropic_key_env
        google_key = ""
# Place the rich global CSS from backup (kept intact)
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=DM+Sans:wght@300;400;500;600;700&family=Bebas+Neue&display=swap');

:root {
    --bg: #050a0f; --surface: #0d1520; --card: #111c2a; --border: #1e3048;
    --accent: #f7931a; --accent2: #00c9a7; --accent3: #e84393;
    --red: #ff4757; --green: #2ed573; --yellow: #ffa502;
    --muted: #4a6580; --text: #c8daf0; --textbright: #eaf4ff;
}

html, body, .stApp { background: var(--bg) !important; font-family: 'DM Sans', sans-serif; color: var(--text); }

/* hide main menu/footer when auto-keys present; otherwise visible */
#MainMenu, footer { visibility: visible; }

.block-container { padding: 1.5rem 2rem !important; max-width: 1400px !important; }

[data-testid="stSidebar"] { background: var(--surface) !important; border-right: 1px solid var(--border) !important; }
[data-testid="stSidebar"] * { color: var(--text) !important; }

.stRadio > div { gap: 0.5rem !important; }
.stRadio label { background: var(--card) !important; border: 1px solid var(--border) !important; border-radius: 8px !important; padding: 0.5rem 1rem !important; cursor: pointer !important; }
.stRadio label:has(input:checked) { border-color: var(--accent) !important; background: rgba(247,147,26,0.1) !important; }

.hero { display:flex; flex-direction:column; align-items:center; justify-content:center; text-align:center; padding: 2rem 1rem 1rem; }
.hero-title { font-family: 'Bebas Neue', cursive; font-size: clamp(2.2rem, 4vw, 3.5rem); letter-spacing: 3px; background: linear-gradient(135deg, #f7931a 0%, #e84393 50%, #00c9a7 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text; margin: 0; line-height: 1.1; }
.hero-sub { color: var(--muted); font-size: 0.9rem; margin-top: 0.3rem; font-weight: 300; }

.provider-badge { display: inline-flex; align-items: center; gap: 0.4rem; padding: 0.3rem 0.8rem; border-radius: 20px; font-size: 0.72rem; font-family: 'Space Mono', monospace; letter-spacing: 1px; text-transform: uppercase; margin-top: 0.5rem; }
.provider-google { background: rgba(66,133,244,0.15); color: #4285F4; border: 1px solid #4285F4; }
.provider-anthropic { background: rgba(201,100,66,0.15); color: #c96442; border: 1px solid #c96442; }

.stTextInput > div > div > input { background: var(--card) !important; border: 1.5px solid var(--border) !important; border-radius: 8px !important; color: var(--textbright) !important; font-family: 'Space Mono', monospace !important; font-size: 1rem !important; padding: 0.7rem 1rem !important; letter-spacing: 2px; }
.stTextInput > div > div > input:focus { border-color: var(--accent) !important; box-shadow: 0 0 0 3px rgba(247,147,26,0.15) !important; }

.stButton > button { background: linear-gradient(135deg, #f7931a, #e84393) !important; color: #fff !important; border: none !important; border-radius: 8px !important; font-family: 'Bebas Neue', cursive !important; font-size: 1.1rem !important; letter-spacing: 2px !important; padding: 0.7rem 2rem !important; width: 100%; }
.stButton > button:hover { opacity: 0.85 !important; }

.card { background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 1.2rem 1.4rem; margin-bottom: 1rem; position: relative; overflow: hidden; }
.card::before { content: ''; position: absolute; top: 0; left: 0; right: 0; height: 2px; background: linear-gradient(90deg, var(--accent), var(--accent3), var(--accent2)); }

.card-label { font-family: 'Space Mono', monospace; font-size: 0.62rem; letter-spacing: 2px; text-transform: uppercase; color: var(--muted); margin-bottom: 0.3rem; }
.card-value { font-family: 'Space Mono', monospace; font-size: 1.5rem; font-weight: 700; color: var(--textbright); }
.card-value.red { color: var(--red); } .card-value.green { color: var(--green); } .card-value.yellow { color: var(--yellow); }

.decision-badge { display: inline-block; font-family: 'Bebas Neue', cursive; font-size: 1.8rem; letter-spacing: 3px; padding: 0.3rem 1.2rem; border-radius: 8px; margin-top: 0.3rem; }
.decision-badge.buy { background: rgba(46,213,115,0.15); color: var(--green); border: 1.5px solid var(--green); }
.decision-badge.sell { background: rgba(255,71,87,0.15); color: var(--red); border: 1.5px solid var(--red); }
.decision-badge.hold { background: rgba(255,165,2,0.15); color: var(--yellow); border: 1.5px solid var(--yellow); }

.section-header { font-family: 'Space Mono', monospace; font-size: 0.65rem; letter-spacing: 3px; text-transform: uppercase; color: var(--accent); margin-bottom: 0.8rem; display: flex; align-items: center; gap: 0.5rem; }
.section-header::after { content: ''; flex: 1; height: 1px; background: linear-gradient(90deg, var(--border), transparent); }

.gauge-bar { background: var(--surface); border-radius: 4px; height: 7px; overflow: hidden; margin: 0.4rem 0; }
.gauge-fill { height: 100%; border-radius: 4px; }

.stat-row { display: flex; justify-content: space-between; padding: 0.35rem 0; border-bottom: 1px solid var(--border); font-size: 0.84rem; }
.stat-row:last-child { border-bottom: none; }
.stat-label { color: var(--muted); } .stat-val { font-family: 'Space Mono', monospace; color: var(--textbright); }

.alert-banner { background: rgba(247,147,26,0.08); border: 1px solid rgba(247,147,26,0.3); border-radius: 8px; padding: 0.7rem 1.1rem; margin-bottom: 1rem; font-size: 0.83rem; color: var(--accent); display: flex; align-items: center; gap: 0.5rem; }

.reasoning-box { background: rgba(0,201,167,0.05); border: 1px solid rgba(0,201,167,0.2); border-radius: 10px; padding: 1.1rem 1.4rem; font-size: 0.86rem; line-height: 1.7; color: var(--text); font-style: italic; margin-top: 1rem; }

.pill { display: inline-block; padding: 0.18rem 0.65rem; border-radius: 20px; font-size: 0.68rem; font-family: 'Space Mono', monospace; letter-spacing: 1px; text-transform: uppercase; }
.pill-neutral { background: rgba(74,101,128,0.3); color: var(--muted); border: 1px solid var(--muted); }
.pill-bullish { background: rgba(46,213,115,0.15); color: var(--green); border: 1px solid var(--green); }
.pill-bearish { background: rgba(255,71,87,0.15); color: var(--red); border: 1px solid var(--red); }
.pill-high { background: rgba(232,67,147,0.15); color: var(--accent3); border: 1px solid var(--accent3); }

.nse-note { font-size: 0.7rem; color: var(--muted); margin-top: 0.2rem; }
.headline-item { padding: 0.4rem 0; border-bottom: 1px solid var(--border); font-size: 0.8rem; color: var(--text); display: flex; gap: 0.5rem; align-items: flex-start; }
.headline-item:last-child { border-bottom: none; }
.headline-dot { color: var(--accent); margin-top: 2px; flex-shrink: 0; }

.key-info { background: rgba(30,48,72,0.5); border: 1px solid var(--border); border-radius: 8px; padding: 0.7rem 1rem; font-size: 0.78rem; color: var(--muted); margin-top: 0.5rem; line-height: 1.6; }
</style>
""", unsafe_allow_html=True)

# Prepare default key vars if sidebar will be used
google_key = globals().get("google_key", "")
anthropic_key = globals().get("anthropic_key", "")

# If .env has keys, hide Streamlit menu & sidebar via small CSS; otherwise sidebar shown below
if auto_keys_present:
    hide_css = """
    <style>
      #MainMenu, header, footer {visibility: hidden !important}
      [data-testid="stSidebar"] {display: none !important}
    </style>
    """
    st.markdown(hide_css, unsafe_allow_html=True)

# ═════════════════════════════════════════════════════════════════════════════=
# SIDEBAR — Provider Selection (only when not auto-loading keys)
# ═════════════════════════════════════════════════════════════════════════════=
if not auto_keys_present:
    with st.sidebar:
        st.markdown("### 🔑 AI Provider")
        st.markdown("---")
        provider = st.radio(
            "Choose provider",
            ["🔵 Google Gemini", "🟠 Anthropic Claude"],
            index=0,
            label_visibility="collapsed",
        )
        is_google = provider.startswith("🔵")
        prov_icon = "🔵" if is_google else "🟠"
        if is_google:
            st.markdown("**Google Gemini API Key**")
            google_key = st.text_input(
                "key",
                type="password",
                placeholder="AIza...",
                label_visibility="collapsed",
                key="gkey",
            )
            st.markdown(
                """
<div class="key-info">
           🆓 Free tier available<br>
           Get key → <b>aistudio.google.com</b><br>
           Model: <b>gemini-2.5-flash</b>
</div>""",
                unsafe_allow_html=True,
            )
            anthropic_key = ""
        else:
            st.markdown("**Anthropic Claude API Key**")
            anthropic_key = st.text_input(
                "key",
                type="password",
                placeholder="sk-ant-...",
                label_visibility="collapsed",
                key="akey",
            )
            st.markdown(
                """
<div class="key-info">
           💳 ~$5 free credits on signup<br>
           Get key → <b>console.anthropic.com</b><br>
           Model: <b>claude-sonnet-4</b>
</div>""",
                unsafe_allow_html=True,
            )
            google_key = ""
        st.markdown("---")
        st.markdown(
            """
<div style="font-size:0.72rem; color:#2a4060; line-height:1.6;">
       ⚠️ Keys used only in your session.<br><br>
       📊 Data: Yahoo Finance (NSE/BSE)<br>
       🤖 4 specialized AI agents<br>
       🇮🇳 Indian market context
</div>""",
            unsafe_allow_html=True,
        )
def fetch_stock_data(ticker: str) -> dict:
    for sfx in [".NS", ".BO", ""]:
        sym = ticker.upper() + sfx
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?interval=1d&range=3mo"
        try:
            r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=10)
            res = r.json().get("chart", {}).get("result")
            if res and res[0].get("meta", {}).get("regularMarketPrice"):
                m = res[0]["meta"]
                q = res[0].get("indicators", {}).get("quote", [{}])[0]
                return {
                    "symbol": sym,
                    "name": m.get("longName", ticker.upper()),
                    "price": m.get("regularMarketPrice", 0),
                    "prev_close": m.get("previousClose", 0),
                    "52w_high": m.get("fiftyTwoWeekHigh", 0),
                    "52w_low": m.get("fiftyTwoWeekLow", 0),
                    "volume": m.get("regularMarketVolume", 0),
                    "exchange": m.get("exchangeName", "NSE"),
                    "closes": [c for c in q.get("close", []) if c][-60:],
                    "volumes": [v for v in q.get("volume", []) if v][-60:],
                }
        except Exception:
            continue
    return {}


def compute_technicals(data: dict) -> dict:
    c = data.get("closes", [])
    if len(c) < 10:
        return {}

    def sma(p, n):
        return round(sum(p[-n:]) / n, 2) if len(p) >= n else (p[-1] if p else 0)

    def rsi(p, n=14):
        if len(p) < n + 1:
            return 50.0
        g = [max(p[i] - p[i - 1], 0) for i in range(1, len(p))]
        l = [max(p[i - 1] - p[i], 0) for i in range(1, len(p))]
        ag, al = sum(g[-n:]) / n, sum(l[-n:]) / n
        return 100.0 if al == 0 else round(100 - 100 / (1 + ag / al), 2)

    ma20, ma50, ma200 = sma(c, 20), sma(c, 50), sma(c, min(200, len(c)))
    rsi_v, price = rsi(c), c[-1]
    n = min(20, len(c))
    mid = sma(c, n)
    std = math.sqrt(sum((x - mid) ** 2 for x in c[-n:]) / n)
    bull = sum([price > ma20, price > ma50, rsi_v > 50, ma20 > ma50])
    return {
        "rsi": rsi_v,
        "ma20": ma20,
        "ma50": ma50,
        "ma200": ma200,
        "bb_upper": round(mid + 2 * std, 2),
        "bb_lower": round(mid - 2 * std, 2),
        "bullish_signals": bull,
        "bearish_signals": 4 - bull,
        "trend": "Bullish" if bull > 2 else "Bearish",
    }


def compute_risk(data: dict) -> dict:
    c = data.get("closes", [])
    if len(c) < 5:
        return {
            "volatility": 0,
            "beta_est": 1.0,
            "risk_level": "Unknown",
            "support": 0,
            "resistance": 0,
            "max_drawdown": 0,
        }
    rets = [(c[i] - c[i - 1]) / c[i - 1] for i in range(1, len(c))]
    mr = sum(rets) / len(rets)
    av = round(
        math.sqrt(sum((r - mr) ** 2 for r in rets) / len(rets)) * math.sqrt(252) * 100,
        2,
    )
    beta = round(max(0.3, min(3.0, 1 + (av - 25) / 50)), 2)
    price, high = c[-1], max(c)
    recent = c[-5:]
    rl = (
        "VERY HIGH"
        if av > 40
        else "HIGH" if av > 28 else "MODERATE" if av > 18 else "LOW"
    )
    return {
        "volatility": av,
        "beta_est": beta,
        "max_drawdown": round((price - high) / high * 100, 2),
        "risk_level": rl,
        "support": round(min(recent) * 0.98, 2),
        "resistance": round(max(recent) * 1.02, 2),
    }


# AI agent implementations live in `utils.py` and are imported above.

from utils import (
    CLAUDE_MODEL,
    GEMINI_MODEL,
    GEMINI_API,
    ANTHROPIC_API,
    agent_technical,
    agent_sentiment,
    agent_risk,
    agent_cio,
)

# ══════════════════════════════════════════════════════════════════════════════
# MAIN UI
# ══════════════════════════════════════════════════════════════════════════════
prov_name = "Google Gemini" if is_google else "Anthropic Claude"
prov_model = GEMINI_MODEL if is_google else CLAUDE_MODEL
prov_cls = "provider-google" if is_google else "provider-anthropic"
prov_icon = "🔵" if is_google else "🟠"
st.markdown(
    """
<style>
    /* Hero container */
    .hero{display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:2.4rem 1.2rem 1.2rem}
    .hero > div:first-child{font-size:2.6rem}
    .hero-title{font-family: 'Bebas Neue', cursive; font-size: clamp(2.6rem, 5vw, 4.5rem); letter-spacing: 3px; background: linear-gradient(135deg, #f7931a 0%, #e84393 50%, #00c9a7 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; margin:0; line-height:1.05}
    .hero-sub{color:#475569;font-size:1rem;margin-top:6px}

    /* Provider badge */
    .provider-badge{display:inline-block;padding:8px 14px;border-radius:999px;font-weight:700;font-size:1rem}
    .provider-google{background:linear-gradient(90deg,#eef2ff,#f0f9ff);color:#075985}
    .provider-anthropic{background:linear-gradient(90deg,#fff7ed,#fff1f2);color:#92400e}

    /* Small helpers */
    .nse-note{font-size:0.85rem;color:#475569;margin-top:0.45rem}
    .alert-banner{background:#fff7ed;padding:10px 14px;border-left:4px solid #f59e0b;border-radius:6px;margin:12px 0;color:#92400e}

    /* Improve readability inside Streamlit columns */
    .stTextInput>div>div>input{font-size:1.02rem}

    /* Responsive tweak */
    @media (max-width:640px){
        .hero{flex-direction:column;align-items:flex-start}
        .hero-title{font-size:1.25rem}
    }
</style>
""",
        unsafe_allow_html=True,
)
st.markdown(
    f"""
<div class="hero">
<div style="font-size:2rem;">🇮🇳</div>
<div class="hero-title">Bharat Agentic Stock Intelligence</div>
<div class="hero-sub">Multi-agent AI analysis for NSE &amp; BSE equities · Technical · Sentiment · Risk</div>
<div><span class="provider-badge {prov_cls}">{prov_icon} {prov_name} · {prov_model}</span></div>
</div>
""",
    unsafe_allow_html=True,
)
active_key = google_key if is_google else anthropic_key
if not active_key:
    st.warning(
        f"⬅️ Please enter your **{prov_name} API key** in the sidebar to get started."
    )
    st.stop()
col_inp, col_btn = st.columns([4, 1])
with col_inp:
    ticker = st.text_input(
        "Ticker",
        value="RELIANCE",
        placeholder="RELIANCE, TCS, INFY…",
        label_visibility="collapsed",
    )
    st.markdown(
        '<div class="nse-note">Enter NSE ticker · e.g. TATAMOTORS · WIPRO · BAJFINANCE · HDFCBANK · ZOMATO</div>',
        unsafe_allow_html=True,
    )
with col_btn:
    analyze = st.button("⚡ ANALYSE")
if not analyze:
    st.markdown(
        """
<div style="text-align:center; padding:3rem 1rem; color:#2a4060;">
<div style="font-size:3rem;">📊</div>
<div style="font-family:'Space Mono',monospace; font-size:0.75rem; letter-spacing:3px; margin-top:1rem;">ENTER TICKER → ANALYSE</div>
<div style="font-size:0.78rem; margin-top:0.5rem;">4 specialized AI agents · Live NSE/BSE data</div>
</div>""",
        unsafe_allow_html=True,
    )
    st.stop()
# ── Fetch ─────────────────────────────────────────────────────────────────────
ticker = ticker.strip().upper()
with st.spinner(f"Fetching market data for {ticker}…"):
    stock = fetch_stock_data(ticker)
if not stock:
    st.error(
        f"❌ Could not find **{ticker}**. Try exact NSE symbol (e.g. BAJAJ-AUTO, M&M, LTIM, HDFCBANK)."
    )
    st.stop()
tech = compute_technicals(stock)
risk = compute_risk(stock)
price = stock["price"]
prev = stock.get("prev_close", price)
change, pct = price - prev, ((price - prev) / prev * 100) if prev else 0
# ── Run agents ────────────────────────────────────────────────────────────────
prog = st.progress(0, text=f"🤖 Agent 1/4 — Quant Technicals ({prov_name})…")
tech_out = agent_technical(stock, tech, is_google, active_key)
prog.progress(25, text=f"📡 Agent 2/4 — Market Sentiment ({prov_name})…")
sent_out = agent_sentiment(stock, is_google, active_key)
prog.progress(50, text=f"⚠️  Agent 3/4 — Risk Assessment ({prov_name})…")
risk_out = agent_risk(stock, risk, tech, is_google, active_key)
prog.progress(75, text=f"🎯 Agent 4/4 — CIO Synthesis ({prov_name})…")
cio = agent_cio(stock, tech_out, sent_out, risk_out, is_google, active_key)
prog.progress(100, text="✅ Analysis complete!")
time.sleep(0.4)
prog.empty()
# ── Macro alert ───────────────────────────────────────────────────────────────
m_risks = risk_out.get("macro_risks", [])
if m_risks:
    st.markdown(
        f'<div class="alert-banner">⚡ <strong>MACRO ALERT:</strong> {m_risks[0]}</div>',
        unsafe_allow_html=True,
    )
# ── Header card ───────────────────────────────────────────────────────────────
decision = cio.get("decision", "HOLD")
conf = cio.get("confidence", 60)
chg_col, chg_arr = ("green", "▲") if change >= 0 else ("red", "▼")
st.markdown(
    f"""
<div class="card">
<div style="display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:1rem;">
<div>
<div style="display:flex; align-items:center; gap:0.8rem; margin-bottom:0.3rem;">
<span style="font-family:'Bebas Neue',cursive; font-size:1.7rem; color:var(--textbright); letter-spacing:2px;">{stock['symbol']}</span>
<span class="pill pill-neutral">{stock['exchange']}</span>
<span class="provider-badge {prov_cls}" style="margin:0;">{prov_icon} {prov_name}</span>
</div>
<div style="color:var(--muted); font-size:0.88rem; margin-bottom:0.2rem;">{stock['name']}</div>
<div style="font-size:0.78rem; color:var(--muted);">{sent_out.get('sector_note','')}</div>
</div>
<div style="text-align:right;">
<div class="card-label">CIO DECISION</div>
<div class="decision-badge {decision.lower()}">{decision}</div>
<div style="font-size:0.72rem; color:var(--muted); margin-top:0.3rem;">Confidence: {conf}%</div>
</div>
</div>
</div>
""",
    unsafe_allow_html=True,
)
# ── Metrics row ───────────────────────────────────────────────────────────────
entry = tech_out.get("entry_zone", price)
target = tech_out.get("target_price", price)
stop = tech_out.get("stop_loss", price * 0.92)
for col, icon, label, value, color, extra in zip(
    st.columns(4),
    ["$", "◎", "🎯", "🛑"],
    ["Current Price", "Entry Zone", "Target Price", "Stop Loss"],
    [f"₹{price:,.2f}", f"₹{entry:,.2f}", f"₹{target:,.2f}", f"₹{stop:,.2f}"],
    ["textbright", "yellow", "green", "red"],
    [
        f'<div style="font-size:0.78rem;color:var(--{chg_col});">{chg_arr} {abs(change):.2f} ({abs(pct):.2f}%)</div>',
        "",
        "",
        "",
    ],
):
    with col:
        st.markdown(
            f"""
<div class="card" style="text-align:center;">
<div class="card-label">{icon} {label}</div>
<div class="card-value {color}">{value}</div>{extra}
</div>""",
            unsafe_allow_html=True,
        )
# ── Confidence bar ────────────────────────────────────────────────────────────
bar_col = "#2ed573" if conf >= 65 else "#ffa502" if conf >= 45 else "#ff4757"
st.markdown(
    f"""
<div class="card">
<div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.4rem;">
<span class="section-header" style="margin:0;">🤖 Agent Network Confidence</span>
<span style="font-family:'Space Mono',monospace; font-size:1.1rem; color:var(--textbright);">{conf}%</span>
</div>
<div class="gauge-bar"><div class="gauge-fill" style="width:{conf}%; background:{bar_col};"></div></div>
<div style="font-size:0.72rem; color:var(--muted); margin-top:0.3rem;">
   4-agent consensus · {prov_name} ({prov_model}) · Technical · Sentiment · Risk · CIO
</div>
</div>
""",
    unsafe_allow_html=True,
)
# ── Three agent panels ────────────────────────────────────────────────────────
c1, c2, c3 = st.columns(3)
with c1:
    sig = tech_out.get("signal", "NEUTRAL")
    sig_cls = (
        "bullish" if sig == "BULLISH" else "bearish" if sig == "BEARISH" else "neutral"
    )
    obs_html = "".join(
        f'<li style="margin:.3rem 0;font-size:.8rem;">{o}</li>'
        for o in tech_out.get("key_observations", [])
    )
    rv = tech.get("rsi", 50)
    rc = "#ff4757" if rv < 30 else "#2ed573" if rv > 70 else "#ffa502"
    st.markdown(
        f"""
<div class="card">
<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:.9rem;">
<span class="section-header" style="margin:0;">📈 Quant Technicals</span>
<span class="pill pill-{sig_cls}">{sig}</span>
</div>
<div style="margin-bottom:.8rem;">
<div style="display:flex;justify-content:space-between;margin-bottom:.3rem;">
<span style="font-size:.72rem;color:var(--muted);font-family:'Space Mono',monospace;">RSI (14)</span>
<span style="font-family:'Space Mono',monospace;color:{rc};font-weight:700;">{rv}</span>
</div>
<div class="gauge-bar"><div class="gauge-fill" style="width:{min(rv,100)}%;background:{rc};"></div></div>
<div style="display:flex;justify-content:space-between;font-size:.62rem;color:var(--muted);margin-top:2px;">
<span>OVERSOLD</span><span>NEUTRAL</span><span>OVERBOUGHT</span>
</div>
</div>
<div class="stat-row"><span class="stat-label">MA(20)</span><span class="stat-val">₹{tech.get('ma20'):,.2f}</span></div>
<div class="stat-row"><span class="stat-label">MA(50)</span><span class="stat-val">₹{tech.get('ma50'):,.2f}</span></div>
<div class="stat-row"><span class="stat-label">MA(200)</span><span class="stat-val">₹{tech.get('ma200'):,.2f}</span></div>
<div class="stat-row"><span class="stat-label">BB Upper</span><span class="stat-val">₹{tech.get('bb_upper'):,.2f}</span></div>
<div class="stat-row"><span class="stat-label">BB Lower</span><span class="stat-val">₹{tech.get('bb_lower'):,.2f}</span></div>
<div class="stat-row"><span class="stat-label">Volume</span><span class="stat-val">{stock.get('volume',0)/1e5:.1f}L</span></div>
<div style="margin-top:.8rem;">
<div style="font-size:.68rem;color:var(--muted);margin-bottom:.3rem;font-family:'Space Mono',monospace;letter-spacing:1px;">KEY OBSERVATIONS</div>
<ul style="margin:0;padding-left:1.2rem;color:var(--text);">{obs_html}</ul>
</div>
</div>""",
        unsafe_allow_html=True,
    )
with c2:
    ns = sent_out.get("net_score", 0)
    sl = sent_out.get("label", "NEUTRAL")
    sc = "bullish" if sl == "BULLISH" else "bearish" if sl == "BEARISH" else "neutral"
    sp = int((ns + 1) / 2 * 100)
    sg = "#2ed573" if ns > 0.2 else "#ff4757" if ns < -0.2 else "#ffa502"
    hl_html = "".join(
        f'<div class="headline-item"><span class="headline-dot">◆</span>{h}</div>'
        for h in sent_out.get("headlines", [])
    )
    mf_html = "".join(
        f'<li style="font-size:.8rem;margin:.2rem 0;">{m}</li>'
        for m in sent_out.get("macro_factors", [])
    )
    st.markdown(
        f"""
<div class="card">
<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:.9rem;">
<span class="section-header" style="margin:0;">📡 Market Sentiment</span>
<span class="pill pill-{sc}">{sl}</span>
</div>
<div style="margin-bottom:.9rem;">
<div style="display:flex;justify-content:space-between;margin-bottom:.3rem;">
<span style="font-size:.72rem;color:var(--muted);font-family:'Space Mono',monospace;">NET SCORE</span>
<span style="font-family:'Space Mono',monospace;color:{sg};font-weight:700;">{ns:.2f}</span>
</div>
<div class="gauge-bar">
<div class="gauge-fill" style="width:{sp}%;background:linear-gradient(90deg,#ff4757,#ffa502,#2ed573);"></div>
</div>
</div>
<div style="font-size:.78rem;color:var(--muted);margin-bottom:.8rem;">📊 FII/DII: {sent_out.get('fii_dii_sentiment','')}</div>
<div style="font-size:.68rem;color:var(--muted);margin-bottom:.3rem;font-family:'Space Mono',monospace;letter-spacing:1px;">AI-SIMULATED HEADLINES</div>
     {hl_html}
<div style="margin-top:.8rem;">
<div style="font-size:.68rem;color:var(--muted);margin-bottom:.3rem;font-family:'Space Mono',monospace;letter-spacing:1px;">MACRO FACTORS</div>
<ul style="margin:0;padding-left:1.2rem;">{mf_html}</ul>
</div>
</div>""",
        unsafe_allow_html=True,
    )
with c3:
    rl = risk_out.get("risk_level", risk.get("risk_level", "MODERATE"))
    rl_cls = "high" if "HIGH" in rl else "bearish" if rl == "MODERATE" else "bullish"
    mr_html = "".join(
        f'<li style="font-size:.8rem;margin:.2rem 0;">{r}</li>'
        for r in risk_out.get("macro_risks", [])
    )
    st.markdown(
        f"""
<div class="card">
<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:.9rem;">
<span class="section-header" style="margin:0;">⚠️ Risk Profile</span>
<span class="pill pill-{rl_cls}">{rl}</span>
</div>
<div style="font-size:.68rem;color:var(--muted);margin-bottom:.3rem;font-family:'Space Mono',monospace;letter-spacing:1px;">VOLATILITY ASSESSMENT</div>
<div style="font-size:.83rem;margin-bottom:.9rem;">
       Annualized vol: <strong style="color:var(--textbright);">{risk.get('volatility')}%</strong> &nbsp;·&nbsp;
       Beta (est): <strong style="color:var(--textbright);">{risk.get('beta_est')}</strong>
</div>
<div class="stat-row"><span class="stat-label">Max Drawdown (3mo)</span><span class="stat-val" style="color:var(--red);">{risk.get('max_drawdown')}%</span></div>
<div class="stat-row"><span class="stat-label">Support Level</span><span class="stat-val">₹{risk.get('support'):,.2f}</span></div>
<div class="stat-row"><span class="stat-label">Resistance Level</span><span class="stat-val">₹{risk.get('resistance'):,.2f}</span></div>
<div class="stat-row"><span class="stat-label">52W High</span><span class="stat-val">₹{stock.get('52w_high',0):,.2f}</span></div>
<div class="stat-row"><span class="stat-label">52W Low</span><span class="stat-val">₹{stock.get('52w_low',0):,.2f}</span></div>
<div style="margin-top:.8rem;">
<div style="font-size:.68rem;color:var(--muted);margin-bottom:.3rem;font-family:'Space Mono',monospace;letter-spacing:1px;">MACRO RISKS</div>
<ul style="margin:0;padding-left:1.2rem;">{mr_html}</ul>
</div>
<div style="margin-top:.8rem;font-size:.78rem;color:var(--muted);">🔒 SEBI Circuit: {risk_out.get('circuit_breaker_note','')}</div>
<div style="margin-top:.3rem;font-size:.78rem;color:var(--accent2);">📐 Sizing: {risk_out.get('position_sizing','')}</div>
</div>""",
        unsafe_allow_html=True,
    )
# ── CIO Reasoning ─────────────────────────────────────────────────────────────
kr_html = " · ".join(
    f'<span class="pill pill-high">{r}</span>' for r in cio.get("key_risks", [])
)
st.markdown(
    f"""
<div class="card">
<div class="section-header">🎯 CIO Synthesized Reasoning</div>
<div class="reasoning-box">"{cio.get('reasoning','')}"</div>
<div style="margin-top:.8rem;display:flex;gap:.5rem;flex-wrap:wrap;align-items:center;">
<span style="font-size:.72rem;color:var(--muted);">Time Horizon: <strong style="color:var(--textbright);">{cio.get('time_horizon','medium term')}</strong></span>
&nbsp;·&nbsp; {kr_html}
</div>
</div>
""",
    unsafe_allow_html=True,
)
st.markdown(
    f"""
<div style="text-align:center;padding:1.5rem 0 .5rem;color:#2a4060;font-size:.7rem;font-family:'Space Mono',monospace;letter-spacing:1px;">
 ⚠️ FOR EDUCATIONAL PURPOSES ONLY · NOT SEBI-REGISTERED INVESTMENT ADVICE<br>
 Data: Yahoo Finance · AI: {prov_name} ({prov_model}) · Indian Market Focus 🇮🇳
</div>
""",
    unsafe_allow_html=True,
)
