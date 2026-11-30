"""Skeptical verification (family B: crypto on Binance) of CATALOGO_ESTRATEGIAS.md.

What it does (read-only on the study; writes only to ./results):
  1. Reproducibility: copies docs/daytrade/research/09_cripto to a temp dir, re-runs a-e and
     compares every results/*.json with the committed one (sha256).
  2. Robustness of the NY-open ORB (b_orb.py rules) and M1 (c_momentum.py rules), BTC/ETH:
     - 1-bar entry delay (ORB-DIR: entry at the open of bar 2; M1: entry 15 min later);
     - exit 1 bar before the NYSE close (what the catalog says the live bot does);
     - tail dependence: mean without the top 1 % of trades, median, winsorised mean;
     - stop-size quintiles: where the mean R comes from, and its cost in R;
     - equity return at 0.25 % risk with a notional cap (none / 3x / 1x), costs maker/mixed/taker;
     - realistic maker entry: post-only limit valid for 1 bar (fills only if price comes back).
  3. Forking paths: how many t statistics the 09 study reports vs the 78 tests in its Holm family.
  4. Daily trend claim (B27): MaxDD of BTC buy & hold scaled to the 15 % volatility target over the
     same OOS window as FINAL_REPORT (2022-01-01 .. 2026-03-09), vs T3's 18.22 %.
  5. Data checks: 15m coverage and gaps, flat bars, funding sampling hours and share of zeros.

Data: /home/user/harness/data (never committed), override with RESEARCH_DATA_ROOT.
Run:  python3 docs/daytrade/catalogo/verificacion/B/verify_b_crypto.py
"""
from __future__ import annotations

import hashlib
import json
import math
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
STUDY = HERE.parents[2] / "research" / "09_cripto"
OUT = HERE / "results"
sys.path.insert(0, str(STUDY))

import b_orb  # noqa: E402
import c_momentum  # noqa: E402
from common import (COSTS_RT_BP, DATA_ROOT, load_15m, load_1d, load_calendar,  # noqa: E402
                    load_funding, summarize)

SYMS = ("BTCUSDT", "ETHUSDT")
RISK = 0.0025  # 0.25 % of equity per trade (catalog cap)
CAPS = {"none": None, "3x": 3.0, "1x": 1.0}


def r4(x):
    if isinstance(x, (float, np.floating)):
        return None if not np.isfinite(x) else round(float(x), 4)
    if isinstance(x, dict):
        return {k: r4(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [r4(v) for v in x]
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.bool_,)):
        return bool(x)
    return x


def short(s: dict) -> dict:
    return {k: s[k] for k in ("n", "mean", "lo", "hi", "t") if k in s}


# ------------------------------------------------------------------ 1. reproducibility
def reproducibility() -> dict:
    out = {}
    with tempfile.TemporaryDirectory() as tmp:
        dst = Path(tmp) / "09_cripto"
        shutil.copytree(STUDY, dst, ignore=shutil.ignore_patterns("__pycache__"))
        for f in (dst / "results").glob("*.json"):
            f.unlink()
        for script in ("a_seasonality.py", "b_orb.py", "c_momentum.py", "d_funding_weekend.py", "e_summary.py"):
            subprocess.run([sys.executable, script], cwd=dst, check=True, capture_output=True)
        for f in sorted((STUDY / "results").glob("*.json")):
            a = hashlib.sha256(f.read_bytes()).hexdigest()
            b = hashlib.sha256((dst / "results" / f.name).read_bytes()).hexdigest()
            out[f.name] = {"committed_sha256": a[:16], "rerun_sha256": b[:16], "identical": a == b}
    return out


# ------------------------------------------------------------------ helpers on ORB trades
def ny(sym: str, cal: pd.DataFrame):
    df = load_15m(sym)
    b = b_orb.Bars(df, load_funding(sym))
    st = b_orb.sessions("NY", df.index, cal)
    st = st[(st.s >= 0) & (st.n > 2)].reset_index(drop=True)
    return df, b, st


def tail_stats(x: np.ndarray) -> dict:
    x = np.sort(x[np.isfinite(x)])
    n = len(x)
    k1 = max(1, int(round(0.01 * n)))
    k5 = max(1, int(round(0.05 * n)))
    lo, hi = np.percentile(x, [1, 99])
    w = np.clip(x, lo, hi)
    ex = x[:-k1]
    return {"n": n, "mean": x.mean(), "median": float(np.median(x)), "max": x.max(),
            "share_of_sum_from_top5pct": x[-k5:].sum() / x.sum() if x.sum() != 0 else float("nan"),
            "mean_without_top1pct": ex.mean(), "t_without_top1pct": ex.mean() / (ex.std(ddof=1) / math.sqrt(len(ex))),
            "winsor_1_99_mean": w.mean(), "winsor_1_99_t": w.mean() / (w.std(ddof=1) / math.sqrt(n))}


