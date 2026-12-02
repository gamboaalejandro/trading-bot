"""Shared helpers for docs/daytrade/research/12_basura (gaps H30 and H31; agent basura-minorista).

Data (never committed; RESEARCH_DATA_ROOT overrides /home/user/harness/data):
- BTCUSDT perpetual 15m/1h/4h/1d bars and funding: github.com/kbsingh1399/Backtesting_Data @
  735eb87ffafb5c431162d7fec0d9bb3bf88d6d47, normalised by docs/research/data_scripts/regenerate_data.py; the sha256 of
  every file is checked against the annex of docs/daytrade/catalogo/DATOS_REGENERADOS.md (``provenance``).
- SPY 1m: github.com/prsdro/spy @ 36c18e584a32cd3b4f119a15ef786e3a023fdcb7, data/candles_1m.csv.gz; sha256 checked
  against docs/daytrade/catalogo/verificacion/A/results/inputs_provenance.json.
- Official Binance archive (https://data.binance.vision): BTCUSDT 1m perpetual klines 2023-09..2026-08 and the daily
  klines and funding of the cross-sectional universe, downloaded by fetch_vision.py; every zip was checked against its
  .CHECKSUM and is listed in results/fetch_sha256.txt.

Conventions (as in the 09 and 11 studies):
- signals use CLOSED bars only and are executed at the open of the next bar; missing bars are dropped, never filled
  (indicators run on the bars that exist, as a chart shows them);
- P&L is additive, in bp of notional (constant notional): a trade's gross result is the sum over the bars it is held
  of direction x open-to-open return; costs are round trip in bp (USDT-M futures maker 4 / mixed 9 / taker 14, from
  09 common.COSTS_RT_BP; Binance spot 0.10 % per side = 20 bp, 15 bp with the BNB discount);
- funding: a settlement at time s is paid by the position held just before s (a long pays a positive rate);
- statistics: mean with a 95 % percentile bootstrap (2 000 resamples, seed 20261202), iid over trades or clustered by
  session (UTC day; New York session for SPY); proportions with the Wilson interval; Sharpe of daily P&L annualised
  with sqrt(365) (crypto) or sqrt(252) (SPY), with an iid bootstrap over days; Holm over the family of this area.
"""
from __future__ import annotations

import hashlib
import io
import json
import math
import os
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
RESULTS = HERE / "results"
for _p in (REPO, HERE):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

DATA_ROOT = Path(os.environ.get("RESEARCH_DATA_ROOT", "/home/user/harness/data"))
VISION = DATA_ROOT / "ta_minorista"
SPY_RAW = DATA_ROOT / "raw" / "spy" / "data" / "candles_1m.csv.gz"
SEED = 20261202
N_BOOT = 2000

SRC_PERP = "github.com/kbsingh1399/Backtesting_Data@735eb87ffafb5c431162d7fec0d9bb3bf88d6d47"
SRC_SPY = "github.com/prsdro/spy@36c18e584a32cd3b4f119a15ef786e3a023fdcb7 (data/candles_1m.csv.gz)"
SRC_VISION = "https://data.binance.vision (official archive; zips checked against .CHECKSUM, results/fetch_sha256.txt)"
EXPECTED_SHA256 = {
    "futures/BTCUSDT_15m.csv": "578793aeaffd8b0bac9623339a527b763a8ea5fa7be030dffeca95b656eed968",
    "futures/BTCUSDT_1h.csv": "8410af3185579520ddf9fea9b31b50185fae4e6eb5c2553a83602c67e97bb36d",
    "futures/BTCUSDT_4h.csv": "c0443ed70140b5862f75b1e4e2ec2d03f6d9b5b40cce1b66a7145afa295633df",
    "futures/BTCUSDT_1d.csv": "c268e7bca56fd228b669f64b414a193e252d306c07dd285d558f15b0274e2283",
    "funding/BTCUSDT.csv": "bed68ff8e480c6dc987dff31080cff2c612fa292bb33faa27db15b8146fd8b4a",
    "raw/spy/data/candles_1m.csv.gz": "371ed38b698322bd0119f2de34a984da524145b356c4dc8578dedc4db9406dc8",
}

