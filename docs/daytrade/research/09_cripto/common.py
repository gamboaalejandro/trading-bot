"""Shared helpers for the crypto intraday study (see ../09_cripto_intradia.md).

Data: Binance USDT-M perpetuals, 15m bars, from /home/user/harness/data (never committed;
provenance in docs/daytrade/catalogo/DATOS_REGENERADOS.md). Override with RESEARCH_DATA_ROOT.

Rules used by every script:
- bar timestamp = bar open (UTC); a bar is usable only after it closes (ts + 15m);
- missing bars stay NaN (never filled); a trade/session touching a NaN bar is skipped;
- every daily context variable for day D uses data up to D-1 only (shifted by one day);
- intrabar ambiguity is always resolved against the trade (worst case);
- costs are round trip, in bp of notional, reported separately (gross / maker / taker).
"""
from __future__ import annotations

import json
import math
import os
from pathlib import Path

import numpy as np
import pandas as pd

DATA_ROOT = Path(os.environ.get("RESEARCH_DATA_ROOT", "/home/user/harness/data"))
HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
BAR = pd.Timedelta(minutes=15)
SYMBOLS = ("BTCUSDT", "ETHUSDT", "SOLUSDT")
SEED = 20261130
N_BOOT = 2000
N_PERM = 2000

# Round-trip costs in bp of notional. Binance USDT-M: 0.05% taker / 0.02% maker per side
# (docs/research/PLAN.md section 5.4, VERIFY live with /fapi/v1/commissionRate); taker adds the
# PLAN tier-A slippage of 2 bp per side. "maker" is an optimistic bound: stops are always taker.
COSTS_RT_BP = {"gross": 0.0, "maker": 4.0, "mixed": 9.0, "taker": 14.0}

SUBPERIODS = {
    "2020-21": ("2020-09-01", "2021-12-31"),
    "2022-23": ("2022-01-01", "2023-12-31"),
    "2024-26": ("2024-01-01", "2026-12-31"),
}


# --------------------------------------------------------------------------- data
def load_15m(symbol: str) -> pd.DataFrame:
    """15m OHLCV on a complete 15m grid (missing bars = NaN rows)."""
    df = pd.read_csv(DATA_ROOT / "futures" / f"{symbol}_15m.csv")
    df.index = pd.to_datetime(df.pop("timestamp"), unit="ms", utc=True)
    full = pd.date_range(df.index[0], df.index[-1], freq=BAR, tz="UTC")
    return df.reindex(full)


def load_1d(symbol: str) -> pd.DataFrame:
    """Complete UTC daily bars (harness rule: all 96 sub-bars real), missing days = NaN."""
    df = pd.read_csv(DATA_ROOT / "futures" / f"{symbol}_1d.csv")
    df.index = pd.to_datetime(df.pop("timestamp"), unit="ms", utc=True)
    full = pd.date_range(df.index[0], df.index[-1], freq="1D", tz="UTC")
    return df.reindex(full)


def load_funding(symbol: str) -> pd.Series:
    f = pd.read_csv(DATA_ROOT / "funding" / f"{symbol}.csv")
    return pd.Series(f.funding_rate.to_numpy(), index=pd.to_datetime(f.timestamp, unit="ms", utc=True))


def load_calendar() -> pd.DataFrame:
    """NYSE sessions (exchange_calendars XNYS), built by build_calendars.py."""
    c = pd.read_csv(HERE / "calendar_xnys.csv", parse_dates=["date"])
    c["open_utc"] = pd.to_datetime(c.open_utc, utc=True)
    c["close_utc"] = pd.to_datetime(c.close_utc, utc=True)
    c["date"] = c.date.dt.tz_localize("UTC")
    return c.set_index("date")


def load_events() -> pd.DataFrame:
    e = pd.read_csv(HERE / "events_us.csv", parse_dates=["date"])
    e["date"] = e.date.dt.tz_localize("UTC")
    return e


