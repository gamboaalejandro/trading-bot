"""R09 (revisión v0.3): the 09 trials MOM-01, 05, 06, 10, 11 and 15 (M1 and M5 of BTC, ETH and SOL) with the funding
that their net was missing.

With pandas 3, 09_cripto/c_momentum.funding_between compares the integer timestamps of a funding index in ms with a
calendar in us: it never finds a settlement and returns 0. Every net figure of M1-M5 in 09/results/c_momentum.json and
e_summary.json was computed without funding, although the 09 docstring says "funding settlements inside y are charged".

NOT A NEW TRIAL (data/trials/daytrade/README.md §4): the same registered configurations, re-run after fixing a code
error; N does not change. The script
1. rebuilds M1-M5 of BTC, ETH and SOL twice, with the 09 function as it is and with common11.funding_between (one time
   unit), and checks that the first reproduces the net of 09/results/e_summary.json and that both give the same gross;
2. for the trials whose net changes (the windows of M1 and M5 cross a settlement; M2-M4 never do), appends to
   data/trials/daytrade/cripto_intradia.jsonl a copy of their last metrics record with the corrected net and a "nota"
   (append-only: no line is edited; the gross, its p, the placebos and Holm do not change);
3. writes results/p10_correccion_funding.json and .md with the figures before and after.
MOM-16, MOM-17 (BNB and XRP) and M1_OPER-02 (H35) are corrected by re-running p2_bnb_xrp.py and p3_h35_hold_winners.py.
09/results/c_momentum.{json,md}, e_summary.json and 09_cripto_intradia.md are outside this directory: their owner has to
fix c_momentum.funding_between and regenerate them.
Run: python3 -I docs/daytrade/research/11_cripto_pendientes/p10_correccion_funding.py
"""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import common11 as cm
from t0_backfill_trials import st
from trials_daytrade import open_log, record_once

SYMBOLS = ("BTCUSDT", "ETHUSDT", "SOLUSDT")
SPECS = ("M1", "M2", "M3", "M4", "M5")
FILES = [f"{k}/{s}{suf}" for s in SYMBOLS for k, suf in (("futures", "_15m.csv"), ("funding", ".csv"))]
E_SUMMARY = cm.STUDY09 / "results" / "e_summary.json"
COSTS = ("maker", "mixed", "taker")
KEYS = {"maker": "neto_maker", "mixed": "neto_mixto", "taker": "neto_taker"}
NOTE = ("corrección R09 (revisión v0.3): sustituye al registro de métricas anterior, cuyo neto tenía funding 0 por un "
        "error de unidades de tiempo (ms frente a us) en 09_cripto/c_momentum.funding_between; mismo ensayo, N igual; "
        "recalculado con docs/daytrade/research/11_cripto_pendientes/p10_correccion_funding.py; el bruto, su p, los "
        "placebos y Holm no cambian")


def nets(t, fund) -> tuple[np.ndarray, dict, np.ndarray]:
    side = np.sign(t.x.to_numpy())
    gross = side * t.y.to_numpy() * 1e4
    fund_bp = side * np.asarray(fund, float) * 1e4
    out = {k: cm.c09.summarize(gross - cm.COSTS_RT_BP[k] - fund_bp) for k in COSTS}
    return gross, out, fund_bp


def trial_ids(log) -> dict:
    """(prueba, simbolo) -> id of the retroactive 09 trials of family MOM."""
    out = {}
    for r in log.records():
        if r["kind"] == "trial" and r["family"] == "MOM" and str(r["params"].get("origen", "")).startswith("09_cripto"):
            out[(r["params"]["prueba"], r["params"]["simbolo"])] = r["id"]
    return out