COSTS_FUT_RT_BP = {"maker": 4.0, "mixed": 9.0, "taker": 14.0}
COSTS_SPOT_RT_BP = {"bnb": 15.0, "standard": 20.0}
COSTS_SPY_RT_BP = {"cfd_0.64": 0.64, "etf_2": 2.0}
SUBPERIODS_CRYPTO = {"2020-21": ("2020-01-01", "2021-12-31"), "2022-23": ("2022-01-01", "2023-12-31"),
                     "2024-26": ("2024-01-01", "2026-12-31")}


# ------------------------------------------------------------------------------------------------ provenance
def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def provenance(rel_files: list[str]) -> dict:
    """sha256 of each local data file used; raises if one differs from its documented hash."""
    out = {}
    for rel in rel_files:
        got = sha256_file(DATA_ROOT / rel)
        exp = EXPECTED_SHA256.get(rel)
        if exp is not None and got != exp:
            raise RuntimeError(f"{rel}: sha256 {got} differs from the documented {exp}")
        out[rel] = {"sha256": got, "matches_documented": exp is not None}
    return out


def vision_provenance(rel_zips: list[str]) -> dict:
    """Check the downloaded official zips against results/fetch_sha256.txt (written by fetch_vision.py)."""
    listed = {}
    for line in (RESULTS / "fetch_sha256.txt").read_text(encoding="utf-8").splitlines():
        h, rel = line.split("  ", 1)
        listed[rel] = h
    bad = []
    for rel in rel_zips:
        if rel not in listed or sha256_file(VISION / rel) != listed[rel]:
            bad.append(rel)
    if bad:
        raise RuntimeError(f"{len(bad)} official zips differ from fetch_sha256.txt, e.g. {bad[:3]}")
    return {"source": SRC_VISION, "n_zips": len(rel_zips), "all_match_fetch_sha256": True}


# ------------------------------------------------------------------------------------------------ data
def load_perp(symbol: str, tf: str) -> pd.DataFrame:
    """Local perpetual bars (bars that exist only; UTC open time index)."""
    df = pd.read_csv(DATA_ROOT / "futures" / f"{symbol}_{tf}.csv")
    df.index = pd.to_datetime(df.pop("timestamp"), unit="ms", utc=True)
    return df[["open", "high", "low", "close", "volume"]].astype(float).sort_index()


def load_funding_local(symbol: str) -> pd.Series:
    f = pd.read_csv(DATA_ROOT / "funding" / f"{symbol}.csv")
    s = pd.Series(f.funding_rate.to_numpy(float), index=pd.to_datetime(f.timestamp, unit="ms", utc=True))
    return s.sort_index()


def months(first: str, last: str) -> list[str]:
    out, (y, m) = [], map(int, first.split("-"))
    ly, lm = map(int, last.split("-"))
    while (y, m) <= (ly, lm):
        out.append(f"{y:04d}-{m:02d}")
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


_KCOLS = ["open_time", "open", "high", "low", "close", "volume", "close_time", "quote_volume", "count",
          "taker_buy_volume", "taker_buy_quote_volume", "ignore"]


def _read_zip_csv(path: Path) -> pd.DataFrame:
    with zipfile.ZipFile(path) as z:
        raw = z.read(z.namelist()[0])
    first = raw[:200].decode("utf-8", "replace").splitlines()[0]
    header = 0 if first[:1].isalpha() else None
    return pd.read_csv(io.BytesIO(raw), header=header)


def vision_kline_files(symbol: str, interval: str, first: str, last: str) -> list[str]:
    rels = [f"futures/um/monthly/klines/{symbol}/{interval}/{symbol}-{interval}-{m}.zip" for m in months(first, last)]
    return [r for r in rels if (VISION / r).exists()]


