"""H13: BNBUSDT and XRPUSDT at the New York open with the unchanged rules of the 09 study (6 trials).

PREREG (below) was written and pushed to git before the first run. The script registers the 6 trials in
data/trials/daytrade/cripto_intradia.jsonl (ORB-DIR and ORB-BRK in family ORB_NY, M1 in family MOM) BEFORE loading
any market data, then computes them with the 09 functions themselves (b_orb.py and c_momentum.py, imported, not
copied) and appends the metrics. Holm over the extended family is computed in p9_holm_familia.py.

Outputs: results/p2_bnb_xrp.json and results/p2_bnb_xrp.md.
Run: python3 -I docs/daytrade/research/11_cripto_pendientes/p2_bnb_xrp.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import common11 as cm  # noqa: E402
from trials_daytrade import AGENT, TAG_PREREG, open_log, record_once  # noqa: E402

SYMBOLS = ("BNBUSDT", "XRPUSDT")
FILES = [f"{k}/{s}{suf}" for s in SYMBOLS for k, suf in (("futures", "_15m.csv"), ("futures", "_1d.csv"), ("funding", ".csv"))]
D09 = "docs/daytrade/research/09_cripto"

COMMON = {
    "hueco": "H13",
    "origen": "11_cripto_pendientes (preregistrado)",
    "datos": {"fuente": cm.DATA_SOURCE, "archivos": FILES, "periodo": "2020-09-01 a 2026-09-10 (todo el histórico local)",
              "sha256": "comprobados contra docs/daytrade/catalogo/DATOS_REGENERADOS.md al ejecutar",
              "calendario": f"{D09}/calendar_xnys.csv"},
    "funding": ("se usa el archivo local tal cual; el de BNB tiene un 36-65 % de ceros exactos por año, quizá correcto "
                "(componente de interés 0 % en BNBUSDT) [VERIFICAR]; robustez: neto sin funding"),
    "costes_ida_vuelta_pb": {"maker": 4.0, "mixto": 9.0, "taker": 14.0},
    "metrica_primaria": "bruto medio por operación (R en el ORB, pb en M1) con p bilateral normal: la misma que la familia de 09",
    "placebos": "de hora (96 inicios de cuarto de hora), de dirección (solo ORB-DIR) y permutación de signos (M1), como en 09",
    "criterios": {
        "candidato": ("✅ (bruto) si: p de Holm del bruto en la familia ampliada < 0.05, IC95 del bruto excluye 0, mismo "
                      "signo en 2020-21, 2022-23 y 2024-26, placebo de hora en el percentil >= 90 y, en ORB-DIR, placebo "
                      "de dirección p < 0.05"),
        "debil": "⚠️ si el bruto es > 0 con p sin corregir < 0.05 pero falla alguna de las anteriores",
        "basura": "🗑️ si el IC95 del bruto incluye el 0 (no se distingue del azar) o el bruto es negativo"},
    "cuenta_como_ensayos": 1,
}
TESTS = []
for _sym in SYMBOLS:
    for _kind in ("DIR", "BRK"):
        TESTS.append(("ORB_NY", {**COMMON, "prueba": f"ORB-{_kind} NY", "simbolo": _sym, "unidad": "R",
                                 "reglas": f"{D09}/b_orb.py (docstring preregistrado; reglas sin cambios, contexto 'all')"}))
    TESTS.append(("MOM", {**COMMON, "prueba": "MOM M1", "simbolo": _sym, "unidad": "pb",
                          "reglas": f"{D09}/c_momentum.py (docstring preregistrado; especificación M1 sin cambios)"}))
PREREG = {"ensayos": [{"familia": f, **{k: v for k, v in p.items() if k in ("prueba", "simbolo", "unidad", "reglas")}}
                      for f, p in TESTS], **COMMON}


def orb_ny(sym: str, cal: pd.DataFrame, rng) -> dict:
    import b_orb  # 09 study module
    df = cm.c09.load_15m(sym)
    b = b_orb.Bars(df, cm.c09.load_funding(sym))
    st = b_orb.sessions("NY", df.index, cal)
    st = st[(st.s >= 0) & (st.n > 2)].reset_index(drop=True)
    s, n = st.s.to_numpy(), st.n.to_numpy()
    out = {}
    for kind, fn in (("DIR", b_orb.orb_dir), ("BRK", b_orb.orb_brk)):
        t = b_orb.add_costs(fn(b, s, n), b, s)
        t["date"] = pd.DatetimeIndex(st.date)
        if kind == "DIR":
            t["opp_R"] = b_orb.orb_dir(b, s, n, flip=True)["R"]
        t = t[t.valid].reset_index(drop=True)
        r = {"n": int(len(t)), "gross_R": cm.summ(t.gross_R), "gross_bp": cm.summ(t.gross_bp),
             "risk_bp_median": float(t.risk_bp.median()), "stopped_pct": float(100 * t.stopped.mean()),
             "amb_pct": float(100 * t.amb.mean()), "fund_R_mean": float(t.fund_R.mean())}
        for k in ("maker", "mixed", "taker"):
            r[f"net_{k}_R"] = cm.summ(t[f"net_{k}_R"])
        r["net_taker_R_without_funding"] = cm.summ(t.gross_R - cm.COSTS_RT_BP["taker"] / t.risk_bp)
        sp = cm.subperiod_of(t.date)
        r["subperiods_gross_R"] = {p: cm.summ(t.gross_R[sp == p]) for p in cm.SUBPERIODS}
        yrs = pd.DatetimeIndex(t.date).year
        r["by_year_gross_R"] = {int(y): cm.summ(t.gross_R[yrs == y]) for y in sorted(set(yrs))}
        if kind == "DIR":
            obs, allR, opp = t.gross_R.mean(), t.gross_R.to_numpy(), t.opp_R.to_numpy()
            sims = np.array([np.where(rng.random(len(allR)) < 0.5, allR, opp).mean() for _ in range(cm.c09.N_PERM)])
            r["p_direction_placebo"] = float((sims >= obs).mean())
        base = pd.DatetimeIndex(st.date)
        nfix = np.full(len(st), int(np.median(n)))
        means = {}
        for q in range(96):
            sq = cm.c09.bar_index(df.index, base + pd.Timedelta(minutes=15 * q))
            ok = (sq >= 0) & (sq + nfix < len(df))
            tq = b_orb.add_costs(fn(b, sq[ok], nfix[ok]), b, sq[ok])
            means[f"{q // 4:02d}:{(q % 4) * 15:02d}"] = float(tq[tq.valid].gross_R.mean())
        vals = np.array(list(means.values()))
        r["time_placebo"] = {"pct_rank": float((vals < t.gross_R.mean()).mean()), "median": float(np.median(vals)),
                             "max": float(vals.max()), "best": sorted(means, key=means.get, reverse=True)[:5]}
        out[kind] = r
    return out


def m1(sym: str, cal: pd.DataFrame, rng) -> dict:
    import c_momentum  # 09 study module
    t = c_momentum.build(sym, cal)["M1"]
    ctx = cm.c09.daily_context(sym)
    r = c_momentum.evaluate(t, ctx, rng)
    pl = c_momentum.time_placebo(sym, cal)
    vals = np.array(list(pl.values()))
    r["time_placebo"] = {"pct_rank": float((vals < r["gross"]["mean"]).mean()), "median": float(np.median(vals)),
                         "best": sorted(pl, key=pl.get, reverse=True)[:5]}
    g = np.sign(t.x.to_numpy()) * t.y.to_numpy() * 1e4
    r["taker_without_funding"] = cm.summ(g - cm.COSTS_RT_BP["taker"])
    yrs = pd.DatetimeIndex(t.index).year
    r["by_year_gross_bp"] = {int(y): cm.summ(g[yrs == y]) for y in sorted(set(yrs))}
    x = np.sort(g)
    r["gross_without_top1pct"] = cm.summ(x[:-max(1, int(round(0.01 * len(x))))])
    return r


def main() -> None:
    np.seterr(divide="ignore", invalid="ignore")
    log = open_log("cripto_intradia")
    ids = {(p["simbolo"], p["prueba"]): log.register(f, p, agent=AGENT, tag=TAG_PREREG) for f, p in TESTS}
    prov = cm.provenance(FILES)
    cal = cm.c09.load_calendar()
    res = {"trial_ids": {f"{k[0]}|{k[1]}": v for k, v in ids.items()}, "provenance": prov}
    for sym in SYMBOLS:
        rng = np.random.default_rng(cm.SEED)
        res[sym] = {"ORB": orb_ny(sym, cal, rng), "M1": m1(sym, cal, rng)}
    for sym in SYMBOLS:
        for kind in ("DIR", "BRK"):
            r = res[sym]["ORB"][kind]
            g = r["gross_R"]
            record_once(log, ids[(sym, f"ORB-{kind} NY")], cm.clean({
                "metrica_primaria": "bruto", "unidad": "R", "n": g["n"], "p": g["p"], "sharpe": g.get("sharpe_obs"),
                "sharpe_unidad": "por_operacion", "bruto": g, "neto_maker": r["net_maker_R"], "neto_mixto": r["net_mixed_R"],
                "neto_taker": r["net_taker_R"], "stop_mediano_pb": r["risk_bp_median"],
                "placebo_hora_percentil": r["time_placebo"]["pct_rank"], "placebo_direccion_p": r.get("p_direction_placebo"),
                "subperiodos_bruto": r["subperiods_gross_R"], "resultados": "results/p2_bnb_xrp.json"}))
        v = res[sym]["M1"]
        record_once(log, ids[(sym, "MOM M1")], cm.clean({
            "metrica_primaria": "bruto", "unidad": "pb", "n": v["gross"]["n"], "p": v["gross"]["p"],
            "sharpe": v["gross"]["t"] / np.sqrt(v["gross"]["n"]),
            "sharpe_unidad": "por_operacion", "bruto": v["gross"], "neto_maker": v["maker"], "neto_mixto": v["mixed"],
            "neto_taker": v["taker"], "p_permutacion": v["p_perm"], "placebo_hora_percentil": v["time_placebo"]["pct_rank"],
            "subperiodos_bruto": {p: s["gross"] for p, s in v["by_sub"].items()}, "resultados": "results/p2_bnb_xrp.json"}))
    log.verify()
    cm.save_json(res, "p2_bnb_xrp.json")
    write_md(res)
    for sym in SYMBOLS:
        print(sym, {k: round(res[sym]["ORB"][k]["gross_R"]["mean"], 3) for k in ("DIR", "BRK")},
              "M1", round(res[sym]["M1"]["gross"]["mean"], 2))


def write_md(res: dict) -> None:
    f3 = lambda s: cm.fmt(s, nd=3)  # noqa: E731
    L = ["# H13 · BNB y XRP en la apertura de NY con las reglas de 09", "",
         "Celdas: media [IC95 bootstrap por operación] (t, n). R en el ORB, pb en M1. Neto = tras coste de ida y vuelta y funding.", "",
         "| Prueba | Símbolo | Bruto | Neto mixto | Neto taker | Placebo de hora (percentil) | Placebo de dirección o permutación | Signo 2020-21 / 2022-23 / 2024-26 |",
         "|---|---|---|---|---|---|---|---|"]
    for sym in SYMBOLS:
        for kind in ("DIR", "BRK"):
            r = res[sym]["ORB"][kind]
            subs = "/".join("+" if r["subperiods_gross_R"][p]["mean"] > 0 else "−" for p in cm.SUBPERIODS)
            pd_ = f"p {r['p_direction_placebo']:.3f}" if "p_direction_placebo" in r else "—"
            L.append(f"| ORB-{kind} NY | {sym} | {f3(r['gross_R'])} | {f3(r['net_mixed_R'])} | {f3(r['net_taker_R'])} | "
                     f"{100 * r['time_placebo']['pct_rank']:.0f} | {pd_} | {subs} |")
        v = res[sym]["M1"]
        subs = "/".join("+" if v["by_sub"][p]["gross"]["mean"] > 0 else "−" for p in cm.SUBPERIODS)
        L.append(f"| M1 | {sym} | {cm.fmt(v['gross'])} | {cm.fmt(v['mixed'])} | {cm.fmt(v['taker'])} | "
                 f"{100 * v['time_placebo']['pct_rank']:.0f} | perm. p {v['p_perm']:.3f} | {subs} |")
    L += ["", "Stop mediano del ORB (pb): " + "; ".join(
        f"{s} DIR {res[s]['ORB']['DIR']['risk_bp_median']:.0f}, BRK {res[s]['ORB']['BRK']['risk_bp_median']:.0f}" for s in SYMBOLS), ""]
    (cm.RESULTS / "p2_bnb_xrp.md").write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
