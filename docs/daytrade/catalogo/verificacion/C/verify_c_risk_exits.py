"""Verifier C: risk, exits, costs, sizing and kill-switch checks for CATALOGO_ESTRATEGIAS.md.

Skeptical, independent re-computation on real data (no synthetic data). Market data is read from
/home/user/harness/data (never committed; provenance in docs/daytrade/catalogo/DATOS_REGENERADOS.md).

What it checks (claim ids from the catalog verification list, family C):
  1. Crypto NY-open ORB (BTC/ETH, DIR and BRK, rules of 09_cripto/b_orb.py):
     - baseline reproduction of b_orb.json (self-test);
     - exit variants as a DIAGNOSTIC of S3/S6/S5 (time exit vs fixed target vs breakeven vs earlier
       time exits, and the live rule "1 bar before the NYSE close"). These are NOT selection trials:
       nothing here may be used to pick parameters (that would consume trial budget, constitution I);
     - tail share of the gross edge (C26), worst single-trade loss (kill-switch reachability, C15);
     - mean cost in R vs cost at the median stop (C06/C10/F1);
     - notional / equity distribution under fixed-fractional sizing (C13, P3) with and without F1;
     - Kelly fraction at the mean and at the bootstrap lower bound (C17).
  2. QQQ 1m 2024-08..2026-08 (proxy of the Nasdaq-100 CFD): ORB-5 stop distribution, cost in R and
     notional / equity (C05, C09, C13).
  3. Correlation between the QQQ open and the BTC/ETH open on the same NYSE days (C50, P7).
  4. BTC/ETH buy-and-hold vs the constitution kill-switch (-5 % daily close, 20 % drawdown stop)
     for the C10 option "DCA/B&H de BTC acotado" (C10, C15, C23).
  5. Bailey et al. (2014): expected maximum Sharpe of N=7 null configurations over 2 years (C43).

Run: python3 docs/daytrade/catalogo/verificacion/C/verify_c_risk_exits.py
Output: docs/daytrade/catalogo/verificacion/C/results/verify_c_risk_exits.json
Dependencies: numpy, pandas (no scipy).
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
REPO = HERE.parents[4]
ORB_SRC = REPO / "docs" / "daytrade" / "research" / "09_cripto"
sys.path.insert(0, str(ORB_SRC))

import b_orb  # noqa: E402  (repo module: rules of the crypto intraday study)
import common  # noqa: E402

OUT = HERE / "results" / "verify_c_risk_exits.json"
RISK_LEVELS = (0.0020, 0.0025)
COSTS_RT_BP = {"maker": 4.0, "mixed": 9.0, "taker": 14.0}
COST_GATE_R = 0.10
SEED = 20261130


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def summ(x) -> dict:
    s = common.summarize(np.asarray(x, float))
    return {k: (round(v, 4) if isinstance(v, float) else v) for k, v in s.items()}


# ----------------------------------------------------------------------------- 1. crypto ORB
def simulate(b: b_orb.Bars, s: np.ndarray, n: np.ndarray, kind: str, target_r: float | None = None,
             max_bars: int | None = None, breakeven_r: float | None = None, exit_offset: int = 1) -> dict:
    """ORB-DIR / ORB-BRK with optional fixed target, time stop or breakeven.

    Same entry/stop/ambiguity rules as b_orb.py. Conservative extras: if stop and target are
    touched in the same bar the stop wins; targets fill exactly at the level (no favourable gap);
    BRK targets are only checked from the bar after the entry bar; a breakeven move becomes active
    from the bar after the one that reached +breakeven_r. exit_offset=1 exits at the close of the
    last session bar (b_orb rule), 2 exits one bar earlier (live rule "1 vela antes del cierre").
    """
    W = int(n.max())
    o, h, l, c = b.window(s, W)
    rows = np.arange(len(s))
    cols = np.arange(W)[None, :]
    inwin = cols < n[:, None]
    complete = (np.isfinite(o) | ~inwin).all(1) & (np.isfinite(c) | ~inwin).all(1)
    if kind == "DIR":
        d = np.sign(c[:, 0] - o[:, 0])
        E = o[:, 1]
        risk = np.where(d > 0, E - l[:, 0], h[:, 0] - E)
        valid = complete & (d != 0) & (risk > 0)
        side = d
        entry_col = np.ones(len(s), int)
        amb = np.zeros(len(s), bool)
        same = np.zeros(len(s), bool)
        first_check = entry_col.copy()          # entry at the bar open: the entry bar can stop
        first_target = entry_col.copy()
    else:
        H0, L0 = h[:, 0], l[:, 0]
        risk = H0 - L0
        post = inwin & (cols >= 1)
        up = (h >= H0[:, None]) & post
        dn = (l <= L0[:, None]) & post
        trig = (up | dn).any(1)
        j = np.argmax(up | dn, axis=1)
        oj, lj, hj = o[rows, j], l[rows, j], h[rows, j]
        upj, dnj = up[rows, j], dn[rows, j]
        side = np.where(oj >= H0, 1, np.where(oj <= L0, -1, np.where(upj & ~dnj, 1, np.where(dnj & ~upj, -1, 0))))
        amb = trig & (side == 0)
        E = np.where(side > 0, np.maximum(H0, oj), np.where(side < 0, np.minimum(L0, oj), H0))
        same = ((side > 0) & (oj >= H0) & (lj <= L0)) | ((side < 0) & (oj <= L0) & (hj >= H0))
        valid = complete & (risk > 0) & trig
        entry_col = j
        first_check = j + 1
        first_target = j + 1
    sgn = np.where(side == 0, 1, side)
    stop = E - sgn * risk
    tgt = E + sgn * risk * target_r if target_r is not None else None
    last_bar = n - exit_offset
    if max_bars is not None:  # DIR enters at a bar open, BRK inside the bar: hold ~max_bars bars
        last_bar = np.minimum(last_bar, entry_col + max_bars - (1 if kind == "DIR" else 0))
    done = amb | same | ~valid
    exitp = np.where(same, stop, np.nan)
    last = np.where(amb | same, entry_col, last_bar)
    stopped = amb | same
    hit_tgt = np.zeros(len(s), bool)
    be_active = np.zeros(len(s), bool)
    cur_stop = stop.copy()
    for k in range(W):
        live = ~done & (k >= first_check) & (k <= last_bar)
        if not live.any():
            continue
        ok_, hk, lk = o[:, k], h[:, k], l[:, k]
        s_hit = live & np.where(sgn > 0, lk <= cur_stop, hk >= cur_stop)
        fill_s = np.where(sgn > 0, np.minimum(cur_stop, ok_), np.maximum(cur_stop, ok_))
        t_hit = np.zeros(len(s), bool)
        if tgt is not None:
            t_hit = live & ~s_hit & (k >= first_target) & np.where(sgn > 0, hk >= tgt, lk <= tgt)
        exitp = np.where(s_hit, fill_s, np.where(t_hit, tgt if tgt is not None else np.nan, exitp))
        last = np.where(s_hit | t_hit, k, last)
        stopped |= s_hit
        hit_tgt |= t_hit
        done |= s_hit | t_hit
        if breakeven_r is not None:
            reach = live & ~done & np.where(sgn > 0, hk >= E + risk * breakeven_r, lk <= E - risk * breakeven_r)
            newly = reach & ~be_active
            be_active |= reach
            cur_stop = np.where(newly, E, cur_stop)
    time_exit = ~done & valid
    exitp = np.where(time_exit, c[rows, np.clip(last_bar, 0, W - 1)], exitp)
    R = np.where(amb, -1.0, sgn * (exitp - E) / risk)
    risk_bp = risk / E * 1e4
    a = s + entry_col
    z = s + last
    fund = b.cumf[np.clip(z, 0, len(b.cumf) - 1)] - b.cumf[np.clip(a, 0, len(b.cumf) - 1)]
    fund_r = sgn * fund * E / risk
    df = pd.DataFrame({"valid": valid, "R": R, "risk_bp": risk_bp, "fund_R": fund_r,
                       "stopped": stopped, "target": hit_tgt, "amb": amb})
    for k_, bp in COSTS_RT_BP.items():
        df[f"net_{k_}"] = df.R - bp / df.risk_bp - df.fund_R
    return df[df.valid].reset_index(drop=True)


VARIANTS = {
    "base_no_target_exit_at_close": {},
    "live_rule_exit_1_bar_before_close": {"exit_offset": 2},
    "target_1R": {"target_r": 1.0},
    "target_2R": {"target_r": 2.0},
    "target_3R": {"target_r": 3.0},
    "target_5R": {"target_r": 5.0},
    "target_10R": {"target_r": 10.0},
    "time_exit_after_1h": {"max_bars": 4},
    "time_exit_after_2h": {"max_bars": 8},
    "time_exit_after_4h": {"max_bars": 16},
    "breakeven_at_1R": {"breakeven_r": 1.0},
}


def crypto_block(cal: pd.DataFrame, orb_ref: dict) -> tuple[dict, dict]:
    out, per_day = {}, {}
    for sym in ("BTCUSDT", "ETHUSDT"):
        df = common.load_15m(sym)
        b = b_orb.Bars(df, common.load_funding(sym))
        st = b_orb.sessions("NY", df.index, cal)
        st = st[(st.s >= 0) & (st.n > 2)].reset_index(drop=True)
        s, n = st.s.to_numpy(), st.n.to_numpy()
        for kind in ("DIR", "BRK"):
            key = f"{sym}|NY|{kind}"
            ref = orb_ref[key]["contexts"]["all"]
            res = {}
            base = None
            for vname, kw in VARIANTS.items():
                t = simulate(b, s, n, kind, **kw)
                if base is None:
                    base = t  # baseline rows are reused for the tail, cost, sizing and correlation blocks
                res[vname] = {
                    "n": int(len(t)),
                    "gross": summ(t.R), "net_mixed": summ(t.net_mixed), "net_taker": summ(t.net_taker),
                    "stopped_pct": round(100 * float(t.stopped.mean()), 1),
                    "target_hit_pct": round(100 * float(t.target.mean()), 1),
                }
            # self-test: baseline must reproduce b_orb.json
            selftest = {"ref_gross_mean": round(ref["gross"]["mean"], 4), "ref_n": ref["n"],
                        "ref_taker_mean": round(ref["taker"]["mean"], 4),
                        "ok": bool(abs(res["base_no_target_exit_at_close"]["gross"]["mean"] - ref["gross"]["mean"]) < 1e-3
                                   and res["base_no_target_exit_at_close"]["n"] == ref["n"])}
            R = base.R.to_numpy()
            srt = np.sort(R)[::-1]
            tot = R.sum()
            sd = float(R.std(ddof=1))
            skew = float(((R - R.mean()) ** 3).mean() / R.std() ** 3)
            tail = {
                "mean_R": round(float(R.mean()), 4), "sd_R": round(sd, 3), "skew": round(skew, 2),
                "median_R": round(float(np.median(R)), 3),
                "share_of_total_gross_R_from_top_5pct_trades": round(float(srt[: int(0.05 * len(R))].sum() / tot), 2),
                "share_of_total_gross_R_from_top_10pct_trades": round(float(srt[: int(0.10 * len(R))].sum() / tot), 2),
                "mean_R_without_top_5pct_trades": round(float(srt[int(0.05 * len(R)):].mean()), 3),
                "mean_R_of_stopped_trades": round(float(R[base.stopped.to_numpy()].mean()), 3),
                "mean_R_of_non_stopped_trades": round(float(R[~base.stopped.to_numpy()].mean()), 3),
                "worst_gross_R": round(float(R.min()), 3),
                "worst_net_taker_R": round(float(base.net_taker.min()), 3),
                "worst_day_loss_pct_equity_at_0.25pct_risk": round(float(-base.net_taker.min() * 0.25), 3),
            }
            rb = base.risk_bp.to_numpy()
            costs = {}
            for k_, bp in COSTS_RT_BP.items():
                costs[k_] = {"cost_R_at_median_stop": round(bp / float(np.median(rb)), 3),
                             "mean_cost_R_per_trade": round(float((bp / rb).mean()), 3),
                             "mean_cost_plus_funding_R": round(float(R.mean() - base[f"net_{k_}"].mean()), 3),
                             "share_passing_F1_cost_over_R_le_0.10": round(float((bp / rb <= COST_GATE_R).mean()), 3)}
            notional = {}
            for r in RISK_LEVELS:
                q = r / (rb / 1e4)
                row = {"median_x": round(float(np.median(q)), 2),
                       "p90_x": round(float(np.percentile(q, 90)), 2),
                       "p99_x": round(float(np.percentile(q, 99)), 2),
                       "max_x": round(float(q.max()), 2),
                       "share_gt_1x": round(float((q > 1).mean()), 3),
                       "share_gt_3x": round(float((q > 3).mean()), 3)}
                for k_, bp in COSTS_RT_BP.items():
                    g = bp / rb <= COST_GATE_R
                    row[f"max_x_after_F1_{k_}"] = round(float(q[g].max()), 2) if g.any() else None
                notional[f"risk_{r:.2%}"] = row
            kelly = {}
            for k_ in ("gross", "mixed", "taker"):
                x = R if k_ == "gross" else base[f"net_{k_}"].to_numpy()
                ss = common.summarize(x)
                var = float(x.var(ddof=1))
                kelly[k_] = {"f_star_risk_fraction_at_mean": round(ss["mean"] / var, 4),
                             "f_star_at_bootstrap_lower_bound": round(ss["lo"] / var, 4),
                             "quarter_kelly_on_half_edge_pct_risk": round(100 * 0.25 * 0.5 * ss["mean"] / var, 3),
                             "ci95": [round(ss["lo"], 4), round(ss["hi"], 4)]}
            out[key] = {"selftest_vs_b_orb_json": selftest, "exit_variants": res, "tail": tail,
                        "costs": costs, "notional_over_equity": notional, "kelly": kelly}
            dates = pd.DatetimeIndex(st.date)
            vmask = simulate_valid_mask(b, s, n, kind)
            per_day[key] = pd.Series(base.R.to_numpy(), index=dates[vmask].tz_localize(None).normalize())
            print(key, "selftest", selftest["ok"], "base", res["base_no_target_exit_at_close"]["gross"]["mean"])
    return out, per_day


def simulate_valid_mask(b, s, n, kind) -> np.ndarray:
    """Validity mask of simulate() (same rules), to align per-trade results with session dates."""
    W = int(n.max())
    o, h, l, c = b.window(s, W)
    cols = np.arange(W)[None, :]
    inwin = cols < n[:, None]
    complete = (np.isfinite(o) | ~inwin).all(1) & (np.isfinite(c) | ~inwin).all(1)
    if kind == "DIR":
        d = np.sign(c[:, 0] - o[:, 0])
        E = o[:, 1]
        risk = np.where(d > 0, E - l[:, 0], h[:, 0] - E)
        return complete & (d != 0) & (risk > 0)
    H0, L0 = h[:, 0], l[:, 0]
    post = inwin & (cols >= 1)
    trig = ((h >= H0[:, None]) & post | (l <= L0[:, None]) & post).any(1)
    return complete & (H0 - L0 > 0) & trig


# ----------------------------------------------------------------------------- 2. QQQ ORB-5
def qqq_block(cal: pd.DataFrame) -> tuple[dict, pd.DataFrame]:
    path = common.DATA_ROOT / "intraday" / "QQQ_1m.csv"
    q = pd.read_csv(path)
    ts = pd.to_datetime(q.timestamp, unit="ms", utc=True)
    q["date"] = ts.dt.tz_convert("America/New_York").dt.tz_localize(None).dt.normalize()
    cal2 = cal.copy()
    cal2.index = cal2.index.tz_localize(None)
    q = q.join(cal2[["open_utc", "close_utc"]], on="date", how="inner")
    q = q[(ts.loc[q.index] >= q.open_utc) & (ts.loc[q.index] < q.close_utc)].copy()
    q["k"] = ((ts.loc[q.index] - q.open_utc).dt.total_seconds() // 60).astype(int)
    rows = []
    for d, g in q.groupby("date"):
        g = g.set_index("k").sort_index()
        if not all(i in g.index for i in range(6)):
            continue
        orh, orl = g.loc[0:4, "high"].max(), g.loc[0:4, "low"].min()
        o0, c4 = g.loc[0, "open"], g.loc[4, "close"]
        E = g.loc[5, "open"]
        direction = np.sign(c4 - o0)
        after = g.loc[5:]
        last_close = float(after["close"].iloc[-1])
        # DIR
        r_dir = np.nan
        risk_dir = np.nan
        if direction != 0:
            stop = orl if direction > 0 else orh
            risk_dir = (E - stop) * direction
            if risk_dir > 0:
                hit = after[(after.low <= stop)] if direction > 0 else after[(after.high >= stop)]
                if len(hit):
                    k0 = hit.index[0]
                    fill = min(stop, after.loc[k0, "open"]) if direction > 0 else max(stop, after.loc[k0, "open"])
                else:
                    fill = last_close
                r_dir = direction * (fill - E) / risk_dir
        # session return from 09:45 (entry time of the crypto ORB) to the close
        r_0945 = (last_close / g.loc[15, "open"] - 1) * 1e4 if 15 in g.index else np.nan
        rows.append({"date": d, "risk_dir_pb": risk_dir / E * 1e4 if risk_dir == risk_dir else np.nan,
                     "risk_brk_pb": (orh - orl) / E * 1e4, "R_dir": r_dir, "ret_0945_close_pb": r_0945,
                     "ret_open_close_pb": (last_close / o0 - 1) * 1e4})
    t = pd.DataFrame(rows).set_index("date")
    res = {"n_sessions": int(len(t)), "first": str(t.index.min().date()), "last": str(t.index.max().date()),
           "catalog_implied_us100_stop_pb": 32.0}
    for col in ("risk_dir_pb", "risk_brk_pb"):
        x = t[col].dropna().to_numpy()
        x = x[x > 0]
        blk = {"median": round(float(np.median(x)), 1), "p10": round(float(np.percentile(x, 10)), 1),
               "p25": round(float(np.percentile(x, 25)), 1), "p75": round(float(np.percentile(x, 75)), 1)}
        for bp in (0.35, 0.64, 1.6):
            blk[f"cost_R_at_median_{bp}pb"] = round(bp / float(np.median(x)), 4)
            blk[f"mean_cost_R_{bp}pb"] = round(float((bp / x).mean()), 4)
            blk[f"share_cost_R_gt_0.10_{bp}pb"] = round(float((bp / x > COST_GATE_R).mean()), 3)
        for r in RISK_LEVELS:
            nx = r / (x / 1e4)
            blk[f"notional_x_median_risk_{r:.2%}"] = round(float(np.median(nx)), 2)
            blk[f"share_notional_gt_1x_risk_{r:.2%}"] = round(float((nx > 1).mean()), 3)
            blk[f"share_notional_gt_3x_risk_{r:.2%}"] = round(float((nx > 3).mean()), 3)
            blk[f"notional_x_p90_risk_{r:.2%}"] = round(float(np.percentile(nx, 90)), 2)
        res[col] = blk
    res["R_dir_gross_all_days"] = summ(t.R_dir.dropna())
    return res, t


# ----------------------------------------------------------------------------- 3. correlation
def corr_block(per_day: dict, qt: pd.DataFrame, cal: pd.DataFrame) -> dict:
    rng = np.random.default_rng(SEED)

    def corr_ci(a: np.ndarray, b: np.ndarray) -> dict:
        m = np.isfinite(a) & np.isfinite(b)
        a, b = a[m], b[m]
        pear = float(np.corrcoef(a, b)[0, 1])
        ra, rb_ = pd.Series(a).rank().to_numpy(), pd.Series(b).rank().to_numpy()
        spear = float(np.corrcoef(ra, rb_)[0, 1])
        bs = []
        for _ in range(2000):
            i = rng.integers(0, len(a), len(a))
            bs.append(np.corrcoef(ra[i], rb_[i])[0, 1])
        lo, hi = np.percentile(bs, [2.5, 97.5])
        both_lose = float(((a < 0) & (b < 0)).mean())
        indep = float((a < 0).mean() * (b < 0).mean())
        return {"n_days": int(len(a)), "pearson": round(pear, 3), "spearman": round(spear, 3),
                "spearman_ci95": [round(float(lo), 3), round(float(hi), 3)],
                "p_both_lose": round(both_lose, 3), "p_both_lose_if_independent": round(indep, 3)}

    out = {}
    for sym in ("BTCUSDT", "ETHUSDT"):
        # crypto session return 09:45 ET -> NYSE close (same window as the crypto ORB entry/exit)
        df = common.load_15m(sym)
        st = b_orb.sessions("NY", df.index, cal)
        st = st[(st.s >= 0) & (st.n > 2)]
        o = df.open.to_numpy()
        c = df.close.to_numpy()
        e_idx = st.s.to_numpy() + 1
        x_idx = st.s.to_numpy() + st.n.to_numpy() - 1
        ret = (c[x_idx] / o[e_idx] - 1) * 1e4
        cr = pd.Series(ret, index=pd.DatetimeIndex(st.date).tz_localize(None).normalize())
        j = qt.join(cr.rename("crypto_ret"), how="inner")
        out[f"QQQ_vs_{sym}_ret_0945_to_close"] = corr_ci(j.ret_0945_close_pb.to_numpy(), j.crypto_ret.to_numpy())
        for kind in ("DIR", "BRK"):
            s_ = per_day[f"{sym}|NY|{kind}"]
            jj = qt.join(s_.rename("crypto_R"), how="inner")
            out[f"QQQ_ORB5_DIR_R_vs_{sym}_ORB_{kind}_R"] = corr_ci(jj.R_dir.to_numpy(), jj.crypto_R.to_numpy())
    return out


# ----------------------------------------------------------------------------- 4. kill-switch
def killswitch_block() -> dict:
    out = {}
    for sym in ("BTCUSDT", "ETHUSDT"):
        d = common.load_1d(sym)
        cl = d.close.dropna()
        r = cl.pct_change().dropna()
        years = (cl.index[-1] - cl.index[0]).days / 365.25
        dd = cl / cl.cummax() - 1
        # first breach of a 20 % drawdown for a buy-and-hold started on each day (peak = entry day onwards)
        arr = cl.to_numpy()
        n = len(arr)
        first_breach = []
        for i in range(n):
            peak = np.maximum.accumulate(arr[i:])
            hit = np.nonzero(arr[i:] / peak - 1 <= -0.20)[0]
            first_breach.append(hit[0] if len(hit) else np.nan)
        fb = np.array(first_breach, float)
        horizon_ok = np.arange(n) + 365 < n
        out[sym] = {
            "days": int(len(r)), "years": round(years, 2),
            "days_le_minus5pct": int((r <= -0.05).sum()),
            "days_le_minus5pct_per_year": round(float((r <= -0.05).sum() / years), 1),
            "days_le_minus2pct_per_year": round(float((r <= -0.02).sum() / years), 1),
            "max_drawdown_pct": round(float(-dd.min() * 100), 1),
            "share_of_days_in_drawdown_ge_20pct": round(float((dd <= -0.20).mean()), 3),
            "share_of_1y_windows_breaching_20pct_dd": round(float((fb[horizon_ok] <= 365).mean()), 3),
            "median_days_to_first_20pct_dd": float(np.nanmedian(fb)),
            "worst_daily_return_pct": round(float(r.min() * 100), 1),
            # largest share of equity in the coin that never trips -5 % daily nor a 20 % drawdown in this sample
            "max_exposure_without_daily_5pct_trigger": round(float(0.05 / -r.min()), 2),
            "max_exposure_without_20pct_dd_trigger": round(float(0.20 / -dd.min()), 2),
        }
    return out


# ----------------------------------------------------------------------------- 5. Bailey et al.
def bailey_block() -> dict:
    z = np.linspace(-10, 10, 200001)
    phi = np.exp(-z ** 2 / 2) / math.sqrt(2 * math.pi)
    cdf = np.cumsum(phi) * (z[1] - z[0])
    out = {}
    for N in (7, 45):
        pdf_max = N * cdf ** (N - 1) * phi
        e_max = float(np.sum(z * pdf_max) * (z[1] - z[0]))
        g = 0.5772156649
        inv = lambda p: float(np.interp(p, cdf, z))  # noqa: E731
        approx = (1 - g) * inv(1 - 1 / N) + g * inv(1 - 1 / (N * math.e))
        out[f"N={N}"] = {"E_max_Z_exact": round(e_max, 3), "E_max_Z_bailey_approx": round(approx, 3),
                         "E_max_annual_SR_2y_exact": round(e_max / math.sqrt(2), 3),
                         "E_max_annual_SR_5y_exact": round(e_max / math.sqrt(5), 3),
                         "years_for_E_max_SR_eq_1_approx": round(approx ** 2, 2)}
    return out


def main() -> None:
    np.seterr(divide="ignore", invalid="ignore")
    cal = common.load_calendar()
    orb_ref = json.loads((ORB_SRC / "results" / "b_orb.json").read_text())
    crypto, per_day = crypto_block(cal, orb_ref)
    qqq, qt = qqq_block(cal)
    out = {
        "inputs_sha256": {p: sha256(common.DATA_ROOT / p) for p in (
            "futures/BTCUSDT_15m.csv", "futures/ETHUSDT_15m.csv", "funding/BTCUSDT.csv", "funding/ETHUSDT.csv",
            "futures/BTCUSDT_1d.csv", "futures/ETHUSDT_1d.csv", "intraday/QQQ_1m.csv")},
        "note": "Exit variants are diagnostics of catalog claims, not selection trials; do not pick parameters from them.",
        "crypto_orb_ny": crypto,
        "qqq_orb5_2024_2026": qqq,
        "correlation_open_qqq_vs_crypto": corr_block(per_day, qt, cal),
        "killswitch_vs_buy_and_hold": killswitch_block(),
        "bailey_2014_expected_max_sharpe": bailey_block(),
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "crypto_orb_ny"}, indent=1)[:6000])


if __name__ == "__main__":
    main()