def load_vision_klines(symbol: str, interval: str, first: str, last: str) -> pd.DataFrame:
    """Official USDT-M klines (bars that exist only), UTC open-time index."""
    parts = []
    for rel in vision_kline_files(symbol, interval, first, last):
        d = _read_zip_csv(VISION / rel)
        if d.columns[0] != "open_time":
            d.columns = _KCOLS[: d.shape[1]]
        parts.append(d[["open_time", "open", "high", "low", "close", "volume", "count"]])
    if not parts:
        return pd.DataFrame(columns=["open", "high", "low", "close", "volume", "count"])
    df = pd.concat(parts, ignore_index=True)
    df = df.drop_duplicates("open_time", keep="last").sort_values("open_time")
    df.index = pd.to_datetime(df.pop("open_time").astype("int64"), unit="ms", utc=True)
    return df.astype(float)


def vision_funding_files(symbol: str, first: str, last: str) -> list[str]:
    rels = [f"futures/um/monthly/fundingRate/{symbol}/{symbol}-fundingRate-{m}.zip" for m in months(first, last)]
    return [r for r in rels if (VISION / r).exists()]


def load_vision_funding(symbol: str, first: str, last: str) -> pd.Series:
    """Official funding settlements (rate as a fraction), timestamps rounded to the minute."""
    parts = [_read_zip_csv(VISION / rel) for rel in vision_funding_files(symbol, first, last)]
    if not parts:
        return pd.Series(dtype=float)
    f = pd.concat(parts, ignore_index=True)
    ts = pd.to_datetime(f["calc_time"].astype("int64"), unit="ms", utc=True).dt.round("min")
    s = pd.Series(f["last_funding_rate"].to_numpy(float), index=ts)
    return s[~s.index.duplicated(keep="last")].sort_index()


# ------------------------------------------------------------------------------------------------ indicators
def wilder(x: np.ndarray, n: int) -> np.ndarray:
    """Wilder smoothing (RMA): first value = simple mean of the first n, then prev + (x - prev) / n."""
    x = np.asarray(x, float)
    out = np.full(len(x), np.nan)
    if len(x) < n:
        return out
    out[n - 1] = np.mean(x[:n])
    for i in range(n, len(x)):
        out[i] = out[i - 1] + (x[i] - out[i - 1]) / n
    return out


def true_range(h, l, c) -> np.ndarray:
    pc = np.r_[np.nan, c[:-1]]
    tr = np.fmax(h - l, np.fmax(np.abs(h - pc), np.abs(l - pc)))
    tr[0] = h[0] - l[0]
    return tr


def atr(h, l, c, n: int = 14) -> np.ndarray:
    return wilder(true_range(h, l, c), n)


def rsi_wilder(c: np.ndarray, n: int = 14) -> np.ndarray:
    d = np.diff(c, prepend=np.nan)
    gain, loss = np.where(d > 0, d, 0.0), np.where(d < 0, -d, 0.0)
    ag, al = wilder(gain[1:], n), wilder(loss[1:], n)
    ag, al = np.r_[np.nan, ag], np.r_[np.nan, al]
    with np.errstate(divide="ignore", invalid="ignore"):
        rs = ag / al
        out = 100.0 - 100.0 / (1.0 + rs)
    out = np.where((al == 0) & (ag > 0), 100.0, out)
    out = np.where((al == 0) & (ag == 0), 50.0, out)
    out[np.isnan(ag) | np.isnan(al)] = np.nan
    return out


def bollinger(c: np.ndarray, n: int = 20, k: float = 2.0):
    s = pd.Series(c)
    mid = s.rolling(n).mean().to_numpy()
    sd = s.rolling(n).std(ddof=0).to_numpy()
    return mid, mid + k * sd, mid - k * sd, sd


