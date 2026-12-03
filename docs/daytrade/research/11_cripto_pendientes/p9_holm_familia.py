"""Holm correction over the extended crypto intraday family (gaps H12, H13, H35). Reads only the trials log.

Two families, both from data/trials/daytrade/cripto_intradia.jsonl (each trial's primary p = the first metrics record
of that trial with a p; robustness records have none):
- 'ampliada' (primary, the one the preregistrations of p1-p3 refer to): every trial of the crypto intraday log;
- '09_mas_nuevos' (09 convention): the 78 tests of the 09 study plus the 8 trials preregistered on 2026-12-02.
The p is two-sided: a trial can survive Holm because it LOSES. Since the v0.3 review (R40) the report separates the
survivors with a positive primary effect from those with a negative one (sign of the t of the primary statistic, or of
its Sharpe when the record keeps no t).
Outputs: results/p9_holm_familia.json and .md.
Run: python3 -I docs/daytrade/research/11_cripto_pendientes/p9_holm_familia.py
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import common11 as cm
from trials_daytrade import TAG_PREREG, open_log


def primary_p(m: dict) -> float | None:
    """p of the primary gross statistic, recomputed from its t when the record keeps t (more digits than a rounded p)."""
    for key in ("bruto", "bruto_llenadas"):
        blk = m.get(key)
        if isinstance(blk, dict) and blk.get("t") is not None and m.get("metrica_primaria") == key:
            return cm.p_two_sided(blk["t"])
    return m.get("p")


def primary_sign(m: dict) -> int | None:
    """+1 / -1: sign of the primary statistic of the record (its t, else its mean, else the record's Sharpe)."""
    for key in ("bruto", "bruto_llenadas"):
        blk = m.get(key)
        if isinstance(blk, dict) and m.get("metrica_primaria") == key:
            v = blk.get("t") if blk.get("t") is not None else blk.get("mean")
            if v is not None:
                return 1 if v > 0 else (-1 if v < 0 else 0)
    sh = m.get("sharpe")
    if isinstance(sh, (int, float)):
        return 1 if sh > 0 else (-1 if sh < 0 else 0)
    return None


def main() -> None:
    log = open_log("cripto_intradia")
    log.verify()
    rows = []
    for tr in log.trials():
        first = next((m for m in log.metrics_records(tr["id"]) if m.get("p") is not None), None)
        p = primary_p(first) if first is not None else None
        prm = tr["params"]
        name = prm.get("prueba") or prm.get("id")
        rows.append({"id": tr["id"], "familia": tr["family"], "tag": tr["tag"], "prueba": name,
                     "simbolo": (prm.get("simbolo") or (prm.get("datos") or {}).get("simbolo")
                                 or ("ETHUSDT+BTCUSDT" if prm.get("hueco") == "H35" else "")),
                     "origen": prm.get("origen", prm.get("hueco", "")), "p": p,
                     "signo": primary_sign(first) if first is not None else None})
    with_p = {r["id"]: r["p"] for r in rows if r["p"] is not None}
    h_all = cm.holm(with_p)
    fam09 = {r["id"]: r["p"] for r in rows if r["p"] is not None and
             (str(r["origen"]).startswith("09_cripto") or r["tag"] == TAG_PREREG)}
    h_09 = cm.holm(fam09)
    for r in rows:
        r["p_holm_ampliada"] = h_all.get(r["id"])
        r["p_holm_09_mas_nuevos"] = h_09.get(r["id"])
    rows.sort(key=lambda r: (r["p"] is None, r["p"] if r["p"] is not None else 1.0))
    res = {"n_familia_ampliada": len(with_p), "n_familia_09_mas_nuevos": len(fam09),
           "sobreviven_ampliada": [r["id"] for r in rows if (r["p_holm_ampliada"] or 1) < 0.05],
           "sobreviven_09_mas_nuevos": [r["id"] for r in rows if (r["p_holm_09_mas_nuevos"] or 1) < 0.05],
           "sobreviven_ampliada_efecto_negativo": [r["id"] for r in rows
                                                   if (r["p_holm_ampliada"] or 1) < 0.05 and (r["signo"] or 0) < 0],
           "sobreviven_09_mas_nuevos_efecto_negativo": [r["id"] for r in rows if (r["p_holm_09_mas_nuevos"] or 1) < 0.05
                                                        and (r["signo"] or 0) < 0],
           "nuevos": [r for r in rows if r["tag"] == TAG_PREREG], "filas": rows}
    cm.save_json(res, "p9_holm_familia.json")
    L = [f"# Holm sobre la familia ampliada de cripto intradía ({len(with_p)} ensayos con p)", "",
         (f"Familia ampliada: todos los ensayos de `cripto_intradia.jsonl` ({len(with_p)}). Familia de 09 más los nuevos: "
         f"{len(fam09)}. p = p bilateral de la métrica primaria de cada ensayo (bruto)."), "",
         ("El p es bilateral: un ensayo puede sobrevivir a Holm porque **pierde**. Por eso se separan los que sobreviven "
          "con efecto positivo de los que sobreviven con efecto negativo (signo del t de la métrica primaria)."), "",
         "Sobreviven (Holm < 0.05) en la ampliada, con efecto positivo: "
         + (", ".join(i for i in res["sobreviven_ampliada"] if i not in res["sobreviven_ampliada_efecto_negativo"])
            or "ninguno") + "; con efecto negativo (pierden): "
         + (", ".join(res["sobreviven_ampliada_efecto_negativo"]) or "ninguno") + ".",
         "En la de 09 más los nuevos, con efecto positivo: "
         + (", ".join(i for i in res["sobreviven_09_mas_nuevos"] if i not in res["sobreviven_09_mas_nuevos_efecto_negativo"])
            or "ninguno") + "; con efecto negativo (pierden): "
         + (", ".join(res["sobreviven_09_mas_nuevos_efecto_negativo"]) or "ninguno") + ".", "",
         "## Ensayos nuevos (preregistrados el 2026-12-02)", "",
         "| Id | Prueba | Símbolo | p | Holm ampliada | Holm 09 + nuevos |", "|---|---|---|---|---|---|"]
    for r in res["nuevos"]:
        L.append(f"| {r['id']} | {r['prueba']} | {r['simbolo']} | {r['p']:.2g} | {r['p_holm_ampliada']:.3f} | {r['p_holm_09_mas_nuevos']:.3f} |")
    L += ["", "## Los 25 ensayos con menor p", "",
          "| Id | Familia | Prueba | Símbolo | Signo del efecto | p | Holm ampliada | Holm 09 + nuevos |",
          "|---|---|---|---|---|---|---|---|"]
    for r in rows[:25]:
        h9 = "—" if r["p_holm_09_mas_nuevos"] is None else f"{r['p_holm_09_mas_nuevos']:.3f}"
        sg = {1: "+", -1: "− (pierde)", 0: "0"}.get(r["signo"], "—")
        L.append(f"| {r['id']} | {r['familia']} | {r['prueba']} | {r['simbolo']} | {sg} | {r['p']:.2g} | "
                 f"{r['p_holm_ampliada']:.3f} | {h9} |")
    (cm.RESULTS / "p9_holm_familia.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(res["n_familia_ampliada"], res["sobreviven_ampliada"], res["sobreviven_09_mas_nuevos"])


if __name__ == "__main__":
    main()
