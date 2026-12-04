import numpy as np
import pandas as pd
import streamlit as st
import yfinance as yf

st.set_page_config(
    page_title="NSE Market Structure & Swing Desk",
    page_icon="📈",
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
            "Initiative breakouts with strong volume expansion, firm closes,"
            " and outperformance vs. NIFTY 50."
        ),
        "Tightened": {
            "Large": {
                "min_rvol": 1.6,
                "require_uptrend": True,
                "min_roe": 14.0,
                "use_rs": True,
                "use_52w_low_rev": False,
                "low_lookback_days": 45,
                "max_above_52w_low": 15.0,
                "use_52w": True,
                "max_below_52w": 8.0,
                "use_ema_dist": True,
                "max_dist_ema20": 8.0,
                "use_close_pos": True,
                "min_close_pos": 0.75,
                "use_turnover": True,
                "min_turnover_cr": 60.0,
                "use_atr": False,
                "max_atr_pct": 4.5,
            },
            "Mid": {
                "min_rvol": 1.6,
                "require_uptrend": True,
                "min_roe": 14.0,
                "use_rs": True,
                "use_52w_low_rev": False,
                "low_lookback_days": 45,
                "max_above_52w_low": 15.0,
                "use_52w": True,
                "max_below_52w": 10.0,
                "use_ema_dist": True,
                "max_dist_ema20": 9.0,
                "use_close_pos": True,
                "min_close_pos": 0.75,
                "use_turnover": True,
                "min_turnover_cr": 25.0,
                "use_atr": False,
                "max_atr_pct": 5.5,
            },
            "Small": {
                "min_rvol": 1.7,
                "require_uptrend": True,
                "min_roe": 13.0,
                "use_rs": True,
                "use_52w_low_rev": False,
                "low_lookback_days": 45,
                "max_above_52w_low": 15.0,
                "use_52w": True,
                "max_below_52w": 10.0,
                "use_ema_dist": True,
                "max_dist_ema20": 10.0,
                "use_close_pos": True,
                "min_close_pos": 0.75,
                "use_turnover": True,
                "min_turnover_cr": 15.0,
                "use_atr": True,
                "max_atr_pct": 6.0,
            },
        },
        "Loose": {
            "Large": {
                "min_rvol": 1.15,
                "require_uptrend": True,
                "min_roe": 10.0,
                "use_rs": True,
                "use_52w_low_rev": False,
                "low_lookback_days": 45,
                "max_above_52w_low": 18.0,
                "use_52w": True,
                "max_below_52w": 18.0,
                "use_ema_dist": False,
                "max_dist_ema20": 14.0,
                "use_close_pos": False,
                "min_close_pos": 0.60,
                "use_turnover": True,
                "min_turnover_cr": 25.0,
                "use_atr": False,
                "max_atr_pct": 6.0,
            },
            "Mid": {
                "min_rvol": 1.2,
                "require_uptrend": True,
                "min_roe": 10.0,
                "use_rs": True,
                "use_52w_low_rev": False,
                "low_lookback_days": 45,
                "max_above_52w_low": 18.0,
                "use_52w": True,
                "max_below_52w": 20.0,
                "use_ema_dist": False,
                "max_dist_ema20": 15.0,
                "use_close_pos": False,
                "min_close_pos": 0.60,
                "use_turnover": True,
                "min_turnover_cr": 10.0,
                "use_atr": False,
                "max_atr_pct": 7.0,
            },
            "Small": {
                "min_rvol": 1.25,
                "require_uptrend": True,
                "min_roe": 8.0,
                "use_rs": True,
                "use_52w_low_rev": False,
                "low_lookback_days": 45,
                "max_above_52w_low": 20.0,
                "use_52w": False,
                "max_below_52w": 25.0,
                "use_ema_dist": False,
                "max_dist_ema20": 16.0,
                "use_close_pos": False,
                "min_close_pos": 0.60,
                "use_turnover": True,
                "min_turnover_cr": 5.0,
                "use_atr": False,
                "max_atr_pct": 8.0,
            },
        },
    },
    "52W Low Bottom Reversal": {
        "desc": (
            "Weekly-investing bases: tested near 52-week low and reclaiming"
            " price above a rising 20 EMA."
        ),
        "Tightened": {
            "Large": {
                "min_rvol": 1.3,
                "require_uptrend": False,
                "min_roe": 14.0,
                "use_rs": True,
                "use_52w_low_rev": True,
                "low_lookback_days": 45,
                "max_above_52w_low": 12.0,
                "use_52w": False,
                "max_below_52w": 25.0,
                "use_ema_dist": True,
                "max_dist_ema20": 6.0,
                "use_close_pos": True,
                "min_close_pos": 0.70,
                "use_turnover": True,
                "min_turnover_cr": 40.0,
                "use_atr": False,
                "max_atr_pct": 5.0,
            },
            "Mid": {
                "min_rvol": 1.3,
                "require_uptrend": False,
                "min_roe": 13.0,
                "use_rs": True,
                "use_52w_low_rev": True,
                "low_lookback_days": 45,
                "max_above_52w_low": 14.0,
                "use_52w": False,
                "max_below_52w": 25.0,
                "use_ema_dist": True,
                "max_dist_ema20": 7.0,
                "use_close_pos": True,
                "min_close_pos": 0.70,
                "use_turnover": True,
                "min_turnover_cr": 15.0,
                "use_atr": False,
                "max_atr_pct": 6.0,
            },
            "Small": {
                "min_rvol": 1.35,
                "require_uptrend": False,
                "min_roe": 12.0,
                "use_rs": True,
                "use_52w_low_rev": True,
                "low_lookback_days": 45,
                "max_above_52w_low": 15.0,
                "use_52w": False,
                "max_below_52w": 25.0,
                "use_ema_dist": True,
                "max_dist_ema20": 8.0,
                "use_close_pos": True,
                "min_close_pos": 0.65,
                "use_turnover": True,
                "min_turnover_cr": 8.0,
                "use_atr": True,
                "max_atr_pct": 6.5,
            },
        },
        "Loose": {
            "Large": {
                "min_rvol": 0.9,
                "require_uptrend": False,
                "min_roe": 8.0,
                "use_rs": False,
                "use_52w_low_rev": True,
                "low_lookback_days": 60,
                "max_above_52w_low": 22.0,
                "use_52w": False,
                "max_below_52w": 30.0,
                "use_ema_dist": False,
                "max_dist_ema20": 12.0,
                "use_close_pos": False,
                "min_close_pos": 0.55,
                "use_turnover": True,
                "min_turnover_cr": 15.0,
                "use_atr": False,
                "max_atr_pct": 7.0,
            },
            "Mid": {
                "min_rvol": 0.95,
                "require_uptrend": False,
                "min_roe": 8.0,
                "use_rs": False,
                "use_52w_low_rev": True,
                "low_lookback_days": 60,
                "max_above_52w_low": 24.0,
                "use_52w": False,
                "max_below_52w": 30.0,
                "use_ema_dist": False,
                "max_dist_ema20": 14.0,
                "use_close_pos": False,
                "min_close_pos": 0.55,
                "use_turnover": True,
                "min_turnover_cr": 5.0,
                "use_atr": False,
                "max_atr_pct": 8.0,
            },
            "Small": {
                "min_rvol": 1.0,
                "require_uptrend": False,
                "min_roe": 5.0,
                "use_rs": False,
                "use_52w_low_rev": True,
                "low_lookback_days": 60,
                "max_above_52w_low": 28.0,
                "use_52w": False,
                "max_below_52w": 35.0,
                "use_ema_dist": False,
                "max_dist_ema20": 15.0,
                "use_close_pos": False,
                "min_close_pos": 0.55,
                "use_turnover": True,
                "min_turnover_cr": 3.0,
                "use_atr": False,
                "max_atr_pct": 9.0,
            },
        },
    },
    "Value Pullback to 20 EMA": {
        "desc": (
            "Uptrending tickers cooling off into 20 EMA value without"
            " high-volume breakdown."
        ),
        "Tightened": {
            "Large": {
                "min_rvol": 0.7,
                "require_uptrend": True,
                "min_roe": 15.0,
                "use_rs": True,
                "use_52w_low_rev": False,
                "low_lookback_days": 45,
                "max_above_52w_low": 15.0,
                "use_52w": True,
                "max_below_52w": 14.0,
                "use_ema_dist": True,
                "max_dist_ema20": 4.0,
                "use_close_pos": False,
                "min_close_pos": 0.60,
                "use_turnover": True,
                "min_turnover_cr": 50.0,
                "use_atr": True,
                "max_atr_pct": 3.5,
            },
            "Mid": {
                "min_rvol": 0.7,
                "require_uptrend": True,
                "min_roe": 14.0,
                "use_rs": True,
                "use_52w_low_rev": False,
                "low_lookback_days": 45,
                "max_above_52w_low": 16.0,
                "use_52w": True,
                "max_below_52w": 16.0,
                "use_ema_dist": True,
                "max_dist_ema20": 5.0,
                "use_close_pos": False,
                "min_close_pos": 0.60,
                "use_turnover": True,
                "min_turnover_cr": 20.0,
                "use_atr": True,
                "max_atr_pct": 4.5,
            },
            "Small": {
                "min_rvol": 0.75,
                "require_uptrend": True,
                "min_roe": 12.0,
                "use_rs": True,
                "use_52w_low_rev": False,
                "low_lookback_days": 45,
                "max_above_52w_low": 18.0,
                "use_52w": False,
                "max_below_52w": 20.0,
                "use_ema_dist": True,
                "max_dist_ema20": 5.0,
                "use_close_pos": False,
                "min_close_pos": 0.60,
                "use_turnover": True,
                "min_turnover_cr": 10.0,
                "use_atr": True,
                "max_atr_pct": 5.0,
            },
        },
        "Loose": {
            "Large": {
                "min_rvol": 0.5,
                "require_uptrend": True,
                "min_roe": 10.0,
                "use_rs": False,
                "use_52w_low_rev": False,
                "low_lookback_days": 45,
                "max_above_52w_low": 18.0,
                "use_52w": False,
                "max_below_52w": 22.0,
                "use_ema_dist": True,
                "max_dist_ema20": 7.0,
                "use_close_pos": False,
                "min_close_pos": 0.55,
                "use_turnover": True,
                "min_turnover_cr": 20.0,
                "use_atr": False,
                "max_atr_pct": 5.0,
            },
            "Mid": {
                "min_rvol": 0.5,
                "require_uptrend": True,
                "min_roe": 10.0,
                "use_rs": False,
                "use_52w_low_rev": False,
                "low_lookback_days": 45,
                "max_above_52w_low": 20.0,
                "use_52w": False,
                "max_below_52w": 25.0,
                "use_ema_dist": True,
                "max_dist_ema20": 8.0,
                "use_close_pos": False,
                "min_close_pos": 0.55,
                "use_turnover": True,
                "min_turnover_cr": 8.0,
                "use_atr": False,
                "max_atr_pct": 6.0,
            },
            "Small": {
                "min_rvol": 0.5,
                "require_uptrend": True,
                "min_roe": 8.0,
                "use_rs": False,
                "use_52w_low_rev": False,
                "low_lookback_days": 45,
                "max_above_52w_low": 22.0,
                "use_52w": False,
                "max_below_52w": 28.0,
                "use_ema_dist": True,
                "max_dist_ema20": 9.0,
                "use_close_pos": False,
                "min_close_pos": 0.55,
                "use_turnover": True,
                "min_turnover_cr": 4.0,
                "use_atr": False,
                "max_atr_pct": 7.0,
            },
        },
    },
}

