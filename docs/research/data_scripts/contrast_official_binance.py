"""Official Binance archive: contrast with the third-party perpetuals (gap H14) and untouched samples (gap H16).

Official source: https://data.binance.vision (Binance public data archive). Every zip has a ``.CHECKSUM``
file with its SHA-256; a zip whose hash does not match is rejected and never used. Real data only:
nothing is filled, interpolated or synthesised. The data live OUTSIDE git:

  /home/user/harness/data/official/  mirror of data/futures/um/... used by ``fetch`` and ``compare``
  /home/user/harness/data/holdout/   untouched samples written by ``holdout`` (read-only, see HOLDOUT_LOCK.md)

Subcommands
  fetch    Monthly 15m klines and monthly fundingRate of the USDT-M perpetuals BTC, ETH, SOL, BNB and XRP,
           2020-09..2026-08, plus the DAILY 15m files from 2026-09-01 up to the last day present in the local
           third-party CSV of each symbol (so the whole local range is covered; nothing after it is fetched).
  compare  Candle by candle (OHLCV) and funding event by funding event against the local third-party files
           (/home/user/harness/data/futures/{SYM}_15m.csv and funding/{SYM}.csv). Writes a deterministic
           JSON report to /home/user/harness/data/official/contrast_report.json (no timestamps of the run).
  holdout  Fetches the untouched samples: spot 15m BTCUSDT/ETHUSDT 2017-08..2020-08 and perpetual 15m
           BTCUSDT/ETHUSDT monthly 2026-09..last published month plus the daily files after it. Runs
           STRUCTURAL quality checks only (rows, duplicates, grid alignment, OHLC consistency counts, gaps).
           It never prints or stores prices, returns, volatilities or any strategy statistic. Writes
           holdout/MANIFEST.json and makes every file read-only.

Run (isolated interpreter, the downloads are untrusted data):
  python3 -I docs/research/data_scripts/contrast_official_binance.py fetch
  python3 -I docs/research/data_scripts/contrast_official_binance.py compare
  python3 -I docs/research/data_scripts/contrast_official_binance.py holdout

Report: docs/daytrade/catalogo/CONTRASTE_DATOS_OFICIALES.md (H14) and docs/daytrade/catalogo/HOLDOUT_LOCK.md (H16).
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import io
import json
import os
import stat
import sys
import time
import urllib.error
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

BASE_URL = "https://data.binance.vision/data"
DATA = Path(os.environ.get("HARNESS_DATA", "/home/user/harness/data"))
OFFICIAL = DATA / "official"
HOLDOUT = DATA / "holdout"
LOCAL_FUT = DATA / "futures"
LOCAL_FUND = DATA / "funding"
SYMBOLS = ["BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT", "XRPUSDT"]
MONTHS = ("2020-09", "2026-08")          # inclusive range of the contrast (task H14)
HOLDOUT_SPOT = ("2017-08", "2020-08")    # inclusive (task H16)
HOLDOUT_FWD_START = "2026-09-11"         # first UTC day of the forward sample ("after 2026-09-10")
HOLDOUT_SYMBOLS = ["BTCUSDT", "ETHUSDT"]
BAR_MS = 900_000
KCOLS = ["open_time", "open", "high", "low", "close", "volume", "close_time", "quote_volume", "count",
         "taker_buy_volume", "taker_buy_quote_volume", "ignore"]
OHLCV = ["open", "high", "low", "close", "volume"]
UA = "trading-bot-research/1.0 (python urllib)"
WORKERS = 4


# ----------------------------------------------------------------------------------------------- utilities
def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def wilson(k: int, n: int, z: float = 1.959964) -> list[float] | None:
    """Wilson 95 % interval of a proportion, in % (the counts here are a census of every bar; see the report)."""
    if n == 0:
        return None
    p = k / n
    den = 1 + z * z / n
    mid = (p + z * z / (2 * n)) / den
    half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return [round(100 * (mid - half), 4), round(100 * (mid + half), 4)]


def iso(ms: int | float | None) -> str | None:
    if ms is None or (isinstance(ms, float) and not np.isfinite(ms)):
        return None
    return dt.datetime.fromtimestamp(int(ms) / 1000, tz=dt.timezone.utc).strftime("%Y-%m-%d %H:%M")


def months(first: str, last: str) -> list[str]:
    out, (y, m) = [], map(int, first.split("-"))
    ly, lm = map(int, last.split("-"))
    while (y, m) <= (ly, lm):
        out.append(f"{y:04d}-{m:02d}")
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


def days(first: dt.date, last: dt.date) -> list[str]:
    n = (last - first).days
    return [(first + dt.timedelta(days=i)).isoformat() for i in range(n + 1)]


def http_get(url: str, attempts: int = 3) -> bytes | None:
    """GET with a short, bounded retry for transient errors (429/5xx). 404 returns None at once."""
    for k in range(attempts):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if e.code in (429, 500, 502, 503, 504) and k + 1 < attempts:
                time.sleep(5 * (k + 1))
                continue
            raise
        except (urllib.error.URLError, TimeoutError):
            if k + 1 < attempts:
                time.sleep(5 * (k + 1))
                continue
            raise
    return None


def kline_path(market: str, freq: str, sym: str, period: str, interval: str = "15m") -> str:
    """Relative archive path, e.g. futures/um/monthly/klines/BTCUSDT/15m/BTCUSDT-15m-2020-09.zip."""
    root = "futures/um" if market == "futures" else "spot"
    return f"{root}/{freq}/klines/{sym}/{interval}/{sym}-{interval}-{period}.zip"


def funding_path(sym: str, month: str) -> str:
    return f"futures/um/monthly/fundingRate/{sym}/{sym}-fundingRate-{month}.zip"


def fetch_one(rel: str, root: Path) -> dict:
    """Download ``rel`` and its .CHECKSUM into ``root/rel``; verify the SHA-256. Idempotent."""
    url = f"{BASE_URL}/{rel}"
    dest = root / rel
    rec = {"file": rel, "url": url}
    ck = http_get(url + ".CHECKSUM")
    if ck is None:
        return {**rec, "status": "missing"}
    expected = ck.decode("ascii").split()[0].strip().lower()
    if dest.exists() and sha256_file(dest) == expected:
        return {**rec, "status": "ok", "sha256": expected, "bytes": dest.stat().st_size, "checksum_ok": True}
    blob = http_get(url)
    if blob is None:
        return {**rec, "status": "missing"}
    got = sha256_bytes(blob)
    if got != expected:
        return {**rec, "status": "checksum_mismatch", "sha256": got, "expected": expected, "checksum_ok": False}
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".part")
    tmp.write_bytes(blob)
    os.replace(tmp, dest)
    (dest.parent / (dest.name + ".CHECKSUM")).write_bytes(ck)
    return {**rec, "status": "ok", "sha256": got, "bytes": len(blob), "checksum_ok": True}


def fetch_many(rels: list[str], root: Path) -> list[dict]:
    with ThreadPoolExecutor(max_workers=WORKERS) as ex:
        out = list(ex.map(lambda r: fetch_one(r, root), rels))
    bad = [r for r in out if r["status"] != "ok"]
    print(f"fetched {len(out) - len(bad)}/{len(out)} ok; problems: {[(r['file'], r['status']) for r in bad][:20]}")
    return out


def read_zip_csv(path: Path, names: list[str] | None, header_token: bytes) -> pd.DataFrame:
    """Read the single CSV inside an archive zip; some files carry a header row and some do not."""
    with zipfile.ZipFile(path) as z:
        members = z.namelist()
        if len(members) != 1:
            raise ValueError(f"{path}: expected one member, got {members}")
        raw = z.read(members[0])
    has_header = raw.lstrip().startswith(header_token)
    return pd.read_csv(io.BytesIO(raw), header=0 if has_header else None, names=None if has_header else names)


def read_klines(path: Path) -> pd.DataFrame:
    df = read_zip_csv(path, KCOLS, b"open_time")
    df = df[KCOLS].copy()
    # spot archives switched to microseconds in 2025; futures use milliseconds. Normalise to ms.
    for c in ("open_time", "close_time"):
        v = df[c].astype("int64")
        df[c] = np.where(v > 10**14, v // 1000, v)
    return df


def write_json(obj: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")


def local_last_day(sym: str) -> dt.date:
    ts = pd.read_csv(LOCAL_FUT / f"{sym}_15m.csv", usecols=["timestamp"]).timestamp
    return pd.Timestamp(int(ts.max()), unit="ms", tz="UTC").date()


# ----------------------------------------------------------------------------------------------- fetch (H14)
def contrast_files() -> list[str]:
    rels = []
    for sym in SYMBOLS:
        for m in months(*MONTHS):
            rels.append(kline_path("futures", "monthly", sym, m))
            rels.append(funding_path(sym, m))
        for d in days(dt.date(2026, 9, 1), local_last_day(sym)):
            rels.append(kline_path("futures", "daily", sym, d))
    return rels


def incomplete_days(sym: str) -> list[str]:
    """UTC days of the contrast window with fewer than 96 bars in the MONTHLY official files of ``sym``."""
    have = pd.concat([read_klines(OFFICIAL / kline_path("futures", "monthly", sym, m)).open_time
                      for m in months(*MONTHS)])
    per_day = pd.to_datetime(have, unit="ms", utc=True).dt.date.value_counts()
    # from the first archived day of the symbol (SOLUSDT was listed on 2020-09-14): earlier days do not exist
    first = max(dt.date.fromisoformat(MONTHS[0] + "-01"), min(per_day.index))
    y, m = map(int, MONTHS[1].split("-"))
    last = dt.date(y, m, pycal_monthrange(y, m))
    return [d for d in days(first, last) if per_day.get(dt.date.fromisoformat(d), 0) < 96]


def pycal_monthrange(y: int, m: int) -> int:
    return (dt.date(y + (m == 12), m % 12 + 1, 1) - dt.timedelta(days=1)).day


def cmd_fetch(_: argparse.Namespace) -> None:
    res = fetch_many(contrast_files(), OFFICIAL)
    # a monthly file can miss days (e.g. SOLUSDT and XRPUSDT 2022-02-26..28): complete with the daily files
    gaps = {sym: incomplete_days(sym) for sym in SYMBOLS}
    print("days with < 96 bars in the monthly files:", {s: len(v) for s, v in gaps.items()})
    res += fetch_many([kline_path("futures", "daily", s, d) for s, v in gaps.items() for d in v], OFFICIAL)
    manifest = {
        "source": "https://data.binance.vision (Binance public data archive)",
        "fetched_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "script": "docs/research/data_scripts/contrast_official_binance.py fetch",
        "files": sorted(res, key=lambda r: r["file"]),
    }
    write_json(manifest, OFFICIAL / "MANIFEST.json")
    print("manifest:", OFFICIAL / "MANIFEST.json", "sha256", sha256_file(OFFICIAL / "MANIFEST.json"))


# ----------------------------------------------------------------------------------------------- compare (H14)
def official_klines(sym: str, report: dict | None = None) -> pd.DataFrame:
    """Monthly files first; daily files only add bars that the monthly files do not have."""
    monthly = pd.concat([read_klines(OFFICIAL / kline_path("futures", "monthly", sym, m)) for m in months(*MONTHS)],
                        ignore_index=True)
    daily_files = sorted((OFFICIAL / f"futures/um/daily/klines/{sym}/15m").glob(f"{sym}-15m-*.zip"))
    daily = pd.concat([read_klines(p) for p in daily_files], ignore_index=True) if daily_files else monthly.iloc[:0]
    both = monthly.merge(daily, on="open_time", suffixes=("_m", "_d"))
    if report is not None:
        report["official_daily_files"] = len(daily_files)
        report["official_daily_monthly_overlap_bars"] = int(len(both))
        report["official_daily_monthly_conflicts"] = int(sum(
            (both[f"{c}_m"].to_numpy(float) != both[f"{c}_d"].to_numpy(float)).sum() for c in OHLCV))
        report["official_bars_from_daily_only"] = int((~daily.open_time.isin(monthly.open_time)).sum())
    out = pd.concat([monthly, daily[~daily.open_time.isin(monthly.open_time)]], ignore_index=True)
    return out.sort_values("open_time").reset_index(drop=True)


def official_funding(sym: str) -> pd.DataFrame:
    parts = []
    for m in months(*MONTHS):
        p = OFFICIAL / funding_path(sym, m)
        if p.exists():
            parts.append(read_zip_csv(p, ["calc_time", "funding_interval_hours", "last_funding_rate"], b"calc_time"))
    return pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()


def nyse_mask(ms: pd.Series) -> pd.Series:
    """True for 15m bars inside a NYSE regular session (config/calendars/xnys_sessions.csv)."""
    cal_path = Path(__file__).resolve().parents[3] / "config" / "calendars" / "xnys_sessions.csv"
    cal = pd.read_csv(cal_path)
    # pandas 3 infers second/microsecond resolution: convert explicitly to milliseconds
    o = pd.to_datetime(cal.open_utc, utc=True).dt.as_unit("ms").astype("int64")
    c = pd.to_datetime(cal.close_utc, utc=True).dt.as_unit("ms").astype("int64")
    v = ms.to_numpy(dtype="int64")
    idx = np.searchsorted(o.to_numpy(), v, side="right") - 1
    ok = idx >= 0
    inside = np.zeros(len(v), dtype=bool)
    inside[ok] = v[ok] < c.to_numpy()[idx[ok]]
    return pd.Series(inside, index=ms.index)


def compare_klines(sym: str) -> dict:
    loc = pd.read_csv(LOCAL_FUT / f"{sym}_15m.csv")
    res: dict = {}
    off = official_klines(sym, res)
    lo, hi = int(loc.timestamp.min()), int(loc.timestamp.max())
    dup_off = int(off.open_time.duplicated().sum())
    off = off.drop_duplicates("open_time", keep="first")
    off_all = off.copy()
    off = off[(off.open_time >= lo) & (off.open_time <= hi)]
    m = loc.merge(off, left_on="timestamp", right_on="open_time", how="outer", indicator=True,
                  suffixes=("_loc", "_off"))
    both = m[m._merge == "both"].copy()
    only_loc = m[m._merge == "left_only"]
    only_off = m[m._merge == "right_only"]
    res.update({
        "local_file": f"futures/{sym}_15m.csv",
        "local_sha256": sha256_file(LOCAL_FUT / f"{sym}_15m.csv"),
        "window_utc": [iso(lo), iso(hi)],
        "rows_local": int(len(loc)),
        "rows_official_in_window": int(len(off)),
        "official_duplicates": dup_off,
        "official_misaligned": int((off.open_time % BAR_MS != 0).sum()),
        "official_close_time_ok_pct": round(float(((off.close_time - off.open_time) == BAR_MS - 1).mean() * 100), 4),
        "matched": int(len(both)),
        "missing_in_local": int(len(only_off)),
        "extra_in_local": int(len(only_loc)),
    })
    eq = {}
    for c in OHLCV:
        a, b = both[f"{c}_loc"].to_numpy(float), both[f"{c}_off"].to_numpy(float)
        same = a == b
        rel = np.abs(a - b) / np.maximum(np.abs(b), 1e-12)
        eq[c] = same
        res[f"{c}_identical_pct"] = round(float(same.mean() * 100), 4)
        res[f"{c}_n_diff"] = int((~same).sum())
        res[f"{c}_max_abs_diff"] = float(np.max(np.abs(a - b))) if len(a) else None
        res[f"{c}_max_rel_diff"] = float(np.max(rel)) if len(a) else None
        res[f"{c}_n_rel_diff_gt_1e-9"] = int((rel > 1e-9).sum())
    all_same = np.logical_and.reduce([eq[c] for c in OHLCV])
    res["ohlcv_identical_pct"] = round(float(all_same.mean() * 100), 4)
    res["ohlcv_identical_n"] = int(all_same.sum())
    res["ohlcv_identical_wilson95"] = wilson(int(all_same.sum()), len(all_same))
    ohlc_same = np.logical_and.reduce([eq[c] for c in OHLCV[:4]])
    res["ohlc_identical_pct"] = round(float(ohlc_same.mean() * 100), 4)
    res["ohlc_identical_n"] = int(ohlc_same.sum())
    res["ohlc_identical_wilson95"] = wilson(int(ohlc_same.sum()), len(ohlc_same))
    # volume: how much of the difference is a reassignment between two adjacent bars (sum conserved)?
    b2 = both.sort_values("timestamp").reset_index(drop=True)
    dv = (b2.volume_loc - b2.volume_off).to_numpy(float)
    contiguous = np.diff(b2.timestamp.to_numpy()) == BAR_MS
    nz = np.abs(dv) > 1e-9
    pair_next = np.zeros(len(dv), dtype=bool)
    pair_next[:-1] = contiguous & nz[:-1] & nz[1:] & (np.abs(dv[:-1] + dv[1:]) < 1e-6)
    paired = pair_next | np.r_[False, pair_next[:-1]]
    res["volume_diffs_paired_adjacent_opposite"] = int((paired & nz).sum())
    res["volume_diffs_unpaired"] = int((nz & ~paired).sum())
    day = pd.to_datetime(b2.timestamp, unit="ms", utc=True).dt.date
    g = pd.DataFrame({"day": day, "l": b2.volume_loc, "o": b2.volume_off}).groupby("day")[["l", "o"]].sum()
    dd = (g.l - g.o).abs()
    res["volume_daily_sum_days"] = int(len(g))
    res["volume_daily_sum_days_diff_gt_1e-6"] = int((dd > 1e-6).sum())
    res["volume_daily_sum_days_rel_diff_gt_1pct"] = int((dd / g.o > 0.01).sum())
    res["volume_total_rel_diff"] = float((b2.volume_loc.sum() - b2.volume_off.sum()) / b2.volume_off.sum())
    rel_v = np.abs(dv) / np.maximum(b2.volume_off.to_numpy(float), 1e-12)
    top = np.argsort(-rel_v)[:10]
    res["volume_top_rel_diffs"] = [
        {"utc": iso(b2.timestamp[i]), "local": float(b2.volume_loc[i]), "official": float(b2.volume_off[i]),
         "official_trades": int(b2["count"][i]), "rel_diff": round(float(rel_v[i]), 4)} for i in top]
    diff_rows = both[~all_same]
    if len(diff_rows):
        res["first_diffs"] = [
            {"utc": iso(r.timestamp), **{f"{c}_loc": float(getattr(r, f"{c}_loc")) for c in OHLCV},
             **{f"{c}_off": float(getattr(r, f"{c}_off")) for c in OHLCV}}
            for r in diff_rows.head(10).itertuples()]
        res["diff_in_nyse_session"] = int(nyse_mask(diff_rows.timestamp).sum())
        res["diff_by_year"] = {str(k): int(v) for k, v in
                               pd.to_datetime(diff_rows.timestamp, unit="ms", utc=True).dt.year.value_counts()
                               .sort_index().items()}
    # official bars that the local file does not have: describe them (filler bars removed on purpose?)
    if len(only_off):
        oo = only_off[["open_time", "volume_off", "count"]].rename(columns={"volume_off": "volume"})
        res["missing_in_local_detail"] = [
            {"utc": iso(r.open_time), "official_volume": float(r.volume), "official_trades": int(r.count)}
            for r in oo.itertuples()][:40]
        res["missing_in_local_with_trades"] = int((oo["count"] > 0).sum())
        res["missing_in_local_in_nyse_session"] = int(nyse_mask(oo.open_time).sum())
    if len(only_loc):
        res["extra_in_local_detail"] = [iso(t) for t in only_loc.timestamp.head(40)]
    # official bars with zero trades inside the whole official span (filler-like bars in the official archive)
    res["official_zero_trade_bars"] = int((off_all["count"] == 0).sum())
    res["official_zero_volume_bars"] = int((off_all["volume"] == 0).sum())
    # gaps of the official grid inside the window (missing bars in BOTH sources)
    grid = np.arange(lo, hi + 1, BAR_MS)
    res["official_grid_missing"] = int(len(np.setdiff1d(grid, off.open_time.to_numpy())))
    res["official_grid_missing_utc"] = [iso(t) for t in np.setdiff1d(grid, off.open_time.to_numpy())[:40]]
    return res


def compare_funding(sym: str) -> dict:
    loc = pd.read_csv(LOCAL_FUND / f"{sym}.csv")
    off = official_funding(sym)
    if off.empty:
        return {"official_rows": 0}
    off = off.copy()
    off["t"] = off.calc_time.astype("int64")
    jitter = off.t % 60_000
    off["t_min"] = (off.t + 30_000) // 60_000 * 60_000   # nearest minute
    # the monthly archive covers MONTHS only (there is no daily fundingRate archive): compare inside it
    y, mo = map(int, MONTHS[1].split("-"))
    archive_end = int(pd.Timestamp(dt.date(y, mo, pycal_monthrange(y, mo))).tz_localize("UTC").value // 10**6) \
        + 86_400_000 - 1
    n_local_after = int((loc.timestamp > archive_end).sum())
    loc = loc[loc.timestamp <= archive_end]
    lo, hi = int(loc.timestamp.min()), int(loc.timestamp.max())
    off_w = off[(off.t_min >= lo) & (off.t_min <= archive_end)].drop_duplicates("t_min", keep="last")
    m = loc.merge(off_w, left_on="timestamp", right_on="t_min", how="outer", indicator=True)
    both = m[m._merge == "both"]
    a, b = both.funding_rate.to_numpy(float), both.last_funding_rate.to_numpy(float)
    only_off = m[m._merge == "right_only"]
    only_loc = m[m._merge == "left_only"]
    res = {
        "local_file": f"funding/{sym}.csv",
        "local_sha256": sha256_file(LOCAL_FUND / f"{sym}.csv"),
        "window_utc": [iso(lo), iso(archive_end)],
        "rows_local_in_window": int(len(loc)),
        "rows_local_after_archive_not_contrasted": n_local_after,
        "rows_official_in_window": int(len(off_w)),
        "official_calc_time_not_on_minute": int((jitter != 0).sum()),
        "official_interval_hours": {str(k): int(v) for k, v in off_w.funding_interval_hours.value_counts().sort_index().items()},
        "matched": int(len(both)),
        "identical_pct": round(float((a == b).mean() * 100), 4) if len(a) else None,
        "equal_within_1e-12_pct": round(float((np.abs(a - b) <= 1e-12).mean() * 100), 4) if len(a) else None,
        "equal_within_1e-12_wilson95": wilson(int((np.abs(a - b) <= 1e-12).sum()), len(a)),
        "n_diff": int((a != b).sum()),
        "max_abs_diff": float(np.max(np.abs(a - b))) if len(a) else None,
        "missing_in_local": int(len(only_off)),
        "extra_in_local": int(len(only_loc)),
        "official_exact_zero_pct": round(float((off_w.last_funding_rate == 0).mean() * 100), 2),
        "official_exact_0p01pct_pct": round(float((off_w.last_funding_rate == 0.0001).mean() * 100), 2),
    }
    if len(only_off):
        res["missing_in_local_detail"] = [iso(t) for t in only_off.t_min.head(30)]
        hours = pd.to_datetime(only_off.t_min, unit="ms", utc=True).dt.hour
        res["missing_in_local_on_00_08_16"] = int(hours.isin([0, 8, 16]).sum())
        res["missing_in_local_by_year"] = {str(k): int(v) for k, v in pd.to_datetime(
            only_off.t_min, unit="ms", utc=True).dt.year.value_counts().sort_index().items()}
    if len(only_loc):
        res["extra_in_local_detail"] = [iso(t) for t in only_loc.timestamp.head(30)]
        # a local row off the official event grid carries the value of the previous official event?
        left = only_loc[["timestamp", "funding_rate"]].astype({"timestamp": "int64"}).sort_values("timestamp")
        right = off_w[["t_min", "last_funding_rate"]].astype({"t_min": "int64"}).sort_values("t_min")
        prev = pd.merge_asof(left, right, left_on="timestamp", right_on="t_min", direction="backward")
        res["extra_in_local_equal_previous_official"] = int((prev.funding_rate == prev.last_funding_rate).sum())
        hrs = pd.to_datetime(left.timestamp, unit="ms", utc=True)
        res["extra_in_local_on_00_08_16"] = int(hrs.dt.hour.isin([0, 8, 16]).sum())
    if (a != b).any():
        d = both[a != b].head(10)
        res["first_diffs"] = [{"utc": iso(r.timestamp), "local": float(r.funding_rate),
                               "official": float(r.last_funding_rate)} for r in d.itertuples()]
    return res


def cmd_compare(_: argparse.Namespace) -> None:
    man = json.loads((OFFICIAL / "MANIFEST.json").read_text())
    bad = [f for f in man["files"] if f["status"] != "ok"]
    report = {
        "script": "docs/research/data_scripts/contrast_official_binance.py compare",
        "official_manifest_sha256": sha256_file(OFFICIAL / "MANIFEST.json"),
        "official_files_ok": sum(f["status"] == "ok" for f in man["files"]),
        "official_files_problems": bad,
        "pandas": pd.__version__,
        "klines": {},
        "funding": {},
    }
    for sym in SYMBOLS:
        report["klines"][sym] = compare_klines(sym)
        report["funding"][sym] = compare_funding(sym)
        k, f = report["klines"][sym], report["funding"][sym]
        print(f"{sym}: OHLCV identical {k['ohlcv_identical_pct']}% of {k['matched']}; missing_in_local "
              f"{k['missing_in_local']}; extra_in_local {k['extra_in_local']} | funding identical "
              f"{f.get('identical_pct')}% of {f.get('matched')}; missing {f.get('missing_in_local')}; "
              f"extra {f.get('extra_in_local')}")
    out = OFFICIAL / "contrast_report.json"
    write_json(report, out)
    print("report:", out, "sha256", sha256_file(out))


# ----------------------------------------------------------------------------------------------- holdout (H16)
def holdout_files() -> list[str]:
    rels = []
    for sym in HOLDOUT_SYMBOLS:
        for m in months(*HOLDOUT_SPOT):
            rels.append(kline_path("spot", "monthly", sym, m))
    today = dt.datetime.now(dt.timezone.utc).date()
    last_month = (today.replace(day=1) - dt.timedelta(days=1)).strftime("%Y-%m")
    for sym in HOLDOUT_SYMBOLS:
        for m in months("2026-09", last_month):
            rels.append(kline_path("futures", "monthly", sym, m))
        for d in days(today.replace(day=1), today - dt.timedelta(days=1)):
            rels.append(kline_path("futures", "daily", sym, d))
    return rels


def structural_qc(df: pd.DataFrame, lo: int, hi: int) -> dict:
    """Structure only: counts. No price level, return, range or volatility is computed or stored."""
    d = df[(df.open_time >= lo) & (df.open_time <= hi)]
    o, h, l, c = (d[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    grid = np.arange(lo, hi + 1, BAR_MS) if hi >= lo else np.array([], dtype=np.int64)
    present = np.intersect1d(grid, d.open_time.to_numpy())
    missing = np.setdiff1d(grid, present)
    longest = 0
    if len(missing):
        runs = np.split(missing, np.where(np.diff(missing) != BAR_MS)[0] + 1)
        longest = max(len(r) for r in runs)
    return {
        "rows": int(len(d)),
        "first_utc": iso(d.open_time.min()) if len(d) else None,
        "last_utc": iso(d.open_time.max()) if len(d) else None,
        "duplicates": int(d.open_time.duplicated().sum()),
        "misaligned": int((d.open_time % BAR_MS != 0).sum()),
        "close_time_mismatch": int(((d.close_time - d.open_time) != BAR_MS - 1).sum()),
        "nan_cells": int(d[OHLCV].isna().sum().sum()),
        "ohlc_inconsistent": int(((h < np.maximum(o, c)) | (l > np.minimum(o, c)) | (l <= 0)).sum()),
        "zero_volume_bars": int((d.volume == 0).sum()),
        "zero_trade_bars": int((d["count"] == 0).sum()),
        "grid_bars_expected": int(len(grid)),
        "grid_bars_missing": int(len(missing)),
        "longest_gap_bars": int(longest),
    }


def make_read_only(root: Path) -> None:
    for p in sorted(root.rglob("*")):
        if p.is_file():
            p.chmod(stat.S_IRUSR | stat.S_IRGRP | stat.S_IROTH)
    for p in sorted([root, *[q for q in root.rglob("*") if q.is_dir()]], reverse=True):
        p.chmod(stat.S_IRUSR | stat.S_IXUSR | stat.S_IRGRP | stat.S_IXGRP | stat.S_IROTH | stat.S_IXOTH)


def cmd_holdout(_: argparse.Namespace) -> None:
    if (HOLDOUT / "MANIFEST.json").exists():
        sys.exit(f"{HOLDOUT}/MANIFEST.json exists: the samples are already locked. Verify them with "
                 "`sha256sum -c` against HOLDOUT_LOCK.md; never rewrite the lock.")
    rels = holdout_files()
    res = fetch_many(rels, HOLDOUT)
    if any(r["status"] != "ok" for r in res):
        sys.exit("some holdout files failed; nothing was locked")
    samples = {}
    for sym in HOLDOUT_SYMBOLS:
        spot = pd.concat([read_klines(HOLDOUT / r) for r in rels if r.startswith(f"spot/monthly/klines/{sym}/")],
                         ignore_index=True)
        lo = int(spot.open_time.min())
        hi = int(pd.Timestamp("2020-08-31 23:45", tz="UTC").value // 10**6)
        samples[f"spot_{sym}_15m_2017-08_2020-08"] = {
            "files": [r for r in rels if r.startswith(f"spot/monthly/klines/{sym}/")],
            "range_rule": "first listed bar of 2017-08 .. 2020-08-31 23:45 UTC", **structural_qc(spot, lo, hi)}
        fwd_rels = [r for r in rels if r.startswith(("futures/um/monthly/klines/" + sym + "/",
                                                     "futures/um/daily/klines/" + sym + "/"))]
        fwd = pd.concat([read_klines(HOLDOUT / r) for r in fwd_rels], ignore_index=True)
        fwd = fwd.drop_duplicates("open_time", keep="last")
        lo = int(pd.Timestamp(HOLDOUT_FWD_START, tz="UTC").value // 10**6)
        hi = int(fwd.open_time.max())
        samples[f"futures_um_{sym}_15m_from_{HOLDOUT_FWD_START}"] = {
            "files": fwd_rels, "range_rule": f"{HOLDOUT_FWD_START} 00:00 UTC .. last published bar",
            **structural_qc(fwd, lo, hi)}
    manifest = {
        "rule": "LOCKED. Nobody computes anything on these samples until a preregistered specification "
                "names them (docs/daytrade/catalogo/HOLDOUT_LOCK.md).",
        "source": "https://data.binance.vision (Binance public data archive)",
        "fetched_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "script": "docs/research/data_scripts/contrast_official_binance.py holdout",
        "files": sorted(res, key=lambda r: r["file"]),
        "samples": samples,
    }
    write_json(manifest, HOLDOUT / "MANIFEST.json")
    lines = [f"{r['sha256']}  {r['file']}" for r in sorted(res, key=lambda r: r["file"])]
    (HOLDOUT / "SHA256SUMS").write_text("\n".join(lines) + "\n", encoding="ascii")
    make_read_only(HOLDOUT)
    print(json.dumps(samples, indent=1, sort_keys=True)[:4000])
    print("MANIFEST.json sha256", sha256_file(HOLDOUT / "MANIFEST.json"))
    print("SHA256SUMS sha256", sha256_file(HOLDOUT / "SHA256SUMS"))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("fetch").set_defaults(fn=cmd_fetch)
    sub.add_parser("compare").set_defaults(fn=cmd_compare)
    sub.add_parser("holdout").set_defaults(fn=cmd_holdout)
    args = ap.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
