"""Regenerate the local datasets from pinned raw sources (real data only, nothing synthetic).

Fetch the raw files first with ``fetch_raw_sources.sh``. Run with ``python3 -I`` (raw files are untrusted).

Inputs (RAW, default /home/user/harness/data/raw):
  bt/Binance_Data/{SYM}USDT_15m_master_2020_2026.parquet  Binance USDT-M perps, 15m, with funding_rate_pct
  rt/data_cache/QQQ_1m.parquet                            Alpaca SIP 1m RAW, pre/post, tz America/New_York
Outputs (OUT, default /home/user/harness/data):
  futures/{SYM}USDT_{15m,1h,4h,1d}.csv  timestamp,open,high,low,close,volume  (bar OPEN time, ms UTC; base volume)
  funding/{SYM}USDT.csv                 timestamp,funding_rate               (fraction: 0.0001 = 0.01 %)
  intraday/QQQ_{1m,5m}.csv              timestamp,open,high,low,close,volume,trade_count,vwap
  meta/regenerated_manifest.json        sources, filters and sha256/rows/range of every output
  meta/qc_regenerated.json              quality-control results
  meta/sources/                         upstream manifests (kept after the raw clones are deleted)

Rules:
  * Futures 15m: drop filler bars, i.e. ``volume == 0`` OR ``trade_count == 0`` (flat OHLC that the source
    used to fill outages; see DATOS_REGENERADOS.md). Never filled or interpolated.
  * Aggregates (1h/4h/1d) come from the filtered 15m bars and are emitted only when ALL their 15m
    sub-bars are real (same completeness rule as normalize_data.py).
  * Funding: same derivation as normalize_data.py (value at every 00/08/16 UTC bar plus any bar where
    the propagated value changes), computed on the unfiltered series.
  * QQQ: exact UTC from the tz-aware New York index; 5m = aggregate of the 1m bars present (a minute
    without trades has no bar in the source; that is not a gap to fill).
  * Compatibility: the unfiltered outputs of the ORIGINAL rule (normalize_data.py) are hashed and
    compared with the sha256 recorded in docs/research/results/E0/data_audit.md.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import shutil
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[3]
COLS = ["timestamp", "open", "high", "low", "close", "volume"]
TF_MS = {"1m": 60_000, "5m": 300_000, "15m": 900_000, "1h": 3_600_000, "4h": 14_400_000, "1d": 86_400_000}
SOURCES = {
    "crypto": {"repo": "https://github.com/kbsingh1399/Backtesting_Data",
               "commit": "735eb87ffafb5c431162d7fec0d9bb3bf88d6d47", "license": "not declared"},
    "qqq": {"repo": "https://github.com/ramires666/rtharb",
            "commit": "3c95880f5b9977f84e042a4076b96669f2f8f895", "license": "not declared"},
}


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def iso(ms: int) -> str:
    return pd.Timestamp(int(ms), unit="ms", tz="UTC").isoformat()


def resample(df: pd.DataFrame, tf: str, base_ms: int, require_full: bool = True) -> pd.DataFrame:
    """OHLCV aggregation by bar OPEN time. With require_full, keep only bars with all sub-bars present."""
    ms = TF_MS[tf]
    g = df.groupby(df.timestamp // ms * ms)
    r = pd.DataFrame({"open": g.open.first(), "high": g.high.max(), "low": g.low.min(),
                      "close": g.close.last(), "volume": g.volume.sum(), "n": g.size()})
    if "vwap" in df.columns:
        r["trade_count"] = g.trade_count.sum()
        pv = (df.vwap * df.volume).groupby(df.timestamp // ms * ms).sum()
        r["vwap"] = (pv / r.volume).where(r.volume > 0)
    r.index.name = "timestamp"
    r = r.reset_index()
    if require_full:
        r = r[r.n == ms // base_ms]
    return r.drop(columns="n")


def funding_from(d: pd.DataFrame) -> pd.DataFrame:
    ts = pd.to_datetime(d.timestamp, unit="ms")
    mask = ((ts.dt.hour % 8 == 0) & (ts.dt.minute == 0)) | (d.funding_rate_pct.diff().fillna(0) != 0)
    return pd.DataFrame({"timestamp": d.timestamp[mask], "funding_rate": d.funding_rate_pct[mask] / 100.0})


def e0_hashes() -> dict[str, str]:
    """sha256 of the files used by the 2026-10 crypto research (docs/research/results/E0/data_audit.md)."""
    p = REPO / "docs/research/results/E0/data_audit.md"
    if not p.is_file():
        return {}
    return dict(re.findall(r"`((?:futures|funding|spot)/[A-Z0-9]+(?:_\w+)?\.csv)`: `([0-9a-f]{64})`", p.read_text()))


def write_csv(df: pd.DataFrame, path: Path, manifest: dict, out: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    manifest[str(path.relative_to(out))] = {
        "sha256": sha256_file(path), "rows": int(len(df)),
        "first": iso(df.timestamp.iloc[0]), "last": iso(df.timestamp.iloc[-1])}


def ohlc_qc(df: pd.DataFrame, tf: str) -> dict:
    ms = TF_MS[tf]
    diff = df.timestamp.diff().dropna()
    gaps = diff[diff > ms]
    bad = ((df.high < df[["open", "close"]].max(axis=1)) | (df.low > df[["open", "close"]].min(axis=1))
           | (df[["open", "high", "low", "close"]] <= 0).any(axis=1))
    return {"rows": int(len(df)), "first": iso(df.timestamp.iloc[0]), "last": iso(df.timestamp.iloc[-1]),
            "dups": int(df.timestamp.duplicated().sum()), "unaligned": int((df.timestamp % ms != 0).sum()),
            "unsorted": int((diff <= 0).sum()), "gaps": int(len(gaps)), "missing_bars": int(((gaps / ms) - 1).sum()),
            "max_gap_h": round(float(gaps.max()) / 3.6e6, 2) if len(gaps) else 0.0,
            "bad_ohlc": int(bad.sum()), "zero_volume": int((df.volume == 0).sum()),
            "nan_cells": int(df.isna().sum().sum())}


def crypto(sym: str, raw: Path, out: Path, manifest: dict, qc: dict, expected: dict, sources: dict) -> None:
    pair = f"{sym}USDT"
    src = raw / "bt/Binance_Data" / f"{pair}_15m_master_2020_2026.parquet"
    cols = ["open_time_ms", "close_time_ms", "open", "high", "low", "close", "volume_base", "volume_quote",
            "trade_count", "funding_rate_pct", "spot_close"]
    d = pd.read_parquet(src, columns=cols).rename(columns={"open_time_ms": "timestamp", "volume_base": "volume"})
    d = d.sort_values("timestamp").drop_duplicates("timestamp").reset_index(drop=True)
    assert ((d.close_time_ms - d.timestamp) == TF_MS["15m"] - 1).all(), f"{pair}: close_time != open + 15m - 1ms"
    up = json.loads((src.parent / f"{pair}_dataset_manifest.json").read_text())
    src_sha = sha256_file(src)
    sources[pair] = {"file": src.name, "sha256": src_sha, "rows": int(len(d)),
                     "upstream_manifest_rows": up.get("total_rows"), "upstream_manifest_sha256": up.get("master_sha256"),
                     "sha256_matches_upstream_manifest": src_sha == up.get("master_sha256"),
                     "first": iso(d.timestamp.iloc[0]), "last": iso(d.timestamp.iloc[-1])}

    # 1) Compatibility with the files used by the 2026-10 research (original rule, unfiltered).
    compat = {}
    legacy = {"15m": d[COLS]} | {tf: resample(d, tf, TF_MS["15m"])[COLS] for tf in ("1h", "4h", "1d")}
    fu = funding_from(d)
    for name, frame in [(f"futures/{pair}_{tf}.csv", f) for tf, f in legacy.items()] + [(f"funding/{pair}.csv", fu)]:
        got = sha256_bytes(frame.to_csv(index=False).encode())
        compat[name] = {"expected": expected.get(name), "got": got, "identical": got == expected.get(name)}

    # 2) Filtered outputs.
    filler = (d.volume == 0) | (d.trade_count == 0)
    real = d[~filler]
    write_csv(real[COLS], out / f"futures/{pair}_15m.csv", manifest, out)
    agg = {tf: resample(real, tf, TF_MS["15m"])[COLS] for tf in ("1h", "4h", "1d")}
    for tf, frame in agg.items():
        write_csv(frame, out / f"futures/{pair}_{tf}.csv", manifest, out)
    write_csv(fu, out / f"funding/{pair}.csv", manifest, out)

    # 3) QC.
    fts = pd.to_datetime(fu.timestamp, unit="ms", utc=True)
    ch = d.funding_rate_pct.diff().fillna(0) != 0
    t = pd.to_datetime(d.timestamp, unit="ms", utc=True)
    off8 = ch & ~((t.dt.hour % 8 == 0) & (t.dt.minute == 0))
    basis = (real.close / real.spot_close - 1).replace([np.inf, -np.inf], np.nan).dropna()
    daily = agg["1d"].assign(y=pd.to_datetime(agg["1d"].timestamp, unit="ms", utc=True).dt.year)
    qc[pair] = {
        "fillers_removed": {"volume_zero": int((d.volume == 0).sum()),
                            "trade_count_zero_volume_pos": int(((d.trade_count == 0) & (d.volume > 0)).sum()),
                            "filler_all_flat": bool(((d.open == d.high) & (d.high == d.low) & (d.low == d.close))[filler].all()),
                            "times_utc": sorted({iso(x)[:16] for x in d.timestamp[filler]}),
                            "spot_close_distinct_in_fillers": int(d.spot_close[filler].nunique()),
                            "max_volume_filler": [iso(d.timestamp[filler & (d.volume == d.volume[filler].max())].iloc[0]),
                                                  float(d.volume[filler].max())]},
        "ohlc": {tf: ohlc_qc(f, tf) for tf, f in [("15m", real[COLS])] + list(agg.items())},
        "aggregates_dropped_vs_legacy": {tf: int(len(legacy[tf]) - len(agg[tf])) for tf in agg},
        "basis_vs_spot_close": {"median_bps": round(float(basis.median()) * 1e4, 2),
                                "p99_abs_bps": round(float(basis.abs().quantile(0.99)) * 1e4, 2),
                                "close_eq_spot_close_share_by_year": {
                                    int(y): round(float(g.mean()), 4) for y, g in
                                    (real.close == real.spot_close).groupby(pd.to_datetime(real.timestamp, unit="ms").dt.year)}},
        "close_by_year_1d": {int(y): [float(g.close.min()), float(g.close.max())] for y, g in daily.groupby("y")},
        "funding": {"rows": int(len(fu)), "first": fts.iloc[0].isoformat(), "last": fts.iloc[-1].isoformat(),
                    "min": float(fu.funding_rate.min()), "max": float(fu.funding_rate.max()),
                    "min_at": iso(fu.timestamp.loc[fu.funding_rate.idxmin()]),
                    "max_at": iso(fu.timestamp.loc[fu.funding_rate.idxmax()]),
                    "median_bps": round(float(fu.funding_rate.median()) * 1e4, 3),
                    "share_exact_zero": round(float((fu.funding_rate == 0).mean()), 4),
                    "share_0.0001": round(float((np.isclose(fu.funding_rate, 1e-4, rtol=0, atol=1e-12)).mean()), 4),
                    "changes_off_8h_grid": int(off8.sum()),
                    "changes_off_8h_first_last": [iso(d.timestamp[off8].iloc[0]), iso(d.timestamp[off8].iloc[-1])]
                    if off8.any() else None,
                    "share_exact_zero_by_year": {int(y): round(float(g.mean()), 3)
                                                 for y, g in (fu.funding_rate == 0).groupby(fts.dt.year)},
                    "share_0.0001_by_year": {int(y): round(float(g.mean()), 3) for y, g in pd.Series(
                        np.isclose(fu.funding_rate, 1e-4, rtol=0, atol=1e-12), index=fu.index).groupby(fts.dt.year)},
                    "annual_sum_pct": {int(y): round(float(g.sum()) * 100, 3)
                                       for y, g in fu.funding_rate.groupby(fts.dt.year)}},
        "compat_with_E0": compat,
    }
    print(pair, "rows", len(d), "->", len(real), "| fillers", int(filler.sum()),
          "| E0 identical", sum(v["identical"] for v in compat.values()), "/", len(compat))


def us_dst(day: dt.date) -> bool:
    """US DST rule since 2007 (2nd Sunday of March to 1st Sunday of November), independent of tzdata."""
    def nth_sunday(year, month, n):
        first = dt.date(year, month, 1)
        return first + dt.timedelta(days=(6 - first.weekday()) % 7 + 7 * (n - 1))
    return nth_sunday(day.year, 3, 2) <= day < nth_sunday(day.year, 11, 1)


def qqq(raw: Path, out: Path, manifest: dict, qc: dict, sources: dict) -> None:
    src = raw / "rt/data_cache/QQQ_1m.parquet"
    up = json.loads((raw / "rt/data_cache/mega_cap_sip_manifest.json").read_text())["symbols"]["QQQ"]
    q = pd.read_parquet(src)
    assert isinstance(q.index, pd.DatetimeIndex) and str(q.index.tz) == "America/New_York", q.index.dtype
    ny = q.index
    q = q.reset_index(drop=True)
    q.insert(0, "timestamp", ny.tz_convert("UTC").as_unit("ms").asi8)
    assert (q.timestamp % TF_MS["1m"] == 0).all(), "QQQ: timestamps not on whole minutes"
    for c in ("volume", "trade_count"):
        if np.array_equal(q[c], np.round(q[c])):
            q[c] = q[c].astype("int64")
    q = q.sort_values("timestamp").reset_index(drop=True)
    sources["QQQ"] = {"file": src.name, "sha256": sha256_file(src), "upstream_manifest_sha256": up["sha256"],
                      "sha256_matches_upstream_manifest": sha256_file(src) == up["sha256"],
                      "rows": int(len(q)), "upstream_manifest_rows": up["rows"],
                      "provider": "Alpaca", "feed": "SIP", "adjustment": "RAW (not split/dividend adjusted)"}
    cols = COLS + ["trade_count", "vwap"]
    write_csv(q[cols], out / "intraday/QQQ_1m.csv", manifest, out)
    q5 = resample(q, "5m", TF_MS["1m"], require_full=False)[cols]
    write_csv(q5, out / "intraday/QQQ_5m.csv", manifest, out)

    # QC: sessions vs the source's market calendar, DST mapping, extended-hours bounds, plausibility.
    cal = pd.read_csv(raw / "rt/data_cache/market_calendar.csv")
    local = pd.to_datetime(q.timestamp, unit="ms", utc=True).dt.tz_convert("America/New_York")
    q["date"] = local.dt.date
    q["minute"] = local.dt.hour * 60 + local.dt.minute
    by_date = dict(tuple(q.groupby("date")))
    sessions, short, dst_bad, missing_days = 0, [], [], []
    for row in cal.itertuples(index=False):
        day = dt.date.fromisoformat(row.date)
        oh, om = map(int, row.open.split(":"))
        ch_, cm = map(int, row.close.split(":"))
        o, c = oh * 60 + om, ch_ * 60 + cm
        g = by_date.get(day)
        if g is None:
            missing_days.append(row.date)
            continue
        rth = g[(g.minute >= o) & (g.minute < c)]
        sessions += 1
        if len(rth) != c - o:
            short.append((row.date, int(len(rth)), c - o))
        if rth.empty:
            continue
        first_utc = pd.Timestamp(int(rth.timestamp.iloc[0]), unit="ms", tz="UTC")
        exp_utc_h = (o + (240 if us_dst(day) else 300)) / 60  # NY offset -4h (EDT) / -5h (EST)
        if first_utc.hour + first_utc.minute / 60 != exp_utc_h:
            dst_bad.append((row.date, first_utc.isoformat()))
    cal_days = set(cal.date)
    extra_days = sorted(str(x) for x in by_date if str(x) not in cal_days)
    r = q.close.pct_change()
    same_day = q.date.eq(q.date.shift())
    r = r[same_day]
    top = r.abs().sort_values(ascending=False).head(5)
    rth_mask = (q.minute >= 570) & (q.minute < 960)
    daily = q[rth_mask].groupby("date").agg(hi=("high", "max"), lo=("low", "min"), c=("close", "last"))
    qc["QQQ"] = {
        "ohlc_1m": ohlc_qc(q[cols], "1m"), "ohlc_5m": ohlc_qc(q5[cols], "5m"),
        "calendar_sessions": int(len(cal)), "sessions_with_data": sessions,
        "calendar_days_without_data": missing_days, "data_days_not_in_calendar": extra_days,
        "sessions_with_incomplete_rth": short, "dst_mapping_errors": dst_bad,
        "ny_minute_range": [int(q.minute.min()), int(q.minute.max())],
        "rows_by_ny_time": {"lt_0930": int((q.minute < 570).sum()), "0930_1600": int(rth_mask.sum()),
                            "ge_1600": int((q.minute >= 960).sum())},
        "zero_volume_bars": int((q.volume == 0).sum()),
        "rth_close_range_by_year": {int(y): [float(g.c.min()), float(g.c.max())]
                                    for y, g in daily.groupby(pd.to_datetime(daily.index).year)},
        "median_rth_range_pct": round(float(((daily.hi / daily.lo) - 1).median()) * 100, 3),
        "top_abs_1m_returns_intraday": [(local[i].isoformat(), round(float(r[i]) * 100, 3)) for i in top.index],
        "vwap_outside_hl_1m": int(((q.vwap > q.high + 1e-9) | (q.vwap < q.low - 1e-9)).sum()),
    }
    print("QQQ rows", len(q), "5m", len(q5), "| sessions", sessions, "| incomplete RTH", len(short),
          "| DST errors", len(dst_bad))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default="/home/user/harness/data/raw")
    ap.add_argument("--out", default="/home/user/harness/data")
    ap.add_argument("--symbols", default="BTC,ETH,SOL,BNB,XRP")
    a = ap.parse_args()
    raw, out = Path(a.raw), Path(a.out)
    manifest, qc, sources = {}, {}, {}
    expected = e0_hashes()
    for sym in a.symbols.split(","):
        crypto(sym, raw, out, manifest, qc, expected, sources)
    qqq(raw, out, manifest, qc, sources)
    meta = out / "meta"
    (meta / "sources").mkdir(parents=True, exist_ok=True)
    for f in list((raw / "bt/Binance_Data").glob("*.json")) + [raw / "rt/data_cache/mega_cap_sip_manifest.json",
                                                              raw / "rt/data_cache/market_calendar.csv"]:
        shutil.copy2(f, meta / "sources" / f.name)
    for name in ("bt.blobs.txt", "rt.blobs.txt"):
        if (raw / name).is_file():
            shutil.copy2(raw / name, meta / "sources" / name)
    info = {"generated_utc": pd.Timestamp.now(tz="UTC").isoformat(timespec="seconds"),
            "script": "docs/research/data_scripts/regenerate_data.py", "pandas": pd.__version__,
            "sources": SOURCES, "raw_files": sources, "outputs": manifest}
    (meta / "regenerated_manifest.json").write_text(json.dumps(info, indent=2, default=str))
    (meta / "qc_regenerated.json").write_text(json.dumps(qc, indent=2, default=str))
    print("wrote", len(manifest), "files; manifest and QC in", meta)


if __name__ == "__main__":
    main()