def ema(x: np.ndarray, n: int) -> np.ndarray:
    return pd.Series(x).ewm(span=n, adjust=False).mean().to_numpy()


def zigzag(h: np.ndarray, l: np.ndarray, a: np.ndarray, k: float = 2.0) -> list[tuple[int, float, int, int]]:
    """Causal ATR zigzag: list of pivots (bar of the extreme, price, +1 high / -1 low, bar that confirms it).

    The running extreme of the current leg becomes a pivot when price retraces k x ATR (ATR of the extreme's bar)
    from it. If a bar makes a new extreme, the reversal is not evaluated on that same bar. The pivot is known at the
    close of the confirming bar. Pivots alternate high/low by construction.
    """
    n = len(h)
    ok = np.flatnonzero(np.isfinite(a))
    if len(ok) == 0:
        return []
    s = int(ok[0])
    piv: list[tuple[int, float, int, int]] = []
    hi_i = lo_i = s
    dirn, ext = 0, s
    for t in range(s + 1, n):
        if dirn == 0:
            if h[t] > h[hi_i]:
                hi_i = t
            if l[t] < l[lo_i]:
                lo_i = t
            if hi_i < t and h[hi_i] - l[t] >= k * a[hi_i]:
                piv.append((hi_i, float(h[hi_i]), 1, t))
                dirn, ext = -1, t
            elif lo_i < t and h[t] - l[lo_i] >= k * a[lo_i]:
                piv.append((lo_i, float(l[lo_i]), -1, t))
                dirn, ext = 1, t
            continue
        if dirn == 1:
            if h[t] > h[ext]:
                ext = t
            elif h[ext] - l[t] >= k * a[ext]:
                piv.append((ext, float(h[ext]), 1, t))
                dirn, ext = -1, t
        else:
            if l[t] < l[ext]:
                ext = t
            elif h[t] - l[ext] >= k * a[ext]:
                piv.append((ext, float(l[ext]), -1, t))
                dirn, ext = 1, t
    return piv


# ------------------------------------------------------------------------------------------------ engine
def open_returns(o: np.ndarray) -> np.ndarray:
    """r[t] = o[t+1] / o[t] - 1 (open-to-open over consecutive existing bars); last = nan."""
    r = np.full(len(o), np.nan)
    r[:-1] = o[1:] / o[:-1] - 1.0
    return r


def positions_from_signal(sig: np.ndarray, delay: int = 0) -> np.ndarray:
    """Signal computed at the close of bar t -> position held during bar t+1+delay. Flat at the last bar."""
    sig = np.nan_to_num(np.asarray(sig, float), nan=0.0)
    pos = np.zeros(len(sig))
    k = 1 + delay
    if len(sig) > k:
        pos[k:] = sig[:-k]
    pos[-1] = 0.0
    return pos


def funding_per_bar(ts: pd.DatetimeIndex, funding: pd.Series | None) -> np.ndarray:
    """fb[k] = sum of the funding settlements s with ts[k] < s <= ts[k+1]: paid by the position held during bar k."""
    fb = np.zeros(len(ts))
    if funding is None or len(funding) == 0:
        return fb
    f = funding[(funding.index > ts[0]) & (funding.index <= ts[-1])]
    k = np.searchsorted(ts.as_unit("ns").asi8, f.index.as_unit("ns").asi8, side="left") - 1
    ok = k >= 0
    np.add.at(fb, k[ok], f.to_numpy()[ok])
    return fb


def episodes(pos: np.ndarray) -> list[tuple[int, int, float]]:
    """Runs of constant non-zero position: (first bar, last bar, direction)."""
    out, a = [], None
    for t in range(len(pos)):
        if a is not None and pos[t] != pos[a]:
            out.append((a, t - 1, float(pos[a])))
            a = None
        if a is None and pos[t] != 0:
            a = t
    if a is not None:
        out.append((a, len(pos) - 1, float(pos[a])))
    return out


