"""B. Opening-range analogues on Binance perps (15m bars): New York open and 00:00 UTC.

Pre-registered rules (fixed before looking at any result of this script):
- OR bar = first 15m bar of the session. NY session = NYSE day, 09:30 ET open to the NYSE close
  (13:30/14:30 UTC by US DST; early closes respected). UTC session = 00:00 to 24:00, every day.
- ORB-DIR (Zarattini-Aziz analogue): direction = colour of the OR bar (doji = no trade); entry at
  the open of the next bar; stop at the opposite extreme of the OR bar; no target ("let it run");
  exit at the close of the last bar of the session.
- ORB-BRK (classic): after the OR bar closes, buy-stop at OR high and sell-stop at OR low, first
  trigger only; stop at the other side of the OR; exit at the session close.
- Fills: stop fills gap-aware (min(stop, bar open) for longs); a bar that touches both OR sides
  before the position is known counts as -1R (worst case); entries through a gap fill at the open.
- Context (known before the open of day D): inside day on D-1 (UTC daily bars); gap analogue =
  (session open - last NYSE close) / ATR14(D-1) with |gap| >= 0.25 ATR.
- Day types: trend (close D-1 vs SMA50), volatility tercile (ATR14/close vs trailing 365 d),
  FOMC and CPI days, weekend (UTC session only).
- Costs: round trip in bp (gross / maker 4 / mixed 9 / taker 14) converted to R with the trade's
  own risk; perpetual funding paid/received at every 00/08/16 UTC settlement held.
Placebos: (1) time: same rule started at each of the 96 quarter hours of the day; (2) direction:
random direction with the same stop distance (ORB-DIR); (3) filter: random day subsets of the
same size as each context.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from common import (COSTS_RT_BP, N_PERM, RESULTS, SEED, SUBPERIODS, SYMBOLS, bar_index,
                    daily_context, fmt, load_15m, load_calendar, load_funding, save_json,
                    subperiod, summarize)

CONTEXTS = ("all", "inside", "gap", "gap_small", "ctx_any", "ctx_none")


def gather(arr: np.ndarray, starts: np.ndarray, width: int) -> np.ndarray:
    idx = starts[:, None] + np.arange(width)[None, :]
    out = np.full(idx.shape, np.nan)
    ok = (idx >= 0) & (idx < len(arr))
    out[ok] = arr[idx[ok]]
    return out


class Bars:
    def __init__(self, df: pd.DataFrame, funding: pd.Series):
        self.grid = df.index
        self.o, self.h, self.l, self.c = (df[k].to_numpy() for k in ("open", "high", "low", "close"))
        fg = np.zeros(len(df))
        pos = bar_index(self.grid, funding.index)
        keep = (pos >= 0) & np.isin(funding.index.hour, (0, 8, 16)) & (funding.index.minute == 0)
        fg[pos[keep]] = funding.to_numpy()[keep]
        self.cumf = np.cumsum(fg)  # cumf[j] = sum of settlements at bar starts <= j

    def window(self, s: np.ndarray, width: int):
        return [gather(a, s, width) for a in (self.o, self.h, self.l, self.c)]


def _first(mask: np.ndarray):
    anyhit = mask.any(axis=1)
    return anyhit, np.argmax(mask, axis=1)


def orb_dir(b: Bars, s: np.ndarray, n: np.ndarray, flip: bool = False) -> dict:
    W = int(n.max())
    o, h, l, c = b.window(s, W)
    rows = np.arange(len(s))
    cols = np.arange(W)[None, :]
    inwin = cols < n[:, None]
    complete = (np.isfinite(o) | ~inwin).all(1) & (np.isfinite(c) | ~inwin).all(1)
    d = np.sign(c[:, 0] - o[:, 0])
    E = o[:, 1]
    risk = np.where(d > 0, E - l[:, 0], h[:, 0] - E)
    valid = complete & (d != 0) & (risk > 0)
    dd = -d if flip else d  # flip = opposite direction with the SAME stop distance (placebo)
    stop = E - dd * risk
    post = inwin & (cols >= 1)
    hit = np.where((dd > 0)[:, None], l <= stop[:, None], h >= stop[:, None]) & post
    anyhit, j = _first(hit)
    oj = o[rows, j]
    fill = np.where(dd > 0, np.minimum(stop, oj), np.maximum(stop, oj))
    exitp = np.where(anyhit, fill, c[rows, n - 1])
    last = np.where(anyhit, j, n - 1)
    R = dd * (exitp - E) / risk
    return {"valid": valid, "dir": dd, "E": E, "risk": risk, "R": R, "stopped": anyhit,
            "amb": np.zeros(len(s), bool), "entry_col": np.ones(len(s), int), "last_col": last}


def orb_brk(b: Bars, s: np.ndarray, n: np.ndarray) -> dict:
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
    trig, j = _first(up | dn)
    oj, lj, hj = o[rows, j], l[rows, j], h[rows, j]
    upj, dnj = up[rows, j], dn[rows, j]
    side = np.where(oj >= H0, 1, np.where(oj <= L0, -1, np.where(upj & ~dnj, 1, np.where(dnj & ~upj, -1, 0))))
    amb = trig & (side == 0)
    E = np.where(side > 0, np.maximum(H0, oj), np.where(side < 0, np.minimum(L0, oj), H0))
    stop = np.where(side > 0, L0, H0)
    # same-bar stop is only certain when the entry happened at the bar open (gap through the level)
    same = ((side > 0) & (oj >= H0) & (lj <= L0)) | ((side < 0) & (oj <= L0) & (hj >= H0))
    after = inwin & (cols > j[:, None])
    hit = np.where((side > 0)[:, None], l <= stop[:, None], h >= stop[:, None]) & after
    anyhit, k = _first(hit)
    ok_ = o[rows, k]
    fill = np.where(side > 0, np.minimum(stop, ok_), np.maximum(stop, ok_))
    exitp = np.where(same, stop, np.where(anyhit, fill, c[rows, n - 1]))
    R = np.where(amb, -1.0, side * (exitp - E) / risk)
    stopped = amb | same | anyhit
    last = np.where(amb | same, j, np.where(anyhit, k, n - 1))
    valid = complete & (risk > 0) & trig
    return {"valid": valid, "dir": np.where(amb, 1, side), "E": E, "risk": risk, "R": R,
            "stopped": stopped, "amb": amb, "entry_col": j, "last_col": last}


def add_costs(res: dict, b: Bars, s: np.ndarray) -> pd.DataFrame:
    E, risk = res["E"], res["risk"]
    risk_bp = risk / E * 1e4
    # funding settlements strictly after the entry bar start and up to the last bar in position
    a = s + res["entry_col"]
    z = s + res["last_col"]
    fund = b.cumf[np.clip(z, 0, len(b.cumf) - 1)] - b.cumf[np.clip(a, 0, len(b.cumf) - 1)]
    fund_R = res["dir"] * fund * E / risk  # long pays positive funding
    out = pd.DataFrame({"valid": res["valid"], "dir": res["dir"], "risk_bp": risk_bp,
                        "gross_R": res["R"], "gross_bp": res["R"] * risk_bp, "fund_R": fund_R,
                        "stopped": res["stopped"], "amb": res["amb"]})
    for k, bp in COSTS_RT_BP.items():
        out[f"net_{k}_R"] = out.gross_R - bp / out.risk_bp - (0 if k == "gross" else out.fund_R)
    return out


def sessions(kind: str, grid: pd.DatetimeIndex, cal: pd.DataFrame):
    """Session table: date, start/end bar positions and the last NYSE close before the start."""
    if kind == "NY":
        t = cal[(cal.open_utc >= grid[0] + pd.Timedelta(days=2)) & (cal.close_utc <= grid[-1])]
        dates, start, end = t.index, t.open_utc, t.close_utc
    else:
        days = pd.date_range(grid[0].normalize() + pd.Timedelta(days=2), grid[-1].normalize() - pd.Timedelta(days=1), freq="1D", tz="UTC")
        dates, start, end = days, days, days + pd.Timedelta(days=1)
    closes = cal.close_utc.to_numpy()
    k = np.searchsorted(closes, pd.DatetimeIndex(start).to_numpy(), side="left") - 1
    prev_close = pd.DatetimeIndex(closes[np.clip(k, 0, None)])
    s = bar_index(grid, start)
    e = bar_index(grid, pd.DatetimeIndex(end) - pd.Timedelta(minutes=15)) + 1
    return pd.DataFrame({"date": dates, "start": np.asarray(start), "s": s, "n": e - s,
                         "prev_close_bar": bar_index(grid, prev_close) - 1})


def run_symbol(sym: str, cal: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    df = load_15m(sym)
    b = Bars(df, load_funding(sym))
    ctx = daily_context(sym)
    trades, placebo = [], {}
    for sess in ("NY", "UTC"):
        st = sessions(sess, df.index, cal)
        st = st[(st.s >= 0) & (st.n > 2)].reset_index(drop=True)
        s, n = st.s.to_numpy(), st.n.to_numpy()
        c = ctx.reindex(pd.DatetimeIndex(st.date))
        prev_close = np.where(st.prev_close_bar >= 0, b.c[np.clip(st.prev_close_bar, 0, None)], np.nan)
        gap = (b.o[s] - prev_close) / c.atr14.to_numpy()
        for kind, fn in (("DIR", orb_dir), ("BRK", orb_brk)):
            res = fn(b, s, n)
            t = add_costs(res, b, s)
            t["sym"], t["session"], t["kind"] = sym, sess, kind
            t["date"] = pd.DatetimeIndex(st.date)
            t["gap_atr"] = gap
            for col in ("inside_prev", "trend_up", "vol_tercile", "fomc", "cpi", "weekday"):
                t[col] = c[col].to_numpy()
            if kind == "DIR":  # direction placebo needs the opposite outcome with the same stop
                t["opp_R"] = orb_dir(b, s, n, flip=True)["R"]
            trades.append(t[t.valid])
            # time placebo: same rule started at every quarter hour, same dates, same length
            base = pd.DatetimeIndex(st.date)
            means = {}
            nfix = np.full(len(st), int(np.median(n)))
            for q in range(96):
                start = base + pd.Timedelta(minutes=15 * q)
                sq = bar_index(df.index, start)
                ok = (sq >= 0) & (sq + nfix < len(df))
                r = fn(b, sq[ok], nfix[ok])
                tq = add_costs(r, b, sq[ok])
                tq = tq[tq.valid]
                means[f"{q // 4:02d}:{(q % 4) * 15:02d}"] = float(tq.gross_R.mean())
            placebo[f"{sess}_{kind}"] = means
    return pd.concat(trades, ignore_index=True), placebo


def ctx_mask(t: pd.DataFrame, name: str) -> np.ndarray:
    inside = t.inside_prev.to_numpy() == 1
    gap = np.abs(t.gap_atr.to_numpy()) >= 0.25
    gap_known = np.isfinite(t.gap_atr.to_numpy())
    return {"all": np.ones(len(t), bool), "inside": inside, "gap": gap & gap_known,
            "gap_small": (~gap) & gap_known, "ctx_any": inside | (gap & gap_known),
            "ctx_none": (~inside) & (~gap) & gap_known}[name]


def summarize_group(t: pd.DataFrame) -> dict:
    out = {"n": int(len(t))}
    if len(t) < 5:
        return out
    for k in ("gross", "maker", "taker"):
        out[k] = summarize(t[f"net_{k}_R"].to_numpy())
    out["gross_bp"] = summarize(t.gross_bp.to_numpy())
    out["mixed"] = summarize(t["net_mixed_R"].to_numpy())
    out["risk_bp_median"] = float(t.risk_bp.median())
    out["cost_taker_R_median"] = float((COSTS_RT_BP["taker"] / t.risk_bp).median())
    out["stopped_pct"] = float(100 * t.stopped.mean())
    out["amb_pct"] = float(100 * t.amb.mean())
    out["fund_R_mean"] = float(t.fund_R.mean())
    return out


def analyse(trades: pd.DataFrame, placebo: dict) -> dict:
    rng = np.random.default_rng(SEED)
    out = {}
    for (sym, sess, kind), t in trades.groupby(["sym", "session", "kind"]):
        key = f"{sym}|{sess}|{kind}"
        r = {"contexts": {}, "subperiods": {}, "daytypes": {}}
        allR = t.gross_R.to_numpy()
        for cname in CONTEXTS:
            m = ctx_mask(t, cname)
            g = summarize_group(t[m])
            # filter placebo: random subsets of the same size drawn from all sessions
            if cname != "all" and m.sum() >= 5:
                k = int(m.sum())
                sims = np.array([allR[rng.choice(len(allR), k, replace=False)].mean() for _ in range(N_PERM)])
                g["p_filter"] = float((sims >= allR[m].mean()).mean())
            r["contexts"][cname] = g
            if cname in ("all", "inside", "gap", "ctx_none"):
                sp = subperiod(t.date)
                r["subperiods"][cname] = {p: summarize_group(t[m & (sp == p)]) for p in SUBPERIODS}
        if kind == "DIR":  # direction placebo: random direction, same stop distance
            opp = t.opp_R.to_numpy()
            obs = allR.mean()
            sims = np.array([np.where(rng.random(len(allR)) < 0.5, allR, opp).mean() for _ in range(N_PERM)])
            r["p_direction"] = float((sims >= obs).mean())
            r["opp_mean_R"] = float(np.nanmean(opp))
        pl = placebo[f"{sess}_{kind}"]
        vals = np.array(list(pl.values()))
        obs = float(allR.mean())
        r["time_placebo"] = {"obs_gross_R": obs, "pct_rank": float((vals < obs).mean()),
                             "placebo_median": float(np.median(vals)), "placebo_max": float(vals.max()),
                             "best_slots": sorted(pl, key=pl.get, reverse=True)[:5]}
        dt = {"trend_up": t.trend_up == 1, "trend_down": t.trend_up == 0,
              "vol_low": t.vol_tercile == 0, "vol_mid": t.vol_tercile == 1, "vol_high": t.vol_tercile == 2,
              "fomc": t.fomc == True, "cpi": t.cpi == True,  # noqa: E712
              "no_event": (t.fomc == False) & (t.cpi == False)}  # noqa: E712
        if sess == "UTC":
            dt["weekend"] = t.weekday >= 5
            dt["weekday"] = t.weekday < 5
        r["daytypes"] = {k: summarize_group(t[v.to_numpy()]) for k, v in dt.items()}
        # descriptive: the MT5 playbook cost gate (cost/R <= 0.10) applied with each fee level
        r["cost_gate"] = {lvl: {"share": float((COSTS_RT_BP[lvl] / t.risk_bp <= 0.10).mean()),
                                **summarize_group(t[(COSTS_RT_BP[lvl] / t.risk_bp <= 0.10).to_numpy()])}
                          for lvl in ("maker", "taker")}
        out[key] = r
    return out


def write_md(res: dict) -> None:
    L = ["# B. ORB en Binance (perpetuos, 15m)", "",
         "R = múltiplos del riesgo inicial. Celdas: media [IC95 bootstrap] (t). Neto = tras coste ida y vuelta y funding.", ""]
    for key, r in res.items():
        L += [f"## {key}", "", "| contexto | n | bruto R | neto maker R | neto taker R | bruto pb | riesgo pb (mediana) | coste taker R (mediana) | % stop | % ambiguo | p filtro |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
        for c, g in r["contexts"].items():
            if g["n"] < 5:
                L.append(f"| {c} | {g['n']} | | | | | | | | | |")
                continue
            L.append(f"| {c} | {g['n']} | {fmt(g['gross'])} | {fmt(g['maker'])} | {fmt(g['taker'])} | {fmt(g['gross_bp'], nd=1)} | "
                     f"{g['risk_bp_median']:.0f} | {g['cost_taker_R_median']:.2f} | {g['stopped_pct']:.0f} | {g['amb_pct']:.1f} | {g.get('p_filter', float('nan')):.3f} |")
        tp = r["time_placebo"]
        L += ["", f"Placebo de hora: bruto observado {tp['obs_gross_R']:+.3f} R, percentil {100 * tp['pct_rank']:.0f} entre 96 horas de inicio "
                  f"(mediana placebo {tp['placebo_median']:+.3f}, máx {tp['placebo_max']:+.3f}; mejores {', '.join(tp['best_slots'])})."]
        if "p_direction" in r:
            L.append(f"Placebo de dirección (misma distancia de stop, dirección aleatoria): p = {r['p_direction']:.3f}; media de la dirección opuesta {r['opp_mean_R']:+.3f} R.")
        L += ["", "| subperiodo | contexto | n | bruto R | neto taker R |", "|---|---|---|---|---|"]
        for c, sp in r["subperiods"].items():
            for p, g in sp.items():
                if g["n"] >= 5:
                    L.append(f"| {p} | {c} | {g['n']} | {fmt(g['gross'])} | {fmt(g['taker'])} |")
        L += ["", "| tipo de día | n | bruto R | neto maker R | neto taker R |", "|---|---|---|---|---|"]
        for k, g in r["daytypes"].items():
            if g["n"] >= 5:
                L.append(f"| {k} | {g['n']} | {fmt(g['gross'])} | {fmt(g['maker'])} | {fmt(g['taker'])} |")
        L.append("")
    (RESULTS / "b_orb.md").write_text("\n".join(L))


def main() -> None:
    np.seterr(divide="ignore", invalid="ignore")  # invalid sessions are dropped via `valid`
    cal = load_calendar()
    allt, pl = [], {}
    for sym in SYMBOLS:
        t, p = run_symbol(sym, cal)
        allt.append(t)
        for k, v in p.items():
            pl[k] = v
        res_sym = analyse(t, p)
        pl_sym = res_sym
        print(sym, {k: round(v["contexts"]["all"]["gross"]["mean"], 3) for k, v in pl_sym.items()})
        save_json(pl_sym, f"b_orb_{sym}.json")
    res = {}
    for sym in SYMBOLS:
        import json
        res.update(json.loads((RESULTS / f"b_orb_{sym}.json").read_text()))
    save_json(res, "b_orb.json")
    for sym in SYMBOLS:
        (RESULTS / f"b_orb_{sym}.json").unlink()
    write_md(res)


if __name__ == "__main__":
    main()
