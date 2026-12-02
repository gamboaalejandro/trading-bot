"""Reproducible arithmetic behind the [CÁLCULO] figures of GATE_INTRADIA.md and DE_LA_MESA_AL_MOTOR.md.

Nothing here is a backtest and nothing reads market data. It is arithmetic on:
- the edge and dispersion of trials already registered in data/trials/daytrade/ (copied from the result files
  that the example templates cite in sizing.kelly_p4, and re-read from those files by the tests);
- the Sharpe ratios and sample sizes stored in the hash-chained trials logs (for the DSR threshold);
- standard formulas: O'Brien-Fleming group-sequential boundaries, normal power, Wilson intervals, binomial
  probabilities, Bailey and López de Prado's expected maximum Sharpe.

Run:  python3 tests/daytrade/aritmetica_daytrade.py      (stdlib only; prints Markdown tables)
The tests in test_aritmetica_daytrade.py check that the documents quote these numbers.
"""
from __future__ import annotations

import json
import math
import sys
from dataclasses import dataclass
from pathlib import Path
from statistics import NormalDist

REPO = Path(__file__).resolve().parents[2]
TRIALS_DIR = REPO / "data" / "trials" / "daytrade"
N01 = NormalDist()
EULER_GAMMA = 0.5772156649015329
ALPHA_ONE_SIDED = 0.025
POWER = 0.80
WEEKS_DEMO = 4
SESSIONS_PER_WEEK = 5


@dataclass(frozen=True)
class Candidate:
    """Net edge in the unit of the preregistered primary metric (per trade or per session)."""
    key: str
    label: str
    mean: float
    sd: float
    per_year: float      # trades or sessions per year
    unit: str
    source: str

    @property
    def sharpe(self) -> float:
        return self.mean / self.sd


# Figures from registered trials (README of the log, §4: arithmetic on registered trials is not a new trial).
CANDIDATES = (
    Candidate("C11", "C11 · US100 ORB-15 de ruptura con gap (neto 0.64 pb, por operación)", 0.1358, 1.59, 125.5,
              "R por operación", "docs/daytrade/catalogo/results/arith_post_verificacion.json"),
    Candidate("C2", "C2 · ORB-5 de ruptura con gap, SPY (neto 0.64 pb, por operación)", 0.088, 2.33, 122.8,
              "R por operación", "docs/daytrade/catalogo/results/arith_post_verificacion.json"),
    Candidate("C12", "C12 · ORB-5 de dirección con gap, SPY (neto 0.64 pb, por operación)", 0.131, 3.01, 122.8,
              "R por operación", "docs/daytrade/catalogo/results/arith_post_verificacion.json"),
    Candidate("C13", "C13 · M1 de ETH con stop y llenado (neto mixto, por sesión)", 13.839842, 211.440325, 229.18,
              "pb por sesión", "docs/daytrade/research/11_cripto_pendientes/results/p1_c13_c4b.json"),
    Candidate("C4b", "C4b · ORB-DIR de ETH con límite (neto mixto, por sesión)", 0.157131, 3.460551, 229.18,
              "R por sesión", "docs/daytrade/research/11_cripto_pendientes/results/p1_c13_c4b.json"),
)


# --------------------------------------------------------------------------- group-sequential design
def _bvn_below(c1: float, c2: float, rho: float, m1: float = 0.0, m2: float = 0.0, steps: int = 4000) -> float:
    """P(Z1 < c1, Z2 < c2) for standard bivariate normals with means m1, m2 and correlation rho."""
    lo = m1 - 9.0
    hi = min(c1, m1 + 9.0)
    if hi <= lo:
        return 0.0
    h = (hi - lo) / steps
    s = math.sqrt(1.0 - rho * rho)
    total = 0.0
    for i in range(steps + 1):
        z1 = lo + i * h
        w = 0.5 if i in (0, steps) else 1.0
        dens = math.exp(-0.5 * (z1 - m1) ** 2) / math.sqrt(2 * math.pi)
        cond_mean = m2 + rho * (z1 - m1)
        total += w * dens * N01.cdf((c2 - cond_mean) / s)
    return total * h


def obrien_fleming_two_looks(alpha: float = ALPHA_ONE_SIDED) -> tuple[float, float]:
    """One-sided O'Brien-Fleming boundaries for two equally spaced looks: c1 = c·√2, c2 = c."""
    rho = math.sqrt(0.5)
    lo, hi = 1.5, 3.0
    for _ in range(60):
        c = 0.5 * (lo + hi)
        crossing = 1.0 - _bvn_below(c * math.sqrt(2.0), c, rho)
        if crossing > alpha:
            lo = c
        else:
            hi = c
    c = 0.5 * (lo + hi)
    return c * math.sqrt(2.0), c


