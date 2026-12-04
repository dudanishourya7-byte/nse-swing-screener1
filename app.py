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

STRATEGY_PRESETS = {
    "Breakout Momentum": {
        "desc": (
            "Stocks pushing higher on solid volume with "
            "constructive trend alignment."
        ),
        "Tightened": {
            "Large": {
                "min_rvol": 1.2,
                "require_uptrend": True,
                "min_roe": 8.0,
                "use_rs": False,
                "use_52w_low_rev": False,
                "low_lookback_days": 45,
                "max_above_52w_low": 20.0,
                "use_52w": True,
                "max_below_52w": 16.0,
                "use_ema_dist": False,
                "max_dist_ema20": 12.0,
                "use_close_pos": False,
                "min_close_pos": 0.65,
                "use_turnover": True,
                "min_turnover_cr": 20.0,
                "use_atr": False,
                "max_atr_pct": 6.0,
            },
            "Mid": {
                "min_rvol": 1.25,
                "require_uptrend": True,
                "min_roe": 8.0,
                "use_rs": False,
                "use_52w_low_rev": False,
                "low_lookback_days": 45,
                "max_above_52w_low": 22.0,
                "use_52w": True,
                "max_below_52w": 18.0,
                "use_ema_dist": False,
                "max_dist_ema20": 14.0,
                "use_close_pos": False,
                "min_close_pos": 0.65,
                "use_turnover": True,
                "min_turnover_cr": 10.0,
                "use_atr": False,
                "max_atr_pct": 7.0,
            },
            "Small": {
                "min_rvol": 1.25,
                "require_uptrend": True,
                "min_roe": 6.0,
                "use_rs": False,
                "use_52w_low_rev": False,
                "low_lookback_days": 45,
                "max_above_52w_low": 25.0,
                "use_52w": False,
                "max_below_52w": 22.0,
                "use_ema_dist": False,
                "max_dist_ema20": 15.0,
                "use_close_pos": False,
                "min_close_pos": 0.60,
                "use_turnover": True,
                "min_turnover_cr": 5.0,
                "use_atr": False,
                "max_atr_pct": 8.0,
            },
        },
        "Loose": {
            "Large": {
                "min_rvol": 0.9,
                "require_uptrend": True,
                "min_roe": 0.0,
                "use_rs": False,
                "use_52w_low_rev": False,
                "low_lookback_days": 45,
                "max_above_52w_low": 25.0,
                "use_52w": False,
                "max_below_52w": 25.0,
                "use_ema_dist": False,
                "max_dist_ema20": 18.0,
                "use_close_pos": False,
                "min_close_pos": 0.55,
                "use_turnover": False,
                "min_turnover_cr": 10.0,
                "use_atr": False,
                "max_atr_pct": 8.0,
            },
            "Mid": {
                "min_rvol": 0.95,
                "require_uptrend": True,
                "min_roe": 0.0,
                "use_rs": False,
                "use_52w_low_rev": False,
                "low_lookback_days": 45,
                "max_above_52w_low": 28.0,
                "use_52w": False,
                "max_below_52w": 28.0,
                "use_ema_dist": False,
                "max_dist_ema20": 20.0,
                "use_close_pos": False,
                "min_close_pos": 0.55,
                "use_turnover": False,
                "min_turnover_cr": 5.0,
                "use_atr": False,
                "max_atr_pct": 9.0,
            },
            "Small": {
                "min_rvol": 1.0,
                "require_uptrend": True,
                "min_roe": 0.0,
                "use_rs": False,
                "use_52w_low_rev": False,
                "low_lookback_days": 45,
                "max_above_52w_low": 30.0,
                "use_52w": False,
                "max_below_52w": 30.0,
                "use_ema_dist": False,
                "max_dist_ema20": 20.0,
                "use_close_pos": False,
                "min_close_pos": 0.50,
                "use_turnover": False,
                "min_turnover_cr": 2.0,
                "use_atr": False,
                "max_atr_pct": 10.0,
            },
        },
    },
    "52W Low Bottom Reversal": {
        "desc": (
            "Weekly-investing bases: tested near 52-week low and "
            "turning upward above a rising 20 EMA."
        ),
        "Tightened": {
            "Large": {
                "min_rvol": 1.0,
                "require_uptrend": False,
                "min_roe": 8.0,
                "use_rs": False,
                "use_52w_low_rev": True,
                "low_lookback_days": 50,
                "max_above_52w_low": 18.0,
                "use_52w": False,
                "max_below_52w": 30.0,
                "use_ema_dist": False,
                "max_dist_ema20": 10.0,
                "use_close_pos": False,
                "min_close_pos": 0.60,
                "use_turnover": True,
                "min_turnover_cr": 15.0,
                "use_atr": False,
                "max_atr_pct": 7.0,
            },
            "Mid": {
                "min_rvol": 1.05,
                "require_uptrend": False,
                "min_roe": 8.0,
                "use_rs": False,
                "use_52w_low_rev": True,
                "low_lookback_days": 50,
                "max_above_52w_low": 20.0,
                "use_52w": False,
                "max_below_52w": 32.0,
                "use_ema_dist": False,
                "max_dist_ema20": 12.0,
                "use_close_pos": False,
                "min_close_pos": 0.60,
                "use_turnover": True,
                "min_turnover_cr": 8.0,
                "use_atr": False,
                "max_atr_pct": 8.0,
            },
            "Small": {
                "min_rvol": 1.1,
                "require_uptrend": False,
                "min_roe": 5.0,
                "use_rs": False,
                "use_52w_low_rev": True,
                "low_lookback_days": 55,
                "max_above_52w_low": 22.0,
                "use_52w": False,
                "max_below_52w": 35.0,
                "use_ema_dist": False,
                "max_dist_ema20": 14.0,
                "use_close_pos": False,
                "min_close_pos": 0.55,
                "use_turnover": True,
                "min_turnover_cr": 3.0,
                "use_atr": False,
                "max_atr_pct": 9.0,
            },
        },
        "Loose": {
            "Large": {
                "min_rvol": 0.75,
                "require_uptrend": False,
                "min_roe": 0.0,
                "use_rs": False,
                "use_52w_low_rev": True,
                "low_lookback_days": 60,
                "max_above_52w_low": 28.0,
                "use_52w": False,
                "max_below_52w": 35.0,
                "use_ema_dist": False,
                "max_dist_ema20": 16.0,
                "use_close_pos": False,
                "min_close_pos": 0.50,
                "use_turnover": False,
                "min_turnover_cr": 5.0,
                "use_atr": False,
                "max_atr_pct": 9.0,
            },
            "Mid": {
                "min_rvol": 0.8,
                "require_uptrend": False,
                "min_roe": 0.0,
                "use_rs": False,
                "use_52w_low_rev": True,
                "low_lookback_days": 60,
                "max_above_52w_low": 30.0,
                "use_52w": False,
                "max_below_52w": 35.0,
                "use_ema_dist": False,
                "max_dist_ema20": 18.0,
                "use_close_pos": False,
                "min_close_pos": 0.50,
                "use_turnover": False,
                "min_turnover_cr": 3.0,
                "use_atr": False,
                "max_atr_pct": 10.0,
            },
            "Small": {
                "min_rvol": 0.85,
                "require_uptrend": False,
                "min_roe": 0.0,
                "use_rs": False,
                "use_52w_low_rev": True,
                "low_lookback_days": 60,
                "max_above_52w_low": 30.0,
                "use_52w": False,
                "max_below_52w": 35.0,
                "use_ema_dist": False,
                "max_dist_ema20": 20.0,
                "use_close_pos": False,
                "min_close_pos": 0.50,
                "use_turnover": False,
                "min_turnover_cr": 1.0,
                "use_atr": False,
                "max_atr_pct": 10.0,
            },
        },
    },
    "Value Pullback to 20 EMA": {
        "desc": (
            "Uptrending stocks cooling off near their 20-day moving "
            "average without heavy selling."
        ),
        "Tightened": {
            "Large": {
                "min_rvol": 0.65,
                "require_uptrend": True,
                "min_roe": 8.0,
                "use_rs": False,
                "use_52w_low_rev": False,
                "low_lookback_days": 45,
                "max_above_52w_low": 22.0,
                "use_52w": False,
                "max_below_52w": 20.0,
                "use_ema_dist": True,
                "max_dist_ema20": 7.0,
                "use_close_pos": False,
                "min_close_pos": 0.55,
                "use_turnover": True,
                "min_turnover_cr": 20.0,
                "use_atr": False,
                "max_atr_pct": 5.5,
            },
            "Mid": {
                "min_rvol": 0.7,
                "require_uptrend": True,
                "min_roe": 8.0,
                "use_rs": False,
                "use_52w_low_rev": False,
                "low_lookback_days": 45,
                "max_above_52w_low": 24.0,
                "use_52w": False,
                "max_below_52w": 22.0,
                "use_ema_dist": True,
                "max_dist_ema20": 8.0,
                "use_close_pos": False,
                "min_close_pos": 0.55,
                "use_turnover": True,
                "min_turnover_cr": 10.0,
                "use_atr": False,
                "max_atr_pct": 6.5,
            },
            "Small": {
                "min_rvol": 0.75,
                "require_uptrend": True,
                "min_roe": 6.0,
                "use_rs": False,
                "use_52w_low_rev": False,
                "low_lookback_days": 45,
                "max_above_52w_low": 25.0,
                "use_52w": False,
                "max_below_52w": 25.0,
                "use_ema_dist": True,
                "max_dist_ema20": 9.0,
                "use_close_pos": False,
                "min_close_pos": 0.55,
                "use_turnover": True,
                "min_turnover_cr": 4.0,
                "use_atr": False,
                "max_atr_pct": 7.5,
            },
        },
        "Loose": {
            "Large": {
                "min_rvol": 0.5,
                "require_uptrend": True,
                "min_roe": 0.0,
                "use_rs": False,
                "use_52w_low_rev": False,
                "low_lookback_days": 45,
                "max_above_52w_low": 28.0,
                "use_52w": False,
                "max_below_52w": 28.0,
                "use_ema_dist": True,
                "max_dist_ema20": 11.0,
                "use_close_pos": False,
                "min_close_pos": 0.50,
                "use_turnover": False,
                "min_turnover_cr": 10.0,
                "use_atr": False,
                "max_atr_pct": 7.5,
            },
            "Mid": {
                "min_rvol": 0.5,
                "require_uptrend": True,
                "min_roe": 0.0,
                "use_rs": False,
                "use_52w_low_rev": False,
                "low_lookback_days": 45,
                "max_above_52w_low": 30.0,
                "use_52w": False,
                "max_below_52w": 30.0,
                "use_ema_dist": True,
                "max_dist_ema20": 12.0,
                "use_close_pos": False,
                "min_close_pos": 0.50,
                "use_turnover": False,
                "min_turnover_cr": 5.0,
                "use_atr": False,
                "max_atr_pct": 8.5,
            },
            "Small": {
                "min_rvol": 0.5,
                "require_uptrend": True,
                "min_roe": 0.0,
                "use_rs": False,
                "use_52w_low_rev": False,
                "low_lookback_days": 45,
                "max_above_52w_low": 30.0,
                "use_52w": False,
                "max_below_52w": 35.0,
                "use_ema_dist": True,
                "max_dist_ema20": 14.0,
                "use_close_pos": False,
                "min_close_pos": 0.50,
                "use_turnover": False,
                "min_turnover_cr": 2.0,
                "use_atr": False,
                "max_atr_pct": 9.5,
            },
        },
    },
}

