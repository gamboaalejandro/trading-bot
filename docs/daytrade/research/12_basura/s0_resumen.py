"""Summary of the 17 preregistered retail-TA trials (gaps H30 and H31): primary p, Holm over the area, and the level
that the preregistered criteria of prereg.py (COMUN["criterios_nivel"]) give to each trial.

It reads the results JSON of t1..t7, verifies the hash chain of data/trials/daytrade/ta_minorista.jsonl, appends
the Holm p of each trial as a metrics record (idempotent) and writes results/s0_resumen.json and .md.

Idempotence (correction R14 of the v0.3 review): a record is appended only when the p, the Holm p or the level differ
from the last summary record of the trial, compared WITHOUT its "nota". Before, a rerun appended 5 copies that only
lacked the "nota". test_basura12.py runs s0 twice on a copy of the committed log and requires 0 new lines.

Run (after t1..t7): python3 -I docs/daytrade/research/12_basura/s0_resumen.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import common12 as cm
import prereg as pr


def load(name: str) -> dict:
    return json.loads((cm.RESULTS / name).read_text(encoding="utf-8"))


def ci(s: dict) -> tuple:
    return (s.get("lo"), s.get("hi"))


def strip_note(m: dict) -> dict:
    """Copy of a metrics payload without its "nota" (the note explains a record; it is not a figure)."""
    return {k: v for k, v in m.items() if k != "nota"}


# Why the primary p of a trial changed after its first summary record (same trial, same N): one note per correction.
NOTES_P_CHANGED = {
    "BB_1H-02": ("corrección R10 (revisión v0.3): t4_bollinger.py comparaba el funding (índice en ms) con las velas "
                 "(en us) y el filtro de funding del corto nunca actuaba; con la regla preregistrada el p primario pasa "
                 "de 0.691 a 0.525; mismo ensayo, N igual; Holm y nivel sin cambios"),
}


def main() -> None:
    t1, t2, t3, t4 = load("t1_fibonacci.json"), load("t2_figuras.json"), load("t3_velas_canales.json"), load("t4_bollinger.json")
    t5, t6, t7 = load("t5_un_minuto.json"), load("t6_transversal.json"), load("t7_bots.json")
    rows = []
    for k in ("FIB-RET", "FIB-EXT"):
        r = t1[k]
        rows.append({"prueba": k, "id": t1["trial_ids"][k], "metric": "R6 (ATR)", "value": r["R6_atr"]["mean"],
                     "ci": ci(r["R6_atr"]), "p": r["placebo_R6"]["p_ge"], "net_ci": None, "subs": r["subperiods_R6"]})
    for k in ("HCH", "DOBLE"):
        r = t2[k]
        rows.append({"prueba": k, "id": t2["trial_ids"][k], "metric": "bruto 24 velas (pb)", "value": r["gross_bp"]["mean"],
                     "ci": ci(r["gross_bp"]), "p": r["placebo"]["p_ge"], "net_ci": ci(r["net_taker_bp"]),
                     "subs": r["subperiods_gross_bp"]})
    for k in ("HEIKIN-ASHI", "VELAS-NORMALES", "ICHIMOKU", "KELTNER"):
        r = t3[k]
        rows.append({"prueba": k, "id": t3["trial_ids"][k], "metric": "Sharpe bruto", "value": r["sharpe_gross"]["sharpe"],
                     "ci": ci(r["sharpe_gross"]), "p": r["placebo_sharpe"]["p_ge"], "net_ci": ci(r["sharpe_net_taker"]),
                     "subs": {sp: {"mean": v.get("sharpe")} for sp, v in r["subperiods_sharpe_gross"].items()}})
    for k in ("BB-SIMPLE-1H", "MR-RANGE-1H"):
        r = t4[k]
        rows.append({"prueba": k, "id": t4["trial_ids"][k], "metric": "bruto por operación (pb)", "value": r["gross_bp"]["mean"],
                     "ci": ci(r["gross_bp"]), "p": (r.get("placebo_trade_mean") or {}).get("p_ge"),
                     "net_ci": ci(r["net_taker_bp"]), "subs": r["subperiods_gross_bp"]})
    for k, real in (("BBRSI-1M-SPY", "net_etf_2_bp"), ("BBRSI-1M-BTC", "net_taker_bp")):
        r = t5[k]
        subs = r.get("subperiods_gross_bp") or r.get("by_year_gross_bp")
        rows.append({"prueba": k, "id": t5["trial_ids"][k], "metric": "bruto por operación (pb)", "value": r["gross_bp"]["mean"],
                     "ci": ci(r["gross_bp"]), "p": r["placebo"]["p_ge"], "net_ci": ci(r[real]), "subs": subs})
    for k in ("XS-TOPK", "XS-LS", "XS-REV"):
        r = t6["U18"][k]
        rows.append({"prueba": k, "id": t6["trial_ids"][k], "metric": "bruto pb/semana", "value": r["gross_bp_week"]["mean"],
                     "ci": ci(r["gross_bp_week"]), "p": r["placebo"]["p_ge"], "net_ci": ci(r["net_bp_week"]),
                     "subs": r["by_period_gross_bp_week"]})
    g = t7["GRID-SPOT"]
    rows.append({"prueba": "GRID-SPOT", "id": t7["trial_ids"]["GRID-SPOT"], "metric": "valor añadido pb/ventana",
                 "value": g["value_added_bp"]["mean"], "ci": ci(g["value_added_bp"]), "p": g["value_added_bp"]["p"],
                 "net_ci": ci(g["value_added_bp"]), "subs": None})
    d = t7["DCA-MARTINGALA"]["sharpe_diff"]
    rows.append({"prueba": "DCA-MARTINGALA", "id": t7["trial_ids"]["DCA-MARTINGALA"], "metric": "Sharpe bot - pasivo",
                 "value": d["diff"], "ci": (d["lo"], d["hi"]), "p": d["p_bootstrap"], "net_ci": (d["lo"], d["hi"]), "subs": None})
    assert len(rows) == pr.TOTAL
    hp = cm.holm({r["prueba"]: r["p"] for r in rows})
    for r in rows:
        r["holm"] = hp.get(r["prueba"])
        subs = [v.get("mean") for v in (r["subs"] or {}).values() if v and v.get("mean") is not None]
        same_sign = all(x > 0 for x in subs) or all(x < 0 for x in subs) if subs else None
        net_lo, net_hi = r["net_ci"] if r["net_ci"] else (None, None)
        two_sided = r["prueba"] in ("GRID-SPOT", "DCA-MARTINGALA")   # preregistered two-sided p (bot vs benchmark)
        beats = r["p"] is not None and r["p"] < 0.05 and (not two_sided or r["value"] > 0)
        loses = net_hi is not None and net_hi < 0
        if not beats:
            lvl = ("🗑️ basura medida: pierde (IC95 neto entero bajo 0)" if loses
                   else "🗑️ basura medida: no se distingue del placebo o del benchmark")
        elif loses:
            lvl = "🗑️ basura medida: supera al placebo en bruto pero pierde neto"
        elif (r["holm"] or 1) >= 0.05 or (net_lo is not None and net_lo <= 0) or same_sign is False:
            lvl = "⚠️ débil"
        else:
            lvl = "⚠️ pendiente de réplica independiente (no puede ser ✅ sin ella)"
        r["level_by_prereg_rule"] = lvl
        r["subperiods_same_sign"] = same_sign
    log = pr.open_log()
    log.verify()
    for r in rows:
        prev = [m for m in log.metrics_records(r["id"]) if "nivel_segun_regla_preregistrada" in m]
        payload = cm.clean({"holm_area_ta_minorista": r["holm"], "p_primario": r["p"], "n_ensayos_familia_holm": len(rows),
                            "nivel_segun_regla_preregistrada": r["level_by_prereg_rule"]})
        if prev and strip_note(prev[-1]) == payload:
            continue                      # R14: same figures and level as the last summary record; nothing new
        notes = []
        if prev and prev[-1]["nivel_segun_regla_preregistrada"] != r["level_by_prereg_rule"]:
            notes.append("sustituye la etiqueta del registro anterior: ahora distingue 'pierde' de 'no se distingue' "
                         "y no trata como mejora un efecto negativo con p bilateral")
        if prev and prev[-1].get("p_primario") != payload["p_primario"]:
            notes.append(NOTES_P_CHANGED.get(r["id"], "sustituye al registro anterior: el p primario cambió al "
                                                      "corregir el script del ensayo; mismo ensayo, N igual"))
        elif prev and prev[-1].get("holm_area_ta_minorista") != payload["holm_area_ta_minorista"]:
            notes.append("sustituye al registro anterior: el Holm cambió porque cambió el p de otro ensayo del área")
        if notes:
            payload["nota"] = "; ".join(notes)
        pr.record_once(r["id"], payload)
    n_log = sum(1 for x in log.records() if x["kind"] == "trial")
    out = {"rows": rows, "trials_in_log": n_log}
    cm.save_json(out, "s0_resumen.json")
    lines = ["# s0 · Resumen de los 17 ensayos de análisis técnico minorista", "",
             f"Log `data/trials/daytrade/ta_minorista.jsonl`: {n_log} ensayos, cadena de hash verificada.", "",
             "| Ensayo | Id | Métrica primaria | Valor [IC95] | p primario | Holm (17) | IC95 neto realista | Nivel por la regla |",
             "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        lo, hi = r["ci"]
        nl = f"[{r['net_ci'][0]:+.2f}; {r['net_ci'][1]:+.2f}]" if r["net_ci"] and r["net_ci"][0] is not None else "—"
        lines.append(f"| {r['prueba']} | {r['id']} | {r['metric']} | {r['value']:+.3f} [{lo:+.3f}; {hi:+.3f}] | "
                     f"{r['p']:.3f} | {r['holm']:.3f} | {nl} | {r['level_by_prereg_rule']} |")
    (cm.RESULTS / "s0_resumen.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