def gs_power(theta: float, c1: float, c2: float) -> float:
    """Power of the two-look design when the final z has mean theta (look 1 at half the information)."""
    rho = math.sqrt(0.5)
    return 1.0 - _bvn_below(c1, c2, rho, m1=theta * math.sqrt(0.5), m2=theta)


def gs_n_max(sharpe: float, c1: float, c2: float, power: float = POWER) -> float:
    """Final sample size (trades or sessions) that gives `power` to an edge with this per-unit Sharpe."""
    lo, hi = 0.0, 10.0
    for _ in range(60):
        th = 0.5 * (lo + hi)
        if gs_power(th, c1, c2) < power:
            lo = th
        else:
            hi = th
    theta = 0.5 * (lo + hi)
    return (theta / sharpe) ** 2


def fixed_n(sharpe: float, z: float) -> float:
    return (z / sharpe) ** 2


# --------------------------------------------------------------------------- DSR threshold from the log
def expected_max_z(n_trials: float) -> float:
    """Bailey and López de Prado (2014): expected maximum of n standard normal Sharpe estimates."""
    return ((1 - EULER_GAMMA) * N01.inv_cdf(1 - 1 / n_trials)
            + EULER_GAMMA * N01.inv_cdf(1 - 1 / (n_trials * math.e)))


SHARPE_UNITS = ("por_operacion", "por_sesion", "por_dia")


def trial_sharpes() -> dict:
    """N of the log (README §6 weights) and the per-unit Sharpe ratios and sample sizes of its trials.

    Only metrics whose Sharpe is per trade, per session or per day enter the variance (the units of the
    candidates); weekly or per-event Sharpe ratios are left out and counted.
    """
    n_weighted = 0.0
    sharpe_by_trial: dict[str, tuple[float, int]] = {}
    other_units = 0
    files = sorted(TRIALS_DIR.glob("*.jsonl"))
    for f in files:
        for line in f.read_text(encoding="utf-8").splitlines():
            rec = json.loads(line)
            if rec.get("kind") == "trial":
                params = rec.get("params") or {}
                n_weighted += float(params.get("n_equivalente", 1)) if rec.get("tag") == "perdido-aprox" else 1.0
            elif rec.get("kind") == "metrics":
                m = rec.get("metrics") or {}
                if isinstance(m.get("sharpe"), (int, float)) and isinstance(m.get("n"), int) and m["n"] > 1:
                    if m.get("sharpe_unidad") in SHARPE_UNITS:
                        sharpe_by_trial[rec["trial_id"]] = (float(m["sharpe"]), int(m["n"]))
                    else:
                        other_units += 1
    values = [s for s, _ in sharpe_by_trial.values()]
    mean = sum(values) / len(values)
    v_emp = sum((x - mean) ** 2 for x in values) / (len(values) - 1)
    v_null = sum(1.0 / n for _, n in sharpe_by_trial.values()) / len(values)
    return {"files": [f.name for f in files], "n_log": int(round(n_weighted)), "n_sharpes": len(values),
            "other_units": other_units, "v_emp": v_emp, "v_null": v_null}


def dsr_sessions_needed(sharpe: float, sr0: float, z: float = 1.6449) -> float:
    """Sample size at which PSR(sr0) reaches Φ(z) if the true Sharpe equals `sharpe` (no skew/kurtosis)."""
    if sharpe <= sr0:
        return math.inf
    return 1.0 + (z / (sharpe - sr0)) ** 2


# --------------------------------------------------------------------------- demo arithmetic
def wilson_low(k: int, n: int, z: float = 1.959964) -> float:
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return centre - half


def prob_wilson_low_at_least(n: int, p_true: float, floor: float) -> float:
    """P(Wilson lower bound >= floor) when the true fill rate is p_true (exact binomial)."""
    return sum(math.comb(n, k) * p_true ** k * (1 - p_true) ** (n - k)
               for k in range(n + 1) if wilson_low(k, n) >= floor)


def sessions_for_fill_check(p_true: float, floor: float, power: float = POWER, n_max: int = 400) -> int:
    for n in range(5, n_max + 1):
        if prob_wilson_low_at_least(n, p_true, floor) >= power:
            return n
    return -1


def retirement_trigger_prob(true_mean: float, cand: Candidate, block: int, q: float = 0.05) -> float:
    """Probability that one block of `block` trades falls below the floor (normal approximation)."""
    floor = cand.mean - N01.inv_cdf(1 - q) * cand.sd / math.sqrt(block)
    return N01.cdf((floor - true_mean) / (cand.sd / math.sqrt(block)))


