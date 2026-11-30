"""E. Summary table for 09_cripto_intradia.md: one row per pre-registered all-days test, with
Holm-adjusted p-values across the whole family (two-sided, gross), costs and placebos.

Reads results/{b_orb,c_momentum,d_funding_weekend}.json (run a-d first). Writes
results/e_summary.{json,md}.
"""
from __future__ import annotations

import json

import numpy as np

from common import RESULTS, SUBPERIODS, holm, save_json


def sub_signs(d: dict, key: str = "gross") -> str:
    out = []
    for p in SUBPERIODS:
        s = d.get(p, {})
        s = s.get(key, s) if isinstance(s, dict) else {}
        m = s.get("mean", np.nan)
        out.append("+" if m > 0 else ("−" if m < 0 else "?"))
    return "/".join(out)


def main() -> None:
    b = json.loads((RESULTS / "b_orb.json").read_text())
    c = json.loads((RESULTS / "c_momentum.json").read_text())
    d = json.loads((RESULTS / "d_funding_weekend.json").read_text())
    rows = []
    for key, r in b.items():
        sym, sess, kind = key.split("|")
        a = r["contexts"]["all"]
        pl = f"hora p{100 * r['time_placebo']['pct_rank']:.0f}"
        if "p_direction" in r:
            pl += f"; dirección p={r['p_direction']:.3f}"
        rows.append({"test": f"ORB-{kind} {sess}", "sym": sym, "unit": "R", "n": a["n"], "gross": a["gross"],
                     "maker": a["maker"], "mixed": a["mixed"], "taker": a["taker"], "placebo": pl,
                     "subs": sub_signs(r["subperiods"]["all"]), "risk_bp": a["risk_bp_median"]})
        for cx in ("inside", "gap"):
            g = r["contexts"][cx]
            rows.append({"test": f"ORB-{kind} {sess} | {cx}", "sym": sym, "unit": "R", "n": g["n"], "gross": g["gross"],
                         "maker": g["maker"], "mixed": g["mixed"], "taker": g["taker"],
                         "placebo": f"filtro p={g['p_filter']:.3f}", "subs": sub_signs(r["subperiods"][cx]),
                         "risk_bp": g["risk_bp_median"]})
    for sym, r in c.items():
        for spec, v in r.items():
            pl = f"perm p={v['p_perm']:.3f}"
            if "time_placebo" in v:
                pl += f"; hora p{100 * v['time_placebo']['pct_rank']:.0f}"
            rows.append({"test": f"MOM {spec}", "sym": sym, "unit": "pb", "n": v["gross"]["n"], "gross": v["gross"],
                         "maker": v["maker"], "mixed": v["mixed"], "taker": v["taker"], "placebo": pl,
                         "subs": sub_signs(v["by_sub"])})
    for sym, r in d.items():
        for k in ("PRE", "POST"):
            v = r["funding"][k]
            rows.append({"test": f"FUND {k}", "sym": sym, "unit": "pb", "n": v["gross"]["n"], "gross": v["gross"],
                         "maker": v["maker"], "mixed": v["mixed"], "taker": v["taker"], "placebo": "-",
                         "subs": sub_signs({p: {"gross": s} for p, s in v["by_sub"].items()})})
        fw = r["cme"]["weekend"]
        fp = r["cme"]["placebo_tue_thu"]
        rows.append({"test": "CME FADE", "sym": sym, "unit": "R", "n": fw["fade"]["gross"]["n"], "gross": fw["fade"]["gross"],
                     "maker": fw["fade"]["maker"], "mixed": fw["fade"]["mixed"], "taker": fw["fade"]["taker"],
                     "placebo": f"placebo mar-jue {fp['fade']['gross']['mean']:+.3f} R",
                     "subs": sub_signs({p: {"gross": s} for p, s in fw["fade_by_sub"].items()})})
        for h in ("1h", "4h", "24h"):
            for lab in ("after_down", "after_up"):
                v = r["shocks"][h][lab]
                rows.append({"test": f"SHOCK rebote {h} {lab.replace('after_', 'tras ')}", "sym": sym, "unit": "pb",
                             "n": v["gross"]["n"], "gross": v["gross"], "maker": v["maker"], "mixed": v["mixed"],
                             "taker": v["taker"], "placebo": f"deriva {r['shocks'][h]['unconditional_long_bp']:+.1f} pb",
                             "subs": sub_signs({p: {"gross": s} for p, s in v["by_sub"].items()})})
    pv = {i: row["gross"]["p"] for i, row in enumerate(rows)}
    adj = holm(pv)
    for i, row in enumerate(rows):
        row["p_holm"] = adj.get(i, np.nan)
    save_json({"n_tests": len(rows), "rows": rows}, "e_summary.json")

    def cell(s, unit):
        nd = 3 if unit == "R" else 1
        return f"{s['mean']:+.{nd}f} [{s['lo']:+.{nd}f}; {s['hi']:+.{nd}f}]"

    L = [f"# E. Resumen: {len(rows)} pruebas (todas las del registro), p de Holm sobre la familia completa", "",
         "| prueba | símbolo | unidad | n | bruto [IC95] | neto maker | neto mixto | neto taker | p | p Holm | placebo | signo 2020-21/2022-23/2024-26 |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for row in rows:
        u = row["unit"]
        L.append(f"| {row['test']} | {row['sym'].replace('USDT', '')} | {u} | {row['n']} | {cell(row['gross'], u)} | {cell(row['maker'], u)} | "
                 f"{cell(row['mixed'], u)} | {cell(row['taker'], u)} | {row['gross']['p']:.4f} | {row['p_holm']:.3f} | {row['placebo']} | {row['subs']} |")
    (RESULTS / "e_summary.md").write_text("\n".join(L) + "\n")
    print(len(rows), "tests;", sum(1 for r in rows if r["p_holm"] < 0.05), "with Holm p < 0.05")


if __name__ == "__main__":
    main()
