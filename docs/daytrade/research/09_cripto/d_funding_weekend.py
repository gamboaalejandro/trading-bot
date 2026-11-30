"""D. Funding windows, weekend / CME gap, and extreme 15m moves (liquidation-cascade proxy).

Pre-registered tests:
- FUND: returns over [t-1h, t) and [t, t+1h) around every 00/08/16 UTC settlement vs the same
  windows around the other full hours; conditioned on the PREVIOUS settled rate F(t-8h) (known
  before the window opens). Trades: PRE = -sign(F) over [t-1h, t); POST = +sign(F) over
  [t, t+1h), only when F(t-8h) > 0.01% or < 0 (outside the base rate). No funding is paid.
- CME: weekend move g = Binance price at CME reopen (Sunday 17:00 CT) vs CME close (Friday
  16:00 CT). Race from the reopen: back to the Friday close (gap fill) vs a symmetric level on
  the other side, until the next Friday close; both touched in one bar = stop (worst case).
  Placebo: the same race for a Tuesday 16:00 CT -> Thursday 17:00 CT pseudo-gap (same length).
  FADE trade when |g| >= 0.25 ATR: target = Friday close, stop = symmetric, time exit Friday.
- SHOCK: a 15m return beyond 4 sigma (sigma = std of the previous 30 days of 15m returns,
  shifted), declustered 4h; trade the rebound (opposite side) from the next bar open for 1h,
  4h and 24h, funding included for the 24h hold.
Outputs results/d_funding_weekend.{json,md}.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from common import (COSTS_RT_BP, SUBPERIODS, SYMBOLS, RESULTS, bar_index, daily_context, fmt,
                    load_15m, load_funding, save_json, subperiod, summarize)

HOUR = pd.Timedelta(hours=1)


def price_at(c, grid, ts):
    i = bar_index(grid, pd.DatetimeIndex(ts)) - 1
    return np.where(i >= 0, c[np.clip(i, 0, None)], np.nan)


# ----------------------------------------------------------------------------- funding
def funding_windows(df: pd.DataFrame, fund: pd.Series) -> dict:
    g, c = df.index, df.close.to_numpy()
    hours = pd.date_range(g[0].ceil("1h") + 9 * HOUR, g[-1].floor("1h") - 2 * HOUR, freq="1h", tz="UTC")
    pre = np.log(price_at(c, g, hours) / price_at(c, g, hours - HOUR)) * 1e4
    post = np.log(price_at(c, g, hours + HOUR) / price_at(c, g, hours)) * 1e4
    is_set = np.isin(hours.hour, (0, 8, 16))
    f8 = fund[np.isin(fund.index.hour, (0, 8, 16)) & (fund.index.minute == 0)]
    flag = f8.reindex(hours - pd.Timedelta(hours=8)).to_numpy()  # previous settlement, ex-ante
    out = {"settlement": {"pre": summarize(pre[is_set]), "post": summarize(post[is_set])},
           "other_hours": {"pre": summarize(pre[~is_set]), "post": summarize(post[~is_set])}}
    buckets = {"F<0": flag < 0, "0<=F<=0.01%": (flag >= 0) & (flag <= 1e-4),
               "0.01%<F<0.03%": (flag > 1e-4) & (flag < 3e-4), "F>=0.03%": flag >= 3e-4}
    out["by_bucket"] = {k: {"n": int((m & is_set).sum()), "pre": summarize(pre[m & is_set]),
                            "post": summarize(post[m & is_set])} for k, m in buckets.items()}
    active = is_set & np.isfinite(flag) & ((flag > 1e-4) | (flag < 0))
    sgn = np.sign(flag)
    trades = {"PRE": -sgn * pre, "POST": sgn * post}
    sp = subperiod(hours)
    for name, x in trades.items():
        r = {k: summarize(x[active] - bp) for k, bp in COSTS_RT_BP.items()}
        r["by_sub"] = {p: summarize(x[active & (sp == p)]) for p in SUBPERIODS}
        out[name] = r
    return out


# ------------------------------------------------------------------------- CME weekend
def race(df, start_ts, ref_ts, horizon_ts, atr) -> pd.DataFrame:
    """Race from start_ts: back to the price at ref_ts (target) vs symmetric level (stop)."""
    g = df.index
    o, h, l, c = (df[k].to_numpy() for k in ("open", "high", "low", "close"))
    p_ref = price_at(c, g, ref_ts)
    p0 = price_at(c, g, start_ts)
    s = bar_index(g, start_ts)
    e = bar_index(g, horizon_ts)
    rows = []
    for i in range(len(s)):
        if s[i] < 0 or e[i] < 0 or not np.isfinite(p0[i] * p_ref[i]):
            continue
        gap = p0[i] - p_ref[i]
        if gap == 0:
            continue
        d = -np.sign(gap)  # fade direction
        tgt, stp = p_ref[i], p0[i] + gap
        hh, ll, oo = h[s[i]:e[i]], l[s[i]:e[i]], o[s[i]:e[i]]
        if not (np.isfinite(hh).all() and np.isfinite(ll).all()):
            continue
        hit_t = (ll <= tgt) if d < 0 else (hh >= tgt)
        hit_s = (hh >= stp) if d < 0 else (ll <= stp)
        jt = np.argmax(hit_t) if hit_t.any() else 10 ** 9
        js = np.argmax(hit_s) if hit_s.any() else 10 ** 9
        filled_24 = hit_t[:96].any()
        if js <= jt and js < 10 ** 9:  # stop first (ties = stop, worst case)
            fill = max(stp, oo[js]) if d < 0 else min(stp, oo[js])
            res, R = "stop", d * (fill - p0[i]) / abs(gap)
        elif jt < 10 ** 9:
            res, R = "target", 1.0
        else:
            res, R = "time", d * (c[e[i] - 1] - p0[i]) / abs(gap)
        rows.append({"start": start_ts[i], "gap_bp": gap / p_ref[i] * 1e4, "gap_atr": abs(gap) / atr[i],
                     "res": res, "R": R, "filled_any": bool(hit_t.any()), "filled_24h": bool(filled_24)})
    return pd.DataFrame(rows)


def cme(df: pd.DataFrame, ctx: pd.DataFrame) -> dict:
    g = df.index
    fridays = pd.date_range(g[0] + pd.Timedelta(days=7), g[-1] - pd.Timedelta(days=8), freq="W-FRI")
    def ct(days, hhmm, add_days):
        return pd.DatetimeIndex([pd.Timestamp(f"{(d + pd.Timedelta(days=add_days)):%Y-%m-%d} {hhmm}",
                                              tz="America/Chicago").tz_convert("UTC") for d in days])
    fri_close = ct(fridays, "16:00", 0)
    sun_open = ct(fridays, "17:00", 2)
    next_fri = ct(fridays, "16:00", 7)
    tue_close = ct(fridays, "16:00", 4)   # Tuesday after the weekend
    thu_open = ct(fridays, "17:00", 6)
    tue_next = ct(fridays, "16:00", 11)
    atr_w = ctx.atr14.reindex(sun_open.normalize()).to_numpy()
    atr_p = ctx.atr14.reindex(thu_open.normalize()).to_numpy()
    wk = race(df, sun_open, fri_close, next_fri, atr_w)
    pl = race(df, thu_open, tue_close, tue_next, atr_p)
    out = {}
    for name, t in (("weekend", wk), ("placebo_tue_thu", pl)):
        r = {"n": int(len(t))}
        for lab, m in (("all", np.ones(len(t), bool)), ("lt0.25", t.gap_atr < 0.25),
                       ("0.25-0.5", (t.gap_atr >= 0.25) & (t.gap_atr < 0.5)), ("ge0.5", t.gap_atr >= 0.5)):
            tt = t[m]
            if len(tt) < 5:
                continue
            r[lab] = {"n": int(len(tt)), "target_first": float((tt.res == "target").mean()),
                      "stop_first": float((tt.res == "stop").mean()), "time": float((tt.res == "time").mean()),
                      "filled_any": float(tt.filled_any.mean()), "filled_24h": float(tt.filled_24h.mean()),
                      "median_gap_bp": float(tt.gap_bp.abs().median())}
        trade = t[t.gap_atr >= 0.25]
        cost_R = {k: bp / trade.gap_bp.abs() for k, bp in COSTS_RT_BP.items()}
        r["fade"] = {k: summarize((trade.R - v).to_numpy()) for k, v in cost_R.items()}
        r["fade_by_sub"] = {p: summarize(trade.R[subperiod(trade.start) == p].to_numpy()) for p in SUBPERIODS}
        out[name] = r
    # does the weekend move predict the next 24h (Sunday reopen -> Monday CME close)?
    c = df.close.to_numpy()
    mon_close = ct(fridays, "16:00", 3)
    gw = np.log(price_at(c, g, sun_open) / price_at(c, g, fri_close))
    nxt = np.log(price_at(c, g, mon_close) / price_at(c, g, sun_open))
    m = np.isfinite(gw) & np.isfinite(nxt)
    out["weekend_to_monday"] = {"corr": float(np.corrcoef(gw[m], nxt[m])[0, 1]), "n": int(m.sum()),
                                "fade_gross_bp": summarize(-np.sign(gw[m]) * nxt[m] * 1e4)}
    return out


# ------------------------------------------------------------------------------- shocks
def shocks(df: pd.DataFrame, fund: pd.Series, k: float = 4.0) -> dict:
    g = df.index
    o, c = df.open.to_numpy(), df.close.to_numpy()
    r = np.log(df.close).diff()
    sig = r.rolling(2880, min_periods=2000).std().shift(1).to_numpy()
    rv = r.to_numpy()
    z = rv / sig
    ev, last = [], {1: -10 ** 9, -1: -10 ** 9}
    for i in np.flatnonzero(np.abs(z) >= k):
        sgn = int(np.sign(z[i]))
        if i - last[sgn] >= 16 and i + 97 < len(c):
            ev.append((i, sgn))
            last[sgn] = i
    f8 = fund[np.isin(fund.index.hour, (0, 8, 16)) & (fund.index.minute == 0)]
    out = {"n_events": len(ev), "n_down": sum(1 for _, s in ev if s < 0), "n_up": sum(1 for _, s in ev if s > 0)}
    for hname, nb in (("1h", 4), ("4h", 16), ("24h", 96)):
        rows = []
        for i, sgn in ev:
            ent, ex = o[i + 1], c[i + nb]
            if not np.isfinite(ent * ex):
                continue
            d = -sgn  # rebound
            gross = d * np.log(ex / ent) * 1e4
            t0, t1 = g[i + 1], g[i + nb] + pd.Timedelta(minutes=15)
            fsum = f8[(f8.index > t0) & (f8.index < t1)].sum() if nb == 96 else 0.0
            rows.append((g[i], sgn, gross, d * fsum * 1e4))
        t = pd.DataFrame(rows, columns=["ts", "sgn", "gross", "fund"])
        res = {}
        for lab, m in (("all", np.ones(len(t), bool)), ("after_down", t.sgn < 0), ("after_up", t.sgn > 0)):
            tt = t[m]
            res[lab] = {kk: summarize((tt.gross - bp - (0 if kk == "gross" else tt.fund)).to_numpy())
                        for kk, bp in COSTS_RT_BP.items()}
            res[lab]["by_sub"] = {p: summarize(tt.gross[subperiod(tt.ts) == p].to_numpy()) for p in SUBPERIODS}
        drift = np.log(c[nb:] / o[1:len(c) - nb + 1]) * 1e4
        res["unconditional_long_bp"] = float(np.nanmean(drift))
        out[hname] = res
    return out


def main() -> None:
    res = {}
    for sym in SYMBOLS:
        df = load_15m(sym)
        fund = load_funding(sym)
        ctx = daily_context(sym)
        res[sym] = {"funding": funding_windows(df, fund), "cme": cme(df, ctx), "shocks": shocks(df, fund)}
        print(sym, "done")
    save_json(res, "d_funding_weekend.json")
    write_md(res)


def write_md(res: dict) -> None:
    L = ["# D. Funding, fin de semana/CME y shocks de 15m", ""]
    for sym, r in res.items():
        f = r["funding"]
        L += [f"## {sym}", "", "### Ventanas de funding (pb; media [IC95] (t))", "",
              "| ventana | settlement pre | settlement post | otras horas pre | otras horas post |", "|---|---|---|---|---|",
              f"| todas | {fmt(f['settlement']['pre'], nd=2)} | {fmt(f['settlement']['post'], nd=2)} | {fmt(f['other_hours']['pre'], nd=2)} | {fmt(f['other_hours']['post'], nd=2)} |",
              "", "| F previo | n | pre (t-1h→t) | post (t→t+1h) |", "|---|---|---|---|"]
        for k, v in f["by_bucket"].items():
            L.append(f"| {k} | {v['n']} | {fmt(v['pre'], nd=2)} | {fmt(v['post'], nd=2)} |")
        L += ["", "| operación | bruto | maker | taker | 2020-21 | 2022-23 | 2024-26 |", "|---|---|---|---|---|---|---|"]
        for k in ("PRE", "POST"):
            v = f[k]
            L.append(f"| {k} | {fmt(v['gross'], nd=1)} | {fmt(v['maker'], nd=1)} | {fmt(v['taker'], nd=1)} | " +
                     " | ".join(fmt(v['by_sub'][p], nd=1) for p in SUBPERIODS) + " |")
        cm = r["cme"]
        L += ["", "### Hueco del CME (carrera: volver al cierre del viernes vs nivel simétrico)", "",
              "| serie | tramo | n | objetivo primero | stop primero | sin resolver | se rellena alguna vez | en 24h | mediana pb |", "|---|---|---|---|---|---|---|---|---|"]
        for name in ("weekend", "placebo_tue_thu"):
            for lab in ("all", "lt0.25", "0.25-0.5", "ge0.5"):
                v = cm[name].get(lab)
                if v:
                    L.append(f"| {name} | {lab} | {v['n']} | {100 * v['target_first']:.1f}% | {100 * v['stop_first']:.1f}% | {100 * v['time']:.1f}% | "
                             f"{100 * v['filled_any']:.1f}% | {100 * v['filled_24h']:.1f}% | {v['median_gap_bp']:.0f} |")
        for name in ("weekend", "placebo_tue_thu"):
            fd = cm[name]["fade"]
            L.append(f"\nFADE {name} (|g|≥0.25 ATR, R): bruto {fmt(fd['gross'])}; maker {fmt(fd['maker'])}; taker {fmt(fd['taker'])}; "
                     "subperiodos " + ", ".join(f"{p}: {fmt(s)}" for p, s in cm[name]['fade_by_sub'].items()))
        w = cm["weekend_to_monday"]
        L.append(f"\nFin de semana → lunes: corr {w['corr']:+.3f} (n {w['n']}); fade bruto {fmt(w['fade_gross_bp'], nd=1)} pb.")
        sh = r["shocks"]
        L += ["", f"### Shocks de 15m ≥ 4σ (n = {sh['n_events']}: {sh['n_down']} bajistas, {sh['n_up']} alcistas); operación de rebote", "",
              "| horizonte | evento | bruto pb | maker | taker | 2020-21 | 2022-23 | 2024-26 |", "|---|---|---|---|---|---|---|---|"]
        for hname in ("1h", "4h", "24h"):
            for lab in ("all", "after_down", "after_up"):
                v = sh[hname][lab]
                L.append(f"| {hname} | {lab} | {fmt(v['gross'], nd=1)} | {fmt(v['maker'], nd=1)} | {fmt(v['taker'], nd=1)} | " +
                         " | ".join(fmt(v['by_sub'][p], nd=1) for p in SUBPERIODS) + " |")
            L.append(f"| {hname} | deriva incondicional (largo) | {sh[hname]['unconditional_long_bp']:+.1f} | | | | | |")
        L.append("")
    (RESULTS / "d_funding_weekend.md").write_text("\n".join(L))


if __name__ == "__main__":
    main()