def main() -> None:
    np.seterr(divide="ignore", invalid="ignore")
    prov = cm.provenance(FILES)
    import c_momentum as mod09
    if mod09.funding_between is cm.funding_between:
        raise RuntimeError("c_momentum is already patched in this process: run this script on its own")
    original = mod09.funding_between
    rows = {(r["test"], r["sym"]): r for r in json.loads(E_SUMMARY.read_text(encoding="utf-8"))["rows"]}
    cal = cm.c09.load_calendar()
    log = open_log("cripto_intradia")
    ids = trial_ids(log)
    res = {"provenance": prov, "e_summary": str(E_SUMMARY.relative_to(cm.REPO)), "nota": NOTE, "pruebas": {}}
    appended = []
    for sym in SYMBOLS:
        mod09.funding_between = original
        old = mod09.build(sym, cal)
        new = cm.import_c_momentum().build(sym, cal)
        for spec in SPECS:
            a, b = old[spec], new[spec]
            if not (a.index.equals(b.index) and np.allclose(a.x, b.x) and np.allclose(a.y, b.y)):
                raise RuntimeError(f"{sym} {spec}: the corrected build changed the trades")
            g_old, n_old, f_old = nets(a, a.fund)
            g_new, n_new, f_new = nets(b, b.fund)
            ref = rows[(f"MOM {spec}", sym)]
            dev_gross = abs(float(g_new.mean()) - ref["gross"]["mean"])
            dev_old = max(abs(n_old[k]["mean"] - ref[k]["mean"]) for k in COSTS)
            if dev_gross > 1e-9:
                raise RuntimeError(f"{sym} {spec}: gross {g_new.mean()} differs from e_summary {ref['gross']['mean']}")
            changed = bool(np.any(f_new != f_old))
            key = f"MOM {spec}|{sym}"
            res["pruebas"][key] = {
                "id": ids.get((f"MOM {spec}", sym)), "n": int(len(b)),
                "operaciones_con_funding_codigo_09": int((np.asarray(a.fund) != 0).sum()),
                "operaciones_con_funding_corregido": int((np.asarray(b.fund) != 0).sum()),
                "funding_pb_por_operacion_corregido": cm.c09.summarize(f_new),
                "bruto": cm.c09.summarize(g_new),
                "antes": {k: n_old[k] for k in COSTS}, "despues": {k: n_new[k] for k in COSTS},
                "antes_reproduce_e_summary": bool(dev_old < 1e-9), "desviacion_max_antes_vs_e_summary": dev_old,
                "neto_cambia": changed}
            if not changed:
                continue
            tid = ids[(f"MOM {spec}", sym)]
            last = log.metrics_records(tid)[-1]
            payload = copy.deepcopy(last)
            for k in COSTS:
                payload[KEYS[k]] = st(n_new[k])
            payload["funding_pb_por_operacion"] = st(cm.c09.summarize(f_new))
            payload["nota"] = NOTE
            if record_once(log, tid, payload):
                appended.append(tid)
    log.verify()
    res["ensayos_con_registro_corregido"] = [v["id"] for v in res["pruebas"].values() if v["neto_cambia"]]
    cm.save_json(res, "p10_correccion_funding.json")
    write_md(res)
    print("metrics records appended in this run:", appended or "none (already in the log)")
    for k, v in res["pruebas"].items():
        if v["neto_cambia"]:
            print(k, v["id"], f"mixto {v['antes']['mixed']['mean']:+.3f} -> {v['despues']['mixed']['mean']:+.3f}")


def write_md(res: dict) -> None:
    f = lambda s: cm.fmt(s, nd=2)  # noqa: E731
    L = ["# R09 · M1-M5 de 09 con el funding corregido (BTC, ETH y SOL)", "",
         ("[CÁLCULO, `p10_correccion_funding.py`] Mismos ensayos, sin registro nuevo: N no cambia. Celdas: media [IC95 "
          "bootstrap por operación] (t, n), en pb del nocional. Funding: negativo = la estrategia cobra. \"Antes\" es el "
          "neto publicado por 09 (funding 0 por el error de unidades); \"después\", con el funding de cada liquidación "
          "cruzada."), "",
         "| Prueba | Id | Operaciones con funding (antes → después) | Funding por operación | Neto mixto antes | Neto mixto después | Neto taker después |",
         "|---|---|---|---|---|---|---|"]
    for k, v in res["pruebas"].items():
        fund = (f(v['funding_pb_por_operacion_corregido']) if v['operaciones_con_funding_corregido']
                else "0 (no cruza ninguna liquidación)")
        L.append(f"| {k.replace('|', ' ')} | {v['id']} | {v['operaciones_con_funding_codigo_09']} → "
                 f"{v['operaciones_con_funding_corregido']} | {fund} | "
                 f"{f(v['antes']['mixed'])} | {f(v['despues']['mixed'])} | {f(v['despues']['taker'])} |")
    ok = all(v["antes_reproduce_e_summary"] for v in res["pruebas"].values())
    L += ["", f"- El neto \"antes\" reproduce `09/results/e_summary.json` en las {len(res['pruebas'])} pruebas: "
          + ("sí" if ok else "NO") + ". El bruto es idéntico en todas.",
          "- M2, M3 y M4 no cruzan ninguna liquidación (00, 08 y 16 UTC): su 0 era correcto.",
          "- En M1 (de 10:30 ET al cierre de NYSE) la estrategia cobra de media: el error era conservador. En M5 (de 01:00 "
          "a 24:00 UTC, dos liquidaciones) paga: el error era algo optimista. Ningún nivel cambia [CÁLCULO].",
          ("- Ensayos con un registro de métricas corregido en `cripto_intradia.jsonl` (añadido al final, con \"nota\"; "
           f"ninguna línea se edita): {', '.join(res['ensayos_con_registro_corregido'])}."),
          "- Fuera de este directorio quedan por regenerar `09_cripto/results/c_momentum.{json,md}` y `e_summary.json` "
          "y las cifras de `09_cripto_intradia.md` (dueño de 09).", ""]
    (cm.RESULTS / "p10_correccion_funding.md").write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
