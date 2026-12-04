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
    '<div class="filter-note">Profitability bas
