"""Verifier A (claims A07, A10-CFD, A13): ORB-15 on the Dukascopy US100 CFD and ORB-5 on 9 megacaps.

Reuses the rule implementation of verify_open_setups.py (same directory). Independent of the lost scripts.
Data (never committed):
  --cfd  github.com/TheSnowGuru/Financial-Time-Series-Data-Features @ 5fa48d39fd20858d6591db25e6eeee5de45ce6fd
         indices/nasdaq100/USATECHIDXUSD_M15.csv (tab separated, UTC bar-open times; checked: the cash-open
         volatility spike sits at 13:30 UTC in July and 14:30 UTC in January)
  --megacaps  github.com/ramires666/rtharb @ 3c95880f5b9977f84e042a4076b96669f2f8f895 data_cache/{SYM}_1m.parquet
Run:  python3 -I verify_cfd_megacaps.py --cfd <csv> --megacaps <dir>
Output: results/cfd_megacaps.json (aggregate statistics only).

ORB-15 (CFD): range = 09:30-09:45 ET bar; BRK = stop entries at the range from 09:45, first trigger, stop on the
other side, a bar that touches both sides = worst case (-1 R); DIR = colour of the range bar, entry at the 09:45
open. Exit at the 16:00 close (13:00 on half days). Costs for the CFD: 0.35 / 0.64 pb round trip.
Megacaps ORB-5: as in verify_open_setups.py; CFD-on-stock cost 4 / 8 / 12 pb round trip (RESUMEN §1).
"""
from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path

import exchange_calendars as xc
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("vos", HERE / "verify_open_setups.py")
vos = importlib.util.module_from_spec(spec)
spec.loader.exec_module(vos)
SUBS = {"2013-2016": (2013, 2016), "2017-2019": (2017, 2019), "2020-2023": (2020, 2023)}
MEGACAPS = ("NVDA", "AAPL", "MSFT", "GOOGL", "AMZN", "AVGO", "TSLA", "META", "AMD")


def load_cfd(path: str) -> pd.DataFrame:
    df = pd.read_csv(path, sep="\t")
    ts = pd.to_datetime(df["Time"]).dt.tz_localize("UTC").dt.tz_convert("America/New_York")
    out = pd.DataFrame({"ts": ts.dt.tz_localize(None), "open": df["Open"], "high": df["High"],
                        "low": df["Low"], "close": df["Close"], "volume": df["Volume"]})
    out.attrs["qc"] = {"rows": len(df), "first": str(df["Time"].iloc[0]), "last": str(df["Time"].iloc[-1])}
    return out


def load_megacap(path: Path) -> pd.DataFrame:
    p = pd.read_parquet(path)
    ts = pd.Series(p.index.tz_convert("America/New_York").tz_localize(None))
    return pd.DataFrame({"ts": ts.to_numpy(), "open": p["open"].to_numpy(), "high": p["high"].to_numpy(),
                         "low": p["low"].to_numpy(), "close": p["close"].to_numpy(),
                         "volume": p["volume"].to_numpy()})


def orb15(b: dict, version: str) -> pd.DataFrame:
    g, nd, E = b["g"], b["nd"], b["E"]
    rows = np.arange(nd)
    orh, orl, oc = g["h"][:, 0], g["l"][:, 0], g["c"][:, 0]
    ok = ~np.isnan(orh) & ~np.isnan(b["o0"])
    hcol = np.nan_to_num(g["h"], nan=-np.inf)
    lcol = np.nan_to_num(g["l"], nan=np.inf)
    i = vos.first_true(hcol >= orh[:, None], 15, E)
    j = vos.first_true(lcol <= orl[:, None], 15, E)
    if version == "BRK":
        trade = ok & (np.minimum(i, j) < E) & (orh > orl)
        direction = np.where(i < j, 1, -1)
        amb = trade & (i == j)
        o_in = g["o"][rows, np.minimum(np.minimum(i, j), 389)]
        o_in = np.where(np.isnan(o_in), np.where(direction > 0, orh, orl), o_in)
        entry = np.where(direction > 0, np.fmax(orh, o_in), np.fmin(orl, o_in))
    else:
        direction = np.sign(oc - b["o0"]).astype(int)
        entry = g["o"][:, 15]
        trade = ok & (direction != 0) & ~np.isnan(entry) & np.where(direction > 0, entry > orl, entry < orh)
        amb = np.zeros(nd, bool)
    stop = np.where(direction > 0, orl, orh)
    k_stop = np.where(direction > 0, j, i)
    hit = k_stop < E
    exit_px = np.where(hit, vos.stop_exit(g, rows, np.minimum(k_stop, 389), stop, direction), b["ex"])
    risk = np.abs(entry - stop)
    r = direction * (exit_px - entry) / risk
    r = np.where(amb, -1.0, r)
    out = pd.DataFrame({"date": b["dates"], "R": r, "entry": entry, "risk": risk, "amb": amb, "stopped": hit | amb,
                        "ret_pb": direction * (exit_px - entry) / entry * 1e4, "gap": b["gap"], "inside": b["inside"]})
    return out[trade & np.isfinite(r) & (risk > 0)].reset_index(drop=True)


