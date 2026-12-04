import numpy as np
import pandas as pd
import streamlit as st
import yfinance as yf

st.set_page_config(
    page_title="NSE Swing & Reversal Desk",
    page_icon="📊",
    layout="wide",
)

BUCKET_ORDER = [
    "Nifty 50",
    "Midcap 150",
    "Smallcap 150 (1-150)",
    "Smallcap 100 (151-250)",
]


# ------------------------------------------------------------------
# Presets (same values as before, written compactly)
# ------------------------------------------------------------------
def mk(rvol, up, roe, rev, lb, above, u52, below, ema, dist, mcp, tov, tcr, atr):
    return {
        "min_rvol": rvol,
        "require_uptrend": up,
        "min_roe": roe,
        "use_rs": False,
        "use_52w_low_rev": rev,
        "low_lookback_days": lb,
        "max_above_52w_low": above,
        "use_52w": u52,
        "max_below_52w": below,
        "use_ema_dist": ema,
        "max_dist_ema20": dist,
        "use_close_pos": False,
        "min_close_pos": mcp,
        "use_turnover": tov,
        "min_turnover_cr": tcr,
        "use_atr": False,
        "max_atr_pct": atr,
    }


T, F = True, False

STRATEGY_PRESETS = {
    "Breakout Momentum": {
        "desc": (
            "Stocks pushing higher on solid volume and firm closes with"
            " constructive trend alignment."
        ),
        "Tightened": {
            "Large": mk(1.2, T, 8, F, 45, 20, T, 16, F, 12, 0.65, T, 20, 6.0),
            "Mid": mk(1.25, T, 8, F, 45, 22, T, 18, F, 14, 0.65, T, 10, 7.0),
            "Small": mk(1.25, T, 6, F, 45, 25, F, 22, F, 15, 0.60, T, 5, 8.0),
        },
        "Loose": {
            "Large": mk(0.9, T, 0, F, 45, 25, F, 25, F, 18, 0.55, F, 10, 8.0),
            "Mid": mk(0.95, T, 0, F, 45, 28, F, 28, F, 20, 0.55, F, 5, 9.0),
            "Small": mk(1.0, T, 0, F, 45, 30, F, 30, F, 20, 0.50, F, 2, 10.0),
        },
    },
    "52W Low Bottom Reversal": {
        "desc": (
            "Weekly-investing bases: stocks that tested near their 52-week low"
            " and are turning upward above a rising 20 EMA."
        ),
        "Tightened": {
            "Large": mk(1.0, F, 8, T, 50, 18, F, 30, F, 10, 0.60, T, 15, 7.0),
            "Mid": mk(1.05, F, 8, T, 50, 20, F, 32, F, 12, 0.60, T, 8, 8.0),
            "Small": mk(1.1, F, 5, T, 55, 22, F, 35, F, 14, 0.55, T, 3, 9.0),
        },
        "Loose": {
            "Large": mk(0.75, F, 0, T, 60, 28, F, 35, F, 16, 0.50, F, 5, 9.0),
            "Mid": mk(0.8, F, 0, T, 60, 30, F, 35, F, 18, 0.50, F, 3, 10.0),
            "Small": mk(0.85, F, 0, T, 60, 30, F, 35, F, 20, 0.50, F, 1, 10.0),
        },
    },
    "Value Pullback to 20 EMA": {
        "desc": (
            "Uptrending stocks cooling off near their 20-day moving average"
            " without heavy selling pressure."
        ),
        "Tightened": {
            "Large": mk(0.65, T, 8, F, 45, 22, F, 20, T, 7, 0.55, T, 20, 5.5),
            "Mid": mk(0.7, T, 8, F, 45, 24, F, 22, T, 8, 0.55, T, 10, 6.5),
            "Small": mk(0.75, T, 6, F, 45, 25, F, 25, T, 9, 0.55, T, 4, 7.5),
        },
        "Loose": {
            "Large": mk(0.5, T, 0, F, 45, 28, F, 28, T, 11, 0.50, F, 10, 7.5),
            "Mid": mk(0.5, T, 0, F, 45, 30, F, 30, T, 12, 0.50, F, 5, 8.5),
            "Small": mk(0.5, T, 0, F, 45, 30, F, 35, T, 14, 0.50, F, 2, 9.5),
        },
    },
}

DEFAULT_MANUAL = mk(1.0, T, 8, F, 45, 20, F, 18, F, 10, 0.65, F, 10, 7.0)

