"""Download the official Binance archive files used by gap H30/H31 tests (agent basura-minorista).

Source: https://data.binance.vision (Binance public data archive). Every zip has a ``.CHECKSUM`` file with its
SHA-256; a zip whose hash does not match is rejected and never used. Real data only: nothing is filled,
interpolated or synthesised. The files live OUTSIDE git, in /home/user/harness/data/ta_minorista/ (same relative
paths as the archive), with a MANIFEST.json (url, bytes, sha256, checksum status). A copy of the manifest without
the download time is written to results/fetch_manifest.json (hashes only, no market data).

What is fetched (nothing after 2026-08-31, so the forward holdout of HOLDOUT_LOCK.md, which starts on 2026-09-11,
is never touched; nothing from the locked spot 2017-08..2020-08 sample either):
  1. USDT-M perpetual BTCUSDT 1m klines, monthly files 2023-09 .. 2026-08 (test RSI/Bollinger 1m, H31).
  2. USDT-M perpetual daily klines (1d) and monthly fundingRate, 2020-01 .. 2026-08, for the 18 symbols of the
     project's daily research universe (docs/research/DATA.md, fixed on 2026-10-15) plus LUNAUSDT, FTTUSDT and
     SRMUSDT, the collapsed coins the catalog itself names in §1.4 point 7 (cross-sectional tests, H30). A 404 means
     the contract did not trade that month (not listed yet or delisted) and is recorded as such.

Run (isolated interpreter; the downloads are untrusted data and are only parsed as CSV, never executed):
  python3 -I docs/daytrade/research/12_basura/fetch_vision.py
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

BASE_URL = "https://data.binance.vision/data"
DATA = Path(os.environ.get("RESEARCH_DATA_ROOT", "/home/user/harness/data"))
OUT = DATA / "ta_minorista"
HERE = Path(__file__).resolve().parent
UA = "trading-bot-research/1.0 (python urllib)"
WORKERS = 4

SYMBOLS_18 = ["BTCUSDT", "ETHUSDT", "BNBUSDT", "XRPUSDT", "DOGEUSDT", "ADAUSDT", "LINKUSDT", "DOTUSDT", "TRXUSDT",
              "LTCUSDT", "BCHUSDT", "SOLUSDT", "AVAXUSDT", "NEARUSDT", "OPUSDT", "APTUSDT", "ARBUSDT", "SUIUSDT"]
SYMBOLS_DEAD = ["LUNAUSDT", "FTTUSDT", "SRMUSDT"]
XS_MONTHS = ("2020-01", "2026-08")
M1_MONTHS = ("2023-09", "2026-08")


def months(first: str, last: str) -> list[str]:
    out, (y, m) = [], map(int, first.split("-"))
    ly, lm = map(int, last.split("-"))
    while (y, m) <= (ly, lm):
        out.append(f"{y:04d}-{m:02d}")
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


def targets() -> list[str]:
    rel = [f"futures/um/monthly/klines/BTCUSDT/1m/BTCUSDT-1m-{m}.zip" for m in months(*M1_MONTHS)]
    for s in SYMBOLS_18 + SYMBOLS_DEAD:
        for m in months(*XS_MONTHS):
            rel.append(f"futures/um/monthly/klines/{s}/1d/{s}-1d-{m}.zip")
            rel.append(f"futures/um/monthly/fundingRate/{s}/{s}-fundingRate-{m}.zip")
    return rel


def http_get(url: str, attempts: int = 3) -> tuple[int, bytes | None]:
    """GET with a short, bounded retry for transient errors (429/5xx). 404 returns at once."""
    for k in range(attempts):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                return 200, r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return 404, None
            if k == attempts - 1:
                return e.code, None
        except (urllib.error.URLError, TimeoutError):
            if k == attempts - 1:
                return -1, None
        time.sleep(2.0 * (k + 1))
    return -1, None


def fetch_one(rel: str) -> dict:
    dest = OUT / rel
    url = f"{BASE_URL}/{rel}"
    rec = {"file": rel, "url": url}
    code, chk = http_get(url + ".CHECKSUM")
    if code == 404:
        rec["status"] = "404"
        return rec
    if chk is None:
        rec["status"] = f"error_checksum_{code}"
        return rec
    expected = chk.decode("utf-8", "replace").split()[0].strip().lower()
    if dest.exists():
        got = hashlib.sha256(dest.read_bytes()).hexdigest()
        if got == expected:
            rec.update(status="ok", sha256=got, bytes=dest.stat().st_size, checksum_ok=True, cached=True)
            return rec
    code, data = http_get(url)
    if data is None:
        rec["status"] = f"error_zip_{code}"
        return rec
    got = hashlib.sha256(data).hexdigest()
    if got != expected:
        rec.update(status="checksum_mismatch", sha256=got, expected=expected, checksum_ok=False)
        return rec
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)
    rec.update(status="ok", sha256=got, bytes=len(data), checksum_ok=True, cached=False)
    return rec


def main() -> None:
    rel = targets()
    with ThreadPoolExecutor(WORKERS) as ex:
        recs = list(ex.map(fetch_one, rel))
    recs.sort(key=lambda r: r["file"])
    summary: dict[str, int] = {}
    for r in recs:
        summary[r["status"]] = summary.get(r["status"], 0) + 1
    manifest = {"source": "https://data.binance.vision (official Binance public data archive)",
                "fetched_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "rule": "zip kept only if its sha256 equals the .CHECKSUM published next to it",
                "summary": summary, "files": recs}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "MANIFEST.json").write_text(json.dumps(manifest, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    # Committed provenance (no market data): sha256sum-compatible list of the kept zips, plus coverage per series.
    res = HERE / "results"
    res.mkdir(exist_ok=True)
    ok = [r for r in recs if r["status"] == "ok"]
    (res / "fetch_sha256.txt").write_text("".join(f"{r['sha256']}  {r['file']}\n" for r in ok), encoding="utf-8")
    cover: dict[str, dict] = {}
    for r in recs:
        parts = r["file"].split("/")
        key = f"{parts[4]}|{'fundingRate' if parts[3] == 'fundingRate' else parts[5]}"
        month = r["file"][-11:-4]
        c = cover.setdefault(key, {"ok_months": [], "n_404": 0})
        if r["status"] == "ok":
            c["ok_months"].append(month)
        elif r["status"] == "404":
            c["n_404"] += 1
    for c in cover.values():
        m = sorted(c.pop("ok_months"))
        c.update(n_ok=len(m), first=m[0] if m else None, last=m[-1] if m else None)
    (res / "fetch_summary.json").write_text(json.dumps(
        {"source": manifest["source"], "rule": manifest["rule"], "summary": summary, "coverage": cover,
         "sha256_list": "results/fetch_sha256.txt", "local_dir": str(OUT)}, indent=1, sort_keys=True) + "\n",
        encoding="utf-8")
    print(json.dumps(summary, indent=1))
    bad = [r for r in recs if r["status"] not in ("ok", "404")]
    if bad:
        raise SystemExit(f"{len(bad)} files failed: {[b['file'] for b in bad][:10]}")


if __name__ == "__main__":
    main()
