"""H32 (equity part): 95 % intervals by bootstrap over sessions for the E1 version table, the D2 table and U1-U3 of the
catalog, which were published with t only.

Descriptive, no trials: intervals for configurations already in the log (us100_acciones.jsonl, ORB_INDICE and
OPEN_DRIVE, verifier A) are arithmetic on registered trials (data/trials/daytrade/README.md §4).
Method: the trades are rebuilt with the UNCHANGED verifier A code (verify_open_setups.build/orb5/open_drive and
verify_cfd_megacaps.orb15), on the same data and sample filters, and every recomputed mean is checked against the
committed verifier A JSON before its interval is published. One trade = one session, so resampling trades is
resampling sessions (percentile bootstrap, 10 000 resamples, seed 20261202). Medians and break-even costs use the same
resamples (median of the resample; ratio of means). Proportions use Wilson.

Run: python3 -I docs/daytrade/research/13_indices/h32_ic_renta_variable.py
Output: results/h32_ic_renta_variable.json and .md
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common13 as cm  # noqa: E402

vos, vcm = cm.vos, cm.vcm
A = json.loads((cm.VERIF_A / "results" / "open_setups.json").read_text())
C = json.loads((cm.VERIF_A / "results" / "cfd_megacaps.json").read_text())["US100_CFD_2013_2023"]
ROWS: list[dict] = []
MISMATCH: list[str] = []


def get(d: dict, path: str):
    for k in path.split("/"):
        d = d[k]
    return d


def add(tabla: str, cifra: str, x: np.ndarray, ref_path: str | None, ref_root: dict | None, unidad: str = "R") -> None:
    s = cm.summ(x)
    row = {"tabla": tabla, "cifra_catalogo": cifra, "unidad": unidad, "n": s["n"], "media": s.get("mean"),
           "ic95_bootstrap": [s.get("lo"), s.get("hi")], "t": s.get("t")}
    if ref_path:
        ref = get(ref_root, ref_path)
        row["ic95_normal_verif_A"] = ref.get("ci95")
        row["fuente"] = ref_path
        if abs(ref["mean"] - s["mean"]) > 1e-3 or ref["n"] != s["n"]:
            MISMATCH.append(f"{cifra}: recomputed {s['mean']} (n {s['n']}) vs verifier A {ref['mean']} (n {ref['n']})")
    ROWS.append(row)


def add_median(tabla: str, cifra: str, x: np.ndarray, ref: float) -> None:
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    rng = np.random.default_rng(cm.SEED)
    meds = np.empty(cm.N_BOOT)
    for s in range(0, cm.N_BOOT, 500):
        k = min(500, cm.N_BOOT - s)
        meds[s:s + k] = np.median(x[rng.integers(0, len(x), size=(k, len(x)))], axis=1)
    lo, hi = np.percentile(meds, [2.5, 97.5])
    m = float(np.median(x))
    if abs(round(m, 1) - ref) > 0.05:
        MISMATCH.append(f"{cifra}: median {m:.2f} vs {ref}")
    ROWS.append({"tabla": tabla, "cifra_catalogo": cifra, "unidad": "pb", "n": int(len(x)), "media": round(m, 2),
                 "ic95_bootstrap": [round(float(lo), 2), round(float(hi), 2)], "t": None, "estadistico": "mediana"})


def add_breakeven(tabla: str, cifra: str, R: np.ndarray, cost_per_bp: np.ndarray) -> None:
    """Break-even round trip (bp) = mean(R) / mean(R cost of 1 bp); interval by resampling sessions."""
    rng = np.random.default_rng(cm.SEED)
    n = len(R)
    vals = np.empty(cm.N_BOOT)
    for s in range(0, cm.N_BOOT, 500):
        k = min(500, cm.N_BOOT - s)
        idx = rng.integers(0, n, size=(k, n))
        vals[s:s + k] = R[idx].mean(axis=1) / cost_per_bp[idx].mean(axis=1)
    lo, hi = np.percentile(vals, [2.5, 97.5])
    ROWS.append({"tabla": tabla, "cifra_catalogo": cifra, "unidad": "pb ida y vuelta", "n": int(n),
                 "media": round(float(R.mean() / cost_per_bp.mean()), 2),
                 "ic95_bootstrap": [round(float(lo), 2), round(float(hi), 2)], "t": None,
                 "estadistico": "coste de equilibrio"})


def add_wilson(tabla: str, cifra: str, k: int, n: int, ref: float | None = None) -> None:
    w = cm.wilson(k, n)
    if ref is not None and abs(w["p"] - ref) > 0.0015:
        MISMATCH.append(f"{cifra}: share {w['p']} vs {ref}")
    ROWS.append({"tabla": tabla, "cifra_catalogo": cifra, "unidad": "proporción", "n": n, "media": w["p"],
                 "ic95_bootstrap": None, "ic95_wilson": [w["lo"], w["hi"]], "t": None})


def net(t: pd.DataFrame, c_bp: float) -> np.ndarray:
    return (t["R"] - c_bp * 1e-4 * t["entry"] / t["risk"]).to_numpy()


def equity_block(name: str, df: pd.DataFrame, cal, start: int) -> dict:
    b = vos.build(df, cal)
    keep = b["dates"].year >= start
    out = {"b": b, "keep": keep}
    for ver in ("BRK", "DIR"):
        t = vos.orb5(b, ver)
        out[ver] = t[t["date"].dt.year >= start].reset_index(drop=True)
    od, _ = vos.open_drive(b)
    out["OD"] = od[od["date"].dt.year >= start].reset_index(drop=True)
    return out


def subperiod_rows(tabla: str, label: str, t: pd.DataFrame, mask: np.ndarray, spans: dict, ref_root: dict,
                   ref_prefix: str) -> None:
    y = t["date"].dt.year
    for k, (a, z) in spans.items():
        sel = mask & (y >= a) & (y <= z)
        add(tabla, f"{label} {k}", t.loc[sel, "R"].to_numpy(), f"{ref_prefix}/{k}", ref_root)


def main() -> None:
    cal = cm.xnys()
    prov = cm.provenance(["spy_1m", "qqq_1m", "us100_15m"])
    spy = equity_block("SPY", cm.load_spy(), cal, 2001)
    qqq = equity_block("QQQ", cm.load_qqq(), cal, 2024)
    bc = vos.build(cm.load_us100(), cal)
    cfd = {ver: vcm.orb15(bc, ver) for ver in ("BRK", "DIR")}
    S, Q = A["SPY_2001_2026"], A["QQQ_2024_2026"]

    # ------------------------------------------------------------------ E1 version table
    t15 = cfd["BRK"][np.abs(cfd["BRK"]["gap"]) >= 0.25]
    t5b = spy["BRK"][np.abs(spy["BRK"]["gap"]) >= 0.25]
    t5d = spy["DIR"][np.abs(spy["DIR"]["gap"]) >= 0.25]
    for lab, t, root, pre, med_ref in (
            ("E1-15R (C11) · CFD US100 2013-23", t15, C, "ORB15_BRK/gap", 43.7),
            ("E1-5R (C2) · SPY 2001-26", t5b, S, "ORB5_BRK/gap", 18.3),
            ("E1-5D (C12) · SPY 2001-26", t5d, S, "ORB5_DIR/gap", 13.5)):
        add("E1", f"{lab}: bruto", t["R"].to_numpy(), f"{pre}/gross", root)
        k64 = "net_0.64pb" if root is C else "net_cfd_0.64pb_rt"
        add("E1", f"{lab}: neto con 0.64 pb", net(t, 0.64), f"{pre}/{k64}", root)
        add("E1", f"{lab}: neto con 1.6 pb", net(t, 1.6), None if root is C else f"{pre}/net_cfd_1.6pb_rt", root)
        add_median("E1", f"{lab}: stop mediano", (t["risk"] / t["entry"] * 1e4).to_numpy(), med_ref)
        add_breakeven("E1", f"{lab}: coste de equilibrio", t["R"].to_numpy(), (1e-4 * t["entry"] / t["risk"]).to_numpy())
    t15d = cfd["DIR"][np.abs(cfd["DIR"]["gap"]) >= 0.25]
    add("E1", "E1-5D en el CFD (ORB-15 de dirección con gap)", t15d["R"].to_numpy(), "ORB15_DIR/gap/gross", C)

    # ------------------------------------------------------------------ D2 table (and U1)
    subs_spy = vos.SUBPERIODS
    subs_cfd = vcm.SUBS
    for ver, lab in (("BRK", "ruptura"), ("DIR", "dirección")):
        t = spy[ver]
        g = np.abs(t["gap"]) >= 0.25
        ng = np.abs(t["gap"]) < 0.25
        add("D2", f"SPY 2001-26 ORB-5 {lab}: con gap", t.loc[g, "R"].to_numpy(), f"ORB5_{ver}/gap/gross", S)
        add("D2", f"SPY 2001-26 ORB-5 {lab}: con gap, en pb", t.loc[g, "ret_pb"].to_numpy(), f"ORB5_{ver}/gap/gross_pb",
            S, unidad="pb")
        add("D2", f"SPY 2001-26 ORB-5 {lab}: sin gap", t.loc[ng, "R"].to_numpy(), f"ORB5_{ver}/no_gap/gross", S)
        subperiod_rows("D2", f"SPY ORB-5 {lab} con gap,", t, g.to_numpy(), subs_spy, S, f"ORB5_{ver}/gap_sub")
        tc = cfd[ver]
        gc = np.abs(tc["gap"]) >= 0.25
        ngc = np.abs(tc["gap"]) < 0.25
        add("D2", f"CFD US100 2013-23 ORB-15 {lab}: con gap", tc.loc[gc, "R"].to_numpy(), f"ORB15_{ver}/gap/gross", C)
        add("D2", f"CFD US100 2013-23 ORB-15 {lab}: sin gap", tc.loc[ngc, "R"].to_numpy(), f"ORB15_{ver}/no_gap/gross", C)
        subperiod_rows("D2", f"CFD ORB-15 {lab} con gap,", tc, gc.to_numpy(), subs_cfd, C, f"ORB15_{ver}/gap_sub")
        tq = qqq[ver]
        gq = np.abs(tq["gap"]) >= 0.25
        ngq = np.abs(tq["gap"]) < 0.25
        add("D2", f"QQQ 2024-26 ORB-5 {lab}: con gap", tq.loc[gq, "R"].to_numpy(), f"ORB5_{ver}/gap/gross", Q)
        add("D2", f"QQQ 2024-26 ORB-5 {lab}: sin gap", tq.loc[ngq, "R"].to_numpy(), f"ORB5_{ver}/no_gap/gross", Q)

    # gap-fill table (Wilson)
    for inst, blk, root in (("SPY 2001-26", spy, S), ("QQQ 2024-26", qqq, Q)):
        b = blk["b"]
        valid = blk["keep"] & np.isfinite(b["gap"])
        up = b["o0"] > b["prev_cl"]
        filled = np.where(up, b["lo"] <= b["prev_cl"], b["hi"] >= b["prev_cl"])
        edges = [0, 0.1, 0.25, 0.5, 0.75, 1.0, np.inf]
        for lo_, hi_ in zip(edges[:-1], edges[1:]):
            s = valid & (np.abs(b["gap"]) >= lo_) & (np.abs(b["gap"]) < hi_) & (b["o0"] != b["prev_cl"])
            ref = root["gap_fill_same_day"][f"[{lo_},{hi_})"]["filled_same_day"]
            add_wilson("D2 (relleno del gap)", f"{inst}: relleno en el día, |gap|/ATR en [{lo_}, {hi_})",
                       int(filled[s].sum()), int(s.sum()), ref)
        # U1 frequency
        k = int((np.abs(b["gap"][valid]) >= 0.25).sum())
        add_wilson("U1", f"{inst}: sesiones con |gap| ≥ 0.25 ATR", k, int(valid.sum()),
                   root["share_sessions_abs_gap_ge_0.25"])
    validc = np.isfinite(bc["gap"])
    add_wilson("U1", "CFD US100 2013-23: sesiones con |gap| ≥ 0.25 ATR",
               int((np.abs(bc["gap"][validc]) >= 0.25).sum()), int(validc.sum()), C["share_abs_gap_ge_0.25"])

    # ------------------------------------------------------------------ U2 inside day
    for inst, blk, root in (("SPY 2001-26", spy, S),):
        b = blk["b"]
        vin = blk["keep"] & b["consec"] & np.r_[False, b["consec"][:-1]]
        add_wilson("U2", f"{inst}: frecuencia del inside day", int(b["inside"][vin].sum()), int(vin.sum()),
                   root["share_sessions_inside_day"])
    add_wilson("U2", "CFD US100 2013-23: frecuencia del inside day", int(bc["inside"][bc["consec"]].sum()),
               int(bc["consec"].sum()), C["share_inside"])
    for ver, lab in (("BRK", "ruptura"), ("DIR", "dirección")):
        t = spy[ver]
        ins = t["inside"].to_numpy()
        ng = (np.abs(t["gap"]) < 0.25).to_numpy()
        add("U2", f"SPY ORB-5 {lab}: inside day", t.loc[ins, "R"].to_numpy(), f"ORB5_{ver}/inside/gross", S)
        add("U2", f"SPY ORB-5 {lab}: resto de días", t.loc[~ins, "R"].to_numpy(), f"ORB5_{ver}/not_inside", S)
        add("U2", f"SPY ORB-5 {lab}: inside day sin gap", t.loc[ins & ng, "R"].to_numpy(),
            f"ORB5_{ver}/inside_without_gap", S)
        tc = cfd[ver]
        insc = tc["inside"].to_numpy()
        ngc = (np.abs(tc["gap"]) < 0.25).to_numpy()
        add("U2", f"CFD ORB-15 {lab}: inside day", tc.loc[insc, "R"].to_numpy(), f"ORB15_{ver}/inside/gross", C)
        add("U2", f"CFD ORB-15 {lab}: inside day sin gap", tc.loc[insc & ngc, "R"].to_numpy(),
            f"ORB15_{ver}/inside_without_gap", C)

    # ------------------------------------------------------------------ U3 open drive
    for inst, blk, root in (("SPY 2001-26", spy, S), ("QQQ 2024-26", qqq, Q)):
        od = blk["OD"]
        b = blk["b"]
        n_ok = int((blk["keep"] & np.isfinite(b["atr_prev"])).sum())
        add_wilson("U3", f"{inst}: frecuencia del open drive", int(len(od)), n_ok, root["open_drive"]["share_of_sessions"])
        add("U3", f"{inst}: open drive, bruto", od["R"].to_numpy(), "open_drive/gross", root)
        gm = (np.abs(od["gap"]) >= 0.25).to_numpy()
        fin = np.isfinite(od["gap"]).to_numpy()
        add("U3", f"{inst}: open drive sin gap ni inside day", od.loc[~gm & ~od["inside"].to_numpy() & fin, "R"].to_numpy(),
            "open_drive/without_gap_or_inside", root)
        if inst.startswith("SPY"):
            add("U3", f"{inst}: open drive, neto con 2 pb", net(od, 2.0), "open_drive/net_2pb_rt", root)
            y = od["date"].dt.year
            for k, (a, z) in subs_spy.items():
                add("U3", f"{inst}: open drive {k}", od.loc[(y >= a) & (y <= z), "R"].to_numpy(), f"open_drive/sub/{k}", root)

    out = {"procedencia": prov, "commit_codigo": cm.git_head(), "metodo": __doc__.split("Run:")[0].strip(),
           "discrepancias_con_verificador_A": MISMATCH, "filas": ROWS}
    cm.save_json(out, "h32_ic_renta_variable.json")
    write_md(out)
    print(f"{len(ROWS)} rows; mismatches: {MISMATCH}")


def write_md(out: dict) -> None:
    L = ["# H32 en renta variable: IC95 de E1, D2 y U1-U3 (generado por h32_ic_renta_variable.py)", "",
         "IC95 por bootstrap de sesiones (10 000 remuestras); proporciones con Wilson. La columna 'IC normal' es "
         "media ± 1.96·EE que ya guardaba el verificador A (no se publicó en el catálogo).", "",
         f"Discrepancias con el verificador A: {len(out['discrepancias_con_verificador_A'])}.", ""]
    tabla = None
    order = ["E1", "D2", "D2 (relleno del gap)", "U1", "U2", "U3"]
    for r in sorted(out["filas"], key=lambda r: order.index(r["tabla"])):
        if r["tabla"] != tabla:
            tabla = r["tabla"]
            L += ["", f"## {tabla}", "", "| Cifra | Unidad | n | Valor | IC95 | IC normal (verif. A) | t |",
                  "|---|---|---|---|---|---|---|"]
        ic = r.get("ic95_bootstrap") or r.get("ic95_wilson")
        ics = f"[{ic[0]:+.3f}; {ic[1]:+.3f}]" if ic and r["unidad"] == "R" else (
            f"[{ic[0]}; {ic[1]}]" if ic else "—")
        icn = r.get("ic95_normal_verif_A")
        cifra = r["cifra_catalogo"].replace("|", "\\|")
        L.append(f"| {cifra} | {r['unidad']} | {r['n']} | {r['media']} | {ics} | "
                 f"{icn if icn else '—'} | {r['t'] if r['t'] is not None else '—'} |")
    (cm.RESULTS / "h32_ic_renta_variable.md").write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
