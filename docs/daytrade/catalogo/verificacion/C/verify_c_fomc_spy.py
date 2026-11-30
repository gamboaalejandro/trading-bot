"""Verifier C: FOMC veto (F4/U4/C32) and unscheduled tails (F8/C36) on real SPY 1m bars.

Partial, independent re-computation of the lost [CÁLCULO†] figures of RESUMEN_INVESTIGACION.md §4
on the sample that the repo calendar covers (FOMC/CPI dates of 09_cripto/events_us.csv, NYSE
sessions of 09_cripto/calendar_xnys.csv): SPY 1m from 2020-09 to 2026-04 (raw file of the SPY
source cloned by verifier A under /home/user/harness/data/raw/spy; never committed).

Checks:
  1. Volatility multiplier of the 14:00-14:05 ET window on FOMC days vs days without FOMC/CPI
     (catalog: x4.40 on SPY 2015-26).
  2. ORB-5 (DIR and BRK, no context filter) on FOMC days vs other days (catalog: -0.366 R vs
     +0.067 R), and the same FOMC trades closed at 13:55 ET (the F4 rule "flat at 13:55", which the
     catalog never measured).
  3. Share of the 100 largest 5-minute SPY moves that fall in a FOMC (14:00-15:00) or CPI-open
     (09:30-09:45) window (catalog: 75 % of the 100 largest moves were unscheduled).
Run: python3 docs/daytrade/catalogo/verificacion/C/verify_c_fomc_spy.py
Output: docs/daytrade/catalogo/verificacion/C/results/verify_c_fomc_spy.json
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
CAL = REPO / "docs" / "daytrade" / "research" / "09_cripto"
SPY = Path("/home/user/harness/data/raw/spy/data/candles_1m.csv.gz")
OUT = HERE / "results" / "verify_c_fomc_spy.json"
RNG = np.random.default_rng(20261130)
N_BOOT = 2000


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_grid() -> tuple[pd.DatetimeIndex, dict, pd.DataFrame]:
    df = pd.read_csv(SPY, compression="gzip")
    df = df[df.timestamp >= "2020-08-01"].drop_duplicates()
    df["ts"] = pd.to_datetime(df.timestamp, format="%Y-%m-%d %H:%M:%S")  # America/New_York, naive
    df = df.sort_values("ts").drop_duplicates("ts", keep="last")
    cal = pd.read_csv(CAL / "calendar_xnys.csv", parse_dates=["date"])
    cal["open_et"] = pd.to_datetime(cal.open_utc, utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None)
    cal["close_et"] = pd.to_datetime(cal.close_utc, utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None)
    cal = cal[(cal.date >= "2020-09-01") & (cal.date <= df.ts.max().normalize())].set_index("date")
    df["date"] = df.ts.dt.normalize()
    df = df.join(cal[["open_et", "close_et"]], on="date", how="inner")
    df = df[(df.ts >= df.open_et) & (df.ts < df.close_et)]
    df["k"] = ((df.ts - df.open_et).dt.total_seconds() // 60).astype(int)
    dates = pd.DatetimeIndex(sorted(df.date.unique()))
    pos = {d: i for i, d in enumerate(dates)}
    arr = {c: np.full((len(dates), 390), np.nan) for c in ("open", "high", "low", "close")}
    r = df.date.map(pos).to_numpy()
    for c in arr:
        arr[c][r, df.k.to_numpy()] = df[c].to_numpy()
    nmin = ((cal.loc[dates, "close_et"] - cal.loc[dates, "open_et"]).dt.total_seconds() // 60).astype(int).to_numpy()
    return dates, arr, pd.DataFrame({"nmin": nmin}, index=dates)


def boot_ratio(a: np.ndarray, b: np.ndarray) -> dict:
    bs = [a[RNG.integers(0, len(a), len(a))].mean() / b[RNG.integers(0, len(b), len(b))].mean() for _ in range(N_BOOT)]
    lo, hi = np.percentile(bs, [2.5, 97.5])
    return {"ratio": round(float(a.mean() / b.mean()), 2), "ci95": [round(float(lo), 2), round(float(hi), 2)],
            "n_event": int(len(a)), "n_base": int(len(b))}


def boot_mean(x: np.ndarray) -> dict:
    x = x[np.isfinite(x)]
    bs = [x[RNG.integers(0, len(x), len(x))].mean() for _ in range(N_BOOT)]
    lo, hi = np.percentile(bs, [2.5, 97.5])
    return {"n": int(len(x)), "mean": round(float(x.mean()), 3), "ci95": [round(float(lo), 3), round(float(hi), 3)]}


def boot_diff(a: np.ndarray, b: np.ndarray) -> dict:
    a, b = a[np.isfinite(a)], b[np.isfinite(b)]
    bs = [a[RNG.integers(0, len(a), len(a))].mean() - b[RNG.integers(0, len(b), len(b))].mean() for _ in range(N_BOOT)]
    lo, hi = np.percentile(bs, [2.5, 97.5])
    return {"diff": round(float(a.mean() - b.mean()), 3), "ci95": [round(float(lo), 3), round(float(hi), 3)]}


def orb5(arr: dict, nmin: np.ndarray, kind: str, flat_k: np.ndarray) -> np.ndarray:
    """ORB-5 R per day; exit at the close of minute flat_k-1 (gap-aware stop fills)."""
    o, h, l, c = arr["open"], arr["high"], arr["low"], arr["close"]
    nd = len(nmin)
    R = np.full(nd, np.nan)
    for i in range(nd):
        if not np.isfinite(o[i, :6]).all():
            continue
        orh, orl = np.nanmax(h[i, :5]), np.nanmin(l[i, :5])
        last = int(min(flat_k[i], nmin[i])) - 1
        seg = slice(5, last + 1)
        if kind == "DIR":
            d = np.sign(c[i, 4] - o[i, 0])
            if d == 0:
                continue
            E = o[i, 5]
            stop = orl if d > 0 else orh
            risk = (E - stop) * d
            ks = 5
        else:
            up = np.nonzero(h[i, seg] >= orh)[0]
            dn = np.nonzero(l[i, seg] <= orl)[0]
            ju = up[0] + 5 if len(up) else 10 ** 6
            jd = dn[0] + 5 if len(dn) else 10 ** 6
            if ju == jd == 10 ** 6:
                continue
            if ju == jd:  # both sides in the same minute before the side is known: worst case
                R[i] = -1.0
                continue
            d = 1 if ju < jd else -1
            j = min(ju, jd)
            E = max(orh, o[i, j]) if d > 0 else min(orl, o[i, j])
            stop = orl if d > 0 else orh
            risk = orh - orl
            ks = j + 1
        if not risk > 0:
            continue
        lows, highs, opens = l[i, ks:last + 1], h[i, ks:last + 1], o[i, ks:last + 1]
        hit = np.nonzero(lows <= stop)[0] if d > 0 else np.nonzero(highs >= stop)[0]
        if len(hit):
            k0 = hit[0]
            fill = min(stop, opens[k0]) if d > 0 else max(stop, opens[k0])
        else:
            fill = c[i, last]
        R[i] = d * (fill - E) / risk
    return R


def main() -> None:
    dates, arr, meta = load_grid()
    ev = pd.read_csv(CAL / "events_us.csv", parse_dates=["date"])
    fomc = dates.isin(ev.loc[ev.event == "FOMC", "date"])
    cpi = dates.isin(ev.loc[ev.event == "CPI", "date"])
    base = ~fomc & ~cpi
    nmin = meta.nmin.to_numpy()
    o, h, l, c = arr["open"], arr["high"], arr["low"], arr["close"]
    out = {"input_sha256": sha256(SPY), "sessions": int(len(dates)), "first": str(dates[0].date()),
           "last": str(dates[-1].date()), "fomc_days": int(fomc.sum()), "cpi_days": int(cpi.sum())}

    # 1. 14:00-14:05 ET window (minutes 270-274 after a 09:30 open; FOMC days are full sessions)
    w = slice(270, 275)
    rng_w = (np.nanmax(h[:, w], axis=1) - np.nanmin(l[:, w], axis=1)) / o[:, 270] * 1e4
    absret = np.abs(c[:, 274] / o[:, 270] - 1) * 1e4
    rv = np.sqrt(np.nansum(np.diff(np.log(c[:, 269:275]), axis=1) ** 2, axis=1)) * 1e4
    ok = np.isfinite(rng_w) & np.isfinite(absret) & (nmin == 390)
    out["fomc_14h00_14h05"] = {
        "range_ratio_vs_no_event_days": boot_ratio(rng_w[ok & fomc], rng_w[ok & base]),
        "abs_return_ratio": boot_ratio(absret[ok & fomc], absret[ok & base]),
        "realized_vol_ratio": boot_ratio(rv[ok & fomc], rv[ok & base]),
        "catalog_claim": "x4.40 [3.77; 5.06] (SPY 2015-26, definition not preserved)",
    }
    # date QA for C41: every FOMC date of events_us.csv should show a 14:00 spike in SPY
    med_base = float(np.median(rng_w[ok & base]))
    per_date = rng_w[ok & fomc] / med_base
    out["fomc_date_qa"] = {
        "n_fomc_dates_checked": int(len(per_date)),
        "share_with_14h_range_ge_1.5x_base_median": round(float((per_date >= 1.5).mean()), 3),
        "share_with_14h_range_ge_2x_base_median": round(float((per_date >= 2).mean()), 3),
        "dates_below_1.5x": [str(d.date()) for d in dates[ok & fomc][per_date < 1.5]],
    }

    # 2. ORB-5 on FOMC days vs other days, exit at the close or flat at 13:55 ET (minute 265)
    full = np.full(len(dates), 390)
    flat1355 = np.full(len(dates), 265)
    res = {}
    for kind in ("DIR", "BRK"):
        r_close = orb5(arr, nmin, kind, full)
        r_1355 = orb5(arr, nmin, kind, flat1355)
        res[kind] = {
            "fomc_exit_close": boot_mean(r_close[fomc]),
            "non_fomc_exit_close": boot_mean(r_close[~fomc]),
            "diff_fomc_minus_non_fomc_exit_close": boot_diff(r_close[fomc], r_close[~fomc]),
            "fomc_flat_13h55": boot_mean(r_1355[fomc]),
            "non_fomc_flat_13h55_same_rule": boot_mean(r_1355[~fomc]),
            "diff_fomc_flat_13h55_minus_non_fomc_exit_close": boot_diff(r_1355[fomc], r_close[~fomc]),
        }
    res["catalog_claim"] = "ORB-5 SPY on FOMC days -0.366 R vs +0.067 R, diff CI95 [-0.81; -0.03] (sample and version not preserved)"
    out["orb5_fomc"] = res

    # 3. top-100 5-minute moves (non-overlapping 5-minute buckets from the open)
    k5 = np.arange(0, 390, 5)
    r5 = np.abs(c[:, k5 + 4] / o[:, k5] - 1)
    valid = np.isfinite(r5) & (k5[None, :] + 5 <= nmin[:, None])
    flat = np.where(valid, r5, -1).ravel()
    top = np.argsort(flat)[::-1][:100]
    di, bi = np.divmod(top, len(k5))
    start_min = k5[bi]
    in_fomc = fomc[di] & (start_min >= 270) & (start_min < 330)
    in_cpi_open = cpi[di] & (start_min < 15)
    out["top100_5min_moves"] = {
        "share_in_fomc_14h_15h_window": round(float(in_fomc.mean()), 2),
        "share_in_cpi_open_09h30_09h45": round(float(in_cpi_open.mean()), 2),
        "share_outside_fomc_cpi_windows_upper_bound_unscheduled": round(float(1 - (in_fomc | in_cpi_open).mean()), 2),
        "share_in_first_15_min_any_day": round(float((start_min < 15).mean()), 2),
        "n_distinct_days": int(len(np.unique(di))),
        "years_of_top_days": pd.Series(dates[di].year).value_counts().sort_index().to_dict(),
        "note": "Only FOMC and CPI are in the repo calendar; NFP, 10:00 data and speeches are not, so the "
                "last share is an upper bound of 'unscheduled'. Catalog: 75 % (SPY/QQQ, sample not preserved).",
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1, default=str) + "\n")
    print(json.dumps(out, indent=1, default=str))


if __name__ == "__main__":
    main()
