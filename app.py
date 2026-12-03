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

  # Split Smallcap Pool into first 150 and next 100 while preserving order
  smallcap_mask = df_u["bucket"] == "Smallcap Pool"
  smallcap_indices = df_u.index[smallcap_mask].tolist()

  first_150_idx = set(smallcap_indices[:150])
  next_100_idx = set(smallcap_indices[150:250])
  overflow_idx = set(smallcap_indices[250:])

  for idx in first_150_idx:
    df_u.at[idx, "bucket"] = "Smallcap 150 (1-150)"
  for idx in next_100_idx:
    df_u.at[idx, "bucket"] = "Smallcap 100 (151-250)"
  for idx in overflow_idx:
    df_u.at[idx, "bucket"] = "Smallcap 100 (151-250)"

  df_u["roe_fallback"] = pd.to_numeric(
      df_u.get("roe_fallback", 0), errors="coerce"
  ).fillna(0.0)
  return df_u


universe_df = load_universe()

# 1. Sidebar: Scan ONE Bucket at a Time
st.sidebar.header("1. Choose One Bucket to Scan")
available_buckets = [
    b for b in BUCKET_ORDER if b in universe_df["bucket"].unique()
]
extra_buckets = [
    b for b in universe_df["bucket"].unique() if b not in BUCKET_ORDER
]
all_buckets = available_buckets + extra_buckets

selected_bucket = st.sidebar.radio(
    "Scan Bucket (One at a time for speed)",
    options=all_buckets,
    index=0,
)

bucket_df = universe_df[universe_df["bucket"] == selected_bucket].copy()
st.sidebar.caption(f"Stocks in {selected_bucket}: {len(bucket_df)}")

# 2. Sidebar: Price Action, Volume & Fundamental Filters
st.sidebar.header("2. Filter Rules")
min_rvol = st.sidebar.slider(
    "Min Relative Volume (vs 20D Avg)", 0.5, 3.0, 1.2, 0.1
)
require_uptrend = st.sidebar.checkbox("Close > 20 EMA & 50 EMA", value=True)
min_roe = st.sidebar.slider("Min ROE (%)", 0, 35, 12, 1)

# 3. Sidebar: Historical Retest Settings
st.sidebar.header("3. Historical Retest")
hold_days = st.sidebar.slider("Forward Hold (Trading Days)", 3, 20, 10)

scan_clicked = st.sidebar.button(f"Scan {selected_bucket} Only")


@st.cache_data(ttl=900)
def scan_single_bucket(
    bucket_name: str, symbols: tuple, roe_fallbacks: tuple, hold_n: int
):
  tickers = list(symbols)
  if not tickers:
    return pd.DataFrame()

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

      latest = df.iloc[-1]
      uptrend = bool(
          (latest["Close"] > latest["EMA20"])
          and (latest["Close"] > latest["EMA50"])
      )

      # Retest past instances where RVOL > 1.5 in an EMA20/EMA50 uptrend
      df["Signal"] = (
          (df["RVOL"] > 1.5)
          & (df["Close"] > df["EMA20"])
          & (df["Close"] > df["EMA50"])
      )
      df["Fwd_Ret"] = (df["Close"].shift(-hold_n) - df["Close"]) / df["Close"] * 100
      past_signals = df[df["Signal"] & df["Fwd_Ret"].notna()]

      win_rate = (
          (past_signals["Fwd_Ret"] > 0).mean() * 100
          if len(past_signals) > 0
          else 0.0
      )
      avg_ret = past_signals["Fwd_Ret"].mean() if len(past_signals) > 0 else 0.0

      roe = float(roe_fb)
      try:
        info = yf.Ticker(sym).info or {}
        if info.get("returnOnEquity") is not None:
          roe = float(info["returnOnEquity"]) * 100
      except Exception:
        pass

      results.append({
          "Symbol": sym.replace(".NS", ""),
          "Bucket": bucket_name,
          "Price (₹)": round(float(latest["Close"]), 2),
          "RVOL": round(float(latest["RVOL"]), 2),
          "Uptrend": uptrend,
          "ROE (%)": round(roe, 1),
          "1Y Signals": int(len(past_signals)),
          f"Win% ({hold_n}D)": round(float(win_rate), 1),
          f"Avg Move% ({hold_n}D)": round(float(avg_ret), 2),
      })
    except Exception:
      continue

  return pd.DataFrame(results)


if scan_clicked:
  with st.spinner(f"Scanning {selected_bucket} ({len(bucket_df)} stocks)..."):
    df_bucket = scan_single_bucket(
        selected_bucket,
        tuple(bucket_df["symbol"].tolist()),
        tuple(bucket_df["roe_fallback"].tolist()),
        hold_days,
    )

  if df_bucket.empty:
    st.warning(
        f"No data returned for {selected_bucket}. Try again in a moment."
    )
  else:
    filtered = df_bucket[
        (df_bucket["RVOL"] >= min_rvol) & (df_bucket["ROE (%)"] >= min_roe)
    ]
    if require_uptrend:
      filtered = filtered[filtered["Uptrend"] == True]

    st.subheader(
        f"{selected_bucket}: {len(filtered)} Matches (out of {len(df_bucket)}"
        " scanned)"
    )
    st.dataframe(
        filtered.sort_values(by="RVOL", ascending=False),
        use_container_width=True,
    )
else:
  st.info(
      f"Selected bucket: **{selected_bucket}**. Open the sidebar, adjust"
      f" filters if needed, and tap **Scan {selected_bucket} Only**."
  )
  