def equity_bp(t: pd.DataFrame, cost_bp: float, cap) -> np.ndarray:
    """Equity return per trade in bp at RISK per trade, notional capped at `cap` x equity."""
    stop = t.risk_bp.to_numpy() / 1e4
    mult = RISK / stop
    if cap is not None:
        mult = np.minimum(mult, cap)
    fund_bp = 0.0 if cost_bp == 0 else t.fund_R.to_numpy() * t.risk_bp.to_numpy()
    return mult * (t.gross_bp.to_numpy() - cost_bp - fund_bp)


def orb_dir_delay(b, s, n, delay: int = 1) -> dict:
    """ORB-DIR with the entry `delay` bars later (open of bar 1+delay), same stop level.
    A session whose stop was already touched before the delayed entry is not traded."""
    W = int(n.max())
    o, h, l, c = b.window(s, W)
    rows = np.arange(len(s))
    cols = np.arange(W)[None, :]
    inwin = cols < n[:, None]
    complete = (np.isfinite(o) | ~inwin).all(1) & (np.isfinite(c) | ~inwin).all(1)
    d = np.sign(c[:, 0] - o[:, 0])
    lvl = np.where(d > 0, l[:, 0], h[:, 0])
    e0 = 1 + delay
    pre = inwin & (cols >= 1) & (cols < e0)
    touched = (np.where((d > 0)[:, None], l <= lvl[:, None], h >= lvl[:, None]) & pre).any(1)
    E = o[:, e0]
    risk = np.where(d > 0, E - lvl, lvl - E)
    valid = complete & (d != 0) & (risk > 0) & ~touched & (n > e0)
    post = inwin & (cols >= e0)
    hit = np.where((d > 0)[:, None], l <= lvl[:, None], h >= lvl[:, None]) & post
    anyhit = hit.any(1)
    j = np.argmax(hit, axis=1)
    oj = o[rows, j]
    fill = np.where(d > 0, np.minimum(lvl, oj), np.maximum(lvl, oj))
    exitp = np.where(anyhit, fill, c[rows, n - 1])
    R = d * (exitp - E) / risk
    return {"valid": valid, "dir": d, "E": E, "risk": risk, "R": R, "stopped": anyhit,
            "amb": np.zeros(len(s), bool), "entry_col": np.full(len(s), e0), "last_col": np.where(anyhit, j, n - 1),
            "skipped_stop_before_entry": int((complete & (d != 0) & touched).sum())}


def brk_maker(b, s, n, strict: bool = True) -> dict:
    """ORB-BRK with a post-only limit at the broken level, posted at the open of the bar after the
    first (non-ambiguous) touch, valid for that bar only. GTX is rejected if the market is not
    beyond the level at the open, so no order then. Fill needs a trade through (strict) or at the
    level. Stop at the other side of the OR (a fill-bar touch of the stop counts as stopped)."""
    W = int(n.max())
    o, h, l, c = b.window(s, W)
    rows = np.arange(len(s))
    cols = np.arange(W)[None, :]
    inwin = cols < n[:, None]
    complete = (np.isfinite(o) | ~inwin).all(1) & (np.isfinite(c) | ~inwin).all(1)
    H0, L0 = h[:, 0], l[:, 0]
    risk = H0 - L0
    post = inwin & (cols >= 1)
    up = (h >= H0[:, None]) & post
    dn = (l <= L0[:, None]) & post
    trig = (up | dn).any(1)
    j = np.argmax(up | dn, axis=1)
    upj, dnj = up[rows, j], dn[rows, j]
    side = np.where(upj & ~dnj, 1, np.where(dnj & ~upj, -1, 0))
    jf = np.minimum(j + 1, W - 1)
    of, lf, hf = o[rows, jf], l[rows, jf], h[rows, jf]
    can_post = trig & (side != 0) & (j + 1 < n) & np.where(side > 0, of > H0, of < L0)
    if strict:
        touch = np.where(side > 0, lf < H0, hf > L0)
    else:
        touch = np.where(side > 0, lf <= H0, hf >= L0)
    filled = can_post & touch
    E = np.where(side > 0, H0, L0)
    stop = np.where(side > 0, L0, H0)
    after = inwin & (cols >= jf[:, None])
    hit = np.where((side > 0)[:, None], l <= stop[:, None], h >= stop[:, None]) & after
    anyhit = hit.any(1)
    k = np.argmax(hit, axis=1)
    ok_ = o[rows, k]
    fill = np.where(side > 0, np.minimum(stop, ok_), np.maximum(stop, ok_))
    fill = np.where(anyhit & (k == jf), stop, fill)
    exitp = np.where(anyhit, fill, c[rows, n - 1])
    R = side * (exitp - E) / risk
    base_ok = complete & (risk > 0) & trig
    return {"valid": base_ok & filled, "dir": side, "E": E, "risk": risk, "R": R, "stopped": anyhit,
            "amb": np.zeros(len(s), bool), "entry_col": jf, "last_col": np.where(anyhit, k, n - 1),
            "sessions": int(base_ok.sum()), "postable": int((base_ok & can_post).sum()),
            "filled": int((base_ok & filled).sum())}


