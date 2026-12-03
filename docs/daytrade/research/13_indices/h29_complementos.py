"""H29, descriptive complements of the registered trials (NO new trials: same configurations, same code).

data/trials/daytrade/README.md §4: break-even cost, cuts by side, by year or without the best year, and the overlap
with another registered configuration are arithmetic or descriptive cuts of trials already in the log; none of them
becomes a rule here. They answer questions the report needs:
1. break-even round-trip cost of every H29 trial (mean gross / mean sides x 2);
2. noise area: long vs short, without its best year, share of the gross from the best 5 % of sessions, US100 without
   FOMC days (the playbook vetoes them), and overlap with C11 (ORB-15 breakout with gap, verify_cfd_megacaps.orb15)
   on the same US100 sessions: share of days when both trade and Spearman correlation of their daily results.
Run: python3 -I docs/daytrade/research/13_indices/h29_complementos.py  ->  results/h29_complementos.json
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common13 as cm  # noqa: E402
import h27_h28_calendario as cal13  # noqa: E402
import h29_h31_ensayos as hx  # noqa: E402


def spearman_ci(a: np.ndarray, b: np.ndarray, n_boot: int = 5000) -> dict:
    ra, rb = pd.Series(a).rank().to_numpy(), pd.Series(b).rank().to_numpy()
    rho = float(np.corrcoef(ra, rb)[0, 1])
    rng = np.random.default_rng(cm.SEED)
    n = len(a)
    vals = []
    for _ in range(n_boot):
        i = rng.integers(0, n, n)
        vals.append(np.corrcoef(pd.Series(a[i]).rank(), pd.Series(b[i]).rank())[0, 1])
    lo, hi = np.percentile(vals, [2.5, 97.5])
    return {"n": int(n), "rho": round(rho, 3), "lo": round(float(lo), 3), "hi": round(float(hi), 3)}


def dsr_block(series: dict, grids: dict, keep: dict) -> dict:
    """Illustrative in-sample Deflated Sharpe Ratio (Bailey and López de Prado 2014) of the noise area, with the N of
    all day-trading logs (README §6, read with the helper of 11_cripto_pendientes). Not the constitution gate, which
    needs an out-of-sample walk-forward Sharpe. V = variance of the per-session Sharpe of the 8 H29 trials (same unit);
    sensitivity with V = 1/T (null variance of one per-session Sharpe estimate)."""
    import math
    from statistics import NormalDist
    sys.path.insert(0, str(cm.REPO / "docs" / "daytrade" / "research" / "11_cripto_pendientes"))
    from trials_daytrade import n_for_dsr
    z, gam = NormalDist(), 0.5772156649
    ns = n_for_dsr()
    log = cm.open_log()
    srs = [float(m["sharpe"]) for tr in log.trials() for m in log.metrics_records(tr["id"])
           if tr["family"] != "NIVELES_H31" and m.get("sharpe") is not None]
    v = float(np.var(srs, ddof=1))
    out = {"N_daytrade": ns["N_daytrade"], "N_daytrade_alto": ns["N_daytrade_alto"], "V_sharpe_H29": v,
           "n_sharpes": len(srs), "nota": "ilustrativo, dentro de muestra; no es el gate de la constitución",
           # R24 (v0.3 review): N grows with every registered trial; record which state of the logs was read
           "logs_leidos": {"hasta": ns["logs_until"],
                           "archivos": {k: {c: d[c] for c in ("lines", "last_line_ts", "last_line_hash")}
                                        for k, d in ns["files"].items()}}}
    for key in ("NOISE_SPY", "NOISE_US100"):
        r, ok = series[key]
        for lab, x in (("bruto", r["gross"][ok]), ("neto_0.64pb", r["gross"][ok] - r["turnover"][ok] * 0.32)):
            sr = x.mean() / x.std(ddof=1)
            sk, ku = float(pd.Series(x).skew()), float(pd.Series(x).kurt() + 3)
            den = math.sqrt(max(1e-12, 1 - sk * sr + (ku - 1) / 4 * sr ** 2))
            for vlab, vv in (("V_H29", v), ("V_nula_1_T", 1.0 / len(x))):
                for nlab in ("N_daytrade", "N_daytrade_alto"):
                    n = ns[nlab]
                    star = math.sqrt(vv) * ((1 - gam) * z.inv_cdf(1 - 1 / n) + gam * z.inv_cdf(1 - 1 / (n * math.e)))
                    out[f"{key}|{lab}|{vlab}|{nlab}"] = {
                        "SR_sesion": round(float(sr), 4), "SR_estrella": round(star, 4), "T": int(len(x)),
                        "asimetria": round(sk, 2), "curtosis": round(ku, 1),
                        "DSR": round(z.cdf((sr - star) * math.sqrt(len(x) - 1) / den), 4)}
    return out


def main() -> None:
    calx = cm.xnys()
    prov = cm.provenance(["spy_1m", "qqq_1m", "us100_15m"])
    grids = {"SPY": cm.build_1m(cm.load_spy(), calx), "QQQ": cm.build_1m(cm.load_qqq(), calx),
             "US100": cm.build_15m(cm.load_us100(), calx)}
    keep = {"SPY": grids["SPY"]["dates"].year >= 2001, "QQQ": np.ones(grids["QQQ"]["nd"], bool),
            "US100": np.ones(grids["US100"]["nd"], bool)}
    out = {"procedencia": prov, "commit_codigo": cm.git_head(), "equilibrio_pb_ida_y_vuelta": {}}
    series = {}
    for key, spec in hx.PREREG["ensayos"].items():
        if spec["familia"] == "NIVELES_H31":
            continue
        inst = spec["instrumento"]
        b = grids[inst]
        kind = "15m" if inst == "US100" else "1m"
        fam = spec["familia"]
        r = hx.gao(b, kind) if fam == "GAO_MIM" else hx.noise_area(b, kind) if fam == "NOISE_AREA" else hx.vwap_trend(b)
        ok = r["ok"] & keep[inst]
        g, tv = r["gross"][ok], r["turnover"][ok]
        out["equilibrio_pb_ida_y_vuelta"][key] = {"bruto_medio_pb": round(float(g.mean()), 3),
                                                  "lados_medios": round(float(tv.mean()), 3),
                                                  "equilibrio_pb": round(float(2 * g.mean() / tv.mean()), 2)}
        series[key] = (r, ok)

    nz = {}
    for key in ("NOISE_SPY", "NOISE_QQQ", "NOISE_US100"):
        r, ok = series[key]
        inst = hx.PREREG["ensayos"][key]["instrumento"]
        dates = grids[inst]["dates"][ok]
        P, R = r["P"][ok], r["R"][ok]
        longs = (np.where(P > 0, P, 0) * R).sum(axis=1)
        shorts = (np.where(P < 0, P, 0) * R).sum(axis=1)
        g = r["gross"][ok]
        yrs = pd.Series(g, index=dates).groupby(dates.year).sum()
        best = int(yrs.idxmax())
        top = np.sort(g)[::-1]
        k5 = max(1, int(round(0.05 * len(g))))
        nz[key] = {"largos_pb": cm.summ(longs), "cortos_pb": cm.summ(shorts),
                   "mejor_anio": best, "sin_mejor_anio_pb": cm.summ(g[dates.year != best]),
                   "parte_del_bruto_del_5pct_mejor": round(float(top[:k5].sum() / g.sum()), 3),
                   "sin_el_5pct_mejor_pb": cm.summ(np.sort(g)[:-k5])}
    out["noise_area"] = nz

    # US100: without FOMC days, and overlap with C11 on the same sessions
    b = grids["US100"]
    r, ok = series["NOISE_US100"]
    canon = cal13.events_canonical()
    fomc = set(canon.loc[canon["event"] == "FOMC", "date"]) | {pd.Timestamp(d) for d in cal13.FOMC_HIST}
    is_f = b["dates"].isin(sorted(fomc))
    out["noise_us100_sin_fomc_pb"] = cm.summ(r["gross"][ok & ~is_f])
    out["noise_us100_solo_fomc_pb"] = cm.summ(r["gross"][ok & is_f])
    c11 = cm.vcm.orb15(b, "BRK")
    c11 = c11[np.abs(c11["gap"]) >= 0.25].set_index("date")
    nzs = pd.Series(r["gross"], index=b["dates"])[ok]
    active = pd.Series(r["active"], index=b["dates"])[ok]
    common = nzs.index.intersection(c11.index)
    c11_pb = (c11["R"] * c11["risk"] / c11["entry"] * 1e4).loc[common]
    out["solape_con_C11"] = {
        "sesiones_noise": int(len(nzs)), "sesiones_C11": int(len(c11)), "sesiones_comunes": int(len(common)),
        "C11_dias_con_noise_activo": cm.wilson(int(active.loc[common].sum()), int(len(common))),
        "spearman_resultado_diario_pb": spearman_ci(nzs.loc[common].to_numpy(), c11_pb.to_numpy()),
        "noise_en_dias_C11_pb": cm.summ(nzs.loc[common].to_numpy()),
        "noise_en_dias_sin_C11_pb": cm.summ(nzs.loc[nzs.index.difference(c11.index)].to_numpy())}
    out["dsr_ilustrativo"] = dsr_block(series, grids, keep)
    cm.save_json(out, "h29_complementos.json")
    print(out["equilibrio_pb_ida_y_vuelta"])
    print({k: (v["largos_pb"]["mean"], v["cortos_pb"]["mean"], v["mejor_anio"], v["sin_mejor_anio_pb"]["mean"],
               v["parte_del_bruto_del_5pct_mejor"]) for k, v in nz.items()})
    print(out["solape_con_C11"], out["noise_us100_sin_fomc_pb"])


if __name__ == "__main__":
    main()