def compute() -> dict:
    c1, c2 = obrien_fleming_two_looks()
    out: dict = {"obf": {"c1": c1, "c2": c2}}
    # Bonferroni across K combinations in forward test at the same time (alpha / K each).
    out["obf_k"] = {}
    for k in (2, 3):
        b1, b2 = obrien_fleming_two_looks(ALPHA_ONE_SIDED / k)
        n_max = {c.key: gs_n_max(c.sharpe, b1, b2) for c in CANDIDATES if c.key in ("C11", "C13")}
        out["obf_k"][k] = {"c1": b1, "c2": b2, "n_max": n_max,
                           "years_look1": {key: n / 2 / next(c.per_year for c in CANDIDATES if c.key == key)
                                           for key, n in n_max.items()}}
    z_fixed = N01.inv_cdf(1 - ALPHA_ONE_SIDED) + N01.inv_cdf(POWER)
    log = trial_sharpes()
    zmax = expected_max_z(log["n_log"])
    sr0_null, sr0_emp = math.sqrt(log["v_null"]) * zmax, math.sqrt(log["v_emp"]) * zmax
    out["log"] = {**log, "z_max": zmax, "sr0_null": sr0_null, "sr0_emp": sr0_emp}
    rows = {}
    for cand in CANDIDATES:
        n_max = gs_n_max(cand.sharpe, c1, c2)
        n1 = n_max / 2
        need = dsr_sessions_needed(cand.sharpe, sr0_null)
        rows[cand.key] = {
            "label": cand.label, "unit": cand.unit, "sharpe": cand.sharpe, "per_year": cand.per_year,
            "n_fixed_80": fixed_n(cand.sharpe, z_fixed), "n_max": n_max, "n_look1": n1,
            "years_look1": n1 / cand.per_year, "years_max": n_max / cand.per_year,
            "n_expected_t2": fixed_n(cand.sharpe, 1.96), "years_expected_t2": fixed_n(cand.sharpe, 1.96) / cand.per_year,
            "dsr_n_needed": need, "dsr_years_needed": need / cand.per_year,
            # V = 1/T of the decisive sample itself: DSR >= 0.95 needs t >= E[max z] + 1.645.
            "dsr_own_t_needed": zmax + 1.6449,
            "dsr_own_n_needed": ((zmax + 1.6449) / cand.sharpe) ** 2,
            "dsr_own_years_needed": ((zmax + 1.6449) / cand.sharpe) ** 2 / cand.per_year,
            "power_at_4_weeks": 1 - N01.cdf(N01.inv_cdf(1 - ALPHA_ONE_SIDED)
                                             - cand.sharpe * math.sqrt(WEEKS_DEMO * SESSIONS_PER_WEEK)),
        }
    out["candidates"] = rows
    out["fill"] = {
        "wilson_low_20_of_20": wilson_low(20, 20),
        "wilson_low_59_of_60": wilson_low(59, 60),
        "sessions_p098_floor090": sessions_for_fill_check(0.98, 0.90),
        "power_60_p098_floor090": prob_wilson_low_at_least(60, 0.98, 0.90),
        "power_20_p098_floor090": prob_wilson_low_at_least(20, 0.98, 0.90),
    }
    c11 = next(c for c in CANDIDATES if c.key == "C11")
    c13 = next(c for c in CANDIDATES if c.key == "C13")
    gap_share = 0.487
    n_fill = out["fill"]["sessions_p098_floor090"]
    out["demo"] = {
        "c11_trades_in_4_weeks": WEEKS_DEMO * SESSIONS_PER_WEEK * gap_share,
        "weeks_for_20_c11_fills": 20 / (SESSIONS_PER_WEEK * gap_share),
        # C13 places one order per operable session (≈229 a year, without FOMC, CPI and half days).
        "weeks_for_fill_check_c13": n_fill / (c13.per_year / 52.0),
        # 20 entries of C13 (the minimum n of the latency metric of the demo).
        "weeks_for_20_c13_sessions": 20 / (c13.per_year / 52.0),
        # Minimum reference capital so that the notional reaches the exchange minimum (F15).
        "c13_min_capital_usdt": 20.0 * 5.4493347 / 0.10,
        "c11_min_capital_usd_001_lot": 282.0 * 0.437 / 100 / 0.002,
        "c11_min_capital_usd_01_lot": 2820.0 * 0.437 / 100 / 0.002,
    }
    out["retirement"] = {}
    for cand, per_trade_sd in ((c11, c11.sd), (c13, None)):
        if cand.key == "C13":
            # The retirement block of C13 is in R per trade (the unit of sizing.kelly_p4).
            cand = Candidate("C13R", "C13 en R por operación", 0.01796, 0.3713, 229.18, "R", cand.source)
        out["retirement"][cand.key] = {
            "floor": cand.mean - N01.inv_cdf(0.95) * cand.sd / math.sqrt(50),
            "p_trigger_if_edge_true": retirement_trigger_prob(cand.mean, cand, 50),
            "p_trigger_if_edge_zero": retirement_trigger_prob(0.0, cand, 50),
            "p_trigger_5_blocks_if_zero": 1 - (1 - retirement_trigger_prob(0.0, cand, 50)) ** 5,
            "p_trigger_5_blocks_if_true": 1 - (1 - retirement_trigger_prob(cand.mean, cand, 50)) ** 5,
            "months_per_block": 50 / cand.per_year * 12,
        }
    return out