def orb_block(sym: str, cal: pd.DataFrame) -> dict:
    df, b, st = ny(sym, cal)
    s, n = st.s.to_numpy(), st.n.to_numpy()
    out = {}
    base = {"DIR": b_orb.orb_dir(b, s, n), "BRK": b_orb.orb_brk(b, s, n)}
    tb = {k: b_orb.add_costs(v, b, s) for k, v in base.items()}
    tb = {k: v[v.valid].assign(year=pd.DatetimeIndex(st.date)[v.valid.to_numpy()].year) for k, v in tb.items()}
    for kind, t in tb.items():
        r = {"baseline": {k: short(summarize(t[f"net_{k}_R"].to_numpy())) for k in COSTS_RT_BP}}
        r["tail_gross_R"] = tail_stats(t.gross_R.to_numpy())
        r["by_year_gross_R"] = {int(y): short(summarize(g.gross_R.to_numpy())) for y, g in t.groupby("year")}
        q = pd.qcut(t.risk_bp, 5, labels=False)
        tot = t.gross_R.sum()
        r["stop_quintiles"] = {
            int(i): {"stop_bp_range": [float(g.risk_bp.min()), float(g.risk_bp.max())],
                     "gross_R": float(g.gross_R.mean()), "taker_R": float(g.net_taker_R.mean()),
                     "mixed_R": float(g.net_mixed_R.mean()), "share_of_total_gross_R": float(g.gross_R.sum() / tot),
                     "gross_bp_notional": float(g.gross_bp.mean())}
            for i, g in t.groupby(q)}
        r["share_trades_stop_below_25bp"] = float((t.risk_bp < 25).mean())
        r["share_trades_stop_below_12.5bp"] = float((t.risk_bp < 12.5).mean())
        eq = {}
        for cap_name, cap in CAPS.items():
            for scen in ("gross", "maker", "mixed", "taker"):
                x = equity_bp(t, COSTS_RT_BP[scen], cap)
                sm = summarize(x)
                eq[f"{cap_name}|{scen}"] = {"mean_bp_equity_per_trade": sm["mean"], "t": sm["t"],
                                            "pct_equity_per_year_252": sm["mean"] * 252 / 100}
        r["equity_at_0.25pct_risk"] = eq
        n1 = n - 1  # exit at the close of the second-to-last bar (live rule: 1 bar before the close)
        e1 = (b_orb.orb_dir if kind == "DIR" else b_orb.orb_brk)(b, s, n1)
        t1 = b_orb.add_costs(e1, b, s)
        t1 = t1[t1.valid]
        r["exit_one_bar_early"] = {k: short(summarize(t1[f"net_{k}_R"].to_numpy())) for k in ("gross", "mixed", "taker")}
        out[kind] = r
    # 1-bar entry delay (DIR)
    dl = orb_dir_delay(b, s, n, 1)
    td = b_orb.add_costs(dl, b, s)
    td = td[td.valid]
    out["DIR"]["entry_delay_1bar"] = {"skipped_stop_before_entry": dl["skipped_stop_before_entry"],
                                      **{k: short(summarize(td[f"net_{k}_R"].to_numpy())) for k in ("gross", "mixed", "taker")}}
    # baseline on exactly the sessions the delayed version trades (separates delay from selection)
    tb0 = b_orb.add_costs(base["DIR"], b, s)
    same = dl["valid"] & base["DIR"]["valid"]
    out["DIR"]["entry_delay_1bar"]["baseline_same_sessions"] = {
        k: short(summarize(tb0[f"net_{k}_R"][same].to_numpy())) for k in ("gross", "mixed", "taker")}
    # DIR maker fill selection: buy limit at the OR close for bar 1 fills only if bar 1 trades below it
    o, h, l, c = b.window(s, 2)
    d = np.sign(c[:, 0] - o[:, 0])
    res = base["DIR"]
    ok = res["valid"]
    tdir = b_orb.add_costs(res, b, s)
    for strict in (True, False):
        if strict:
            fill = np.where(d > 0, l[:, 1] < c[:, 0], h[:, 1] > c[:, 0])
        else:
            fill = np.where(d > 0, l[:, 1] <= c[:, 0], h[:, 1] >= c[:, 0])
        f, nf = ok & fill, ok & ~fill
        out["DIR"][f"maker_limit_at_OR_close_{'strict' if strict else 'touch'}"] = {
            "fill_rate": float(f.sum() / ok.sum()),
            "filled_gross_R": short(summarize(tdir.gross_R[f].to_numpy())),
            "filled_mixed_R": short(summarize(tdir.net_mixed_R[f].to_numpy())),
            "unfilled_gross_R": short(summarize(tdir.gross_R[nf].to_numpy())),
            "expected_mixed_R_per_session": float(tdir.net_mixed_R[f].sum() / ok.sum())}
    # BRK realistic maker
    for strict in (True, False):
        mk = brk_maker(b, s, n, strict)
        tm = b_orb.add_costs(mk, b, s)
        tm = tm[tm.valid]
        tbrk = tb["BRK"]
        out["BRK"][f"maker_limit_after_break_{'strict' if strict else 'touch'}"] = {
            "sessions": mk["sessions"], "postable": mk["postable"], "filled": mk["filled"],
            "fill_rate_of_sessions": mk["filled"] / mk["sessions"],
            "filled_gross_R": short(summarize(tm.gross_R.to_numpy())),
            "filled_mixed_R": short(summarize(tm.net_mixed_R.to_numpy())),
            "filled_stopped_pct": float(100 * tm.stopped.mean()),
            "expected_mixed_R_per_session": float(tm.net_mixed_R.sum() / mk["sessions"]),
            "catalog_mixed_R_all_trades_as_maker": float(tbrk.net_mixed_R.mean())}
    return out


