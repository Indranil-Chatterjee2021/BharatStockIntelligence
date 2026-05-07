import requests
import json
import math

# LLM / model constants
CLAUDE_MODEL  = "claude-sonnet-4-20250514"
GEMINI_MODEL  = "gemini-1.5-flash"
GEMINI_API    = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent"
ANTHROPIC_API = "https://api.anthropic.com/v1/messages"

def call_gemini(sys_p: str, user_p: str, key: str, max_tok: int = 1500) -> str:
    body = {
        "system_instruction": {"parts": [{"text": sys_p}]},
        "contents": [{"parts": [{"text": user_p}]}],
        "generationConfig": {"maxOutputTokens": max_tok, "temperature": 0.3},
    }
    try:
        r = requests.post(f"{GEMINI_API}?key={key}", json=body,
                          headers={"Content-Type": "application/json"}, timeout=60)
        r.raise_for_status()
        return r.json()["candidates"][0]["content"]["parts"][0]["text"]
    except Exception as e:
        return f"ERROR: {e}"

def call_anthropic(sys_p: str, user_p: str, key: str, max_tok: int = 1500) -> str:
    headers = {"Content-Type": "application/json",
               "x-api-key": key, "anthropic-version": "2023-06-01"}
    body = {"model": CLAUDE_MODEL, "max_tokens": max_tok,
            "system": sys_p, "messages": [{"role": "user", "content": user_p}]}
    try:
        r = requests.post(ANTHROPIC_API, headers=headers, json=body, timeout=60)
        r.raise_for_status()
        return r.json()["content"][0]["text"]
    except Exception as e:
        return f"ERROR: {e}"

def call_llm(sys_p: str, user_p: str, is_google: bool, key: str, max_tok: int = 1500) -> str:
    if is_google:
        return call_gemini(sys_p, user_p, key, max_tok)
    return call_anthropic(sys_p, user_p, key, max_tok)

def call_llm_json(sys_p: str, user_p: str, is_google: bool, key: str) -> dict:
    raw = call_llm(sys_p, user_p, is_google, key)
    if raw.startswith("ERROR"):
        return {}
    try:
        s, e = raw.find("{"), raw.rfind("}") + 1
        return json.loads(raw[s:e])
    except Exception:
        return {}

# MARKET DATA & TECHNICALS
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
                    "symbol":     sym,
                    "name":       m.get("longName", ticker.upper()),
                    "price":      m.get("regularMarketPrice", 0),
                    "prev_close": m.get("previousClose", 0),
                    "52w_high":   m.get("fiftyTwoWeekHigh", 0),
                    "52w_low":    m.get("fiftyTwoWeekLow", 0),
                    "volume":     m.get("regularMarketVolume", 0),
                    "exchange":   m.get("exchangeName", "NSE"),
                    "closes":     [c for c in q.get("close", []) if c][-60:],
                    "volumes":    [v for v in q.get("volume", []) if v][-60:],
                }
        except Exception:
            continue
    return {}

def compute_technicals(data: dict) -> dict:
    c = data.get("closes", [])
    if len(c) < 10: return {}
    def sma(p, n): return round(sum(p[-n:])/n, 2) if len(p) >= n else (p[-1] if p else 0)
    def rsi(p, n=14):
        if len(p) < n+1: return 50.0
        g = [max(p[i]-p[i-1], 0) for i in range(1, len(p))]
        l = [max(p[i-1]-p[i], 0) for i in range(1, len(p))]
        ag, al = sum(g[-n:])/n, sum(l[-n:])/n
        return 100.0 if al == 0 else round(100-100/(1+ag/al), 2)
    ma20, ma50, ma200 = sma(c, 20), sma(c, 50), sma(c, min(200, len(c)))
    rsi_v, price = rsi(c), c[-1]
    n = min(20, len(c)); mid = sma(c, n)
    std = math.sqrt(sum((x-mid)**2 for x in c[-n:]) / n)
    bull = sum([price > ma20, price > ma50, rsi_v > 50, ma20 > ma50])
    return {"rsi": rsi_v, "ma20": ma20, "ma50": ma50, "ma200": ma200,
            "bb_upper": round(mid+2*std, 2), "bb_lower": round(mid-2*std, 2),
            "bullish_signals": bull, "bearish_signals": 4-bull,
            "trend": "Bullish" if bull > 2 else "Bearish"}