def _fmt(x: float, nd: int = 2) -> str:
    return "∞" if math.isinf(x) else f"{x:,.{nd}f}".replace(",", " ")


def main() -> int:
    out = compute()
    obf, log = out["obf"], out["log"]
    print(f"O'Brien-Fleming, dos miradas, alfa unilateral 0.025: z1 = {obf['c1']:.3f}, z2 = {obf['c2']:.3f}")
    for k, b in out["obf_k"].items():
        ns = ", ".join(f"{key} n final {_fmt(v, 0)} ({v / next(c.per_year for c in CANDIDATES if c.key == key):.1f} años)"
                       for key, v in b["n_max"].items())
        looks = ", ".join(f"{key} {y:.1f}" for key, y in b["years_look1"].items())
        print(f"  con K = {k} combinaciones a la vez (alfa {ALPHA_ONE_SIDED / k:.4f}): z1 = {b['c1']:.3f}, "
              f"z2 = {b['c2']:.3f}; {ns}; primera mirada en años: {looks}")
    print(f"Log: N = {log['n_log']} ({', '.join(log['files'])}); Sharpe por operación/sesión de {log['n_sharpes']} "
          f"ensayos ({log['other_units']} en otras unidades fuera)")
    print(f"E[max z] = {log['z_max']:.3f}; SR0 con V nula = {log['sr0_null']:.4f}; con V empírica = {log['sr0_emp']:.4f}")
    print("DSR >= 0.95 con V = 1/T de la propia muestra: t >= {:.2f}; ".format(log["z_max"] + 1.6449)
          + "; ".join(f"{k} n {_fmt(r['dsr_own_n_needed'], 0)} ({r['dsr_own_years_needed']:.1f} años)"
                      for k, r in out["candidates"].items()))
    print("\n| Combinación | Sharpe por unidad | n para 80 % (mirada final) | 1.ª mirada (n) | años a la 1.ª | años a la final | "
          "n para E[t] = 2 | potencia tras 4 semanas | n para DSR 0.95 (V nula) |")
    print("|---|---|---|---|---|---|---|---|---|")
    for key, r in out["candidates"].items():
        print(f"| {key} ({r['unit']}) | {r['sharpe']:.4f} | {_fmt(r['n_max'], 0)} | {_fmt(r['n_look1'], 0)} | "
              f"{r['years_look1']:.1f} | {r['years_max']:.1f} | {_fmt(r['n_expected_t2'], 0)} | "
              f"{100 * r['power_at_4_weeks']:.1f} % | {_fmt(r['dsr_n_needed'], 0)} |")
    f = out["fill"]
    print(f"\nWilson con 20/20 llenadas: {f['wilson_low_20_of_20']:.3f}; con 59/60: {f['wilson_low_59_of_60']:.3f}")
    print(f"Sesiones para que, con un llenado real del 98 %, el límite inferior de Wilson supere 0.90 con prob. 0.8: "
          f"{f['sessions_p098_floor090']} (con 60: {f['power_60_p098_floor090']:.2f}; con 20: {f['power_20_p098_floor090']:.2f})")
    d = out["demo"]
    print(f"C11 en 4 semanas: ≈{d['c11_trades_in_4_weeks']:.1f} operaciones; 20 fills de órdenes stop: "
          f"≈{d['weeks_for_20_c11_fills']:.1f} semanas; {f['sessions_p098_floor090']} sesiones de C13: "
          f"≈{d['weeks_for_fill_check_c13']:.1f} semanas; 20 sesiones de C13: ≈{d['weeks_for_20_c13_sessions']:.1f} semanas")
    print(f"Capital mínimo: C13 ≈{d['c13_min_capital_usdt']:.0f} USDT; C11 ≈{d['c11_min_capital_usd_001_lot']:.0f} USD "
          f"(0.01 lotes) y ≈{d['c11_min_capital_usd_01_lot']:.0f} USD (0.1 lotes)")
    for key, r in out["retirement"].items():
        print(f"Retirada {key}: suelo {r['floor']:.3f}; P(salta | edge histórico) = {r['p_trigger_if_edge_true']:.3f}; "
              f"P(salta | edge 0) = {r['p_trigger_if_edge_zero']:.3f}; en 5 bloques: {r['p_trigger_5_blocks_if_zero']:.2f} "
              f"(edge 0) y {r['p_trigger_5_blocks_if_true']:.2f} (edge histórico); {r['months_per_block']:.1f} meses por bloque")
    return 0


if __name__ == "__main__":
    sys.exit(main())