# ------------------------------------------------------------------ M1 robustness
def m1_block(sym: str, cal: pd.DataFrame) -> dict:
    df = load_15m(sym)
    g, c = df.index, df.close.to_numpy()
    full = cal[(~cal.early_close) & (cal.open_utc >= g[0] + pd.Timedelta(days=2)) & (cal.close_utc <= g[-1])]
    op, cl = full.open_utc, full.close_utc
    H, Q = pd.Timedelta(hours=1), pd.Timedelta(minutes=15)
    pa = c_momentum.price_at
    x = np.log(pa(c, g, op + H) / pa(c, g, op))
    variants = {"base": (op + H, cl), "entry_delay_1bar": (op + H + Q, cl), "exit_one_bar_early": (op + H, cl - Q)}
    out = {}
    for name, (a, z) in variants.items():
        y = np.log(pa(c, g, z) / pa(c, g, a))
        v = np.sign(x) * y * 1e4
        v = v[np.isfinite(v)]
        out[name] = {"gross": short(summarize(v)), "taker": short(summarize(v - COSTS_RT_BP["taker"])),
                     "mixed": short(summarize(v - COSTS_RT_BP["mixed"]))}
        if name == "base":
            out[name]["tail_gross_bp"] = tail_stats(v)
            yrs = pd.DatetimeIndex(full.index)[np.isfinite(np.sign(x) * np.log(pa(c, g, z) / pa(c, g, a)))].year
            out[name]["by_year_gross_bp"] = {int(yy): short(summarize(v[yrs == yy])) for yy in sorted(set(yrs))}
    return out


# ------------------------------------------------------------------ 3. forking paths
def count_tstats() -> dict:
    def walk(o):
        k = 0
        if isinstance(o, dict):
            if {"n", "mean", "t"} <= set(o) and isinstance(o.get("t"), (int, float)):
                k += 1
            for v in o.values():
                k += walk(v)
        elif isinstance(o, list):
            for v in o:
                k += walk(v)
        return k
    out = {}
    for f in ("a_seasonality", "b_orb", "c_momentum", "d_funding_weekend"):
        out[f] = walk(json.loads((STUDY / "results" / f"{f}.json").read_text()))
    out["total"] = sum(out.values())
    out["holm_family"] = json.loads((STUDY / "results" / "e_summary.json").read_text())["n_tests"]
    return out