def run_positions(pos: np.ndarray, o: np.ndarray, ts: pd.DatetimeIndex, funding: pd.Series | None = None) -> dict:
    """Per-bar and per-trade P&L of a position path (bp of notional, constant notional).

    gross_bar = pos x open-to-open return; turn_bar = |change of pos| / 2 (round trips; cost = rt_bp x turn);
    fund_bar = funding paid by the position held over each settlement. Each trade bears one full round trip.
    """
    r = np.nan_to_num(open_returns(o), nan=0.0)
    fb = funding_per_bar(ts, funding)
    gross_bar = pos * r * 1e4
    turn_bar = np.abs(np.diff(pos, prepend=0.0)) / 2.0
    fund_bar = pos * fb * 1e4
    eps = episodes(pos)
    cg = np.r_[0.0, np.cumsum(gross_bar)]
    cf = np.r_[0.0, np.cumsum(fund_bar)]
    tr = pd.DataFrame({"a": [e[0] for e in eps], "z": [e[1] for e in eps], "dir": [e[2] for e in eps]})
    if len(tr):
        tr["gross_bp"] = cg[tr.z + 1] - cg[tr.a]
        tr["fund_bp"] = cf[tr.z + 1] - cf[tr.a]
        tr["entry_ts"] = ts[tr.a]
        tr["bars"] = tr.z - tr.a + 1
    return {"trades": tr, "r": r, "day": ts.floor("D"), "gross_bar": gross_bar, "turn_bar": turn_bar,
            "fund_bar": fund_bar, "exposure": float(np.mean(pos != 0)), "long_share": float(np.mean(pos > 0))}


def daily_pnl(res: dict, rt_bp: float = 0.0, funding: bool = True) -> pd.Series:
    """Daily P&L (bp of notional) of a run_positions result at a round-trip cost of rt_bp."""
    x = res["gross_bar"] - rt_bp * res["turn_bar"] - (res["fund_bar"] if funding else 0.0)
    return pd.Series(x, index=res["day"]).groupby(level=0).sum()


def placebo_positions(res: dict, n_sets: int, rng, tile: bool, ann: float = 365.0) -> tuple[np.ndarray, np.ndarray]:
    """Episode-permutation placebo (PLAN §2.11): same trades (length, direction) at random non-overlapping places.

    Returns (annualised Sharpe of the daily gross P&L, mean gross bp per trade) for each placebo set.
    """
    tr, r = res["trades"], res["r"]
    n = len(r)
    L = tr.bars.to_numpy(int)
    d = tr.dir.to_numpy(float)
    codes, _ = pd.factorize(res["day"])
    nd = int(codes.max()) + 1
    cr = np.r_[0.0, np.cumsum(r * 1e4)]
    offs = np.arange(int(L.sum())) - np.repeat(np.cumsum(L) - L, L)
    sh, means = np.empty(n_sets), np.empty(n_sets)
    for i in range(n_sets):
        s = place_random(L, n - 1, rng, tile=tile)
        pos = np.zeros(n)
        pos[np.repeat(s, L) + offs] = np.repeat(d, L)
        daily = np.bincount(codes, weights=pos * r * 1e4, minlength=nd)
        sdv = daily.std(ddof=1)
        sh[i] = daily.mean() / sdv * math.sqrt(ann) if sdv > 0 else np.nan
        means[i] = (d * (cr[s + L] - cr[s])).mean()
    return sh, means


def place_random(lengths: np.ndarray, n_slots: int, rng, tile: bool = False) -> np.ndarray:
    """Random non-overlapping start positions for episodes of the given lengths inside [0, n_slots).

    Episodes keep their lengths and are shuffled; the free bars are split in random gaps (stars and bars). With
    ``tile`` (no free bars) it is a pure shuffle of the order. Returns the start index of each episode in the ORIGINAL
    order of ``lengths``.
    """
    k = len(lengths)
    order = rng.permutation(k)
    free = n_slots - int(lengths.sum())
    if free < 0:
        raise ValueError("episodes longer than the sample")
    if tile or free == 0:
        gaps = np.zeros(k + 1, int)
    else:
        cuts = np.sort(rng.choice(free + k, size=k, replace=False))
        gaps = np.diff(np.r_[-1, cuts]) - 1          # k gaps before each episode, sum <= free
    starts = np.empty(k, int)
    pos = 0
    for j, idx in enumerate(order):
        pos += gaps[j]
        starts[idx] = pos
        pos += lengths[idx]
    return starts