def cfd_block(t: pd.DataFrame) -> dict:
    res = {"gross": vos.stats(t["R"]), "gross_pb": vos.stats(t["ret_pb"]),
           "median_stop_pb": round(float(np.median(t["risk"] / t["entry"] * 1e4)), 1)}
    for c in (0.35, 0.64):
        res[f"net_{c}pb"] = vos.stats(t["R"] - c * 1e-4 * t["entry"] / t["risk"])
    return res


def cfd_analysis(path: str, cal) -> dict:
    df = load_cfd(path)
    b = vos.build(df, cal)
    out = {"qc": df.attrs["qc"], "sessions": int(b["nd"]),
           "sessions_with_range_bar": int((~np.isnan(b["g"]["h"][:, 0])).sum()),
           "share_abs_gap_ge_0.25": round(float((np.abs(b["gap"][np.isfinite(b["gap"])]) >= 0.25).mean()), 4),
           "share_inside": round(float(b["inside"][b["consec"]].mean()), 4)}
    for ver in ("BRK", "DIR"):
        t = orb15(b, ver)
        gm, ng = np.abs(t["gap"]) >= 0.25, np.abs(t["gap"]) < 0.25
        y = t["date"].dt.year
        out[f"ORB15_{ver}"] = {
            "all": cfd_block(t), "gap": cfd_block(t[gm]), "no_gap": cfd_block(t[ng]),
            "inside": cfd_block(t[t["inside"]]), "inside_without_gap": vos.stats(t.loc[t["inside"] & ng, "R"]),
            "gap_sub": {k: vos.stats(t.loc[gm & (y >= a) & (y <= z), "R"]) for k, (a, z) in SUBS.items()},
            "ambiguous_share": round(float(t["amb"].mean()), 4),
            "p_filter_gap": vos.filter_placebo(t.loc[np.isfinite(t["gap"]), "R"].to_numpy(), t.loc[gm, "R"].mean(), int(gm.sum())),
            "p_filter_inside": vos.filter_placebo(t["R"].to_numpy(), t.loc[t["inside"], "R"].mean(), int(t["inside"].sum()))}
    return out


def megacap_analysis(folder: Path, cal) -> dict:
    out, daily = {}, {"BRK": [], "DIR": []}
    for sym in MEGACAPS:
        b = vos.build(load_megacap(folder / f"{sym}_1m.parquet"), cal)
        out[sym] = {}
        for ver in ("BRK", "DIR"):
            t = vos.orb5(b, ver)
            row = {"gross": vos.stats(t["R"]), "median_stop_pb": round(float(np.median(t["risk"] / t["entry"] * 1e4)), 1)}
            for c in (4, 8, 12):
                net = t["R"] - c * 1e-4 * t["entry"] / t["risk"]
                row[f"net_{c}pb"] = vos.stats(net)
                if c == 8:
                    daily[ver].append(pd.Series(net.to_numpy(), index=t["date"], name=sym))
            gm = np.abs(t["gap"]) >= 0.25
            row["gap_gross"] = vos.stats(t.loc[gm, "R"])
            row["gap_net_8pb"] = vos.stats((t["R"] - 8e-4 * t["entry"] / t["risk"])[gm])
            out[sym][ver] = row
    for ver in ("BRK", "DIR"):
        port = pd.concat(daily[ver], axis=1).mean(axis=1)
        out[f"portfolio_equal_weight_net_8pb_{ver}"] = vos.stats(port.to_numpy())
        out[f"max_abs_t_single_stock_net_8pb_{ver}"] = max(abs(out[s][ver]["net_8pb"]["t"]) for s in MEGACAPS)
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cfd", required=True)
    ap.add_argument("--megacaps", required=True)
    a = ap.parse_args()
    cal = xc.get_calendar("XNYS", start="2000-01-01", end="2027-12-31")
    out = {"US100_CFD_2013_2023": cfd_analysis(a.cfd, cal), "megacaps_2024_2026": megacap_analysis(Path(a.megacaps), cal)}
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results" / "cfd_megacaps.json").write_text(json.dumps(out, indent=1, default=str) + "\n")
    print(json.dumps(out, indent=1, default=str))


if __name__ == "__main__":
    main()