# ------------------------------------------------------------------ 4. vol-matched B&H drawdown
def maxdd(eq: pd.Series) -> float:
    return float((1 - eq / eq.cummax()).max())


def trend_dd_check() -> dict:
    d = load_1d("BTCUSDT").close.dropna()
    r = np.log(d).diff().dropna()
    w0, w1 = pd.Timestamp("2022-01-01", tz="UTC"), pd.Timestamp("2026-03-09", tz="UTC")
    rr = r[(r.index >= w0) & (r.index <= w1)]
    simple = np.expm1(rr)
    out = {"window": [str(w0.date()), str(w1.date())], "n_days": int(len(rr))}
    ann = math.sqrt(365)
    vol = float(simple.std() * ann)
    out["bh_vol_ann"] = vol
    out["bh_maxdd"] = maxdd((1 + simple).cumprod())
    out["bh_sharpe"] = float(simple.mean() / simple.std() * ann)
    # (a) constant exposure with hindsight volatility = 15 %
    w = 0.15 / vol
    eq = (1 + w * simple).cumprod()
    out["const_weight_15pct_vol"] = {"weight": w, "maxdd": maxdd(eq), "sharpe": float((w * simple).mean() / (w * simple).std() * ann)}
    # (b) causal vol target: w_t = min(1, 0.15 / sigma90_{t-1}), daily rebalance, no costs
    sig = (np.expm1(r).rolling(90, min_periods=60).std() * ann).shift(1).reindex(rr.index)
    wt = np.minimum(1.0, 0.15 / sig)
    x = wt * simple
    out["causal_voltarget_15pct_sigma90"] = {"mean_weight": float(wt.mean()), "maxdd": maxdd((1 + x).cumprod()),
                                             "sharpe": float(x.mean() / x.std() * ann), "vol_ann": float(x.std() * ann)}
    out["T3_report"] = {"maxdd": 0.1822, "sharpe": 0.411, "source": "docs/research/results/FINAL_REPORT.md"}
    return out


# ------------------------------------------------------------------ 5. data checks
def data_checks() -> dict:
    out = {}
    for sym in ("BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT", "XRPUSDT"):
        raw = pd.read_csv(DATA_ROOT / "futures" / f"{sym}_15m.csv")
        ts = pd.to_datetime(raw.timestamp, unit="ms", utc=True)
        full = pd.date_range(ts.iloc[0], ts.iloc[-1], freq="15min", tz="UTC")
        flat = (raw.high == raw.low).mean()
        f = pd.read_csv(DATA_ROOT / "funding" / f"{sym}.csv")
        ft = pd.to_datetime(f.timestamp, unit="ms", utc=True)
        on_grid = ((ft.dt.hour % 8 == 0) & (ft.dt.minute == 0)).mean()
        out[sym] = {"first": str(ts.iloc[0]), "last": str(ts.iloc[-1]), "rows": int(len(raw)),
                    "missing_bars": int(len(full) - ts.nunique()), "duplicates": int(ts.duplicated().sum()),
                    "zero_volume_rows": int((raw.volume == 0).sum()), "flat_bar_share": float(flat),
                    "funding_rows": int(len(f)), "funding_share_on_00_08_16": float(on_grid),
                    "funding_share_exact_zero": float((f.funding_rate == 0).mean()),
                    "funding_share_eq_0.01pct": float((f.funding_rate.round(8) == 1e-4).mean())}
    return out


def main() -> None:
    np.seterr(divide="ignore", invalid="ignore")
    cal = load_calendar()
    res = {"reproducibility": reproducibility(), "forking_paths_tstats": count_tstats()}
    res["orb"] = {sym: orb_block(sym, cal) for sym in SYMS}
    res["m1"] = {sym: m1_block(sym, cal) for sym in SYMS}
    res["trend_dd"] = trend_dd_check()
    res["data"] = data_checks()
    OUT.mkdir(exist_ok=True)
    (OUT / "verify_b_crypto.json").write_text(json.dumps(r4(res), indent=1, sort_keys=True) + "\n")
    print(json.dumps(r4({k: res[k] for k in ("reproducibility", "forking_paths_tstats", "trend_dd")}), indent=1))


if __name__ == "__main__":
    main()