DEFAULT_MANUAL = {
    "min_rvol": 1.2,
    "require_uptrend": True,
    "min_roe": 12.0,
    "use_rs": True,
    "use_52w_low_rev": False,
    "low_lookback_days": 45,
    "max_above_52w_low": 15.0,
    "use_52w": False,
    "max_below_52w": 12.0,
    "use_ema_dist": False,
    "max_dist_ema20": 8.0,
    "use_close_pos": False,
    "min_close_pos": 0.70,
    "use_turnover": False,
    "min_turnover_cr": 10.0,
    "use_atr": False,
    "max_atr_pct": 5.0,
}

# Styled trader typography & desk banner
st.markdown(
    """
    <style>
      @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@500;600&family=Space+Grotesk:wght@500;600;700&display=swap');

      html, body, [class*="css"] {
        font-family: 'Space Grotesk', sans-serif;
      }
      div[data-testid="stMetricValue"] {
        font-family: 'IBM Plex Mono', monospace;
        font-size: 1.25rem;
      }
      .desk-banner {
        background: linear-gradient(125deg, rgba(15, 23, 42, 0.96), rgba(30, 41, 59, 0.92));
        border: 1px solid rgba(56, 189, 248, 0.35);
        border-left: 5px solid #38bdf8;
        border-radius: 10px;
        padding: 1rem 1.2rem;
        margin-bottom: 1rem;
      }
      .desk-title {
        font-size: 1.45rem;
        font-weight: 700;
        letter-spacing: -0.02em;
        color: #f8fafc;
        margin: 0 0 0.25rem 0;
      }
      .desk-sub {
        font-size: 0.88rem;
        color: #cbd5e1;
        margin: 0;
      }
      .filter-note {
        font-size: 0.76rem;
        color: #94a3b8;
        margin-top: -0.3rem;
        margin-bottom: 0.55rem;
        line-height: 1.25;
      }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="desk-banner">
      <div class="desk-title">NSE ORDER-FLOW &amp; SWING EXECUTION DESK</div>
      <div class="desk-sub">450-Ticker Universe (Nifty 50 • Midcap 150 • Smallcap 150 • Smallcap 100) • NIFTY 50 Relative Strength • 52W Low Reversals • 1Y Forward Retest</div>
    </div>
    """,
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

# Sidebar Controls
st.sidebar.markdown("## Execution Controls")

available_buckets = [
    b for b in BUCKET_ORDER if b in universe_df["bucket"].unique()
]
extra_buckets = [
    b for b in universe_df["bucket"].unique() if b not in BUCKET_ORDER
]
all_buckets = available_buckets + extra_buckets

selected_bucket = st.sidebar.radio(
    "1. Liquidity Bucket", options=all_buckets, index=0
)
st.sidebar.markdown(
    '<div class="filter-note">Scans one cap group per run so mobile loads stay fast.</div>',
    unsafe_allow_html=True,
)

bucket_df = universe_df[universe_df["bucket"] == selected_bucket].copy()
tier = cap_tier(selected_bucket)

strategy_choices = list(STRATEGY_PRESETS.keys()) + ["Manual Custom"]
selected_strategy = st.sidebar.selectbox(
    "2. Playbook Preset", options=strategy_choices, index=0
)
st.sidebar.markdown(
    '<div class="filter-note">Combined rules for a setup style, or Manual Custom.</div>',
    unsafe_allow_html=True,
)

if selected_strategy in STRATEGY_PRESETS:
  strictness = st.sidebar.radio(
      "3. Filter Strictness",
      options=["Tightened", "Loose"],
      horizontal=True,
      index=0,
  )
  st.sidebar.markdown(
      '<div class="filter-note">Tightened = selective; Loose = wider net so names still appear.</div>',
      unsafe_allow_html=True,
  )
  current_key = (selected_strategy, strictness, tier)
  if st.session_state.applied_key != current_key:
    st.session_state.filters = dict(
        STRATEGY_PRESETS[selected_strategy][strictness][tier]
    )
    st.session_state.applied_key = current_key
  st.sidebar.info(STRATEGY_PRESETS[selected_strategy]["desc"])
else:
  st.session_state.applied_key = None

# Top Scan Button right inside sidebar so you never have to scroll to the bottom
top_scan_clicked = st.sidebar.button(
    f"▶ Scan {selected_bucket} ({len(bucket_df)})",
    type="primary",
    use_container_width=True,
)

f = st.session_state.filters
st.sidebar.divider()
st.sidebar.markdown("### Individual Filters")

min_rvol = st.sidebar.slider(
    "Volume vs. 20D Avg (RVOL)", 0.5, 3.0, float(f["min_rvol"]), 0.05
)
st.sidebar.markdown(
    '<div class="filter-note">Today’s volume ÷ 20-day average; >1.0x shows above-normal flow.</div>',
    unsafe_allow_html=True,
)

require_uptrend = st.sidebar.checkbox(
    "Close Above 20 & 50 EMA", value=bool(f["require_uptrend"])
)
st.sidebar.markdown(
    '<div class="filter-note">Confirms price sits above both short- and medium-term EMAs.</div>',
    unsafe_allow_html=True,
)

min_roe = st.sidebar.slider(
    "Return on Equity Floor (%)", 0.0, 35.0, float(f["min_roe"]), 1.0
)
st.sidebar.markdown(
    '<div class="filter-note">Profitability baseline (uses CSV fallback if missing).</div>',
    unsafe_allow_html=True,
)

use_rs = st.sidebar.checkbox(
    "Outperform NIFTY 50 (20D)", value=bool(f["use_rs"])
)
st.sidebar.markdown(
    '<div class="filter-note">Stock 20-day return exceeds NIFTY 50’s 20-day return.</div>',
    unsafe_allow_html=True,
)

use_52w_low_rev = st.sidebar.checkbox(
    "52-Week Low Bottom Reversal", value=bool(f["use_52w_low_rev"])
)
st.sidebar.markdown(
    '<div class="filter-note">Tested near 52W low and turning up above a rising 20 EMA.</div>',
    unsafe_allow_html=True,
)

low_lookback_days = st.sidebar.slider(
    "Low-Test Lookback (Days)",
    15,
    60,
    int(f["low_lookback_days"]),
    5,
    disabled=not use_52w_low_rev,
)
st.sidebar.markdown(
    '<div class="filter-note">Sessions checked for a touch within 3% of the 52-week low.</div>',
    unsafe_allow_html=True,
)

max_above_52w_low = st.sidebar.slider(
    "Max Bounce Off 52W Low (%)",
    3.0,
    30.0,
    float(f["max_above_52w_low"]),
    1.0,
    disabled=not use_52w_low_rev,
)
st.sidebar.markdown(
    '<div class="filter-note">Caps how far price has climbed above the 52-week low.</div>',
    unsafe_allow_html=True,
)

use_52w = st.sidebar.checkbox("Proximity to 52W High", value=bool(f["use_52w"]))
st.sidebar.markdown(
    '<div class="filter-note">Keeps stocks trading near their 1-year high.</div>',
    unsafe_allow_html=True,
)

max_below_52w = st.sidebar.slider(
    "Max % Below 52W High",
    2.0,
    35.0,
    float(f["max_below_52w"]),
    1.0,
    disabled=not use_52w,
)
st.sidebar.markdown(
    '<div class="filter-note">Excludes names sitting further below 52W high than this %.</div>',
    unsafe_allow_html=True,
)

use_ema_dist = st.sidebar.checkbox(
    "20 EMA Extension Guard", value=bool(f["use_ema_dist"])
)
st.sidebar.markdown(
    '<div class="filter-note">Prevents chasing price stretched too far above 20 EMA.</div>',
    unsafe_allow_html=True,
)

max_dist_ema20 = st.sidebar.slider(
    "Max % Above 20 EMA",
    2.0,
    20.0,
    float(f["max_dist_ema20"]),
    1.0,
    disabled=not use_ema_dist,
)
st.sidebar.markdown(
    '<div class="filter-note">Ceiling on percentage distance above the 20-day EMA.</div>',
    unsafe_allow_html=True,
)

use_close_pos = st.sidebar.checkbox(
    "Close Strength (High-Low %)", value=bool(f["use_close_pos"])
)
st.sidebar.markdown(
    '<div class="filter-note">Checks whether close held near top of day’s range.</div>',
    unsafe_allow_html=True,
)

min_close_pos = st.sidebar.slider(
    "Min Close Location (0.50–0.95)",
    0.50,
    0.95,
    float(f["min_close_pos"]),
    0.05,
    disabled=not use_close_pos,
)
st.sidebar.markdown(
    '<div class="filter-note">0.50 = mid-range; 0.75+ = closed near day highs.</div>',
    unsafe_allow_html=True,
)

use_turnover = st.sidebar.checkbox(
    "Daily Turnover Floor (₹ Cr)", value=bool(f["use_turnover"])
)
st.sidebar.markdown(
    '<div class="filter-note">Filters out thin tickers with low rupee liquidity.</div>',
    unsafe_allow_html=True,
)

min_turnover_cr = st.sidebar.slider(
    "Min Daily Turnover (₹ Cr)",
    1.0,
    100.0,
    float(f["min_turnover_cr"]),
    1.0,
    disabled=not use_turnover,
)
st.sidebar.markdown(
    '<div class="filter-note">Minimum Price × Volume traded (in ₹ Crore).</div>',
    unsafe_allow_html=True,
)

use_atr = st.sidebar.checkbox("Daily Volatility Cap (ATR %)", value=bool(f["use_atr"]))
st.sidebar.markdown(
    '<div class="filter-note">Caps wide daily swings for cleaner stop sizing.</div>',
    unsafe_allow_html=True,
)

max_atr_pct = st.sidebar.slider(
    "Max 14D ATR (%)",
    1.0,
    10.0,
    float(f["max_atr_pct"]),
    0.5,
    disabled=not use_atr,
)
st.sidebar.markdown(
    '<div class="filter-note">14-day Average True Range as % of latest close.</div>',
    unsafe_allow_html=True,
)

st.sidebar.divider()
hold_days = st.sidebar.slider("Historical Retest Hold (Days)", 3, 20, 10)
st.sidebar.markdown(
    '<div class="filter-note">1Y lookback: return N trading days after past signals.</div>',
    unsafe_allow_html=True,
)

bottom_scan_clicked = st.sidebar.button(
    f"▶ Run Scan: {selected_bucket}",
    use_container_width=True,
)

st.session_state.filters = {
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


@st.cache_data(ttl=900)
def fetch_nifty_20d_return() -> float:
  try:
    nifty = yf.download("^NSEI", period="3mo", interval="1d", progress=False)
    if isinstance(nifty.columns, pd.MultiIndex):
      nifty.columns = nifty.columns.get_level_values(0)
    nifty = nifty.dropna(subset=["Close"])
    if len(nifty) > 21:
      return float(
          ((nifty["Close"].iloc[-1] / nifty["Close"].iloc[-21]) - 1) * 100
      )
  except Exception:
    pass
  return 0.0


@st.cache_data(ttl=900)
def scan_single_bucket(
    bucket_name: str,
    symbols: tuple,
    roe_fallbacks: tuple,
    hold_n: int,
    low_window_n: int,
):
  tickers = list(symbols)
  if not tickers:
    return pd.DataFrame(), 0.0

  nifty_20d_ret = fetch_nifty_20d_return()

  hist_data = yf.download(
      tickers,
      period="1y",
      interval="1d",
      group_by="ticker",
      threads=False,
      progress=False,
  )

  results = []
  for sym, roe_fb in zip(tickers, roe_fallbacks):
    try:
      if len(tickers) > 1:
        df = (
            hist_data[sym].dropna().copy()
            if sym in hist_data
            else pd.DataFrame()
        )
      else:
        df = hist_data.dropna().copy()

      if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
      if len(df) < 60:
        continue

      df["EMA20"] = df["Close"].ewm(span=20).mean()
      df["EMA50"] = df["Close"].ewm(span=50).mean()
      df["Vol20"] = df["Volume"].rolling(20).mean()
      df["RVOL"] = df["Volume"] / df["Vol20"]

      prev_close = df["Close"].shift(1)
      tr = pd.concat(
          [
              df["High"] - df["Low"],
              (df["High"] - prev_close).abs(),
              (df["Low"] - prev_close).abs(),
          ],
          axis=1,
      ).max(axis=1)
      df["ATR14"] = tr.rolling(14).mean()

      latest = df.iloc[-1]
      close_px = float(latest["Close"])
      ema20_val = float(latest["EMA20"])
      ema50_val = float(latest["EMA50"])

      uptrend = bool((close_px > ema20_val) and (close_px > ema50_val))
      atr_pct = (
          float((latest["ATR14"] / close_px) * 100) if close_px > 0 else 0.0
      )

      high_52w = float(df["High"].tail(252).max())
      pct_below_52w = (
          float(((high_52w - close_px) / high_52w) * 100)
          if high_52w > 0
          else 0.0
      )

      low_52w = float(df["Low"].tail(252).min())
      recent_low = float(df["Low"].tail(low_window_n).min())
      pct_above_52w_low = (
          float(((close_px - low_52w) / low_52w) * 100)
          if low_52w > 0
          else 999.0
      )
      touched_52w_low_recently = bool(recent_low <= low_52w * 1.03)
      ema20_10d_ago = (
          float(df["EMA20"].iloc[-10]) if len(df) >= 10 else ema20_val
      )
      ema20_rising = bool(ema20_val > ema20_10d_ago)
      early_uptrend = bool((close_px > ema20_val) and ema20_rising)
      is_52w_low_reversal = bool(touched_52w_low_recently and early_uptrend)

      dist_ema20_pct = (
          float(((close_px - ema20_val) / ema20_val) * 100)
          if ema20_val > 0
          else 0.0
      )

      candle_range = float(latest["High"] - latest["Low"])
      close_pos = (
          float((close_px - float(latest["Low"])) / candle_range)
          if candle_range > 0
          else 0.5
      )
      turnover_cr = float((close_px * float(latest["Volume"])) / 1e7)

      stock_20d_ret = (
          float(((close_px / float(df["Close"].iloc[-21])) - 1) * 100)
          if len(df) > 21
          else 0.0
      )
      rs_vs_nifty = round(stock_20d_ret - nifty_20d_ret, 2)

      df["Signal"] = (
          (df["RVOL"] > 1.5)
          & (df["Close"] > df["EMA20"])
          & (df["Close"] > df["EMA50"])
      )
      df["Fwd_Ret"] = (
          (df["Close"].shift(-hold_n) - df["Close"]) / df["Close"] * 100
      )
      past_signals = df[df["Signal"] & df["Fwd_Ret"].notna()]

      win_rate = (
          (past_signals["Fwd_Ret"] > 0).mean() * 100
          if len(past_signals) > 0
          else 0.0
      )
      avg_ret = (
          past_signals["Fwd_Ret"].mean() if len(past_signals) > 0 else 0.0
      )

      roe = float(roe_fb)
      try:
        info = yf.Ticker(sym).info or {}
        if info.get("returnOnEquity") is not None:
          roe = float(info["returnOnEquity"]) * 100
      except Exception:
        pass

      results.append({
          "Symbol": sym.replace(".NS", ""),
          "Price (₹)": round(close_px, 2),
          "RVOL": round(float(latest["RVOL"]), 2),
          "RS vs NIFTY (%)": rs_vs_nifty,
          "52W Low Reversal": is_52w_low_reversal,
          "Above 52W Low (%)": round(pct_above_52w_low, 1),
          "Below 52W High (%)": round(pct_below_52w, 1),
          "Above 20EMA (%)": round(dist_ema20_pct, 1),
          "Close Pos": round(close_pos, 2),
          "ATR (%)": round(atr_pct, 2),
          "Turnover (₹ Cr)": round(turnover_cr, 1),
          "Uptrend": uptrend,
          "ROE (%)": round(roe, 1),
          "1Y Signals": int(len(past_signals)),
          f"Win% ({hold_n}D)": round(float(win_rate), 1),
          f"Avg Move% ({hold_n}D)": round(float(avg_ret), 2),
      })
    except Exception:
      continue

  return pd.DataFrame(results), round(nifty_20d_ret, 2)


# Main screen scan trigger (accessible right on the front page without scrolling sidebar)
col_info, col_btn = st.columns([3, 1])
with col_info:
  st.markdown(
      f"**Active Queue:** `{selected_bucket}` ({len(bucket_df)} tickers •"
      f" {tier} Cap)  |  **Playbook:** `{selected_strategy}`"
  )
with col_btn:
  main_scan_clicked = st.button(
      f"Scan {selected_bucket}",
      type="primary",
      use_container_width=True,
  )

if top_scan_clicked or bottom_scan_clicked or main_scan_clicked:
  with st.spinner(
      f"Fetching 1Y OHLCV & NIFTY 50 benchmark for {selected_bucket}..."
  ):
    df_raw, nifty_ret = scan_single_bucket(
        selected_bucket,
        tuple(bucket_df["symbol"].tolist()),
        tuple(bucket_df["roe_fallback"].tolist()),
        hold_days,
        low_lookback_days,
    )
    st.session_state.scan_output = {
        "bucket": selected_bucket,
        "tier": tier,
        "strategy": selected_strategy,
        "df": df_raw,
        "nifty_ret": nifty_ret,
        "hold_days": hold_days,
    }

tab_table, tab_charts, tab_db = st.tabs(
    ["Execution Watchlist", "Momentum & Retest Charts", "Database & Playbook"]
)

payload = st.session_state.scan_output

if payload is None:
  with tab_table:
    st.info(
        f"Tap **Scan {selected_bucket}** above (or in the sidebar) to pull"
        " live market data and filter setups."
    )
  with tab_charts:
    st.info("Run a scan first to plot Relative Strength and forward moves.")
  with tab_db:
    st.markdown(
        """
        ### Database & Data Flow for Traders
        * **Universe Table (`nse_universe.csv`):** Stores `symbol`, `category`, and `roe_fallback` across `Nifty 50`, `Midcap 150`, `Smallcap 150 (1-150)`, and `Smallcap 100 (151-250)`. Keeping live prices out of the CSV prevents stale price sheets while preserving a fundamental fallback.
        * **Market Feed (`yfinance`):** Pulls daily bars and `^NSEI` (NIFTY 50) on demand, caching each bucket scan for 15 minutes so filter tweaks respond quickly.
        * **Tightened vs. Loose:** Use **Tightened** for high-conviction setups and **Loose** when broader market breadth is quiet so you still surface candidate charts to inspect.
        """
    )
else:
  df_raw = payload["df"]
  nifty_ret = payload["nifty_ret"]
  h_days = payload["hold_days"]
  scan_bucket = payload["bucket"]
  win_col = f"Win% ({h_days}D)"
  avg_col = f"Avg Move% ({h_days}D)"

  if df_raw.empty:
    with tab_table:
      st.warning(
          f"No price data returned for **{scan_bucket}**. Yahoo Finance may"
          " be rate-limiting—wait a moment and scan again."
      )
  else:
    filtered = df_raw[
        (df_raw["RVOL"] >= min_rvol) & (df_raw["ROE (%)"] >= min_roe)
    ].copy()
    if require_uptrend:
      filtered = filtered[filtered["Uptrend"] == True]
    if use_52w_low_rev:
      filtered = filtered[
          (filtered["52W Low Reversal"] == True)
          & (filtered["Above 52W Low (%)"] <= max_above_52w_low)
      ]
    if use_rs:
      filtered = filtered[filtered["RS vs NIFTY (%)"] > 0]
    if use_52w:
      filtered = filtered[filtered["Below 52W High (%)"] <= max_below_52w]
    if use_ema_dist:
      filtered = filtered[filtered["Above 20EMA (%)"] <= max_dist_ema20]
    if use_close_pos:
      filtered = filtered[filtered["Close Pos"] >= min_close_pos]
    if use_turnover:
      filtered = filtered[filtered["Turnover (₹ Cr)"] >= min_turnover_cr]
    if use_atr:
      filtered = filtered[filtered["ATR (%)"] <= max_atr_pct]

    filtered = filtered.sort_values(
        by=["RS vs NIFTY (%)", "RVOL"], ascending=False
    ).reset_index(drop=True)

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Qualified Setups", f"{len(filtered)} / {len(df_raw)}")
    m2.metric("NIFTY 50 (20D)", f"{nifty_ret:+.2f}%")
    m3.metric(
        f"Avg {h_days}D Win%",
        f"{filtered[win_col].mean():.1f}%" if len(filtered) > 0 else "—",
    )
    m4.metric(
        f"Avg {h_days}D Move",
        f"{filtered[avg_col].mean():+.2f}%" if len(filtered) > 0 else "—",
    )

    with tab_table:
      if len(filtered) == 0:
        st.warning(
            "Zero stocks matched this combination. Switch **Filter"
            " Strictness** to **Loose** or relax a filter in the sidebar."
        )
      st.dataframe(filtered, use_container_width=True, hide_index=True)

      if len(filtered) > 0:
        st.download_button(
            label="Export Watchlist CSV",
            data=filtered.to_csv(index=False).encode("utf-8"),
            file_name=f"{scan_bucket.lower().replace(' ', '_')}_watchlist.csv",
            mime="text/csv",
        )

    with tab_charts:
      if len(filtered) > 0:
        st.markdown("#### 20D Relative Strength vs. NIFTY 50 (%)")
        st.bar_chart(filtered.set_index("Symbol")["RS vs NIFTY (%)"].head(25))

        st.markdown(f"#### Past 1Y Signal Average Move ({h_days}D %)")
        st.bar_chart(filtered.set_index("Symbol")[avg_col].head(25))
      else:
        st.info("No qualified setups to chart.")

    with tab_db:
      st.markdown(
          """
          ### Reading the Desk Metrics
          * **RVOL & Close Pos:** High RVOL with a high `Close Pos` (`0.75+`) points to active buyers holding into the close rather than fading intraday spikes.
          * **RS vs NIFTY (%):** Positive numbers show stocks beating `^NSEI` over 20 trading sessions.
          * **52W Low Reversal:** Flags stocks that tested within 3% of their 52-week low inside your lookback window, stayed within your bounce cap, and now trade above a rising 20 EMA.
          * **Retest Columns (`Win%` & `Avg Move%`):** Historical `N`-day forward behavior after past `RVOL > 1.5` uptrend signals—always confirm chart structure, volume levels, and risk stops before trading.
          """
      )
