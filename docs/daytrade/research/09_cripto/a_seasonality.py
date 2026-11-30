"""A. Descriptive intraday structure of BTC/ETH/SOL perps: hour of day, sessions, weekday,
weekend volatility, and the US macro calendar (CPI 08:30 ET, FOMC 14:00 ET).

Outputs results/a_seasonality.{json,md}. Descriptive only: nothing here is a trading rule.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from common import (RESULTS, SYMBOLS, SUBPERIODS, bar_index, fmt, holm, load_15m, load_1d,
                    load_calendar, load_events, save_json, subperiod, summarize)


def price_at(close: np.ndarray, grid: pd.DatetimeIndex, ts) -> np.ndarray:
    """Close of the bar that ends exactly at ts (bar starting ts-15m)."""
    i = bar_index(grid, pd.DatetimeIndex(ts)) - 1
    out = np.where(i >= 0, close[np.clip(i, 0, None)], np.nan)
    return out


def hour_of_day(df: pd.DataFrame) -> dict:
    r = np.log(df.close).diff()
    h = r.groupby(r.index.floor("1h")).sum(min_count=4)
    out, pv = {}, {}
    for hr in range(24):
        x = h[h.index.hour == hr]
        s = summarize(x.to_numpy() * 1e4)
        s["rms_bp"] = float(np.sqrt(np.nanmean(x.to_numpy() ** 2)) * 1e4)
        s["by_sub"] = {k: summarize(x[subperiod(x.index) == k].to_numpy() * 1e4) for k in SUBPERIODS}
        out[hr] = s
        pv[hr] = s["p"]
    adj = holm(pv)
    for hr in out:
        out[hr]["p_holm"] = adj.get(hr, np.nan)
    rms_all = np.mean([out[k]["rms_bp"] for k in out])
    for hr in out:
        out[hr]["vol_ratio"] = out[hr]["rms_bp"] / rms_all
    # 15m-slot range profile (bp), to locate the volatility peaks precisely
    rng = (df.high - df.low) / df.open * 1e4
    slot = rng.groupby(rng.index.hour * 4 + rng.index.minute // 15).mean()
    top = slot.sort_values(ascending=False).head(8)
    return {"hours": out, "slot_range_bp": {f"{k // 4:02d}:{(k % 4) * 15:02d}": float(v)
                                            for k, v in slot.items()},
            "top_slots": [f"{k // 4:02d}:{(k % 4) * 15:02d} ({v:.1f} bp)" for k, v in top.items()]}


def sessions(df: pd.DataFrame, cal: pd.DataFrame) -> dict:
    grid, close = df.index, df.close.to_numpy()
    days = cal[(cal.index >= grid[0].normalize() + pd.Timedelta(days=1)) &
               (cal.index <= grid[-1].normalize() - pd.Timedelta(days=1))]
    d0 = days.index
    p0 = price_at(close, grid, d0)
    p8 = price_at(close, grid, d0 + pd.Timedelta(hours=8))
    po = price_at(close, grid, days.open_utc)
    pc = price_at(close, grid, days.close_utc)
    p24 = price_at(close, grid, d0 + pd.Timedelta(days=1))
    seg = pd.DataFrame({"asia_00_08": np.log(p8 / p0), "europe_08_open": np.log(po / p8),
                        "us_rth": np.log(pc / po), "post_us_close_24": np.log(p24 / pc)}, index=d0)
    seg = seg.dropna()
    res = {}
    for c in seg.columns:
        res[c] = {"all": summarize(seg[c].to_numpy() * 1e4),
                  "by_sub": {k: summarize(seg[c][subperiod(seg.index) == k].to_numpy() * 1e4)
                             for k in SUBPERIODS}}
    # share of the absolute daily path: where does the day's movement happen?
    res["n_days"] = int(len(seg))
    return res


def weekday(df: pd.DataFrame, d1: pd.DataFrame) -> dict:
    r = np.log(d1.close / d1.close.shift(1)).dropna()
    r15 = np.log(df.close).diff()
    rv = np.sqrt((r15 ** 2).groupby(r15.index.normalize()).sum(min_count=90))  # daily realized vol
    out = {}
    for wd in range(7):
        x = r[r.index.dayofweek == wd]
        out[wd] = {"ret_bp": summarize(x.to_numpy() * 1e4),
                   "rv_pct": float(rv[rv.index.dayofweek == wd].mean() * 100)}
    wk = {}
    for k in list(SUBPERIODS) + ["all"]:
        m = np.ones(len(rv), bool) if k == "all" else subperiod(rv.index) == k
        v = rv[m]
        we = v[v.index.dayofweek >= 5].mean()
        wdv = v[v.index.dayofweek < 5].mean()
        wk[k] = float(we / wdv)
    return {"by_weekday": out, "weekend_over_weekday_rv": wk}


def events_qa(df: pd.DataFrame, cal: pd.DataFrame) -> dict:
    """Range of the release bar vs the same UTC slot on the previous 20 non-event NYSE days."""
    ev = load_events()
    rng = ((df.high - df.low) / df.open * 1e4)
    grid = df.index
    out = {}
    nyse_days = cal.index
    for kind in ("CPI", "FOMC"):
        e = ev[ev.event == kind]
        ratios, mult_ev, mult_base, dates = [], [], [], []
        ev_days = set(ev.date)
        for _, row in e.iterrows():
            local = pd.Timestamp(f"{row.date:%Y-%m-%d} {row.time_et}", tz="America/New_York")
            t = local.tz_convert("UTC")
            i = bar_index(grid, [t])[0]
            if i < 0 or not np.isfinite(rng.iloc[i]):
                continue
            prev = [d for d in nyse_days[nyse_days < row.date] if d not in ev_days][-20:]
            base_ts = [d + (t - row.date) for d in prev]
            bi = bar_index(grid, base_ts)
            base = rng.to_numpy()[bi[bi >= 0]]
            base = base[np.isfinite(base)]
            if len(base) < 10:
                continue
            ratios.append(rng.iloc[i] / np.median(base))
            mult_ev.append(rng.iloc[i])
            mult_base.append(np.mean(base))
            dates.append(f"{row.date:%Y-%m-%d}")
        ratios = np.array(ratios)
        mev, mbs = np.array(mult_ev), np.array(mult_base)
        rgen = np.random.default_rng(1)
        boot = []
        for _ in range(2000):
            j = rgen.integers(0, len(mev), len(mev))
            boot.append(mev[j].mean() / mbs[j].mean())
        out[kind] = {"n": int(len(ratios)), "median_ratio": float(np.median(ratios)),
                     "share_ratio_gt_1_5": float((ratios > 1.5).mean()),
                     "share_ratio_gt_2": float((ratios > 2).mean()),
                     "vol_multiplier": float(mev.mean() / mbs.mean()),
                     "vol_multiplier_ci": [float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))],
                     "dates_ratio_lt_1": [d for d, r in zip(dates, ratios) if r < 1.0]}
    return out


def main() -> None:
    cal = load_calendar()
    res = {}
    for sym in SYMBOLS:
        df = load_15m(sym)
        d1 = load_1d(sym)
        res[sym] = {"hour": hour_of_day(df), "sessions": sessions(df, cal),
                    "weekday": weekday(df, d1), "events": events_qa(df, cal)}
        print(sym, "done")
    save_json(res, "a_seasonality.json")
    write_md(res)


def write_md(res: dict) -> None:
    L = ["# A. Estructura intradía (descriptiva)", ""]
    for sym, r in res.items():
        L += [f"## {sym}", "", "### Retorno por hora UTC (pb, media [IC95] (t), p Holm) y volatilidad relativa", "",
              "| hora | retorno | p Holm | vol rel. | 2020-21 | 2022-23 | 2024-26 |", "|---|---|---|---|---|---|---|"]
        for h, s in r["hour"]["hours"].items():
            L.append(f"| {int(h):02d} | {fmt(s, nd=2)} | {s['p_holm']:.2f} | {s['vol_ratio']:.2f} | " +
                     " | ".join(f"{s['by_sub'][k]['mean']:+.2f}" for k in SUBPERIODS) + " |")
        L += ["", "Franjas de 15m con más rango medio: " + ", ".join(r["hour"]["top_slots"]), "",
              "### Sesiones en días hábiles de NYSE (pb por día)", "", "| tramo | todo | 2020-21 | 2022-23 | 2024-26 |",
              "|---|---|---|---|---|"]
        for c, s in r["sessions"].items():
            if c == "n_days":
                continue
            L.append(f"| {c} | {fmt(s['all'], nd=1)} | " + " | ".join(fmt(s['by_sub'][k], nd=1) for k in SUBPERIODS) + " |")
        L += ["", "### Día de la semana (UTC)", "", "| día | retorno pb | vol realizada % |", "|---|---|---|"]
        names = ["lun", "mar", "mié", "jue", "vie", "sáb", "dom"]
        for wd, s in r["weekday"]["by_weekday"].items():
            L.append(f"| {names[int(wd)]} | {fmt(s['ret_bp'], nd=1)} | {s['rv_pct']:.2f} |")
        L.append("")
        L.append("Vol fin de semana / entre semana: " + ", ".join(f"{k}: {v:.2f}" for k, v in r["weekday"]["weekend_over_weekday_rv"].items()))
        L += ["", "### Calendario macro (QA y multiplicador de volatilidad de la vela de 15m del dato)", "",
              "| evento | n | mediana ratio | % >1.5 | % >2 | multiplicador [IC95] | fechas con ratio <1 |", "|---|---|---|---|---|---|---|"]
        for k, s in r["events"].items():
            L.append(f"| {k} | {s['n']} | {s['median_ratio']:.2f} | {100 * s['share_ratio_gt_1_5']:.0f} | {100 * s['share_ratio_gt_2']:.0f} | "
                     f"×{s['vol_multiplier']:.2f} [{s['vol_multiplier_ci'][0]:.2f}; {s['vol_multiplier_ci'][1]:.2f}] | {', '.join(s['dates_ratio_lt_1']) or '-'} |")
        L.append("")
    (RESULTS / "a_seasonality.md").write_text("\n".join(L))


if __name__ == "__main__":
    main()
