"""Shared helpers for docs/daytrade/research/11_cripto_pendientes (gaps H07, H12, H13, H27, H32, H35).

Market data: /home/user/harness/data (never committed; override with RESEARCH_DATA_ROOT). Provenance: Binance USDT-M
perpetuals from github.com/kbsingh1399/Backtesting_Data @ 735eb87ffafb5c431162d7fec0d9bb3bf88d6d47, normalised by
docs/research/data_scripts/regenerate_data.py; expected sha256 of every file below come from the annex of
docs/daytrade/catalogo/DATOS_REGENERADOS.md and are re-checked by ``provenance``.

Statistics follow the 09 study (docs/daytrade/research/09_cripto/common.py): one observation per session or trade,
95 % percentile bootstrap with 2 000 resamples and seed 20261130, two-sided normal p from t, Holm over the family.
Proportions use the Wilson interval.
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
STUDY09 = REPO / "docs" / "daytrade" / "research" / "09_cripto"
RESULTS = HERE / "results"
for p in (HERE, STUDY09):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import common as c09

DATA_ROOT = c09.DATA_ROOT
SEED = c09.SEED
N_BOOT = c09.N_BOOT
BAR = pd.Timedelta(minutes=15)

DATA_SOURCE = "github.com/kbsingh1399/Backtesting_Data@735eb87ffafb5c431162d7fec0d9bb3bf88d6d47"
EXPECTED_SHA256 = {
    "funding/BNBUSDT.csv": "3688e7af69dfe174358a5ea2c34c750e5d5f477583cd3bca227e2f530d32a6d0",
    "funding/BTCUSDT.csv": "bed68ff8e480c6dc987dff31080cff2c612fa292bb33faa27db15b8146fd8b4a",
    "funding/ETHUSDT.csv": "16542a31bca233c366d64dd054b5c9fe313362943db77d230aeacb4e0d2138fd",
    "funding/XRPUSDT.csv": "05071ac0c27a260619896a1497cfd691aa5ef2cd856dbb84c837e229fd8341cc",
    "futures/BNBUSDT_15m.csv": "b893162fca380c5fef63a8c548959b78d77654d300722dfd684c6786262dff74",
    "futures/BNBUSDT_1d.csv": "54cf3758e06ddb456bf977c822ec63e2fa62852afabe24581b770e7260e1c27e",
    "futures/BTCUSDT_15m.csv": "578793aeaffd8b0bac9623339a527b763a8ea5fa7be030dffeca95b656eed968",
    "futures/BTCUSDT_1h.csv": "8410af3185579520ddf9fea9b31b50185fae4e6eb5c2553a83602c67e97bb36d",
    "futures/BTCUSDT_1d.csv": "c268e7bca56fd228b669f64b414a193e252d306c07dd285d558f15b0274e2283",
    "futures/ETHUSDT_15m.csv": "bf94f1ac1ac4a2826037d647581ae09e4ee0c335968fa189ef4dfaa203dbea70",
    "futures/ETHUSDT_1h.csv": "04fd42cbc9b3d5a548aa3a1e49cdf3b6d443be12ab0c44dd004976f89fca7530",
    "futures/ETHUSDT_1d.csv": "d763bd0e3936c36ce0eed0e94101e3be42ca4d6096848771488f03502c571ba8",
    "futures/XRPUSDT_15m.csv": "e5c5ed2200811496335d29ad4f298504624338359370e3c55003a6b37f4d27f7",
    "futures/XRPUSDT_1d.csv": "ae225536282e4bbdba63c8a71cb4279c101397d94a25ca52d33f0ed4387acd46",
    # SOL is only read by p10_correccion_funding.py (the 09 trials MOM-11 and MOM-15)
    "funding/SOLUSDT.csv": "bbc5852b0f57c0804ee51d1508f22f0fcd49356a77bc27ffddd858596ec7d830",
    "futures/SOLUSDT_15m.csv": "6d8cc208cb36a5c437a85373cb0fb886f64e0f4243ac2d368c3a5e1253012812",
}

# Round trip in bp of notional (09 common.COSTS_RT_BP; Binance USDT-M 0.02 % maker / 0.05 % taker per side plus
# 2 bp of slippage per taker side, docs/research/PLAN.md §5.4). Stops and time exits are always taker.
COSTS_RT_BP = dict(c09.COSTS_RT_BP)


# ------------------------------------------------------------------------------------------- provenance
def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def provenance(files: list[str]) -> dict:
    """sha256 of each data file used, compared with DATOS_REGENERADOS.md. Raises if one differs."""
    out = {"source": DATA_SOURCE, "data_root": str(DATA_ROOT), "files": {}}
    for f in files:
        got = sha256(DATA_ROOT / f)
        exp = EXPECTED_SHA256.get(f)
        if exp is not None and got != exp:
            raise RuntimeError(f"{f}: sha256 {got} differs from DATOS_REGENERADOS.md ({exp})")
        out["files"][f] = {"sha256": got, "matches_DATOS_REGENERADOS": exp is not None}
    return out


# ------------------------------------------------------------------------------------------- statistics
def p_two_sided(t: float) -> float:
    return c09.norm_p_two_sided(t)


def summ(x, seed: int = SEED) -> dict:
    """09 summarize (iid percentile bootstrap over sessions/trades) plus sd and per-observation Sharpe."""
    x = np.asarray(x, dtype=float)
    x = x[np.isfinite(x)]
    s = c09.summarize(x, seed=seed)
    if len(x) >= 2:
        sd = float(x.std(ddof=1))
        if sd <= 1e-9 * max(1.0, abs(float(x.mean()))):  # degenerate (all equal): no t, p or Sharpe
            sd = 0.0
            s.update({"t": float("nan"), "p": float("nan")})
        s["sd"] = sd
        s["sharpe_obs"] = float(x.mean() / sd) if sd > 0 else float("nan")
    return s


def wilson(k: int, n: int, z: float = 1.959964) -> dict:
    """Wilson score interval for a proportion k/n."""
    if n <= 0:
        return {"k": int(k), "n": int(n), "p": float("nan"), "lo": float("nan"), "hi": float("nan")}
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return {"k": int(k), "n": int(n), "p": p, "lo": max(0.0, centre - half), "hi": min(1.0, centre + half)}


def boot_paired_diff(a, b, seed: int = SEED, n_boot: int = N_BOOT) -> dict:
    """Mean of a - b over the same sessions, with an iid percentile bootstrap over sessions."""
    d = np.asarray(a, float) - np.asarray(b, float)
    return summ(d[np.isfinite(d)], seed=seed)


def holm(pvals: dict) -> dict:
    return c09.holm(pvals)


def clean(o):
    """JSON-safe copy: numpy -> python, NaN/inf -> None, rounded floats."""
    if isinstance(o, dict):
        return {str(k): clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.bool_,)):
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
    """'mean [lo; hi] (t, n)' for markdown tables."""
    if not s or s.get("n", 0) < 5 or s.get("lo") is None or not np.isfinite(s.get("lo", np.nan)):
        return f"n={s.get('n', 0) if s else 0}"
    return (f"{s['mean'] * scale:+.{nd}f} [{s['lo'] * scale:+.{nd}f}; {s['hi'] * scale:+.{nd}f}] "
            f"(t {s['t']:.2f}, n {s['n']})")


def fmt_w(w: dict) -> str:
    return f"{100 * w['p']:.1f} % [{100 * w['lo']:.1f}; {100 * w['hi']:.1f}] ({w['k']}/{w['n']})"


# ------------------------------------------------------------------------------------------- market data
class Bars:
    """15m OHLC of one perpetual on a complete 15m grid (missing bars = NaN), plus cumulative funding.

    cumf[j] = sum of the funding settlements (00/08/16 UTC) whose time is the start of a bar <= j, as in
    09_cripto/b_orb.Bars: a position held from bar a (entered during a) to bar z (left during or at the end of z) pays
    cumf[z] - cumf[a].
    """

    def __init__(self, symbol: str):
        df = c09.load_15m(symbol)
        self.symbol = symbol
        self.grid = df.index
        self.o, self.h, self.l, self.c = (df[k].to_numpy(dtype=float) for k in ("open", "high", "low", "close"))
        fund = c09.load_funding(symbol)
        fg = np.zeros(len(df))
        pos = c09.bar_index(self.grid, fund.index)
        keep = (pos >= 0) & np.isin(fund.index.hour, (0, 8, 16)) & (fund.index.minute == 0)
        fg[pos[keep]] = fund.to_numpy()[keep]
        self.cumf = np.cumsum(fg)

    def idx(self, ts) -> np.ndarray:
        return c09.bar_index(self.grid, pd.DatetimeIndex(ts))

    def complete(self, a: int, b: int) -> bool:
        """True if every bar a..b (inclusive) exists."""
        if a < 0 or b >= len(self.c) or b < a:
            return False
        return bool(np.isfinite(self.o[a:b + 1]).all() and np.isfinite(self.c[a:b + 1]).all()
                    and np.isfinite(self.h[a:b + 1]).all() and np.isfinite(self.l[a:b + 1]).all())

    def funding(self, a: int, z: int) -> float:
        """Funding rate summed over settlements strictly after the start of bar a and up to bar z (fraction)."""
        return float(self.cumf[z] - self.cumf[a]) if z > a else 0.0


def funding_between(grid, fund: pd.Series, a, b) -> np.ndarray:
    """Sum of the funding settlements (00/08/16 UTC) at times t with a < t < b, for each pair (a, b).

    Same rule as 09_cripto/c_momentum.funding_between, with ONE time unit on both sides (correction R09 of the v0.3
    review). With pandas 3 the funding index comes in datetime64[ms] (load_funding, unit="ms") and the NYSE calendar
    in datetime64[us]; the 09 version compares the raw integers (.asi8) of both, never finds a settlement and returns
    0 for every trade. ``grid`` is unused (kept for the 09 signature).
    """
    f = fund[np.isin(fund.index.hour, (0, 8, 16)) & (fund.index.minute == 0)]
    cs = np.concatenate([[0.0], np.cumsum(f.to_numpy(dtype=float))])
    ti = pd.DatetimeIndex(f.index).as_unit("ns").asi8
    ia = np.searchsorted(ti, pd.DatetimeIndex(a).as_unit("ns").asi8, side="right")
    ib = np.searchsorted(ti, pd.DatetimeIndex(b).as_unit("ns").asi8, side="left")
    return cs[ib] - cs[ia]


def import_c_momentum():
    """The 09 module c_momentum with its funding_between replaced by the unit-safe version above (R09).

    docs/daytrade/research/09_cripto/c_momentum.py lies outside this directory and still has the bug; its own results
    (09_cripto/results/c_momentum.json) are to be regenerated by the owner of 09. Every script of this directory that
    uses c_momentum (p2, p3, s1, p10) imports it through this function, so M1 and M5 pay or collect the funding of the
    settlements they cross. The replacement only changes the time unit: rules, entries and gross returns are the same.
    """
    import c_momentum
    c_momentum.funding_between = funding_between
    return c_momentum


def wilder_atr_daily(symbol: str, n: int = 14) -> pd.Series:
    """Wilder ATR(n) of the UTC daily bars of a perpetual, indexed by the UTC day of the bar it closes.

    Exact ex-ante definition (C13 preregistration): TR_t = max(H_t, C_prev) - min(L_t, C_prev), where C_prev is the
    close of the previous existing daily bar (TR_t = H_t - L_t for the first bar); ATR = simple mean of the first n TR,
    then ATR_t = ATR_prev + (TR_t - ATR_prev) / n. Missing daily bars (NaN rows) are skipped, never filled; the value
    of a missing day is NaN.
    """
    d = c09.load_1d(symbol)
    out = pd.Series(np.nan, index=d.index)
    prev_c, atr, trs = np.nan, np.nan, []
    for ts, row in d.iterrows():
        if not np.isfinite(row.close):
            continue
        tr = row.high - row.low if not np.isfinite(prev_c) else max(row.high, prev_c) - min(row.low, prev_c)
        prev_c = row.close
        if not np.isfinite(atr):
            trs.append(tr)
            if len(trs) == n:
                atr = float(np.mean(trs))
                out[ts] = atr
            continue
        atr = atr + (tr - atr) / n
        out[ts] = atr
    return out


def nyse_sessions(veto_events: bool = True, full_days_only: bool = True) -> pd.DataFrame:
    """NYSE sessions of the 09 calendar (exchange_calendars XNYS) with FOMC/CPI flags from 09 events_us.csv."""
    cal = c09.load_calendar()
    ev = c09.load_events()
    fomc = set(ev.loc[ev.event == "FOMC", "date"])
    cpi = set(ev.loc[ev.event == "CPI", "date"])
    t = cal.copy()
    t["fomc"] = t.index.isin(fomc)
    t["cpi"] = t.index.isin(cpi)
    if full_days_only:
        t = t[~t.early_close]
    if veto_events:
        t = t[~(t.fomc | t.cpi)]
    return t


def first_hit(lo_or_hi: np.ndarray, level: float, side: int, start: int, stop: int) -> int:
    """First bar k in [start, stop] whose low <= level (side > 0, long stop) or high >= level (side < 0); -1 if none."""
    seg = lo_or_hi[start:stop + 1]
    hit = seg <= level if side > 0 else seg >= level
    k = int(np.argmax(hit)) if hit.any() else -1
    return start + k if k >= 0 else -1


SUBPERIODS = c09.SUBPERIODS


def subperiod_of(dates) -> np.ndarray:
    return c09.subperiod(pd.DatetimeIndex(dates))
