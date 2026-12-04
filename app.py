import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st
import yfinance as yf

st.set_page_config(
    page_title="NSE Market Structure & Strategy Terminal",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

BUCKET_ORDER = [
    "Nifty 50",
    "Midcap 150",
    "Smallcap 150 (1-150)",
    "Smallcap 100 (151-250)",
]

# ==============================================================================
# PRE-PLANNED STRATEGIES (LOOSE vs. TIGHTENED, TUNED BY CAP TIER)
# ==============================================================================
STRATEGY_PRESETS = {
    "Breakout Surge": {
        "summary": (
            "Looks for stocks breaking out with heavy volume, strong closes,"
            " and positive momentum ahead of NIFTY 50."
        ),
        "variants": {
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
    },
    "52-Week Low Bottom Reversal": {
        "summary": (
            "Targets stocks that tested near their 52-week low and are turning"
            " upward above a rising 20-day trend for weekly investing."
        ),
        "variants": {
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
    },
    "Orderly Trend Pullback": {
        "summary": (
            "Finds uptrending stocks cooling off neatly near their 20-day"
            " trend on calm volume for low-noise entries."
        ),
        "variants": {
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
    },
}

DEFAULT_MANUAL_STATE = {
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

# ==============================================================================
# DATA-FIRST WORKSTATION STYLING
# ==============================================================================
st.markdown(
    """
    <style>
      .block-container { padding-top: 1.25rem; padding-bottom: 2.2rem; }
      .filter-desc {
        font-size: 0.77rem;
        color: #94a3b8;
        margin-top: -0.35rem;
        margin-bottom: 0.55rem;
        line-height: 1.25;
      }
      .strategy-box {
        background-color: rgba(56, 189, 248, 0.08);
        border: 1px solid rgba(56, 189, 248, 0.25);
        border-radius: 0.45rem;
        padding: 0.7rem 0.85rem;
        margin-bottom: 0.75rem;
        font-size: 0.85rem;
        line-height: 1.38;
      }
      .db-card {
        background-color: rgba(148, 163, 184, 0.07);
        border-left: 3px solid #38bdf8;
        padding: 0.8rem 1rem;
        border-radius: 0.35rem;
        margin-bottom: 0.85rem;
        font-size: 0.92rem;
        line-height: 1.48;
      }
      div[data-testid="stMetricValue"] { font-size: 1.3rem; }
    </style>
    """,
    unsafe_allow_html=True,
)


def filter_desc(text: str) -> None:
  st.markdown(f'<div class="filter-desc">{text}</div>', unsafe_allow_html=True)


def cap_tier_for_bucket(bucket_name: str) -> str:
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


universe_df = load_universe()

# Initialize session state for filter controls
if "filters" not in st.session_state:
  st.session_state.filters = dict(DEFAULT_MANUAL_STATE)
if "last_applied_preset" not in st.session_state:
  st.session_state.last_applied_preset = None


def apply_preset_if_changed(preset_key: tuple) -> None:
  if st.session_state.last_applied_preset != preset_key:
    strategy_name, variant_name, tier_name = preset_key
    if strategy_name in STRATEGY_PRESETS:
      vals = STRATEGY_PRESETS[strategy_name]["variants"][variant_name][
          tier_name
      ]
      st.session_state.filters = dict(vals)
    st.session_state.last_applied_preset = preset_key


# ==============================================================================
# SIDEBAR: BUCKET, PRE-PLANNED STRATEGY (LOOSE / TIGHTENED), & MANUAL FILTERS
# ==============================================================================
st.sidebar.title("Trading Workstation Controls")

st.sidebar.markdown("### 1. Stock Bucket")
available_buckets = [
    b for b in BUCKET_ORDER if b in universe_df["bucket"].unique()
]
extra_buckets = [
    b for b in universe_df["bucket"].unique() if b not in BUCKET_ORDER
]
all_buckets = available_buckets + extra_buckets

selected_bucket = st.sidebar.radio(
    "Choose Bucket to Scan",
    options=all_buckets,
    index=0,
)
filter_desc(
    "Scans one cap group at a time so mobile loads stay quick and clean."
)

bucket_df = universe_df