# ------------------------------------------------------------------------------------------------ statistics
def p_two_sided(t: float) -> float:
    return float(math.erfc(abs(t) / math.sqrt(2.0))) if t is not None and np.isfinite(t) else float("nan")


def summ(x, seed: int = SEED, n_boot: int = N_BOOT) -> dict:
    """Mean, sd, t, two-sided normal p, per-observation Sharpe and 95 % iid percentile-bootstrap CI."""
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    n = len(x)
    if n < 5:
        return {"n": n, "mean": float(np.mean(x)) if n else float("nan")}
    m, sd = float(x.mean()), float(x.std(ddof=1))
    se = sd / math.sqrt(n)
    t = m / se if se > 0 else float("nan")
    rng = np.random.default_rng(seed)
    bs = np.empty(n_boot)
    for i in range(0, n_boot, 200):  # chunked to bound memory on long series
        idx = rng.integers(0, n, size=(min(200, n_boot - i), n))
        bs[i:i + idx.shape[0]] = x[idx].mean(axis=1)
    lo, hi = np.percentile(bs, [2.5, 97.5])
    return {"n": n, "mean": m, "lo": float(lo), "hi": float(hi), "sd": sd, "t": float(t), "p": p_two_sided(t),
            "sharpe_obs": m / sd if sd > 0 else float("nan")}


def cluster_summ(values, groups, seed: int = SEED, n_boot: int = N_BOOT) -> dict:
    """Mean per observation with a bootstrap over clusters (sessions): ratio of resampled sums."""
    v = np.asarray(values, float)
    g = np.asarray(groups)
    ok = np.isfinite(v)
    v, g = v[ok], g[ok]
    if len(v) < 5:
        return {"n": len(v)}
    codes, inv = np.unique(g, return_inverse=True)
    sums = np.bincount(inv, weights=v)
    cnts = np.bincount(inv).astype(float)
    k = len(codes)
    rng = np.random.default_rng(seed)
    bs = np.empty(n_boot)
    for i in range(0, n_boot, 200):
        idx = rng.integers(0, k, size=(min(200, n_boot - i), k))
        bs[i:i + idx.shape[0]] = sums[idx].sum(axis=1) / cnts[idx].sum(axis=1)
    lo, hi = np.percentile(bs, [2.5, 97.5])
    m = float(v.mean())
    se = float(np.std(bs, ddof=1))
    t = m / se if se > 0 else float("nan")
    return {"n": len(v), "n_clusters": int(k), "mean": m, "lo": float(lo), "hi": float(hi),
            "sd": float(v.std(ddof=1)), "t_cluster": t, "p": p_two_sided(t)}


def sharpe_daily(daily: pd.Series | np.ndarray, ann: float = 365.0, seed: int = SEED, n_boot: int = N_BOOT) -> dict:
    """Annualised Sharpe of a daily P&L series (bp) with an iid bootstrap over days."""
    x = np.asarray(daily, float)
    x = x[np.isfinite(x)]
    n = len(x)
    if n < 20 or x.std(ddof=1) == 0:
        return {"n_days": n}
    rng = np.random.default_rng(seed)
    bs = np.empty(n_boot)
    for i in range(0, n_boot, 200):
        idx = rng.integers(0, n, size=(min(200, n_boot - i), n))
        xx = x[idx]
        bs[i:i + idx.shape[0]] = xx.mean(axis=1) / xx.std(axis=1, ddof=1) * math.sqrt(ann)
    lo, hi = np.percentile(bs, [2.5, 97.5])
    sr = float(x.mean() / x.std(ddof=1) * math.sqrt(ann))
    return {"n_days": n, "sharpe": sr, "lo": float(lo), "hi": float(hi),
            "mean_bp_day": float(x.mean()), "total_bp": float(x.sum())}


