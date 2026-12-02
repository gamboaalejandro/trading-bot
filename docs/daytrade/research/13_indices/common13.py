"""Shared helpers for docs/daytrade/research/13_indices (gaps H27, H28, H29, H31 and the equity part of H32).

Market data live in /home/user/harness/data (never committed; override with RESEARCH_DATA_ROOT). ``provenance``
re-checks the sha256 of every file against the values below, which are the ones already published in
docs/daytrade/catalogo/verificacion/A/results/inputs_provenance.json and DATOS_REGENERADOS.md.

Statistics: one observation per session (or per event, clustered by session), 95 % percentile bootstrap over
sessions with N_BOOT resamples and a fixed seed, two-sided normal p from t, Holm over a declared family, Wilson for
proportions. Session grids reuse the verifier A code (verify_open_setups.build) so that ATR14, gap, half days and
the XNYS calendar are computed exactly as in the catalog.

The trials log of this area is data/trials/daytrade/indices_intradia.jsonl, written only by the agent
"indices-intradia". Its families and quotas are fixed here (FAMILIES) before any trial is computed (README §5 of
data/trials/daytrade: "sus agentes fijan sus familias y cuotas en el preregistro de sus scripts").
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import math
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
RESULTS = HERE / "results"
DATA_ROOT = Path(os.environ.get("RESEARCH_DATA_ROOT", "/home/user/harness/data"))
VERIF_A = REPO / "docs" / "daytrade" / "catalogo" / "verificacion" / "A"
CAL_DIR = REPO / "config" / "calendars"
TRIALS_PATH = REPO / "data" / "trials" / "daytrade" / "indices_intradia.jsonl"
AGENT = "indices-intradia"
SEED = 20261202
N_BOOT = 10_000
N_PLACEBO = 2_000
TAG_PREREG = "preregistrado"

if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

# ------------------------------------------------------------------------------------------------ datasets
DATASETS = {
    "spy_1m": {
        "path": "raw/spy/data/candles_1m.csv.gz",
        "sha256": "371ed38b698322bd0119f2de34a984da524145b356c4dc8578dedc4db9406dc8",
        "source": "github.com/prsdro/spy@36c18e584a32cd3b4f119a15ef786e3a023fdcb7 data/candles_1m.csv.gz",
        "note": "SPY 1 min, marcas de tiempo de Nueva York sin zona; falta agosto de 2016; 15 318 duplicados exactos",
    },
    "qqq_1m": {
        "path": "intraday/QQQ_1m.csv",
        "sha256": "4a2931526ea75c6f44eb3bc7939ed0d6106f0bf7dda0075390c0c3439d0422e0",
        "source": ("github.com/ramires666/rtharb@3c95880f5b9977f84e042a4076b96669f2f8f895 data_cache/QQQ_1m.parquet "
                   "(sha256 65058e81354645b79c4990f004e1d19ad586a9f28634cbfdf983135d855f8a96), normalizado por "
                   "docs/research/data_scripts/regenerate_data.py (DATOS_REGENERADOS.md)"),
        "note": "QQQ 1 min SIP de Alpaca, RAW, 2024-08-22 a 2026-08-21; timestamp en ms UTC",
    },
    "us100_15m": {
        "path": "raw/cfd/indices/nasdaq100/USATECHIDXUSD_M15.csv",
        "sha256": "d6ba6a7ba074555213697f4077994325a1420ad6e069772b46ddf019791e2db3",
        "source": ("github.com/TheSnowGuru/Financial-Time-Series-Data-Features@5fa48d39fd20858d6591db25e6eeee5de45ce6fd "
                   "indices/nasdaq100/USATECHIDXUSD_M15.csv (Dukascopy)"),
        "note": ("CFD US100 15 min, 2013-09-03 a 2023-09-11, horas UTC de apertura de vela; 200 000 filas exactas; "
                 "la columna Volume cuenta las velas de 1 min agregadas (15 casi siempre): no es volumen"),
    },
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def provenance(keys: list[str]) -> dict:
    """sha256 of every dataset used; raises if one differs from the published value."""
    out = {"data_root": str(DATA_ROOT), "files": {}}
    for k in keys:
        d = DATASETS[k]
        got = sha256_file(DATA_ROOT / d["path"])
        if got != d["sha256"]:
            raise RuntimeError(f"{d['path']}: sha256 {got} differs from the published {d['sha256']}")
        out["files"][k] = {"path": d["path"], "sha256": got, "source": d["source"]}
    return out


def git_head() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO, capture_output=True, text=True,
                              timeout=10, check=True).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return "unknown"


def file_is_committed(path: Path) -> bool:
    """True if ``path`` is tracked and has no uncommitted changes (the preregistration is in git)."""
    rel = str(path.resolve().relative_to(REPO))
    tracked = subprocess.run(["git", "ls-files", "--error-unmatch", rel], cwd=REPO, capture_output=True).returncode == 0
    clean = subprocess.run(["git", "diff", "--quiet", "HEAD", "--", rel], cwd=REPO).returncode == 0
    return tracked and clean


# ------------------------------------------------------------------------------------------------ verifier A code
def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


vos = _load("vos13", VERIF_A / "verify_open_setups.py")          # build, orb5, open_drive, level_fade, ...
vcm = _load("vcm13", VERIF_A / "verify_cfd_megacaps.py")         # load_cfd, orb15


def xnys():
    import exchange_calendars as xc
    if xc.__version__ != "4.11.1":
        raise RuntimeError(f"exchange_calendars {xc.__version__}: the catalog pins 4.11.1")
    return xc.get_calendar("XNYS", start="2000-01-01", end="2027-12-31")


# ------------------------------------------------------------------------------------------------ loaders
def load_spy() -> pd.DataFrame:
    return vos.load_spy(str(DATA_ROOT / DATASETS["spy_1m"]["path"]))


def load_qqq() -> pd.DataFrame:
    return vos.load_qqq(str(DATA_ROOT / DATASETS["qqq_1m"]["path"]))


def load_us100() -> pd.DataFrame:
    return vcm.load_cfd(str(DATA_ROOT / DATASETS["us100_15m"]["path"]))


def build_1m(df: pd.DataFrame, cal) -> dict:
    """verify_open_setups.build plus a volume grid aligned with the same (session, minute) cells."""
    b = vos.build(df, cal)
    mins = (df["ts"].dt.hour * 60 + df["ts"].dt.minute - 570).to_numpy()
    day = df["ts"].dt.normalize()
    sel = (mins >= 0) & (mins < 390) & day.isin(b["dates"]).to_numpy()
    di = b["dates"].get_indexer(day[sel])
    v = np.full((b["nd"], 390), np.nan)
    v[di, mins[sel]] = df["volume"].to_numpy(dtype=float)[sel]
    v[np.isnan(b["g"]["c"])] = np.nan
    b["g"]["v"] = v
    b["full_day"] = b["cidx"] == 390
    return b


def build_15m(df: pd.DataFrame, cal) -> dict:
    """verify_open_setups.build on 15-min bars, then the 26 bar columns (09:30, 09:45, ..., 15:45)."""
    b = vos.build(df, cal)
    cols = np.arange(0, 390, 15)
    b["g15"] = {k: b["g"][k][:, cols] for k in ("o", "h", "l", "c")}
    b["nbars"] = b["cidx"] // 15
    b["full_day"] = b["cidx"] == 390
    return b


def prev_session_close(b: dict, close_grid: np.ndarray, last_col: np.ndarray) -> np.ndarray:
    """Close of the last bar of the previous XNYS session (NaN if that bar is missing or not consecutive)."""
    nd = b["nd"]
    rows = np.arange(nd)
    cl_last = close_grid[rows, np.clip(last_col, 0, close_grid.shape[1] - 1)]
    prev = np.r_[np.nan, cl_last[:-1]]
    prev[~b["consec"]] = np.nan
    return prev


# ------------------------------------------------------------------------------------------------ statistics
def norm_p(t: float) -> float:
    return float(math.erfc(abs(t) / math.sqrt(2.0))) if t is not None and math.isfinite(t) else float("nan")


def boot_means(x: np.ndarray, seed: int = SEED, n_boot: int = N_BOOT, chunk: int = 500) -> np.ndarray:
    """Bootstrap distribution of the mean (iid resampling of the observations, i.e. of sessions)."""
    rng = np.random.default_rng(seed)
    n = len(x)
    out = np.empty(n_boot)
    for s in range(0, n_boot, chunk):
        k = min(chunk, n_boot - s)
        out[s:s + k] = x[rng.integers(0, n, size=(k, n))].mean(axis=1)
    return out


def summ(x, seed: int = SEED, n_boot: int = N_BOOT, nd: int = 4) -> dict:
    """n, mean, sd, t, two-sided normal p, 95 % percentile-bootstrap CI over sessions, Sharpe per observation."""
    x = np.asarray(x, dtype=float)
    x = x[np.isfinite(x)]
    n = len(x)
    if n < 5:
        return {"n": int(n), "mean": float(np.mean(x)) if n else None}
    m, sd = float(x.mean()), float(x.std(ddof=1))
    t = m / (sd / math.sqrt(n)) if sd > 0 else float("nan")
    bm = boot_means(x, seed, n_boot)
    lo, hi = np.percentile(bm, [2.5, 97.5])
    return {"n": int(n), "mean": round(m, nd), "sd": round(sd, nd), "t": round(t, 2), "p": round(norm_p(t), 6),
            "lo": round(float(lo), nd), "hi": round(float(hi), nd),
            "sharpe": round(m / sd, 5) if sd > 0 else None}


def cluster_summ(values: np.ndarray, groups: np.ndarray, seed: int = SEED, n_boot: int = N_BOOT, nd: int = 4) -> dict:
    """Mean of event values with a bootstrap that resamples sessions (clusters) instead of single events."""
    values = np.asarray(values, float)
    ok = np.isfinite(values)
    values, groups = values[ok], np.asarray(groups)[ok]
    if len(values) < 5:
        return {"n": int(len(values))}
    uniq, inv = np.unique(groups, return_inverse=True)
    sums = np.bincount(inv, weights=values)
    cnts = np.bincount(inv).astype(float)
    rng = np.random.default_rng(seed)
    g = len(uniq)
    bm = np.empty(n_boot)
    for s in range(0, n_boot, 500):
        k = min(500, n_boot - s)
        idx = rng.integers(0, g, size=(k, g))
        bm[s:s + k] = sums[idx].sum(axis=1) / cnts[idx].sum(axis=1)
    m = float(values.mean())
    lo, hi = np.percentile(bm, [2.5, 97.5])
    se = float(bm.std(ddof=1))
    t = m / se if se > 0 else float("nan")
    return {"n": int(len(values)), "sesiones": int(g), "mean": round(m, nd), "lo": round(float(lo), nd),
            "hi": round(float(hi), nd), "t_boot": round(t, 2), "p": round(norm_p(t), 6)}


def boot_diff(a, b, seed: int = SEED, n_boot: int = N_BOOT, nd: int = 4) -> dict:
    """mean(a) - mean(b) for two independent groups of sessions, bootstrap resampling each group."""
    a = np.asarray(a, float)
    a = a[np.isfinite(a)]
    b = np.asarray(b, float)
    b = b[np.isfinite(b)]
    if len(a) < 5 or len(b) < 5:
        return {"n_a": int(len(a)), "n_b": int(len(b))}
    da = boot_means(a, seed, n_boot)
    db = boot_means(b, seed + 1, n_boot)
    d = da - db
    lo, hi = np.percentile(d, [2.5, 97.5])
    return {"n_a": int(len(a)), "n_b": int(len(b)), "diff": round(float(a.mean() - b.mean()), nd),
            "lo": round(float(lo), nd), "hi": round(float(hi), nd)}


def boot_ratio(a, b, seed: int = SEED, n_boot: int = N_BOOT, nd: int = 3) -> dict:
    """mean(a) / mean(b) for two independent groups (e.g. range on event days / range on other days)."""
    a = np.asarray(a, float)
    a = a[np.isfinite(a)]
    b = np.asarray(b, float)
    b = b[np.isfinite(b)]
    if len(a) < 5 or len(b) < 5:
        return {"n_a": int(len(a)), "n_b": int(len(b))}
    r = boot_means(a, seed, n_boot) / boot_means(b, seed + 1, n_boot)
    lo, hi = np.percentile(r, [2.5, 97.5])
    return {"n_a": int(len(a)), "n_b": int(len(b)), "ratio": round(float(a.mean() / b.mean()), nd),
            "lo": round(float(lo), nd), "hi": round(float(hi), nd)}


def wilson(k: int, n: int, z: float = 1.959964) -> dict:
    if n <= 0:
        return {"k": int(k), "n": int(n), "p": None, "lo": None, "hi": None}
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return {"k": int(k), "n": int(n), "p": round(p, 4), "lo": round(max(0.0, centre - half), 4),
            "hi": round(min(1.0, centre + half), 4)}


def holm(pvals: dict) -> dict:
    items = sorted((p, k) for k, p in pvals.items() if p is not None and math.isfinite(p))
    m = len(items)
    out, running = {}, 0.0
    for i, (p, k) in enumerate(items):
        running = max(running, min(1.0, (m - i) * p))
        out[k] = round(running, 6)
    return out


def perm_placebo(P: np.ndarray, R: np.ndarray, n_perm: int = N_PLACEBO, seed: int = SEED) -> dict:
    """Day-permutation placebo.

    P[d, j] is the exposure of the strategy in segment j of session d and R[d, j] the return of that segment.
    The actual statistic is the mean over sessions of sum_j P[d, j] R[d, j]. The placebo applies the exposure path
    of another session, drawn by a random permutation, to the returns of each session: it keeps the time-of-day and
    long/short profile of the strategy and breaks the link with the information of the day.
    p = (1 + #{placebo >= actual}) / (1 + n_perm).
    """
    P = np.nan_to_num(np.asarray(P, float))
    R = np.nan_to_num(np.asarray(R, float))
    nd = P.shape[0]
    M = P @ R.T                                   # M[i, d] = sum_j P[i, j] R[d, j]
    actual = float(np.trace(M) / nd)
    rng = np.random.default_rng(seed)
    cols = np.arange(nd)
    plac = np.empty(n_perm)
    for k in range(n_perm):
        plac[k] = M[rng.permutation(nd), cols].mean()
    return {"actual": actual, "placebo_mean": float(plac.mean()), "placebo_p95": float(np.percentile(plac, 95)),
            "p": round(float((1 + (plac >= actual).sum()) / (1 + n_perm)), 5), "n_perm": int(n_perm)}


# ------------------------------------------------------------------------------------------------ costs
# Round trip in bp of notional. CFD US100: 0.35-0.64 bp (catalog §0.4, optimistic bound) and 1.6 bp (opening spread,
# weak source). ETF: the catalog's conservative 2 bp round trip and 0.01 USD per share and side (verifier A).
COSTS_CFD = (0.35, 0.64, 1.6)
COST_ETF_BP = 2.0
COST_ETF_USD_SIDE = 0.01
COST_X2 = 1.28                                    # robustness: twice the 0.64 bp of the decision scenario


def net_block(gross_bp: np.ndarray, turnover: np.ndarray, price: np.ndarray | None, etf: bool) -> dict:
    """Net per-session returns in bp for every cost scenario. turnover = sum of |position changes| (sides)."""
    out = {"bruto": gross_bp}
    for c in COSTS_CFD + (COST_X2,):
        out[f"neto_{c}pb"] = gross_bp - turnover * c / 2.0
    if etf:
        out[f"neto_{COST_ETF_BP}pb"] = gross_bp - turnover * COST_ETF_BP / 2.0
        out["neto_0.01usd_accion_lado"] = gross_bp - turnover * COST_ETF_USD_SIDE / price * 1e4
        out["neto_4.0pb_x2"] = gross_bp - turnover * 2 * COST_ETF_BP / 2.0
    return out


# ------------------------------------------------------------------------------------------------ trials log
FAMILIES = {
    "GAO_MIM": 3,        # H29 (a): last half-hour timing with the first half-hour return; SPY, QQQ, US100
    "NOISE_AREA": 3,     # H29 (b): noise-area breakout with VWAP trailing stop; SPY, QQQ, US100 (TWAP)
    "VWAP_TREND": 2,     # H29 (c): VWAP trend on 1-min bars; QQQ (paper instrument) and SPY
    "NIVELES_H31": 3,    # H31: classic pivots, Camarilla H3/L3 and VWAP +-2 sigma bands on SPY, vs placebo levels
}
TOTAL = sum(FAMILIES.values())


def open_log():
    from apps.research.validation.trials_log import TrialsLog
    return TrialsLog(path=TRIALS_PATH, quotas=FAMILIES, total=TOTAL, seed_debate=False)


def record_once(log, trial_id: str, metrics: dict) -> bool:
    """Append ``metrics`` unless an identical payload is already recorded (idempotent reruns)."""
    key = json.dumps(metrics, sort_keys=True, ensure_ascii=False, allow_nan=False)
    for old in log.metrics_records(trial_id):
        if json.dumps(old, sort_keys=True, ensure_ascii=False, allow_nan=False) == key:
            return False
    log.record_metrics(trial_id, metrics)
    return True


def clean_json(o):
    """Recursively convert numpy scalars and replace NaN/inf by None (the log rejects non-finite numbers)."""
    if isinstance(o, dict):
        return {str(k): clean_json(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [clean_json(v) for v in o]
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating, float)):
        f = float(o)
        return f if math.isfinite(f) else None
    if isinstance(o, (np.bool_,)):
        return bool(o)
    return o


def save_json(obj, name: str) -> Path:
    RESULTS.mkdir(parents=True, exist_ok=True)
    p = RESULTS / name
    p.write_text(json.dumps(clean_json(obj), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return p


def fmt(s: dict, nd: int = 2, unit: str = "") -> str:
    """'mean [lo; hi] (n)' for markdown tables."""
    if not s or s.get("lo") is None:
        return f"n={s.get('n', 0) if s else 0}"
    return f"{s['mean']:+.{nd}f}{unit} [{s['lo']:+.{nd}f}; {s['hi']:+.{nd}f}] (n {s['n']})"