DEFAULT_MANUAL = {
    "min_rvol": 1.0,
    "require_uptrend": True,
    "min_roe": 8.0,
    "use_rs": False,
    "use_52w_low_rev": False,
    "low_lookback_days": 45,
    "max_above_52w_low": 20.0,
    "use_52w": False,
    "max_below_52w": 18.0,
    "use_ema_dist": False,
    "max_dist_ema20": 10.0,
    "use_close_pos": False,
    "min_close_pos": 0.65,
    "use_turnover": False,
    "min_turnover_cr": 10.0,
    "use_atr": False,
    "max_atr_pct": 7.0,
}

st.markdown(
    """
    <style>
      @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@500;600&family=Space+Grotesk:wght@500;600;700&display=swap');
      html, body, [class*="css"] { font-family: 'Space Grotesk', sans-serif; }
      div[data-testid="stMetricValue"] { font-family: 'IBM Plex Mono', monospace; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("NSE Swing & Bottom-Reversal Desk")
st.caption(
    "Nifty 50 • Midcap 150 • Smallcap 150 • Smallcap 100 | "
    "20D NIFTY 50 RS | 52W Low Reversal | 1Y Retest"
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

  smallcap_mask = df_u["bucket"] == "Smallcap Pool"
  smallcap_indices = df_u.index[smallcap_mask].tolist()

  for idx in smallcap_indices[:150]:
    df_u.at[idx, "bucket"] = "Smallcap 150 (1-150)"
  for idx in smallcap_indices[150:]:
    df_u.at[idx, "bucket"] = "Smallcap 100 (151-250)"

  df_u["roe_fallback"] = pd.to_numeric(
      df_u.get("roe_fallback", 0), errors="coerce"
  ).fillna(0.0)
  return df_u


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

# Sidebar controls
st.sidebar.header("1. Bucket & Strategy")

available_buckets = [
    b for b in BUCKET_ORDER if b in universe_df["bucket"].unique()
]
extra_buckets = [
    b for b in universe_df["bucket"].unique() if b not in BUCKET_ORDER
]
all_buckets = available_buckets + extra_buckets

selected_bucket = st.sidebar.radio("Stock Bucket", options=all_buckets, index=0)
st.sidebar.caption("Scans one cap group per run for quick mobile speed.")

bucket_df = universe_df[universe_df["bucket"] == selected_bucket].copy()
tier = cap_tier(selected_bucket)

strategy_choices = list(STRATEGY_PRESETS.keys()) + ["Manual Custom"]
selected_strategy = st.sidebar.selectbox(
    "Strategy Preset", options=strategy_choices, index=0
)
st.sidebar.caption("Combined setup rules or Manual Custom.")

if selected_strategy in STRATEGY_PRESETS:
  strictness = st.sidebar.radio(
      "Preset Strictness",
      options=["Tightened", "Loose"],
      horizontal=True,
      index=0,
  )
  st.sidebar.caption("Tightened = cleaner setups; Loose = wider net.")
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
    f"Scan {selected_bucket} ({len(bucket_df)})",
    type="primary",
    use_container_width=True,
)

f = st.session_state.filters
st.sidebar.header("2. Filters & Meanings")

min_rvol = st.sidebar.slider(
    "Volume vs. Normal (x)", 0.5, 3.0, float(f["min_rvol"]), 0.05
)
st.sidebar.caption("Today volume ÷ 20D avg; >1.0x shows higher activity.")

require_uptrend = st.sidebar.checkbox(
    "Above 20 & 50 Day Trends", value=bool(f["require_uptrend"])
)
st.sidebar.caption("Close above both 20-day and 50-day moving averages.")

min_roe = st.sidebar.slider(
    "Minimum Profit ROE (%)", 0.0, 35.0, float(f["min_roe"]), 1.0
)
st.sidebar.caption("Return on Equity floor (uses CSV fallback if needed).")

use_rs = st.sidebar.checkbox("Beat NIFTY 50 (20D)", value=bool(f["use_rs"]))
st.sidebar.caption("Stock 20D return higher than NIFTY 50 20D return.")

use_52w_low_rev = st.sidebar.checkbox(
    "52-Week Low Bottom Reversal", value=bool(f["use_52w_low_rev"])
)
st.sidebar.caption("Tested near 52W low and rising above 20 EMA.")

low_lookback_days = st.sidebar.slider(
    "Low-Test Lookback (Days)",
    15,
    60,
    int(f["low_lookback_days"]),
    5,
    disabled=not use_52w_low_rev,
)
st.sidebar.caption("Days checked for a touch within 3% of 52W low.")

max_above_52w_low = st.sidebar.slider(
    "Max Bounce Off 52W Low (%)",
    3.0,
    30.0,
    float(f["max_above_52w_low"]),
    1.0,
    disabled=not use_52w_low_rev,
)
st.sidebar.caption("Caps how far price rose above the 52-week low.")

use_52w = st.sidebar.checkbox("Near 52-Week High", value=bool(f["use_52w"]))
st.sidebar.caption("Keeps stocks trading closer to their 1-year high.")

max_below_52w = st.sidebar.slider(
    "Max % Below 52W High",
    2.0,
    35.0,
    float(f["max_below_52w"]),
    1.0,
    disabled=not use_52w,
)
st.sidebar.caption("Excludes stocks pulled back further than this %.")

use_ema_dist = st.sidebar.checkbox(
    "Cap Stretch Above 20D Trend", value=bool(f["use_ema_dist"])
)
st.sidebar.caption("Avoids chasing price stretched far above 20 EMA.")

max_dist_ema20 = st.sidebar.slider(
    "Max % Above 20D Trend",
    2.0,
    20.0,
    float(f["max_dist_ema20"]),
    1.0,
    disabled=not use_ema_dist,
)
st.sidebar.caption(