def max_drawdown_bp(daily: pd.Series | np.ndarray) -> float:
    """Max drawdown of the cumulative additive P&L (bp of notional)."""
    c = np.cumsum(np.nan_to_num(np.asarray(daily, float)))
    return float((np.maximum.accumulate(np.r_[0.0, c])[1:] - c).max()) if len(c) else float("nan")


def wilson(k: int, n: int, z: float = 1.959964) -> dict:
    if n <= 0:
        return {"k": int(k), "n": int(n), "p": float("nan"), "lo": float("nan"), "hi": float("nan")}
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return {"k": int(k), "n": int(n), "p": p, "lo": max(0.0, centre - half), "hi": min(1.0, centre + half)}


def holm(pvals: dict) -> dict:
    items = sorted((p, k) for k, p in pvals.items() if p is not None and np.isfinite(p))
    m, out, running = len(items), {}, 0.0
    for i, (p, k) in enumerate(items):
        running = max(running, min(1.0, (m - i) * p))
        out[k] = running
    return out


def placebo_p(actual: float, placebo: np.ndarray) -> dict:
    """One-sided p = share of placebo values >= actual (with the +1 correction), and the placebo distribution."""
    pl = np.asarray(placebo, float)
    pl = pl[np.isfinite(pl)]
    return {"n_sets": len(pl), "p_ge": float((1 + (pl >= actual).sum()) / (1 + len(pl))),
            "p_le": float((1 + (pl <= actual).sum()) / (1 + len(pl))), "placebo_mean": float(pl.mean()),
            "placebo_p05": float(np.percentile(pl, 5)), "placebo_p95": float(np.percentile(pl, 95))}


def subperiod_mask(ts: pd.DatetimeIndex | pd.Series, name: str) -> np.ndarray:
    a, b = SUBPERIODS_CRYPTO[name]
    t = pd.DatetimeIndex(ts)
    return np.asarray((t >= pd.Timestamp(a, tz="UTC")) & (t <= pd.Timestamp(b + " 23:59", tz="UTC")))


# ------------------------------------------------------------------------------------------------ output
def clean(o):
    """JSON-safe copy: numpy -> python, NaN/inf -> None, floats rounded to 6 decimals."""
    if isinstance(o, dict):
        return {str(k): clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, np.bool_):
        return bool(o)
    if isinstance(o, (float, np.floating)):
        v = float(o)
        return round(v, 6) if math.isfinite(v) else None
    if isinstance(o, pd.Timestamp):
        return o.isoformat()
    return o


def save_json(obj, name: str) -> Path:
    RESULTS.mkdir(parents=True, exist_ok=True)
    path = RESULTS / name
    path.write_text(json.dumps(clean(obj), indent=1, sort_keys=True, ensure_ascii=False, allow_nan=False) + "\n",
                    encoding="utf-8")
    return path


def fmt(s: dict, nd: int = 1, scale: float = 1.0) -> str:
    """'mean [lo; hi] (n)' for markdown tables."""
    if not s or s.get("lo") is None or not np.isfinite(s.get("lo", np.nan)):
        return f"n {s.get('n', 0) if s else 0}"
    return f"{s['mean'] * scale:+.{nd}f} [{s['lo'] * scale:+.{nd}f}; {s['hi'] * scale:+.{nd}f}] (n {s['n']})"


def fmt_w(w: dict) -> str:
    return f"{100 * w['p']:.1f} % [{100 * w['lo']:.1f}; {100 * w['hi']:.1f}] ({w['k']}/{w['n']})"