def compute_risk(data: dict) -> dict:
    c = data.get("closes", [])
    if len(c) < 5: return {"volatility": 0, "beta_est": 1.0, "risk_level": "Unknown", "support": 0, "resistance": 0, "max_drawdown": 0}
    rets = [(c[i]-c[i-1])/c[i-1] for i in range(1, len(c))]
    mr = sum(rets)/len(rets)
    av = round(math.sqrt(sum((r-mr)**2 for r in rets)/len(rets)) * math.sqrt(252) * 100, 2)
    beta = round(max(0.3, min(3.0, 1+(av-25)/50)), 2)
    price, high = c[-1], max(c)
    recent = c[-5:]
    rl = "VERY HIGH" if av > 40 else "HIGH" if av > 28 else "MODERATE" if av > 18 else "LOW"
    return {"volatility": av, "beta_est": beta, "max_drawdown": round((price-high)/high*100, 2),
            "risk_level": rl, "support": round(min(recent)*0.98, 2), "resistance": round(max(recent)*1.02, 2)}

# AI AGENTS
J = "Respond ONLY with a valid JSON object. No markdown, no text outside JSON."
def agent_technical(d, t, is_google: bool, key: str):
    return call_llm_json(
        f"You are a quant analyst for NSE/BSE Indian equities. {J}",
        f"""Stock: {d['symbol']} | Price: ₹{d['price']}
RSI: {t.get('rsi')} | MA20: ₹{t.get('ma20')} | MA50: ₹{t.get('ma50')} | MA200: ₹{t.get('ma200')}
BB Upper: ₹{t.get('bb_upper')} | BB Lower: ₹{t.get('bb_lower')}
Bull signals: {t.get('bullish_signals')}/4 | 52W H/L: ₹{d.get('52w_high')}/₹{d.get('52w_low')}
Return: {{"signal":"BULLISH|BEARISH|NEUTRAL","entry_zone":<float>,"target_price":<float>,"stop_loss":<float>,"key_observations":["obs1","obs2","obs3"],"confidence":<0-100>}}""",
        is_google, key,
    )

def agent_sentiment(d, is_google: bool, key: str):
    chg = round((d['price'] - d.get('prev_close', d['price'])) / max(d.get('prev_close', 1), 1) * 100, 2)
    return call_llm_json(
        f"You are an Indian equity sentiment analyst tracking FII/DII, RBI policy, India VIX. {J}",
        f"""Stock: {d['symbol']} | Company: {d['name']} | Exchange: {d['exchange']}
Price: ₹{d['price']} | Day Change: {chg}% | Volume: {d['volume']:,}
Return: {{"net_score":<-1 to 1>,"label":"BULLISH|NEUTRAL|BEARISH","fii_dii_sentiment":"<brief>","macro_factors":["f1","f2"],"headlines":["h1","h2","h3"],"sector_note":"<one sentence>"}}""",
        is_google, key,
    )

def agent_risk(d, r, t, is_google: bool, key: str):
    return call_llm_json(
        f"You are a risk manager for Indian equities. Consider SEBI circuit limits, T+1 settlement. {J}",
        f"""Stock: {d['symbol']} | Price: ₹{d['price']}
Vol: {r.get('volatility')}% | Beta: {r.get('beta_est')} | Max DD: {r.get('max_drawdown')}%
Support: ₹{r.get('support')} | Resistance: ₹{r.get('resistance')} | RSI: {t.get('rsi')}
Return: {{"risk_level":"LOW|MODERATE|HIGH|VERY HIGH","volatility_note":"<brief>","india_vix_note":"<brief>","macro_risks":["r1","r2"],"circuit_breaker_note":"<brief>","position_sizing":"<rec>"}}""",
        is_google, key,
    )

def agent_cio(d, to, so, ro, is_google: bool, key: str):
    return call_llm_json(
        f"You are CIO of an Indian equity fund. Synthesize agent outputs into a final decision. {J}",
        f"""Stock: {d['symbol']} @ ₹{d['price']}
Technical: {to.get('signal')}, conf={to.get('confidence')}%, target=₹{to.get('target_price')}, stop=₹{to.get('stop_loss')}
Sentiment: {so.get('label')}, score={so.get('net_score')}
Risk: {ro.get('risk_level')} — {ro.get('volatility_note')}
Return: {{"decision":"BUY|SELL|HOLD","confidence":<0-100>,"reasoning":"<2-3 sentences with Indian market context>","key_risks":["r1","r2"],"time_horizon":"short|medium|long term"}}""",
        is_google, key,
    )
