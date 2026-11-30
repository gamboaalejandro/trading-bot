"""C. Intraday momentum: does the first part of the session predict the rest / the close?

Pre-registered specifications (x = predictor, y = return traded with position sign(x)):
- M1 (primary): x = 09:30->10:30 ET; y = 10:30 ET -> NYSE close (rest of the US session).
- M2: x = 09:30->10:30 ET; y = last hour before the NYSE close.
- M3 (Gao, Han, Li, Zhou 2018 spec): x = previous NYSE close -> 10:00 ET; y = last 30 minutes.
- M4 (Shen, Urquhart, Wang 2022 style, 24h day): x = 00:00->00:30 UTC; y = 23:30->24:00 UTC.
- M5 (24h day): x = 00:00->01:00 UTC; y = 01:00->24:00 UTC.
NY variants use full NYSE days only (early closes dropped). Entry at the first bar of y, exit at
its last close (no stop); round-trip costs and funding settlements inside y are charged.
Outputs results/c_momentum.{json,md}.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from common import (COSTS_RT_BP, N_PERM, RESULTS, SEED, SUBPERIODS, SYMBOLS, bar_index,
                    daily_context, fmt, load_15m, load_calendar, load_funding, save_json,
                    subperiod, summarize)

H = pd.Timedelta(hours=1)
M30 = pd.Timedelta(minutes=30)


def price_at(c: np.ndarray, grid, ts) -> np.ndarray:
    i = bar_index(grid, pd.DatetimeIndex(ts)) - 1
    return np.where(i >= 0, c[np.clip(i, 0, None)], np.nan)


def funding_between(grid, fund: pd.Series, a, b) -> np.ndarray:
    """Sum of settlements at times t with a < t < b (position open across t)."""
    f = fund[np.isin(fund.index.hour, (0, 8, 16)) & (fund.index.minute == 0)]
    cs = np.concatenate([[0.0], np.cumsum(f.to_numpy())])
    ti = f.index.asi8
    ia = np.searchsorted(ti, pd.DatetimeIndex(a).asi8, side="right")
    ib = np.searchsorted(ti, pd.DatetimeIndex(b).asi8, side="left")
    return cs[ib] - cs[ia]


def ols(x: np.ndarray, y: np.ndarray) -> dict:
    m = np.isfinite(x) & np.isfinite(y)
    x, y = x[m], y[m]
    X = np.column_stack([np.ones(len(x)), x])
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    e = y - X @ beta
    XtX = np.linalg.inv(X.T @ X)
    V = XtX @ (X.T * e ** 2) @ X @ XtX * len(x) / (len(x) - 2)  # HC1
    r2 = 1 - (e ** 2).sum() / ((y - y.mean()) ** 2).sum()
    return {"b": float(beta[1]), "t_hc1": float(beta[1] / np.sqrt(V[1, 1])), "r2": float(r2), "n": int(len(x))}


def build(sym: str, cal: pd.DataFrame) -> dict[str, pd.DataFrame]:
    df = load_15m(sym)
    g, c = df.index, df.close.to_numpy()
    fund = load_funding(sym)
    out = {}
    full = cal[(~cal.early_close) & (cal.open_utc >= g[0] + pd.Timedelta(days=2)) & (cal.close_utc <= g[-1])]
    prev_close = cal.close_utc.shift(1).reindex(full.index)
    op, cl = full.open_utc, full.close_utc
    specs = {
        "M1": (op, op + H, op + H, cl),
        "M2": (op, op + H, cl - H, cl),
        "M3": (prev_close, op + M30, cl - M30, cl),
    }
    days = pd.date_range(g[0].normalize() + pd.Timedelta(days=2), g[-1].normalize() - pd.Timedelta(days=1), freq="1D", tz="UTC")
    specs_utc = {"M4": (days, days + M30, days + pd.Timedelta(hours=23, minutes=30), days + pd.Timedelta(days=1)),
                 "M5": (days, days + H, days + H, days + pd.Timedelta(days=1))}
    for name, (xa, xb, ya, yb) in {**specs, **specs_utc}.items():
        idx = full.index if name in specs else days
        x = np.log(price_at(c, g, xb) / price_at(c, g, xa))
        y = np.log(price_at(c, g, yb) / price_at(c, g, ya))
        f = funding_between(g, fund, ya, yb)
        out[name] = pd.DataFrame({"x": x, "y": y, "fund": f}, index=pd.DatetimeIndex(idx)).dropna()
    return out


def time_placebo(sym: str, cal: pd.DataFrame) -> dict:
    """M1 rule started at each quarter hour of the day on the same NYSE dates."""
    df = load_15m(sym)
    g, c = df.index, df.close.to_numpy()
    full = cal[(~cal.early_close) & (cal.open_utc >= g[0] + pd.Timedelta(days=2)) & (cal.close_utc <= g[-1])]
    base = pd.DatetimeIndex(full.index)
    res = {}
    for q in range(96):
        a = base + pd.Timedelta(minutes=15 * q)
        x = np.log(price_at(c, g, a + H) / price_at(c, g, a))
        y = np.log(price_at(c, g, a + pd.Timedelta(minutes=390)) / price_at(c, g, a + H))
        v = np.sign(x) * y
        res[f"{q // 4:02d}:{(q % 4) * 15:02d}"] = float(np.nanmean(v) * 1e4)
    return res


def evaluate(t: pd.DataFrame, ctx: pd.DataFrame, rng) -> dict:
    s = np.sign(t.x.to_numpy())
    gross = s * t.y.to_numpy() * 1e4
    fund_bp = s * t.fund.to_numpy() * 1e4
    r = {"ols": ols(t.x.to_numpy(), t.y.to_numpy()), "hit": float((gross > 0).mean())}
    for k, bp in COSTS_RT_BP.items():
        r[k] = summarize(gross - bp - (0 if k == "gross" else fund_bp))
    obs = gross.mean()
    y = t.y.to_numpy() * 1e4
    sims = np.array([(rng.permutation(s) * y).mean() for _ in range(N_PERM)])
    r["p_perm"] = float((sims >= obs).mean())
    sp = subperiod(t.index)
    r["by_sub"] = {p: {"gross": summarize(gross[sp == p]), "taker": summarize((gross - COSTS_RT_BP["taker"] - fund_bp)[sp == p]),
                       "ols": ols(t.x.to_numpy()[sp == p], t.y.to_numpy()[sp == p])} for p in SUBPERIODS}
    c = ctx.reindex(t.index)
    dt = {"trend_up": c.trend_up == 1, "trend_down": c.trend_up == 0, "vol_low": c.vol_tercile == 0,
          "vol_mid": c.vol_tercile == 1, "vol_high": c.vol_tercile == 2, "fomc": c.fomc == True,  # noqa: E712
          "cpi": c.cpi == True, "weekend": c.weekday >= 5}  # noqa: E712
    r["daytypes"] = {k: {"gross": summarize(gross[v.to_numpy()]),
                         "taker": summarize((gross - COSTS_RT_BP["taker"] - fund_bp)[v.to_numpy()])}
                     for k, v in dt.items() if v.sum() >= 5}
    return r


def main() -> None:
    cal = load_calendar()
    rng = np.random.default_rng(SEED)
    res = {}
    for sym in SYMBOLS:
        ctx = daily_context(sym)
        data = build(sym, cal)
        res[sym] = {name: evaluate(t, ctx, rng) for name, t in data.items()}
        pl = time_placebo(sym, cal)
        obs = res[sym]["M1"]["gross"]["mean"]
        vals = np.array(list(pl.values()))
        res[sym]["M1"]["time_placebo"] = {"pct_rank": float((vals < obs).mean()), "median": float(np.median(vals)),
                                          "best": sorted(pl, key=pl.get, reverse=True)[:5]}
        print(sym, {k: round(v["gross"]["mean"], 2) for k, v in res[sym].items()})
    save_json(res, "c_momentum.json")
    L = ["# C. Momentum intradía (pb por operación; media [IC95] (t))", ""]
    for sym, r in res.items():
        L += [f"## {sym}", "", "| spec | n | b (t HC1) | R² | acierto | bruto | neto maker | neto taker | p perm |", "|---|---|---|---|---|---|---|---|---|"]
        for k, v in r.items():
            o = v["ols"]
            L.append(f"| {k} | {o['n']} | {o['b']:+.3f} ({o['t_hc1']:.2f}) | {o['r2']:.4f} | {100 * v['hit']:.1f}% | {fmt(v['gross'], nd=1)} | "
                     f"{fmt(v['maker'], nd=1)} | {fmt(v['taker'], nd=1)} | {v['p_perm']:.3f} |")
        tp = r["M1"]["time_placebo"]
        L += ["", f"Placebo de hora M1: percentil {100 * tp['pct_rank']:.0f}; mediana placebo {tp['median']:+.1f} pb; mejores {', '.join(tp['best'])}.", "",
              "| spec | subperiodo | bruto | neto taker | b (t) |", "|---|---|---|---|---|"]
        for k, v in r.items():
            for p, s in v["by_sub"].items():
                L.append(f"| {k} | {p} | {fmt(s['gross'], nd=1)} | {fmt(s['taker'], nd=1)} | {s['ols']['b']:+.3f} ({s['ols']['t_hc1']:.2f}) |")
        L += ["", "| spec | tipo de día | bruto | neto taker |", "|---|---|---|---|"]
        for k, v in r.items():
            for d, s in v["daytypes"].items():
                L.append(f"| {k} | {d} | {fmt(s['gross'], nd=1)} | {fmt(s['taker'], nd=1)} |")
        L.append("")
    (RESULTS / "c_momentum.md").write_text("\n".join(L))


if __name__ == "__main__":
    main()
