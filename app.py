import numpy as np
import pandas as pd
import streamlit as st
import yfinance as yf

st.set_page_config(page_title="NSE Swing Screener", layout="wide")
st.title("NSE Curated Swing Screener & Retester")

BUCKET_ORDER = [
    "Nifty 50",
    "Midcap 150",
    "Smallcap 150 (1-150)",
    "Smallcap 100 (151-250)",
]


@st.cache_data(ttl=300)
def load_universe(csv_path="nse_universe.csv"):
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

  # Split Smallcap Pool into first 150 and next 100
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

# 1. Sidebar: Bucket Selector (Scan One Bucket at a Time)
st.sidebar.header("1. Choose One Bucket to Scan")
available_buckets = [
    b for b in BUCKET_ORDER if b in universe_df["bucket"].unique()
]
extra_buckets = [
    b for b in universe_df["bucket"].unique() if b not in BUCKET_ORDER
]
all_buckets = available_buckets + extra_buckets

selected_bucket = st.sidebar.radio(
    "Scan Bucket",
    options=all_buckets,
    index=0,
)
bucket_df = universe_df[universe_df["bucket"] == selected_bucket].copy()
st.sidebar.caption(f"Stocks in {selected_bucket}: {len(bucket_df)}")

# 2. Sidebar: Core Filters
st.sidebar.header("2. Core Trend, Volume & ROE")
min_rvol = st.sidebar.slider("Min Relative Volume (RVOL)", 0.5, 3.0, 1.2, 0.1)
require_uptrend = st.sidebar.checkbox("Close > 20 EMA & 50 EMA", value=True)
min_roe = st.sidebar.slider("Min ROE (%)", 0, 35, 12, 1)

# 3. Sidebar: Combined Price Action & Liquidity Filters (with Toggles)
st.sidebar.header("3. Advanced Combined Filters")

use_rs = st.sidebar.checkbox("Outperforming NIFTY 50 (20D RS > 0)", value=True)

use_52w = st.sidebar.checkbox("Filter by % Below 52W High", value=False)
max_below_52w = st.sidebar.slider(
    "Max % Below 52W High", 2, 35, 12, 1, disabled=not use_52w
)

use_ema_dist = st.sidebar.checkbox("Prevent Overextension vs 20 EMA", value=False)
max_dist_ema20 = st.sidebar.slider(
    "Max % Above 20 EMA", 2, 20, 8, 1, disabled=not use_ema_dist
)

use_close_pos = st.sidebar.checkbox("Strong Daily Close (Top of Candle)", value=False)
min_close_pos = st.sidebar.slider(
    "Min Close Position (0 to 1)", 0.50, 0.95, 0.70, 0.05, disabled=not use_close_pos
)

use_turnover = st.sidebar.checkbox("Filter by Min Daily Turnover", value=False)
min_turnover_cr = st.sidebar.slider(
    "Min Daily Turnover (₹ Cr)", 1, 100, 10, 1, disabled=not use_turnover
)

use_atr = st.sidebar.checkbox("Cap Daily Volatility (ATR %)", value=False)
max_atr_pct = st.sidebar.slider(
    "Max 14D ATR (%)", 1.0, 10.0, 5.0, 0.5, disabled=not use_atr
)

# 4. Sidebar: Historical Retest Settings
st.sidebar.header("4. Historical Retest")
hold_days = st.sidebar.slider("Forward Hold (Trading Days)", 3, 20, 10)

scan_clicked = st.sidebar.button(f"Scan {selected_bucket} Only")


@st.cache_data(ttl=900)
def fetch_nifty_20d_return() -> float:
  try:
    nifty = yf.download("^NSEI", period="3mo", interval="1d", progress=False)
    if isinstance(nifty.columns, pd.MultiIndex):
      nifty.columns = nifty.columns.get_level_values(0)
    nifty = nifty.dropna(subset=["Close"])
    if len(nifty) > 21:
      return float(((nifty["Close"].iloc[-1] / nifty["Close"].iloc[-21]) - 1) * 100)
  except Exception:
    pass
  return 0.0


@st.cache_data(ttl=900)
def scan_single_bucket(
    bucket_name: str, symbols: tuple, roe_fallbacks: tuple, hold_n: int
):
  tickers = list(symbols)
  if not tickers:
    return pd.DataFrame(), 0.0

  nifty_20d_ret = fetch_nifty_20d_return()

  hist_data = yf.download(

    
