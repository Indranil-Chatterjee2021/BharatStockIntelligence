# 🇮🇳 Bharat Agentic Stock Intelligence 

## 🔎 Overview
- **Purpose:** Multi-agent Streamlit app that fetches NSE/BSE market data (Yahoo Finance), computes technicals and risk metrics, and synthesizes signals using LLM-based agents (Google Gemini or Anthropic Claude).
- **Status:** UI in [app.py](app.py), core logic and LLM wrappers in [utils.py](utils.py).

## ✨ Features
- 📊 **Market data:** 3-month daily closes/volumes from Yahoo Finance.
- 📈 **Technicals:** SMA, RSI, Bollinger Bands, trend synthesis.
- ⚠️ **Risk:** Volatility, beta estimate, max drawdown, support/resistance.
- 🤖 **AI agents:** Quant technicals, sentiment, risk manager, CIO synthesizer (JSON outputs parsed by the app).

## ⚙️ Prerequisites
- Python 3.10+ (this workspace used Python 3.13).
- `streamlit` and `requests`.

## 🚀 Setup (recommended)
1. Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

2. Install dependencies:

```bash
pip install --upgrade pip
pip install streamlit requests
```

3. Optional: install from `requirements.txt` (if provided):

```bash
pip install -r requirements.txt
```

## ▶️ Run the app

```bash
source .venv/bin/activate
streamlit run app.py
```

Open the printed URL (typically http://localhost:8501).

## 🧭 Usage
- 🔑 Enter your provider API key in the sidebar (choose Google Gemini or Anthropic Claude).
- 🏷️ Enter an NSE ticker (e.g., RELIANCE, TATAMOTORS) and click **ANALYSE**.
- ⏳ The app fetches market data, runs 4 AI agents, and displays decision, metrics, and reasoning.

## 🗂 Files & Architecture
- 🖥️ `app.py`: Streamlit UI, CSS, layout, and wiring of user inputs to agents.
- 🧰 `utils.py`: Core logic — data fetchers, technicals, risk calculations, LLM callers, and agent wrappers.
- 🔒 `.venv/`: local virtualenv (ignored by `.gitignore`).
- 📄 `.gitignore`: ignores `.venv`.

## 🔐 Configuration & Secrets
- API keys are entered in the sidebar at runtime and used only in-session. Do NOT commit keys to source control.

## 🛠 Troubleshooting
- ❌ **Sidebar missing or not collapsible:** old CSS hid the Streamlit `header`, which also hides the sidebar toggle. Ensure `header` is not set to `visibility: hidden` in the CSS — a fix has been applied to keep `header` visible.
- ⚠️ **Key-warning / app stops:** enter a provider API key in the sidebar.
- 🌐 **Network/API errors:** agent calls return error text; check network connectivity and provider quota/permissions.
- 🧾 **Streamlit issues:** this environment reports `streamlit 1.55.0`. If behavior differs, try upgrading/downgrading Streamlit.

## 🧪 Development notes
- The LLM wrapper functions in `utils.py` return raw strings and `call_llm_json(...)` extracts the first JSON object returned by the model. If models return surrounding text, parsing may fail — tune prompts or add more robust extraction.
- Keep business logic in `utils.py` and UI in `app.py`.

## ✅ Next steps (suggested)
- 📦 Add `requirements.txt` with pinned versions.
- 🧪 Add unit tests for `compute_technicals` and `compute_risk`.
- 🗃️ Add simple caching for Yahoo Finance requests to reduce rate usage during development.

## 📌 License & Disclaimer
- This project is for educational/demo purposes only. Not financial advice. Verify license terms with the project owner before publishing.
