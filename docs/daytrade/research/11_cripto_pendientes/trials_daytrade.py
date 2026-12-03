"""Helpers for the day-trading trials logs in data/trials/daytrade/ (gap H07).

- The families and quotas of the logs written by the agent "pruebas-cripto" live in a JSON block of
  data/trials/daytrade/README.md (single source of truth, constitution V); ``read_quotas`` parses it.
- ``open_log(area)`` returns a ``TrialsLog`` (apps/research/validation/trials_log.py) for one area.
- ``n_for_dsr()`` verifies the hash chain of every data/trials/daytrade/*.jsonl and sums N as the README §6 says:
  one per ``trial`` record, except ``perdido-aprox`` summaries, which weigh ``params.n_equivalente``. It also returns
  the number of lines, the time and the hash of the last line of each log (R24 of the v0.3 review: a result that uses
  the live N says which state of the logs it read).

Run ``python3 docs/daytrade/research/11_cripto_pendientes/trials_daytrade.py`` to print N and its sensitivities.
"""
from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from apps.research.validation.trials_log import METRICS, TRIAL, TrialsLog

TRIALS_DIR = REPO / "data" / "trials" / "daytrade"
README = TRIALS_DIR / "README.md"
DAILY_LOG = REPO / "data" / "trials" / "trials.jsonl"
AGENT = "pruebas-cripto"
TAG_RETRO = "retroactivo"
TAG_PREREG = "preregistrado"
TAG_LOST = "perdido-aprox"
_BLOCK = re.compile(r"<!-- cuotas:inicio -->\s*```json\s*(\{.*?\})\s*```\s*<!-- cuotas:fin -->", re.DOTALL)


def read_quotas() -> dict:
    """Quota block of the README: {area: {"total": int, "cuotas": {family: int}}}."""
    m = _BLOCK.search(README.read_text(encoding="utf-8"))
    if not m:
        raise RuntimeError(f"Quota block not found in {README}")
    q = json.loads(m.group(1))
    for area, spec in q.items():
        if sum(spec["cuotas"].values()) != spec["total"]:
            raise RuntimeError(f"{area}: quotas sum to {sum(spec['cuotas'].values())}, total is {spec['total']}")
    return q


def open_log(area: str) -> TrialsLog:
    spec = read_quotas()[area]
    return TrialsLog(path=TRIALS_DIR / f"{area}.jsonl", quotas=spec["cuotas"], total=spec["total"],
                     seed_debate=False)


def record_once(log: TrialsLog, trial_id: str, metrics: dict) -> bool:
    """Append ``metrics`` unless an identical payload is already recorded (keeps reruns idempotent)."""
    key = json.dumps(metrics, sort_keys=True, ensure_ascii=False, allow_nan=False)
    for old in log.metrics_records(trial_id):
        if json.dumps(old, sort_keys=True, ensure_ascii=False, allow_nan=False) == key:
            return False
    log.record_metrics(trial_id, metrics)
    return True


def p_two_sided(t: float) -> float:
    return float(math.erfc(abs(t) / math.sqrt(2.0))) if t is not None and math.isfinite(t) else float("nan")


def _reader(path: Path) -> TrialsLog:
    return TrialsLog(path=path, quotas={}, total=0, seed_debate=False)


def _stamp(recs: list[dict]) -> dict:
    """State of a log: lines, and time and hash of its last line (the hash chains every earlier line)."""
    last = recs[-1] if recs else {}
    return {"lines": len(recs), "last_line_ts": last.get("ts"), "last_line_hash": last.get("hash")}


def n_for_dsr() -> dict:
    """Verify every daytrade log and sum N (README §6), with its two sensitivities."""
    files = sorted(TRIALS_DIR.glob("*.jsonl"))
    per_file, n, n_high, n_records = {}, 0.0, 0.0, 0
    for f in files:
        recs = _reader(f).records()  # raises TrialsLogCorrupted if the chain is broken
        trials = [r for r in recs if r["kind"] == TRIAL]
        w = [float(r["params"].get("n_equivalente", 1)) if r.get("tag") == TAG_LOST else 1.0 for r in trials]
        wh = [float(r["params"].get("n_cota_superior", r["params"].get("n_equivalente", 1)))
              if r.get("tag") == TAG_LOST else 1.0 for r in trials]
        fams: dict[str, int] = {}
        for r in trials:
            fams[r["family"]] = fams.get(r["family"], 0) + 1
        per_file[f.name] = {"trial_records": len(trials), "metrics_records": sum(r["kind"] == METRICS for r in recs),
                            "n_weighted": sum(w), "n_high": sum(wh), "families": fams,
                            "tags": sorted({r.get("tag", "") for r in trials}), **_stamp(recs)}
        n += sum(w)
        n_high += sum(wh)
        n_records += len(trials)
    daily_recs = _reader(DAILY_LOG).records() if DAILY_LOG.exists() else []
    daily = sum(1 for r in daily_recs if r["kind"] == TRIAL)
    last = [v["last_line_ts"] for v in per_file.values() if v["last_line_ts"]]
    return {"files": per_file, "trial_records": n_records, "N_daytrade": n, "N_daytrade_alto": n_high,
            "N_cripto_diario": daily, "N_proyecto": n + daily, "daily_log": _stamp(daily_recs),
            "logs_until": max(last) if last else None}


if __name__ == "__main__":
    print(json.dumps(n_for_dsr(), indent=1, ensure_ascii=False))
