"""Illustrative Deflated Sharpe Ratio of C13 with the N of the day-trading trials logs (README §6). Reads only the logs
and the C13 session series written by p1 (no market data). It is an in-sample illustration of how N bites, not the gate
of the constitution, which needs an out-of-sample walk-forward Sharpe.

DSR (Bailey and López de Prado 2014): SR* = sqrt(V) * ((1 - g) * Z^-1(1 - 1/N) + g * Z^-1(1 - 1/(N e))),
DSR = Z((SR - SR*) * sqrt(T - 1) / sqrt(1 - skew * SR + (kurt - 1) / 4 * SR^2)), with SR per session (not annualised),
V = variance of the per-observation Sharpe of the primary metric of the crypto intraday trials, g = Euler's constant.
Outputs: results/p8_dsr_ilustrativo.json and .md, with the state of the logs it read (lines, and time and hash of the
last line of each log; R24 of the v0.3 review), because N grows every time a trial is registered.
Run: python3 -I docs/daytrade/research/11_cripto_pendientes/p8_dsr_ilustrativo.py
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from statistics import NormalDist

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import common11 as cm
from trials_daytrade import n_for_dsr, open_log

GAMMA = 0.5772156649
Z = NormalDist()


def sr_star(v: float, n: float) -> float:
    return math.sqrt(v) * ((1 - GAMMA) * Z.inv_cdf(1 - 1 / n) + GAMMA * Z.inv_cdf(1 - 1 / (n * math.e)))


def dsr(x: np.ndarray, v: float, n: float) -> dict:
    sr = x.mean() / x.std(ddof=1)
    s = pd.Series(x)
    skew, kurt = float(s.skew()), float(s.kurt() + 3)
    star = sr_star(v, n)
    den = math.sqrt(max(1e-12, 1 - skew * sr + (kurt - 1) / 4 * sr ** 2))
    return {"N": n, "SR_sesion": sr, "SR_estrella": star, "asimetria": skew, "curtosis": kurt, "T": len(x),
            "DSR": Z.cdf((sr - star) * math.sqrt(len(x) - 1) / den)}


def main() -> None:
    log = open_log("cripto_intradia")
    srs = []
    for tr in log.trials():
        m = next((m for m in log.metrics_records(tr["id"]) if m.get("p") is not None), None)
        if m and m.get("sharpe") is not None and math.isfinite(m["sharpe"]):
            srs.append(float(m["sharpe"]))
    v = float(np.var(srs, ddof=1))
    ns = n_for_dsr()
    sess = pd.read_csv(cm.RESULTS / "sessions_C13_C4b_ETHUSDT.csv")
    tr = pd.read_csv(cm.RESULTS / "trades_C13_ETHUSDT.csv").set_index("fecha")
    net = sess.fecha.map(tr["pb_neto_mixto"]).fillna(0.0).to_numpy()
    gross = sess.fecha.map(tr["pb_bruto"]).fillna(0.0).to_numpy()
    res = {"V_sharpe_ensayos_cripto": v, "n_sharpes": len(srs), "N": {k: ns[k] for k in ("N_daytrade", "N_daytrade_alto", "N_proyecto")},
           "N_solo_cripto_intradia": ns["files"]["cripto_intradia.jsonl"]["trial_records"],
           "logs_leidos": {"hasta": ns["logs_until"],
                           "archivos": {k: {c: d[c] for c in ("lines", "last_line_ts", "last_line_hash")}
                                        for k, d in ns["files"].items()},
                           "trials.jsonl (cripto diario)": ns["daily_log"]},
           "C13": {}}
    v0 = 1.0 / len(net)  # variance of a per-session Sharpe estimate under the null, T observations
    res["V_nula_1_entre_T"] = v0
    for lab, n in (("solo_cripto_intradia", res["N_solo_cripto_intradia"]), ("daytrade", ns["N_daytrade"]),
                   ("daytrade_alto", ns["N_daytrade_alto"]), ("proyecto", ns["N_proyecto"])):
        res["C13"][lab] = {"neto_mixto": dsr(net, v, n), "bruto": dsr(gross, v, n),
                           "neto_mixto_V_nula": dsr(net, v0, n), "bruto_V_nula": dsr(gross, v0, n)}
    cm.save_json(res, "p8_dsr_ilustrativo.json")
    L = ["# DSR ilustrativo de C13 con el N de los logs de ensayos (en muestra; no es el gate)", "",
         (f"N leído de `data/trials/daytrade/*.jsonl` con los logs hasta {str(ns['logs_until'])[:16].replace('T', ' ')} "
          f"UTC (líneas y hash de la última línea de cada log en el JSON): N de day trading {ns['N_daytrade']:.0f}, "
          f"N alto {ns['N_daytrade_alto']:.0f}, N del proyecto {ns['N_proyecto']:.0f}. N cambia cada vez que se "
          "registra un ensayo."), "",
         (f"V empírica = varianza del Sharpe por observación de la métrica primaria de {len(srs)} ensayos de cripto intradía "
         f"= {v:.5f}. V nula = 1/T = {v0:.5f} (varianza de un Sharpe estimado con T sesiones si no hay efecto)."), "",
         "| N usado | N | V | SR* por sesión | SR de C13 neto mixto | DSR neto mixto | SR de C13 bruto | DSR bruto |",
         "|---|---|---|---|---|---|---|---|"]
    for lab, d in res["C13"].items():
        for vlab, a, b in (("empírica", d["neto_mixto"], d["bruto"]), ("nula", d["neto_mixto_V_nula"], d["bruto_V_nula"])):
            L.append(f"| {lab} | {a['N']:.0f} | {vlab} | {a['SR_estrella']:.4f} | {a['SR_sesion']:.4f} | {a['DSR']:.3f} | "
                     f"{b['SR_sesion']:.4f} | {b['DSR']:.3f} |")
    L += ["", ("El gate de la constitución pide DSR >= 0.95 sobre un Sharpe fuera de muestra (walk-forward); esto es solo la "
          "cuenta en muestra con el N de hoy.")]
    (cm.RESULTS / "p8_dsr_ilustrativo.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
