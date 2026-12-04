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

# 1. Sidebar: Bucket Selector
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

# 3. Sidebar: Advanced Combined & 52W Low Reversal Filters
st.sidebar.header("3. Advanced & Reversal Filters")

use_52w_low_rev = st.sidebar.checkbox(
    "52W Low Bottom Reversal (Tested 52W Low + Above 20EMA)", value=False
)
max_above_52w_low = st.sidebar.slider(
    "Max % Bounce Above 52W Low",
    3,
    25,
    12,
    1,
    disabled=not use_52w_low_rev,
)

use_rs = st.sidebar.checkbox("Outperforming NIFTY 50 (20D RS > 0)", value=True)

use_52w = st.sidebar.checkbox("Filter by % Below 52W High", value=False)
max_below_52w = st.sidebar.slider(
    "Max % Below 52W High", 2, 35, 12, 1, disabled=not use_52w
)

use_ema_dist = st.sidebar.checkbox(
    "Prevent Overextension vs 20 EMA", value=False
)
max_dist_ema20 = st.sidebar.slider(
    "Max % Above 20 EMA", 2, 20, 8, 1, disabled=not use_ema_dist
)

use_close_pos = st.sidebar.checkbox(
    "Strong Daily Close (Top of Candle)", value=False
)
min_close_pos = st.sidebar.slider(
    "Min Close Position (0 to 1)",
    0.50,
    0.95,
    0.70,
    0.05,
    disabled=not use_close_pos,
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
      return float(
          ((nifty["Close"].iloc[-1] / nifty["Close"].iloc[-21]) - 1) * 100
      )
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

      # Core Moving Averages & Volume
      df["EMA20"] = df["Close"].ewm(span=20).mean()
      df["EMA50"] = df["Close"].ewm(span=50).mean()
      df["Vol20"] = df["Volume"].rolling(20).mean()
      df["RVOL"] = df["Volume"] / df["Vol20"]

      # ATR (14-Day)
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

      # 52W High & 52W Low Reversal Metrics
      high_52w = float(df["High"].tail(252).max())
      pct_below_52w = (
          float(((high_52w - close_px) / high_52w) * 100)
          if high_52w > 0
          else 0.0
      )

      low_52w = float(df["Low"].tail(252).min())
      recent_30d_low = float(df["Low"].tail(30).min())
      pct_above_52w_low = (
          float(((close_px - low_52w) / low_52w) * 100)
          if low_52w > 0
          else 999.0
      )
      touched_52w_low_recently = bool(recent_30d_low <= low_52w * 1.03)
      ema20_5d_ago = float(df["EMA20"].iloc[-5]) if len(df) >= 5 else ema20_val
      early_uptrend = bool((close_px > ema20_val) and (ema20_val > ema20_5d_ago))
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
          "52W Low Reversal": is_52w_low_reversal,
          "Above 52W Low (%)": round(pct_above_52w_low, 1),
          "RVOL": round(float(latest["RVOL"]), 2),
          "RS vs NIFTY (%)": rs_vs_nifty,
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


if scan_clicked:
  with st.spinner(
      f"Scanning {selected_bucket} ({len(bucket_df)} stocks) + NIFTY 50"
      " benchmark..."
  ):
    df_bucket, nifty_ret = scan_single_bucket(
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
    st.caption(f"NIFTY 50 20-Day Return Benchmark: **{nifty_ret}%**")

    filtered = df_bucket[
        (df_bucket["RVOL"] >= min_rvol) & (df_bucket["ROE (%)"] >= min_roe)
    ]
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

    st.subheader(
        f"{selected_bucket}: {len(filtered)} Matches (out of {len(df_bucket)}"
        " scanned)"
    )
    st.dataframe(
        filtered.sort_values(by=["RS vs NIFTY (%)", "RVOL"], ascending=False),
        use_container_width=True,
    )
else:
  st.info(
      f"Selected bucket: **{selected_bucket}**. Open the sidebar to toggle your"
      f" combined filters, then tap **Scan {selected_bucket} Only**."
  )
    