# ------------------------------------------------------------------
# Styling and header
# ------------------------------------------------------------------
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@500;600&family=Space+Grotesk:wght@500;600;700&display=swap');
html, body, [class*="css"] { font-family: 'Space Grotesk', sans-serif; }
div[data-testid="stMetricValue"] { font-family: 'IBM Plex Mono', monospace; font-size: 1.25rem; }
.terminal-header {
  background: linear-gradient(135deg, rgba(15, 23, 42, 0.96), rgba(30, 41, 59, 0.92));
  border: 1px solid rgba(56, 189, 248, 0.35);
  border-left: 5px solid #38bdf8;
  border-radius: 10px;
  padding: 1rem 1.25rem;
  margin-bottom: 1rem;
}
.terminal-title { font-size: 1.45rem; font-weight: 700; color: #f8fafc; margin: 0 0 0.25rem 0; letter-spacing: -0.02em; }
.terminal-sub { font-size: 0.88rem; color: #cbd5e1; margin: 0; }
.f-hint { font-size: 0.76rem; color: #94a3b8; margin-top: -0.25rem; margin-bottom: 0.55rem; line-height: 1.25; }
.info-panel {
  background-color: rgba(148, 163, 184, 0.08);
  border-left: 3px solid #38bdf8;
  border-radius: 6px;
  padding: 0.85rem 1rem;
  margin-bottom: 0.8rem;
  font-size: 0.92rem;
  line-height: 1.45;
}
</style>
""",
    unsafe_allow_html=True,
)

st.markdown(
    """
<div class="terminal-header">
  <div class="terminal-title">NSE SWING &amp; BOTTOM-REVERSAL TERMINAL</div>
  <div class="terminal-sub">Nifty 50 • Midcap 150 • Smallcap 150 • Smallcap 100 • 20D NIFTY 50 Relative Strength • 52W Low Reversals</div>
</div>
""",
    unsafe_allow_html=True,
)


# ------------------------------------------------------------------
# Helpers
# ------------------------------------------------------------------
def hint(text: str):
    """Sidebar hint. Always pass the text as ONE line, never split the quotes."""
    st.sidebar.markdown(
        f'<div class="f-hint">{text}</div>',
        unsafe_allow_html=True,
    )


def cap_tier(bucket_name: str) -> str:
    if bucket_name == "Nifty 50":
        return "Large"
    if bucket_name == "Midcap 150":
        return "Mid"
    return "Small"


@st.cache_data(ttl=300)
def load_universe(csv_path: str = "nse_universe.csv") -> pd.DataFrame:
    df_u = pd.read_csv(csv_path)
    df_u["symbol"] = df_u["symbol"].astype(str).str.strip().str.upper()
    df_u["symbol"] = df_u["symbol"].apply(
        lambda s: s if s.endswith(".NS") else f"{s}.NS"
    )
    df_u["category"] = df_u["category"].astype(str).str.strip()

    normalize_map = {
        "NIFTY 50": "Nifty 50",
        "MIDCAP": "Midcap 150",
        "MID CAP": "Midcap 150",
        "NIFTY MIDCAP 150": "Midcap 150",
        "SMALLCAP": "Smallcap Pool",
        "SMALL CAP": "Smallcap Pool",
        "GROWING SMALL CAP": "Smallcap Pool",
        "MULTIBAGGER": "Smallcap Pool",
        "NIFTY SMALLCAP 250": "Smallcap Pool",
        "SMALLCAP 150": "Smallcap 150 (1-150)",
        "SMALLCAP 150 (1-150)": "Smallcap 150 (1-150)",
        "SMALLCAP 100": "Smallcap 100 (151-250)",
        "SMALLCAP 100 (151-250)": "Smallcap 100 (151-250)",
    }
    df_u["bucket"] = df_u["category"].apply(
        lambda c: normalize_map.get(c.upper(), c)
    )

    smallcap_indices = df_u.index[df_u["bucket"] == "Smallcap Pool"].tolist()
    for idx in smallcap_indices[:150]:
        df_u.at[idx, "bucket"] = "Smallcap 150 (1-150)"
    for idx in smallcap_indices[150:]:
        df_u.at[idx, "bucket"] = "Smallcap 100 (151-250)"

    df_u["roe_fallback"] = pd.to_numeric(
        df_u.get("roe_fallback", 0), errors="coerce"
    ).fillna(0.0)
    return df_u


@st.cache_data(ttl=900, show_spinner=False)
def download_prices(symbols: tuple) -> dict:
    """Download 1y daily data in chunks. Returns {symbol: DataFrame}."""
    out = {}
    syms = list(symbols)
    for i in range(0, len(syms), 40):
        chunk = syms[i : i + 40]
        try:
            data = yf.download(
                chunk,
                period="1y",
                interval="1d",
                group_by="ticker",
                auto_adjust=True,
                progress=False,
                threads=True,
            )
        except Exception:
            continue
        if data is None or data.empty:
            continue
        if isinstance(data.columns, pd.MultiIndex):
            level0 = data.columns.get_level_values(0)
            for s in chunk:
                if s in level0:
                    d = data[s].dropna(subset=["Close"])
                    if len(d) > 0:
                        out[s] = d
        else:
            d = data.dropna(subset=["Close"])
            if len(d) > 0 and len(chunk) == 1:
                out[chunk[0]] = d
    return out


@st.cache_data(ttl=900, show_spinner=False)
def nifty_20d_return() -> float:
    try:
        n = yf.download(
            "^NSEI", period="3mo", interval="1d", auto_adjust=True, progress=False
        )
        close = n["Close"]
        if isinstance(close, pd.DataFrame):
            close = close.iloc[:, 0]
        close = close.dropna()
        return float(close.iloc[-1] / close.iloc[-21] - 1) * 100
    except Exception:
        return 0.0


def analyze(sym: str, d: pd.DataFrame, roe: float, bench_ret: float):
    if len(d) < 60:
        return None
    close, high, low, vol = d["Close"], d["High"], d["Low"], d["Volume"]

    ema20 = close.ewm(span=20, adjust=False).mean()
    ema50 = close.ewm(span=50, adjust=False).mean()

    last = float(close.iloc[-1])
    avg_vol20 = float(vol.iloc[-21:-1].mean())
    rvol = float(vol.iloc[-1]) / avg_vol20 if avg_vol20 > 0 else 0.0

    low_52 = float(low.min())
    high_52 = float(high.max())
    low_pos = int(np.argmin(low.values))
    days_since_low = len(low) - 1 - low_pos

    pct_above_low = (last / low_52 - 1) * 100 if low_52 > 0 else 999.0
    pct_below_high = (1 - last / high_52) * 100 if high_52 > 0 else 999.0
    dist_ema20 = (last / float(ema20.iloc[-1]) - 1) * 100

    rng = float(high.iloc[-1] - low.iloc[-1])
    close_pos = (last - float(low.iloc[-1])) / rng if rng > 0 else 0.5

    tr = pd.concat(
        [high - low, (high - close.shift()).abs(), (low - close.shift()).abs()],
        axis=1,
    ).max(axis=1)
    atr_pct = float(tr.rolling(14).mean().iloc[-1]) / last * 100

    turnover_cr = last * avg_vol20 / 1e7
    ret20 = (last / float(close.iloc[-21]) - 1) * 100
    rs20 = ret20 - bench_ret

    return {
        "Symbol": sym.replace(".NS", ""),
        "Close": round(last, 2),
        "RVOL (x)": round(rvol, 2),
        "20D Ret %": round(ret20, 1),
        "RS vs Nifty %": round(rs20, 1),
        "% Above 52W Low": round(pct_above_low, 1),
        "% Below 52W High": round(pct_below_high, 1),
        "Dist EMA20 %": round(dist_ema20, 1),
        "Close Pos": round(close_pos, 2),
        "ATR %": round(atr_pct, 1),
        "Turnover (Cr)": round(turnover_cr, 1),
        "ROE %": round(roe, 1),
        "_uptrend": bool(
            last > float(ema20.iloc[-1]) and float(ema20.iloc[-1]) > float(ema50.iloc[-1])
        ),
        "_turning_up": bool(
            last > float(ema20.iloc[-1])
            and float(ema20.iloc[-1]) > float(ema20.iloc[-6])
        ),
        "_days_since_low": days_since_low,
    }


def passes(r: dict, p: dict) -> bool:
    if r["RVOL (x)"] < p["min_rvol"]:
        return False
    if p["require_uptrend"] and not r["_uptrend"]:
        return False
    if r["ROE %"] < p["min_roe"]:
        return False
    if p["use_rs"] and r["RS vs Nifty %"] <= 0:
        return False
    if p["use_52w_low_rev"]:
        if r["% Above 52W Low"] > p["max_above_52w_low"]:
            return False
        if r["_days_since_low"] > p["low_lookback_days"]:
            return False
        if not r["_turning_up"]:
            return False
    if p["use_52w"] and r["% Below 52W High"] > p["max_below_52w"]:
        return False
    if p["use_ema_dist"] and abs(r["Dist EMA20 %"]) > p["max_dist_ema20"]:
        return False
    if p["use_close_pos"] and r["Close Pos"] < p["min_close_pos"]:
        return False
    if p["use_turnover"] and r["Turnover (Cr)"] < p["min_turnover_cr"]:
        return False
    if p["use_atr"] and r["ATR %"] > p["max_atr_pct"]:
        return False
    return True


# ------------------------------------------------------------------
# Load data and session state
# ------------------------------------------------------------------
try:
    universe_df = load_universe()
except Exception as e:
    st.error(f"Could not load nse_universe.csv: {e}")
    st.stop()

if "filters" not in st.session_state:
    st.session_state.filters = dict(DEFAULT_MANUAL)
if "applied_key" not in st.session_state:
    st.session_state.applied_key = None
if "scan_output" not in st.session_state:
    st.session_state.scan_output = None

# ------------------------------------------------------------------
# Sidebar controls
# ------------------------------------------------------------------
st.sidebar.markdown("## Screener Controls")

available_buckets = [b for b in BUCKET_ORDER if b in universe_df["bucket"].unique()]
extra_buckets = [b for b in universe_df["bucket"].unique() if b not in BUCKET_ORDER]
all_buckets = available_buckets + extra_buckets

selected_bucket = st.sidebar.radio("1. Stock Bucket", options=all_buckets, index=0)
hint("Scans one market-cap group per run for quick mobile loading.")

bucket_df = universe_df[universe_df["bucket"] == selected_bucket].copy()
tier = cap_tier(selected_bucket)

strategy_choices = list(STRATEGY_PRESETS.keys()) + ["Manual Custom"]
selected_strategy = st.sidebar.selectbox(
    "2. Strategy Preset", options=strategy_choices, index=0
)
hint("Combined filter setup or Manual Custom mode.")

if selected_strategy in STRATEGY_PRESETS:
    strictness = st.sidebar.radio(
        "3. Preset Strictness",
        options=["Tightened", "Loose"],
        horizontal=True,
        index=0,
    )
    hint("Tightened = cleaner setups; Loose = wider net so stocks appear.")
    current_key = (selected_strategy, strictness, tier)
    if st.session_state.applied_key != current_key:
        st.session_state.filters = dict(
            STRATEGY_PRESETS[selected_strategy][strictness][tier]
        )
        st.session_state.applied_key = current_key
    st.sidebar.info(STRATEGY_PRESETS[selected_strategy]["desc"])
else:
    st.session_state.applied_key = None

top_scan_clicked = st.sidebar.button(
    f"▶ Scan {selected_bucket} ({len(bucket_df)})",
    type="primary",
    use_container_width=True,
)

f = st.session_state.filters
st.sidebar.divider()
st.sidebar.markdown("### Individual Filters")

min_rvol = st.sidebar.slider(
    "Volume vs. Normal (x)", 0.5, 3.0, float(f["min_rvol"]), 0.05
)
hint("Latest volume ÷ 20-day average; above 1.0x signals higher activity.")

require_uptrend = st.sidebar.checkbox(
    "Require uptrend (Close > EMA20 > EMA50)", value=bool(f["require_uptrend"])
)
hint("Price above the 20-day average, and the 20-day above the 50-day.")

min_roe = st.sidebar.slider("Min ROE (%)", 0.0, 30.0, float(f["min_roe"]), 0.5)
hint("Return on equity from your CSV column roe_fallback. Higher = more profitable.")

use_rs = st.sidebar.checkbox(
    "Beat Nifty 50 over 20 days", value=bool(f["use_rs"])
)
hint("Keeps stocks whose 20-day return is better than Nifty 50.")

use_52w_low_rev = st.sidebar.checkbox(
    "52W low reversal", value=bool(f["use_52w_low_rev"])
)
low_lookback_days = st.sidebar.slider(
    "52W low made within last (days)", 10, 120, int(f["low_lookback_days"]), 5
)
max_above_52w_low = st.sidebar.slider(
    "Max % above 52W low", 5.0, 60.0, float(f["max_above_52w_low"]), 1.0
)
hint("Stock hit its yearly low recently, is still close to it, and is turning up.")

use_52w = st.sidebar.checkbox("Near 52W high", value=bool(f["use_52w"]))
max_below_52w = st.sidebar.slider(
    "Max % below 52W high", 2.0, 60.0, float(f["max_below_52w"]), 1.0
)
hint("Keeps stocks trading close to their yearly high.")

use_ema_dist = st.sidebar.checkbox(
    "Near 20 EMA (pullback)", value=bool(f["use_ema_dist"])
)
max_dist_ema20 = st.sidebar.slider(
    "Max distance from EMA20 (%)", 1.0, 30.0, float(f["max_dist_ema20"]), 0.5
)
hint("How far price may be from its 20-day average.")

use_close_pos = st.sidebar.checkbox(
    "Strong close in day range", value=bool(f["use_close_pos"])
)
min_close_pos = st.sidebar.slider(
    "Min close position (0 = low, 1 = high)", 0.0, 1.0, float(f["min_close_pos"]), 0.05
)
hint("Where today's close sits between the day's low and high.")

use_turnover = st.sidebar.checkbox("Liquidity filter", value=bool(f["use_turnover"]))
min_turnover_cr = st.sidebar.slider(
    "Min daily turnover (₹ Cr)", 0.5, 100.0, float(f["min_turnover_cr"]), 0.5
)
hint("Average daily traded value. Avoids stocks that are hard to buy or sell.")

use_atr = st.sidebar.checkbox("Limit volatility (ATR)", value=bool(f["use_atr"]))
max_atr_pct = st.sidebar.slider(
    "Max ATR (% of price)", 1.0, 15.0, float(f["max_atr_pct"]), 0.5
)
hint("Average daily swing as a percent of price. Lower = calmer stock.")

active_filters = {
    "min_rvol": min_rvol,
    "require_uptrend": require_uptrend,
    "min_roe": min_roe,
    "use_rs": use_rs,
    "use_52w_low_rev": use_52w_low_rev,
    "low_lookback_days": low_lookback_days,
    "max_above_52w_low": max_above_52w_low,
    "use_52w": use_52w,
    "max_below_52w": max_below_52w,
    "use_ema_dist": use_ema_dist,
    "max_dist_ema20": max_dist_ema20,
    "use_close_pos": use_close_pos,
    "min_close_pos": min_close_pos,
    "use_turnover": use_turnover,
    "min_turnover_cr": min_turnover_cr,
    "use_atr": use_atr,
    "max_atr_pct": max_atr_pct,
}

side_scan_clicked = st.sidebar.button(
    f"▶ Scan {selected_bucket}", key="scan_bottom", use_container_width=True
)

# ------------------------------------------------------------------
# Scan
# ------------------------------------------------------------------
if top_scan_clicked or side_scan_clicked:
    symbols = tuple(bucket_df["symbol"].tolist())
    roe_map = dict(zip(bucket_df["symbol"], bucket_df["roe_fallback"]))
    name_map = (
        dict(zip(bucket_df["symbol"], bucket_df["name"]))
        if "name" in bucket_df.columns
        else {}
    )

    with st.spinner(f"Downloading prices for {len(symbols)} stocks..."):
        prices = download_prices(symbols)
        bench = nifty_20d_return()

    rows = []
    for sym in symbols:
        d = prices.get(sym)
        if d is None:
            continue
        try:
            r = analyze(sym, d, roe_map.get(sym, 0.0), bench)
        except Exception:
            r = None
        if r is not None and passes(r, active_filters):
            if sym in name_map:
                r["Name"] = name_map[sym]
            rows.append(r)

    st.session_state.scan_output = {
        "bucket": selected_bucket,
        "strategy": selected_strategy,
        "scanned": len(symbols),
        "loaded": len(prices),
        "rows": rows,
        "nifty_20d": bench,
    }

# ------------------------------------------------------------------
# Results
# ------------------------------------------------------------------
out = st.session_state.scan_output

if out is None:
    st.markdown(
        '<div class="info-panel">Pick a bucket and a strategy in the sidebar, then tap '
        "<b>Scan</b>. Use <b>Loose</b> strictness if no stocks appear.</div>",
        unsafe_allow_html=True,
    )
else:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Scanned", out["scanned"])
    c2.metric("Data loaded", out["loaded"])
    c3.metric("Matches", len(out["rows"]))
    c4.metric("Nifty 20D %", f"{out['nifty_20d']:.1f}")

    st.caption(f"{out['bucket']} • {out['strategy']}")

    if out["rows"]:
        res = pd.DataFrame(out["rows"])
        res = res.drop(columns=[c for c in res.columns if c.startswith("_")])
        first_cols = [c for c in ["Symbol", "Name"] if c in res.columns]
        rest = [c for c in res.columns if c not in first_cols]
        res = res[first_cols + rest].sort_values("RVOL (x)", ascending=False)
        st.dataframe(res, use_container_width=True, hide_index=True)
        st.download_button(
            "Download results (CSV)",
            res.to_csv(index=False).encode("utf-8"),
            file_name="nse_scan_results.csv",
            mime="text/csv",
        )
    else:
        st.warning(
            "No stocks matched. Switch Preset Strictness to Loose or untick some filters."
        )

st.caption("For education only. Not investment advice.")
