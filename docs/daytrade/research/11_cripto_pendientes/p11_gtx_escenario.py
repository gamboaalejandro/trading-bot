"""R11 (revisión v0.3): escenario de rechazo de la orden post-only (GTX) de C13 y C4b.

NOT A NEW TRIAL (data/trials/daytrade/README.md §4): the same rules, sessions and code as M1_OPER-01 (C13) and
ORB_NY_EJEC-02 (C4b); only the assumption of the fill model changes, like the "touch" variant that p1 already reports.
Nothing is written to the trials log. N does not change.

p1 counts a long as filled when the low of the entry bar goes below L, even when that bar already OPENS below L (short:
opens above L). A GTX limit at L sent at the open of that bar would be rejected if the best price on the other side has
already crossed L. 15-minute OHLC cannot tell the side of the book, so this is a scenario, not a measure. Assumption of
the review (1 tick of spread, tick = 0.01 USDT): reject the filled sessions whose entry bar opens on the other side of L
by >= 1 tick; milder variant, >= 2 ticks. It can be worse (when the bar opens exactly at L the ask may already be at L)
or better (if the order arrives before the first trade). Measuring it needs bookTicker or aggTrades (pending).

It also gives the probability of meeting the execution condition of the C13 template (Wilson lower bound >= 0.90 with
69 sessions with an order) for a given true fill rate: binomial arithmetic, no data.

Outputs: results/p11_gtx_escenario.json and .md.
Run: python3 -I docs/daytrade/research/11_cripto_pendientes/p11_gtx_escenario.py
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import common11 as cm
import p1_c13_catstop_fill as P1

TICK = 0.01                 # price tick of ETHUSDT perpetual [VERIFICAR en exchangeInfo]
THRESHOLDS = (1, 2)         # reject when the entry bar opens >= k ticks on the other side of L
N_DEMO = 69                 # sessions with an order in the demo (template of C13; DE_LA_MESA_AL_MOTOR.md §5)
WILSON_MIN = 0.90
FILL_RATES = (0.98, 0.95, 0.926, 0.90, 0.722)


def sessions(b: cm.Bars):
    """The tradable sessions of p1 (same code as p1 main)."""
    atr = cm.wilder_atr_daily(P1.SYMBOL)
    sess = cm.nyse_sessions(veto_events=True, full_days_only=True)
    s_idx = b.idx(sess.open_utc)
    m_idx = b.idx(sess.close_utc - 2 * cm.BAR)
    atr_prev = atr.reindex(sess.index - pd.Timedelta(days=1)).to_numpy()
    ok = np.array([s >= 0 and m >= 0 and b.complete(s, m) for s, m in zip(s_idx, m_idx)]) & np.isfinite(atr_prev)
    return sess[ok], s_idx[ok], m_idx[ok], atr_prev[ok]


def scenario(b: cm.Bars, t: pd.DataFrame, unit: str) -> dict:
    """Ticks between L and the open of the entry bar, and the per-session net if GTX rejects the crossed sessions."""
    tr = t[t.traded]
    j = tr.entry_bar.astype(int).to_numpy()
    side = tr.side.astype(int).to_numpy()
    ticks = np.round(side * (tr.L.to_numpy() - b.o[j]) / TICK).astype(int)   # > 0: opens on the other side of L
    col = "net_bp" if unit == "pb" else "R_net"
    out = {"sesiones": len(t), "llenadas": len(tr), "llenado": cm.wilson(len(tr), len(t)),
           "abre_al_otro_lado_ge_1_tick": int((ticks >= 1).sum()), "abre_al_otro_lado_ge_2_ticks": int((ticks >= 2).sum()),
           "abre_justo_en_L": int((ticks == 0).sum()), "abre_del_lado_bueno": int((ticks < 0).sum()),
           "neto_por_sesion_base": cm.summ(t[col]), "rechazo": {}}
    for k in THRESHOLDS:
        rej = pd.Series(False, index=t.index)
        rej.loc[tr.index[ticks >= k]] = True
        x = np.where(rej, 0.0, t[col].to_numpy())
        out["rechazo"][f"ge_{k}_tick"] = {
            "rechazadas": int(rej.sum()), "neto_medio_de_las_rechazadas": cm.summ(tr[col].to_numpy()[ticks >= k]),
            "neto_por_sesion": cm.summ(x), "llenado": cm.wilson(int((t.traded & ~rej).sum()), len(t))}
    return out


def wilson_low(k: int, n: int, z: float = 1.959964) -> float:
    return cm.wilson(k, n, z)["lo"]


def p_condition(p: float, n: int = N_DEMO) -> dict:
    """P(Wilson lower bound of the fill rate >= 0.90 with n orders) when the true fill rate is p."""
    k0 = next((k for k in range(n + 1) if wilson_low(k, n) >= WILSON_MIN), None)
    if k0 is None:
        return {"k_minimo": None, "P_cumplir": 0.0}
    tot = sum(math.exp(math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1) + k * math.log(p)
                       + (n - k) * math.log1p(-p)) for k in range(k0, n + 1))
    n80 = next((m for m in range(20, 3001) if p_condition_n(p, m) >= 0.80), None)
    return {"k_minimo": k0, "P_cumplir": tot, "n_para_P_080": n80}


def p_condition_n(p: float, n: int) -> float:
    k0 = next((k for k in range(n + 1) if wilson_low(k, n) >= WILSON_MIN), None)
    if k0 is None:
        return 0.0
    return sum(math.exp(math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1) + k * math.log(p)
                        + (n - k) * math.log1p(-p)) for k in range(k0, n + 1))


def main() -> None:
    prov = cm.provenance(P1.FILES)
    b = cm.Bars(P1.SYMBOL)
    sess, s_idx, m_idx, atr_prev = sessions(b)
    C = cm.COSTS_RT_BP["mixed"]
    rows = {
        "C13": [P1.run_c13(b, s, m, a, True, True) for s, m, a in zip(s_idx, m_idx, atr_prev)],
        "C13_retraso_1_vela": [P1.run_c13(b, s, m, a, True, True, delay=1) for s, m, a in zip(s_idx, m_idx, atr_prev)],
        "C4b": [P1.run_c4b(b, s, m, True) for s, m in zip(s_idx, m_idx)],
        "C4b_retraso_1_vela": [P1.run_c4b(b, s, m, True, delay=1) for s, m in zip(s_idx, m_idx)]}
    p1 = json.loads((cm.RESULTS / "p1_c13_c4b.json").read_text(encoding="utf-8"))
    published = {"C13": p1["C13"]["C13_mixed"], "C13_retraso_1_vela": p1["C13"]["C13_mixed_delay1"],
                 "C4b": p1["C4b"]["C4b_mixed"], "C4b_retraso_1_vela": p1["C4b"]["C4b_mixed_delay1"]}
    res = {"provenance": prov, "nota": ("escenario de llenado de los ensayos registrados M1_OPER-01 y ORB_NY_EJEC-02; "
                                        "no es un ensayo nuevo; no se registra nada; N no cambia"),
           "supuesto": f"diferencial de 1 tick ({TICK} USDT); una GTX a L se rechaza si la vela de entrada abre al otro "
                       "lado de L por >= k ticks", "escenarios": {}}
    for name, r in rows.items():
        t = P1.session_frame(b, sess, r, C)
        ref = published[name]["per_session"]["net_bp"]["mean"]
        if abs(float(t.net_bp.mean()) - ref) > 1e-6:
            raise RuntimeError(f"{name}: net {t.net_bp.mean()} does not reproduce p1_c13_c4b.json ({ref})")
        res["escenarios"][name] = {"pb": scenario(b, t, "pb")}
        if name.startswith("C4b"):
            res["escenarios"][name]["R"] = scenario(b, t, "R")
    res["condicion_de_ejecucion"] = {"n_demo": N_DEMO, "wilson_minimo": WILSON_MIN,
                                     "por_tasa_de_llenado": {f"{p:.3f}": p_condition(p) for p in FILL_RATES}}
    cm.save_json(res, "p11_gtx_escenario.json")
    write_md(res)
    print((cm.RESULTS / "p11_gtx_escenario.md").read_text(encoding="utf-8"))


def write_md(res: dict) -> None:
    f = lambda s, nd=1: f"{s['mean']:+.{nd}f} [{s['lo']:+.{nd}f}; {s['hi']:+.{nd}f}] (t {s['t']:.2f})"  # noqa: E731
    pc = lambda w: f"{100 * w['p']:.1f} % [{100 * w['lo']:.1f}; {100 * w['hi']:.1f}]"  # noqa: E731
    L = ["# R11 · Escenario de rechazo de la orden post-only (GTX) en C13 y C4b", "",
         ("[CÁLCULO, `p11_gtx_escenario.py`] Robustez de los ensayos registrados M1_OPER-01 (C13) y ORB_NY_EJEC-02 "
          "(C4b): mismas reglas y sesiones, solo cambia el supuesto de llenado. No es un ensayo y no se registra nada. "
          f"**Supuesto:** diferencial de 1 tick ({TICK} USDT): una orden GTX a L se rechaza si la vela de entrada abre "
          "al otro lado de L por ≥ k ticks. Es un escenario, no una medida: con velas de 15 min no se sabe el lado del "
          "libro. Coste mixto (9 pb). IC95 bootstrap iid por sesión (2 000 remuestras), como en p1."), "",
         "| Escenario (unidad) | Llenadas de sesiones | Abren al otro lado de L: ≥ 1 tick / ≥ 2 ticks / justo en L | Neto por sesión, base | Rechazo a ≥ 1 tick: neto por sesión | Llenado | Rechazo a ≥ 2 ticks: neto por sesión | Llenado |",
         "|---|---|---|---|---|---|---|---|"]
    for name, d in res["escenarios"].items():
        for unit, s in d.items():
            n = s["llenadas"]
            r1, r2 = s["rechazo"]["ge_1_tick"], s["rechazo"]["ge_2_tick"]
            nd = 1 if unit == "pb" else 3
            L.append(f"| {name.replace('_', ' ')} ({'pb' if unit == 'pb' else 'R'}) | {n} de {s['sesiones']} | "
                     f"{s['abre_al_otro_lado_ge_1_tick']} ({100 * s['abre_al_otro_lado_ge_1_tick'] / n:.1f} %) / "
                     f"{s['abre_al_otro_lado_ge_2_ticks']} ({100 * s['abre_al_otro_lado_ge_2_ticks'] / n:.1f} %) / "
                     f"{s['abre_justo_en_L']} ({100 * s['abre_justo_en_L'] / n:.1f} %) | {f(s['neto_por_sesion_base'], nd)} | "
                     f"{f(r1['neto_por_sesion'], nd)} | {pc(r1['llenado'])} | {f(r2['neto_por_sesion'], nd)} | "
                     f"{pc(r2['llenado'])} |")
    c13 = res["escenarios"]["C13"]["pb"]["rechazo"]["ge_1_tick"]
    L += ["", "n = 1 371 sesiones operables en todas las filas; las no llenadas o rechazadas cuentan 0.",
          f"- En C13, las {c13['rechazadas']} sesiones que se rechazarían a ≥ 1 tick rendían más que la media: "
          f"{f(c13['neto_medio_de_las_rechazadas'])} pb netos por operación [CÁLCULO].",
          "- Condición de ejecución de la plantilla de C13 (límite inferior de Wilson ≥ 0.90 con 69 sesiones con orden) "
          "según la tasa de llenado real [CÁLCULO, aritmética binomial]:", "",
          "| Tasa de llenado real | Llenadas necesarias de 69 | P(cumplir la condición) | Sesiones para P ≥ 0.80 |",
          "|---|---|---|---|"]
    for p, d in res["condicion_de_ejecucion"]["por_tasa_de_llenado"].items():
        L.append(f"| {float(p):.3f} | {d['k_minimo']} | {d['P_cumplir']:.2f} | "
                 f"{'más de 3 000' if d.get('n_para_P_080') is None else d['n_para_P_080']} |")
    L += ["", ("Pendiente (robustez, N = 0): medir si la GTX a L se habría aceptado, con bookTicker de ETHUSDT "
               "(data.binance.vision, hasta 2024-03-30) o con el lado del primer trade tras las 10:30 ET en aggTrades. "
               "Recotizar dentro de la vela (largo a min(L, mejor bid)) sería una regla nueva: +1 en N por regla "
               "comparada."), ""]
    (cm.RESULTS / "p11_gtx_escenario.md").write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
