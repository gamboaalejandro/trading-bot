"""Verifier A: independent re-computation of the US-equity opening figures marked [CÁLCULO†].

The original scripts were lost; this is a NEW implementation written from the rule text in
RESUMEN_INVESTIGACION.md §2 / CATALOGO_ESTRATEGIAS.md (D2, D3, D4, E1, E2, §4.7). Where the
text is ambiguous, both readings are computed (ORB-5 "breakout" vs "direction").

Claims covered: A04 (PDH/PDL and pre-market levels vs placebo levels), A05 (first-candle rule),
A06/A09 (ORB-5 with |gap| >= 0.25 ATR), A08 (same-day gap fill), A10/A11 (inside day),
A12 (open drive), A17 (which ORB version reproduces the SPY figures), A22 (open-drive stop width).

Data (never committed; see DATA_SOURCES.md / DATOS_REGENERADOS.md):
  --spy  github.com/prsdro/spy @ 36c18e584a32cd3b4f119a15ef786e3a023fdcb7 data/candles_1m.csv.gz
         (naive America/New_York timestamps)
  --qqq  /home/user/harness/data/intraday/QQQ_1m.csv (ms UTC, Alpaca SIP, RAW)
Run:  python3 -I verify_open_setups.py --spy <path> --qqq <path>
Output: results/open_setups.json (aggregate statistics only; no market data).

Rules implemented (ET, RTH 09:30-16:00, XNYS calendar from exchange_calendars 4.11.1):
  * ATR14 = Wilder EWM (alpha 1/14) of the daily RTH true range; the value of D-1 is used on D.
  * gap = (RTH open D - RTH close D-1) / ATR14(D-1); "with gap" if |gap| >= 0.25.
  * inside day: H(D-1) <= H(D-2) and L(D-1) >= L(D-2), RTH, consecutive sessions.
  * ORB-5 range = 09:30-09:34 1m bars (all 5 required). Exit at the 15:55 open (close - 5 min on
    half days). No target.
      BRK: buy stop at range high / sell stop at range low from 09:35; first trigger wins; fill at
           max(level, bar open); stop = other side, filled at min(level, bar open) (gap-through).
           Same-minute double trigger = worst case (-1 R) and counted as ambiguous.
      DIR: direction = colour of the 09:30-09:34 candle; entry at the 09:35 open; stop at the
           opposite range extreme.
  * Open drive: at 10:00, close(09:59) - open >= 0.20 ATR and low(09:30-09:59) >= open - 0.05 ATR
    (mirror for shorts); entry at the 10:00 open, stop at the 30-minute extreme.
  * R = signed (exit - entry) / |entry - stop|. Costs: round trip 0.02 USD/share (0.01 per side),
    2 pb, and CFD US100 0.35 / 0.64 pb applied on the same stop distance.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import exchange_calendars as xc
import numpy as np
import pandas as pd

OUT_DIR = Path(__file__).resolve().parent / "results"
RNG = np.random.default_rng(20261130)
SUBPERIODS = {"2001-2009": (2001, 2009), "2010-2019": (2010, 2019), "2020-2026": (2020, 2026)}


# ----------------------------------------------------------------------------- loading
def load_spy(path: str) -> pd.DataFrame:
    df = pd.read_csv(path, compression="gzip")
    n_raw = len(df)
    df = df.drop_duplicates()
    n_exact_dup = n_raw - len(df)
    df["ts"] = pd.to_datetime(df["timestamp"])
    df = df.sort_values("ts").drop_duplicates("ts", keep="last")
    df.attrs["qc"] = {"rows_raw": n_raw, "exact_duplicates_removed": n_exact_dup,
                      "rows_after_dedup": len(df)}
    return df[["ts", "open", "high", "low", "close", "volume"]].reset_index(drop=True)


def load_qqq(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    ts = pd.to_datetime(df["timestamp"], unit="ms", utc=True).dt.tz_convert("America/New_York")
    df["ts"] = ts.dt.tz_localize(None)
    df.attrs["qc"] = {"rows_raw": len(df)}
    return df[["ts", "open", "high", "low", "close", "volume"]].reset_index(drop=True)


# ----------------------------------------------------------------------------- grid
def build(df: pd.DataFrame, cal) -> dict:
    sched = cal.schedule
    close_et = sched["close"].dt.tz_convert("America/New_York")
    close_idx = (close_et.dt.hour * 60 + close_et.dt.minute - 570).to_numpy()
    sess = pd.DatetimeIndex(sched.index).tz_localize(None).normalize()
    sess_pos = pd.Series(np.arange(len(sess)), index=sess)
    sess_close = pd.Series(close_idx, index=sess)

    mins = (df["ts"].dt.hour * 60 + df["ts"].dt.minute - 570).to_numpy()
    day = df["ts"].dt.normalize()
    rth = (mins >= 0) & (mins < 390) & day.isin(sess).to_numpy()
    d = df[rth]
    m = mins[rth]
    dates, didx = np.unique(d["ts"].dt.normalize().to_numpy(), return_inverse=True)
    dates = pd.DatetimeIndex(dates)
    nd = len(dates)
    g = {k: np.full((nd, 390), np.nan) for k in ("o", "h", "l", "c")}
    for k, col in (("o", "open"), ("h", "high"), ("l", "low"), ("c", "close")):
        g[k][didx, m] = d[col].to_numpy(dtype=float)
    cidx = sess_close.reindex(dates).to_numpy().astype(int)
    late = np.arange(390)[None, :] >= cidx[:, None]          # post-market minutes of half days
    for k in g:
        g[k][late] = np.nan
    pos = sess_pos.reindex(dates).to_numpy()
    consec = np.r_[False, np.diff(pos) == 1]                 # previous data row = previous session

    o0 = g["o"][:, 0]
    hi = np.nanmax(g["h"], axis=1)
    lo = np.nanmin(g["l"], axis=1)
    valid_c = ~np.isnan(g["c"])
    last = 389 - np.argmax(valid_c[:, ::-1], axis=1)
    cl = g["c"][np.arange(nd), last]
    coverage = valid_c.sum(axis=1) / cidx
    prev_cl = np.r_[np.nan, cl[:-1]]
    tr = np.where(consec, np.fmax(hi - lo, np.fmax(np.abs(hi - prev_cl), np.abs(lo - prev_cl))), hi - lo)
    atr = pd.Series(tr).ewm(alpha=1 / 14, adjust=False).mean().to_numpy()
    atr_prev = np.r_[np.nan, atr[:-1]]
    atr_prev[:15] = np.nan
    atr_prev[~consec] = np.nan
    gap = (o0 - prev_cl) / atr_prev
    gap[~consec] = np.nan
    h1, l1 = np.r_[np.nan, hi[:-1]], np.r_[np.nan, lo[:-1]]
    h2, l2 = np.r_[np.nan, np.nan, hi[:-2]], np.r_[np.nan, np.nan, lo[:-2]]
    consec2 = consec & np.r_[False, consec[:-1]]
    inside = consec2 & (h1 <= h2) & (l1 >= l2)
    E = cidx - 5                                             # exit minute (15:55 or 12:55)
    ex = g["o"][np.arange(nd), E]
    # fallback: last close before E if the 15:55 bar is missing
    cb = np.where(np.arange(390)[None, :] < E[:, None], g["c"], np.nan)
    vb = ~np.isnan(cb)
    lastb = 389 - np.argmax(vb[:, ::-1], axis=1)
    ex = np.where(np.isnan(ex), cb[np.arange(nd), lastb], ex)
    return dict(g=g, dates=dates, nd=nd, o0=o0, hi=hi, lo=lo, cl=cl, prev_cl=prev_cl, atr_prev=atr_prev,
                gap=gap, inside=inside, consec=consec, E=E, ex=ex, coverage=coverage, cidx=cidx,
                h1=h1, l1=l1)


def first_true(mask: np.ndarray, start: int, stop: np.ndarray) -> np.ndarray:
    """First column index >= start and < stop[row] where mask is True; 10**6 if none."""
    cols = np.arange(mask.shape[1])[None, :]
    mm = mask & (cols >= start) & (cols < stop[:, None])
    any_ = mm.any(axis=1)
    return np.where(any_, mm.argmax(axis=1), 10**6)


def stop_exit(g, rows, k, level, direction):
    """Exit price when the stop is hit at minute k (gap-through: worse of level and bar open)."""
    o = g["o"][rows, k]
    o = np.where(np.isnan(o), level, o)
    return np.where(direction > 0, np.fmin(level, o), np.fmax(level, o))


# ----------------------------------------------------------------------------- setups
def orb5(b: dict, version: str) -> pd.DataFrame:
    g, nd, E = b["g"], b["nd"], b["E"]
    rng_ok = ~np.isnan(g["h"][:, :5]).any(axis=1) & ~np.isnan(b["o0"])
    orh, orl = np.nanmax(g["h"][:, :5], axis=1), np.nanmin(g["l"][:, :5], axis=1)
    rows = np.arange(nd)
    hcol = np.nan_to_num(g["h"], nan=-np.inf)
    lcol = np.nan_to_num(g["l"], nan=np.inf)
    if version == "BRK":
        i = first_true(hcol >= orh[:, None], 5, E)
        j = first_true(lcol <= orl[:, None], 5, E)
        trade = rng_ok & (np.minimum(i, j) < E) & (orh > orl)
        direction = np.where(i < j, 1, -1)
        amb = trade & (i == j)
        k_in = np.minimum(i, j)
        o_in = g["o"][rows, np.minimum(k_in, 389)]
        o_in = np.where(np.isnan(o_in), np.where(direction > 0, orh, orl), o_in)
        entry = np.where(direction > 0, np.fmax(orh, o_in), np.fmin(orl, o_in))
        stop = np.where(direction > 0, orl, orh)
        k_stop = np.where(direction > 0, j, i)             # first touch of the other side
    else:  # DIR
        col = np.sign(g["c"][:, 4] - b["o0"])
        direction = col.astype(int)
        entry = g["o"][:, 5]
        stop = np.where(direction > 0, orl, orh)
        ok_side = np.where(direction > 0, entry > orl, entry < orh)
        trade = rng_ok & (direction != 0) & ~np.isnan(entry) & ok_side & ~np.isnan(g["c"][:, 4])
        js = first_true(lcol <= orl[:, None], 5, E)
        is_ = first_true(hcol >= orh[:, None], 5, E)
        k_stop = np.where(direction > 0, js, is_)
        amb = np.zeros(nd, bool)
    risk = np.abs(entry - stop)
    hit = k_stop < E
    k_safe = np.minimum(k_stop, 389)
    exit_px = np.where(hit, stop_exit(g, rows, k_safe, stop, direction), b["ex"])
    r = direction * (exit_px - entry) / risk
    if version == "BRK":
        r = np.where(amb, -1.0, r)                          # same-minute double trigger: worst case
    out = pd.DataFrame({"date": b["dates"], "R": r, "dir": direction, "entry": entry, "risk": risk,
                        "ret_pb": direction * (exit_px - entry) / entry * 1e4, "amb": amb,
                        "stopped": hit | amb, "gap": b["gap"], "inside": b["inside"]})
    return out[trade & np.isfinite(r) & (risk > 0)].reset_index(drop=True)


def open_drive(b: dict) -> pd.DataFrame:
    g, nd, E = b["g"], b["nd"], b["E"]
    rows = np.arange(nd)
    ok = (~np.isnan(g["c"][:, :30])).sum(axis=1) >= 28
    ok &= ~np.isnan(b["o0"]) & ~np.isnan(g["c"][:, 29]) & ~np.isnan(g["o"][:, 30]) & ~np.isnan(b["atr_prev"])
    mv = g["c"][:, 29] - b["o0"]
    lo30, hi30 = np.nanmin(g["l"][:, :30], axis=1), np.nanmax(g["h"][:, :30], axis=1)
    a = b["atr_prev"]
    up = (mv >= 0.20 * a) & (lo30 >= b["o0"] - 0.05 * a)
    dn = (mv <= -0.20 * a) & (hi30 <= b["o0"] + 0.05 * a)
    direction = np.where(up, 1, np.where(dn, -1, 0))
    entry = g["o"][:, 30]
    stop = np.where(direction > 0, lo30, hi30)
    lcol = np.nan_to_num(g["l"], nan=np.inf)
    hcol = np.nan_to_num(g["h"], nan=-np.inf)
    k = np.where(direction > 0, first_true(lcol <= lo30[:, None], 30, E), first_true(hcol >= hi30[:, None], 30, E))
    hit = k < E
    exit_px = np.where(hit, stop_exit(g, rows, np.minimum(k, 389), stop, direction), b["ex"])
    risk = np.abs(entry - stop)
    r = direction * (exit_px - entry) / risk
    out = pd.DataFrame({"date": b["dates"], "R": r, "dir": direction, "entry": entry, "risk": risk,
                        "ret_pb": direction * (exit_px - entry) / entry * 1e4, "stopped": hit,
                        "gap": b["gap"], "inside": b["inside"]})
    sel = ok & (direction != 0) & np.isfinite(r) & (risk > 0)
    return out[sel].reset_index(drop=True), int(ok.sum())


# ----------------------------------------------------------------------------- stats
def stats(x: np.ndarray) -> dict:
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    n = len(x)
    if n < 3:
        return {"n": n}
    m, sd = x.mean(), x.std(ddof=1)
    se = sd / math.sqrt(n)
    return {"n": n, "mean": round(m, 4), "sd": round(sd, 3), "t": round(m / se, 2),
            "ci95": [round(m - 1.96 * se, 3), round(m + 1.96 * se, 3)]}


def cost_block(t: pd.DataFrame) -> dict:
    res = {"gross": stats(t["R"]), "gross_pb": stats(t["ret_pb"])}
    res["net_0.01usd_per_share_side"] = stats(t["R"] - 0.02 / t["risk"])
    res["net_2pb_rt"] = stats(t["R"] - 2e-4 * t["entry"] / t["risk"])
    for c in (0.35, 0.64, 1.6):
        res[f"net_cfd_{c}pb_rt"] = stats(t["R"] - c * 1e-4 * t["entry"] / t["risk"])
    res["median_stop_pb"] = round(float(np.median(t["risk"] / t["entry"] * 1e4)), 1)
    res["stopped_share"] = round(float(t["stopped"].mean()), 3) if "stopped" in t else None
    return res


def by_sub(t: pd.DataFrame) -> dict:
    y = t["date"].dt.year
    return {k: stats(t.loc[(y >= a) & (y <= b_), "R"]) for k, (a, b_) in SUBPERIODS.items()}


def filter_placebo(pop: np.ndarray, sel_mean: float, k: int, n_iter: int = 2000) -> float:
    """p = share of random same-size subsets of the population with mean >= observed."""
    pop = pop[np.isfinite(pop)]
    if k < 3 or k >= len(pop):
        return float("nan")
    means = np.array([pop[RNG.choice(len(pop), k, replace=False)].mean() for _ in range(n_iter)])
    return round(float((means >= sel_mean).mean()), 4)


# ----------------------------------------------------------------------------- level placebo (A04)
def level_fade(b: dict, level: np.ndarray, side: int, horizon: int = 30) -> np.ndarray:
    """Fade the first touch of a level after 09:35. side=+1: resistance above the open (short fade),
    side=-1: support below the open (long fade). Return in ATR units after `horizon` minutes."""
    g, nd, E = b["g"], b["nd"], b["E"]
    rows = np.arange(nd)
    o0, a = b["o0"], b["atr_prev"]
    if side > 0:
        approach = o0 < level
        k = first_true(np.nan_to_num(g["h"], nan=-np.inf) >= level[:, None], 5, E - horizon)
    else:
        approach = o0 > level
        k = first_true(np.nan_to_num(g["l"], nan=np.inf) <= level[:, None], 5, E - horizon)
    ok = approach & (k < E - horizon) & np.isfinite(a) & np.isfinite(level)
    kk = np.minimum(k + horizon, 389)
    later = g["c"][rows, kk]
    fade = np.where(side > 0, level - later, later - level) / a
    return fade[ok & np.isfinite(later)]


def level_test(b: dict, lvl_hi: np.ndarray, lvl_lo: np.ndarray, n_iter: int = 300) -> dict:
    act = np.r_[level_fade(b, lvl_hi, +1), level_fade(b, lvl_lo, -1)]
    a = b["atr_prev"]
    plac = []
    for _ in range(n_iter):
        d1 = RNG.uniform(0.1, 0.5, b["nd"]) * RNG.choice([-1, 1], b["nd"])
        d2 = RNG.uniform(0.1, 0.5, b["nd"]) * RNG.choice([-1, 1], b["nd"])
        p = np.r_[level_fade(b, lvl_hi + d1 * a, +1), level_fade(b, lvl_lo + d2 * a, -1)]
        plac.append(p.mean())
    plac = np.array(plac)
    return {"n_events": int(len(act)), "fade_mean_atr": round(float(act.mean()), 4),
            "reversal_share": round(float((act > 0).mean()), 3),
            "placebo_mean_of_means": round(float(plac.mean()), 4),
            "p_placebo_ge_actual": round(float((plac >= act.mean()).mean()), 3)}


def premarket_levels(df: pd.DataFrame, dates: pd.DatetimeIndex) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    mins = df["ts"].dt.hour * 60 + df["ts"].dt.minute
    pm = df[(mins >= 240) & (mins < 570)]
    gpm = pm.groupby(pm["ts"].dt.normalize()).agg(h=("high", "max"), l=("low", "min"), n=("high", "size"))
    gpm = gpm.reindex(dates)
    ok = gpm["n"].fillna(0).to_numpy() >= 60
    return gpm["h"].to_numpy(), gpm["l"].to_numpy(), ok


# ----------------------------------------------------------------------------- main analysis
def analyse(name: str, df: pd.DataFrame, cal, start_year: int) -> dict:
    b = build(df, cal)
    keep = (b["dates"].year >= start_year)
    res: dict = {"qc": df.attrs.get("qc", {})}
    res["sessions_with_rth_bars"] = int(b["nd"])
    res["sessions_coverage_ge_95pct"] = int((b["coverage"] >= 0.95).sum())
    res["sessions_with_complete_opening_5m"] = int((~np.isnan(b["g"]["h"][:, :5]).any(axis=1)).sum())
    res["first_last_session"] = [str(b["dates"][0].date()), str(b["dates"][-1].date())]
    months = pd.Series(b["dates"]).dt.to_period("M").astype(str)
    allm = pd.period_range(months.iloc[0], months.iloc[-1], freq="M").astype(str)
    res["missing_months"] = sorted(set(allm) - set(months))
    res["sample_from_year"] = start_year

    valid = keep & np.isfinite(b["gap"])
    gabs = np.abs(b["gap"][valid])
    res["share_sessions_abs_gap_ge_0.25"] = round(float((gabs >= 0.25).mean()), 4)
    res["n_sessions_with_gap_measure"] = int(valid.sum())
    vin = keep & b["consec"] & np.r_[False, b["consec"][:-1]]
    res["share_sessions_inside_day"] = round(float(b["inside"][vin].mean()), 4)

    # A08: same-day gap fill by |gap|/ATR bucket
    up = b["o0"] > b["prev_cl"]
    filled = np.where(up, b["lo"] <= b["prev_cl"], b["hi"] >= b["prev_cl"])
    edges = [0, 0.1, 0.25, 0.5, 0.75, 1.0, np.inf]
    fill = {}
    for lo_, hi_ in zip(edges[:-1], edges[1:]):
        s = valid & (np.abs(b["gap"]) >= lo_) & (np.abs(b["gap"]) < hi_) & (b["o0"] != b["prev_cl"])
        fill[f"[{lo_},{hi_})"] = {"n": int(s.sum()), "filled_same_day": round(float(filled[s].mean()), 3)}
    res["gap_fill_same_day"] = fill

    # A05 first candle
    g = b["g"]
    colour = np.sign(g["c"][:, 4] - b["o0"])
    rest = np.sign(b["cl"] - g["c"][:, 4])
    s = keep & (colour != 0) & (rest != 0) & np.isfinite(colour) & np.isfinite(rest)
    res["first_candle_hit_rate_rest_of_day"] = {"n": int(s.sum()), "hit": round(float((colour[s] == rest[s]).mean()), 4)}

    for ver in ("BRK", "DIR"):
        t = orb5(b, ver)
        t = t[t["date"].dt.year >= start_year].reset_index(drop=True)
        gm = np.abs(t["gap"]) >= 0.25
        ng = np.abs(t["gap"]) < 0.25
        blk = {"all_days": cost_block(t), "all_days_sub": by_sub(t),
               "gap": cost_block(t[gm]), "gap_sub": by_sub(t[gm]), "no_gap": cost_block(t[ng]),
               "inside": cost_block(t[t["inside"]]), "inside_sub": by_sub(t[t["inside"]]),
               "not_inside": stats(t.loc[~t["inside"], "R"]),
               "gap_or_inside": cost_block(t[gm | t["inside"]]),
               "inside_without_gap": stats(t.loc[t["inside"] & ng, "R"]),
               "ambiguous_share": round(float(t["amb"].mean()), 4) if ver == "BRK" else 0.0}
        pop = t.loc[np.isfinite(t["gap"]), "R"].to_numpy()
        blk["p_filter_gap"] = filter_placebo(pop, t.loc[gm, "R"].mean(), int(gm.sum()))
        blk["p_filter_inside"] = filter_placebo(t["R"].to_numpy(), t.loc[t["inside"], "R"].mean(),
                                                int(t["inside"].sum()))
        if name == "QQQ":
            blk["years"] = {str(y): stats(t.loc[t["date"].dt.year == y, "R"]) for y in sorted(t["date"].dt.year.unique())}
        res[f"ORB5_{ver}"] = blk

    od, n_od_ok = open_drive(b)
    od = od[od["date"].dt.year >= start_year].reset_index(drop=True)
    gm = np.abs(od["gap"]) >= 0.25
    res["open_drive"] = {"share_of_sessions": round(len(od) / max(1, int((keep & np.isfinite(b["atr_prev"])).sum())), 4),
                         **cost_block(od), "sub": by_sub(od), "with_gap": stats(od.loc[gm, "R"]),
                         "without_gap": stats(od.loc[~gm & np.isfinite(od["gap"]), "R"]),
                         "without_gap_or_inside": stats(od.loc[~gm & ~od["inside"] & np.isfinite(od["gap"]), "R"]),
                         "share_with_gap": round(float(gm.mean()), 3)}
    # A22: stop width open drive vs ORB-5 (BRK, same sample)
    t = orb5(b, "BRK")
    t = t[t["date"].dt.year >= start_year]
    res["stop_width_pb_median"] = {"ORB5_BRK": round(float(np.median(t["risk"] / t["entry"] * 1e4)), 1),
                                   "open_drive": round(float(np.median(od["risk"] / od["entry"] * 1e4)), 1)}

    # A04 levels: previous-day high/low (all) and pre-market high/low (where >= 60 pre-market bars)
    sub = dict(b)
    for k in ("o0", "atr_prev"):
        sub[k] = np.where(keep, b[k], np.nan)
    res["level_PDH_PDL"] = level_test(sub, b["h1"], b["l1"])
    pmh, pml, pm_ok = premarket_levels(df, b["dates"])
    sub2 = dict(sub)
    sub2["atr_prev"] = np.where(pm_ok, sub["atr_prev"], np.nan)
    res["level_premarket_HL"] = level_test(sub2, pmh, pml) if pm_ok[keep].sum() > 100 else {"n_sessions": int(pm_ok[keep].sum())}
    res["level_premarket_HL"]["sessions_with_premarket"] = int(pm_ok[keep].sum())
    return res


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--spy", required=True)
    ap.add_argument("--qqq", required=True)
    a = ap.parse_args()
    cal = xc.get_calendar("XNYS", start="2000-01-01", end="2027-12-31")
    out = {"QQQ_2024_2026": analyse("QQQ", load_qqq(a.qqq), cal, 2024),
           "SPY_2001_2026": analyse("SPY", load_spy(a.spy), cal, 2001)}
    OUT_DIR.mkdir(exist_ok=True)
    (OUT_DIR / "open_setups.json").write_text(json.dumps(out, indent=1, default=str) + "\n")
    print(json.dumps(out, indent=1, default=str))


if __name__ == "__main__":
    main()