# ------------------------------------------------------------------ daily context
def daily_context(symbol: str) -> pd.DataFrame:
    """Ex-ante day types for each UTC day D (only data up to the close of D-1)."""
    d = load_1d(symbol)
    prev_c = d.close.shift(1)
    tr = pd.concat([d.high, prev_c], axis=1).max(axis=1, skipna=False) - pd.concat(
        [d.low, prev_c], axis=1).min(axis=1, skipna=False)
    ctx = pd.DataFrame(index=d.index)
    ctx["atr14"] = tr.rolling(14, min_periods=10).mean().shift(1)
    inside = ((d.high <= d.high.shift(1)) & (d.low >= d.low.shift(1))).astype(float)
    inside[d.high.isna() | d.high.shift(1).isna()] = np.nan
    ctx["inside_prev"] = inside.shift(1)
    sma50 = d.close.rolling(50, min_periods=40).mean()
    up = (d.close > sma50).astype(float)  # float so NaN can mark unknown days
    up[d.close.isna() | sma50.isna()] = np.nan
    ctx["trend_up"] = up.shift(1)
    natr = (ctx.atr14 / prev_c)  # both known at the start of D
    ctx["natr"] = natr
    pct = natr.rolling(366, min_periods=121).apply(
        lambda w: np.nan if np.isnan(w[-1]) else (np.nansum(w[:-1] < w[-1]) / np.isfinite(w[:-1]).sum()),
        raw=True)
    ctx["vol_tercile"] = np.select([pct < 1 / 3, pct < 2 / 3, pct >= 2 / 3], [0, 1, 2], default=-1)
    ctx.loc[pct.isna(), "vol_tercile"] = -1
    ev = load_events()
    for kind in ("FOMC", "CPI"):
        days = set(ev.loc[ev.event == kind, "date"])
        ctx[kind.lower()] = ctx.index.isin(days)
    ctx["weekday"] = ctx.index.dayofweek
    return ctx


def subperiod(ts: pd.Series | pd.DatetimeIndex) -> np.ndarray:
    ts = pd.DatetimeIndex(ts)
    out = np.full(len(ts), "", dtype=object)
    for name, (a, b) in SUBPERIODS.items():
        m = (ts >= pd.Timestamp(a, tz="UTC")) & (ts <= pd.Timestamp(b + " 23:59", tz="UTC"))
        out[m] = name
    return out


# --------------------------------------------------------------------------- stats
def norm_p_two_sided(t: float) -> float:
    return float(math.erfc(abs(t) / math.sqrt(2.0))) if np.isfinite(t) else float("nan")


def summarize(x, seed: int = SEED, n_boot: int = N_BOOT) -> dict:
    """Mean, t, two-sided normal p and 95% percentile-bootstrap CI (iid over observations)."""
    x = np.asarray(x, dtype=float)
    x = x[np.isfinite(x)]
    n = len(x)
    if n < 5:
        return {"n": n, "mean": float(np.mean(x)) if n else float("nan"), "lo": float("nan"),
                "hi": float("nan"), "t": float("nan"), "p": float("nan")}
    m = float(x.mean())
    se = float(x.std(ddof=1) / math.sqrt(n))
    t = m / se if se > 0 else float("nan")
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, n, size=(n_boot, n))
    bs = x[idx].mean(axis=1)
    lo, hi = np.percentile(bs, [2.5, 97.5])
    return {"n": n, "mean": m, "lo": float(lo), "hi": float(hi), "t": float(t), "p": norm_p_two_sided(t)}


def holm(pvals: dict) -> dict:
    items = sorted(((p, k) for k, p in pvals.items() if np.isfinite(p)))
    m = len(items)
    out, running = {}, 0.0
    for i, (p, k) in enumerate(items):
        running = max(running, min(1.0, (m - i) * p))
        out[k] = running
    return out


def fmt(s: dict, scale: float = 1.0, nd: int = 3) -> str:
    """'mean [lo; hi] (t)' for markdown tables."""
    if not s or s.get("n", 0) < 5 or not np.isfinite(s.get("lo", np.nan)):
        return f"n={s.get('n', 0)}"
    return (f"{s['mean'] * scale:+.{nd}f} [{s['lo'] * scale:+.{nd}f}; {s['hi'] * scale:+.{nd}f}] "
            f"(t {s['t']:.2f})")


def save_json(obj, name: str) -> None:
    RESULTS.mkdir(parents=True, exist_ok=True)

    def conv(o):
        if isinstance(o, (np.floating,)):
            return float(o)
        if isinstance(o, (np.integer,)):
            return int(o)
        if isinstance(o, (np.bool_,)):
            return bool(o)
        if isinstance(o, (pd.Timestamp,)):
            return o.isoformat()
        raise TypeError(type(o))

    (RESULTS / name).write_text(json.dumps(obj, indent=1, default=conv, sort_keys=True))


def bar_index(grid: pd.DatetimeIndex, ts) -> np.ndarray:
    """Integer position of timestamps on the 15m grid (-1 if outside)."""
    ts = pd.DatetimeIndex(ts)
    pos = ((ts - grid[0]) // BAR).astype("int64")
    pos = np.asarray(pos)
    pos[(pos < 0) | (pos >= len(grid))] = -1
    return pos
