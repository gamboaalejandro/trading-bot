"""H27 (crypto part): CME and Deribit expiry days vs the other NYSE sessions. Descriptive only: no trial is registered,
nothing here may be used to choose a rule (README §4: a cut that became a rule would need its own preregistration).

Dates by rule, cross-checked: the canonical file config/calendars/expiries.csv (scripts/build_calendars.py, another
agent of this branch) is recomputed here independently and every difference is reported:
- CME Bitcoin futures: last Friday of the month, final settlement at 16:00 London (CME CF BRR); if that day is not a
  business day in the UK or the US, the preceding day that is (CME Rule 35002.F as amended by SER 8848; the contract
  page words it with "and": [VERIFICAR]). Business days: exchange_calendars XLON and XNYS.
- Deribit: every Friday at 08:00 UTC; monthly = last Friday of the month; quarterly = last Friday of Mar/Jun/Sep/Dec.
Groups of NYSE sessions (09 calendar, 2020-09 to 2026-09): CME expiry day (monthly), its quarterly subset, other
Fridays (day-of-week control) and all other sessions. Also NFP days (US employment report at 08:30 ET) from the
canonical config/calendars/us_events.csv (H01), against non-NFP sessions and against other Fridays. Metrics, with 95 % bootstrap intervals over sessions:
volatility of the NY session (sum of squared 15m log returns), volatility in the settlement windows (Deribit 07:30-08:00
UTC, CME 15:00-16:00 London), ORB-DIR and ORB-BRK gross R and M1 gross bp with the unchanged 09 rules.
Outputs: results/p5_h27_vencimientos.json and .md.
Run: python3 -I docs/daytrade/research/11_cripto_pendientes/p5_h27_vencimientos.py
"""
from __future__ import annotations

import datetime as dt
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import common11 as cm  # noqa: E402

SYMBOLS = ("BTCUSDT", "ETHUSDT")
EXPIRIES = cm.REPO / "config" / "calendars" / "expiries.csv"
US_EVENTS = cm.REPO / "config" / "calendars" / "us_events.csv"
FILES = [f"futures/{s}_15m.csv" for s in SYMBOLS] + [f"futures/{s}_1d.csv" for s in SYMBOLS] + [f"funding/{s}.csv" for s in SYMBOLS]


def rule_dates(start: dt.date, end: dt.date) -> pd.DataFrame:
    import exchange_calendars as xc
    a, z = str(start - dt.timedelta(days=10)), str(end)
    xl = {d.date() for d in xc.get_calendar("XLON", start=a, end=z).schedule.index}
    xn = {d.date() for d in xc.get_calendar("XNYS", start=a, end=z).schedule.index}
    rows = []
    y, m = start.year, start.month
    while (y, m) <= (end.year, end.month):
        nxt = dt.date(y + (m == 12), m % 12 + 1, 1)
        last = nxt - dt.timedelta(days=1)
        lf = last - dt.timedelta(days=(last.weekday() - 4) % 7)
        cme = lf
        while not (cme in xl or cme in xn):
            cme -= dt.timedelta(days=1)
        rows.append({"mes": f"{y}-{m:02d}", "ultimo_viernes": lf, "cme": cme, "trimestral": m in (3, 6, 9, 12),
                     "cme_regla_y": next(d for d in (lf - dt.timedelta(days=i) for i in range(10)) if d in xl and d in xn)})
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return pd.DataFrame(rows)


def ratio_ci(a: np.ndarray, b: np.ndarray, seed: int = cm.SEED, n_boot: int = cm.N_BOOT) -> dict:
    """mean(a)/mean(b) with an independent bootstrap of each group (sessions)."""
    a, b = a[np.isfinite(a)], b[np.isfinite(b)]
    rng = np.random.default_rng(seed)
    ra = a[rng.integers(0, len(a), (n_boot, len(a)))].mean(1)
    rb = b[rng.integers(0, len(b), (n_boot, len(b)))].mean(1)
    lo, hi = np.percentile(ra / rb, [2.5, 97.5])
    return {"ratio": float(a.mean() / b.mean()), "lo": float(lo), "hi": float(hi), "n_a": int(len(a)), "n_b": int(len(b))}


def diff_ci(a: np.ndarray, b: np.ndarray, seed: int = cm.SEED, n_boot: int = cm.N_BOOT) -> dict:
    a, b = a[np.isfinite(a)], b[np.isfinite(b)]
    rng = np.random.default_rng(seed)
    d = a[rng.integers(0, len(a), (n_boot, len(a)))].mean(1) - b[rng.integers(0, len(b), (n_boot, len(b)))].mean(1)
    lo, hi = np.percentile(d, [2.5, 97.5])
    return {"diff": float(a.mean() - b.mean()), "lo": float(lo), "hi": float(hi), "n_a": int(len(a)), "n_b": int(len(b))}


def window_rv(b: cm.Bars, starts: pd.DatetimeIndex, nbars: int) -> np.ndarray:
    """Sum of squared 15m log returns (bp^2) over nbars bars starting at each timestamp; NaN if a bar is missing."""
    idx = b.idx(starts)
    out = np.full(len(idx), np.nan)
    for i, j in enumerate(idx):
        if j < 1 or j + nbars > len(b.c):
            continue
        seg = np.log(b.c[j:j + nbars] / b.c[j - 1:j + nbars - 1]) * 1e4
        if np.isfinite(seg).all():
            out[i] = float((seg ** 2).sum())
    return out


def main() -> None:
    np.seterr(divide="ignore", invalid="ignore")
    import b_orb
    import c_momentum
    prov = cm.provenance(FILES)
    prov["expiries_csv"] = {"path": "config/calendars/expiries.csv", "sha256": cm.sha256(EXPIRIES)}
    prov["us_events_csv"] = {"path": "config/calendars/us_events.csv", "sha256": cm.sha256(US_EVENTS)}
    ue = pd.read_csv(US_EVENTS)
    nfp_days = {pd.Timestamp(d, tz="UTC") for d in ue.loc[ue.event == "NFP", "date"]}
    ex = pd.read_csv(EXPIRIES)
    cal = cm.c09.load_calendar()
    rd = rule_dates(dt.date(2020, 9, 1), dt.date(2026, 9, 30))
    cme_file = set(pd.to_datetime(ex.loc[ex.event == "cme_btc_vencimiento", "date"]).dt.date)
    der_file = set(pd.to_datetime(ex.loc[ex.event.isin(["deribit_mensual", "deribit_trimestral"]), "date"]).dt.date)
    in_range = [d for d in cme_file if dt.date(2020, 9, 1) <= d <= dt.date(2026, 9, 30)]
    checks = {"cme_regla_propia_vs_archivo": sorted(str(d) for d in set(rd.cme) ^ set(in_range)),
              "deribit_regla_propia_vs_archivo": sorted(str(d) for d in set(rd.ultimo_viernes) ^
                                                        {d for d in der_file if dt.date(2020, 9, 1) <= d <= dt.date(2026, 9, 30)}),
              "cme_lectura_y_difiere_en": [f"{r.mes}: {r.cme} (o) frente a {r.cme_regla_y} (y)" for r in rd.itertuples()
                                           if r.cme != r.cme_regla_y],
              "cme_desplazados_por_festivo": [f"{r.mes}: último viernes {r.ultimo_viernes} -> {r.cme}" for r in rd.itertuples()
                                              if r.cme != r.ultimo_viernes]}
    cme_days = {pd.Timestamp(d, tz="UTC") for d in rd.cme}
    q_days = {pd.Timestamp(d, tz="UTC") for d in rd[rd.trimestral].cme}
    res = {"provenance": prov, "comprobacion_fechas": checks, "simbolos": {}}
    for sym in SYMBOLS:
        df = cm.c09.load_15m(sym)
        bb = b_orb.Bars(df, cm.c09.load_funding(sym))
        st = b_orb.sessions("NY", df.index, cal)
        st = st[(st.s >= 0) & (st.n > 2)].reset_index(drop=True)
        s, n = st.s.to_numpy(), st.n.to_numpy()
        dates = pd.DatetimeIndex(st.date)
        grp = pd.Series("resto", index=dates)
        grp[dates.dayofweek == 4] = "otros_viernes"
        grp[dates.isin(list(cme_days))] = "venc_mensual"
        is_q = pd.Series(dates.isin(list(q_days)), index=dates)
        bars = cm.Bars(sym)
        sess_rv = np.array([np.nansum((np.log(bars.c[a + 1:a + k] / bars.c[a:a + k - 1]) * 1e4) ** 2)
                            if bars.complete(a, a + k - 1) else np.nan for a, k in zip(s, n)])
        der_start = dates + pd.Timedelta(hours=7, minutes=30)
        cme_start = pd.DatetimeIndex([(pd.Timestamp(d.date()).tz_localize("Europe/London") + pd.Timedelta(hours=15)).tz_convert("UTC")
                                      for d in dates])
        rv_der = window_rv(bars, der_start, 2)
        rv_cme = window_rv(bars, cme_start, 4)
        out = {"n": grp.value_counts().to_dict(), "n_trimestral": int(is_q.sum())}
        groups = {"venc_mensual": (grp == "venc_mensual").to_numpy(), "venc_trimestral": is_q.to_numpy(),
                  "otros_viernes": (grp == "otros_viernes").to_numpy(), "resto": (grp == "resto").to_numpy()}
        for lab, x in (("rv_sesion_NY", sess_rv), ("rv_deribit_0730_0800_utc", rv_der), ("rv_cme_1500_1600_londres", rv_cme)):
            out[lab] = {f"{g}_vs_resto": ratio_ci(x[m], x[groups["resto"]]) for g, m in groups.items() if g != "resto"}
            out[lab]["venc_mensual_vs_otros_viernes"] = ratio_ci(x[groups["venc_mensual"]], x[groups["otros_viernes"]])
        for kind, fn in (("DIR", b_orb.orb_dir), ("BRK", b_orb.orb_brk)):
            t = b_orb.add_costs(fn(bb, s, n), bb, s)
            v = t.valid.to_numpy()
            r = np.where(v, t.gross_R.to_numpy(), np.nan)
            out[f"ORB_{kind}_bruto_R"] = {g: cm.summ(r[m]) for g, m in groups.items()}
            out[f"ORB_{kind}_bruto_R"]["mensual_menos_resto"] = diff_ci(r[groups["venc_mensual"]], r[groups["resto"]])
            out[f"ORB_{kind}_bruto_R"]["mensual_menos_otros_viernes"] = diff_ci(r[groups["venc_mensual"]], r[groups["otros_viernes"]])
        m1 = c_momentum.build(sym, cal)["M1"]
        g1 = pd.Series(np.sign(m1.x.to_numpy()) * m1.y.to_numpy() * 1e4, index=pd.DatetimeIndex(m1.index)).reindex(dates).to_numpy()
        out["M1_bruto_pb"] = {g: cm.summ(g1[m]) for g, m in groups.items()}
        out["M1_bruto_pb"]["mensual_menos_resto"] = diff_ci(g1[groups["venc_mensual"]], g1[groups["resto"]])
        out["M1_bruto_pb"]["mensual_menos_otros_viernes"] = diff_ci(g1[groups["venc_mensual"]], g1[groups["otros_viernes"]])
        # NFP (descriptive): NFP sessions vs the others, and NFP Fridays vs Fridays without NFP nor expiry
        is_nfp = dates.isin(list(nfp_days))
        fri = (dates.dayofweek == 4) & ~dates.isin(list(cme_days))
        g_n = {"nfp": is_nfp, "sin_nfp": ~is_nfp, "nfp_viernes": is_nfp & fri, "viernes_sin_nfp": fri & ~is_nfp}
        nfp_start = pd.DatetimeIndex([(pd.Timestamp(d.date()).tz_localize("America/New_York") + pd.Timedelta(hours=8, minutes=30)).tz_convert("UTC")
                                      for d in dates])
        rv_nfp = window_rv(bars, nfp_start, 2)
        o2 = {"n": {k: int(v.sum()) for k, v in g_n.items()},
              "rv_0830_0900_et_nfp_vs_sin_nfp": ratio_ci(rv_nfp[g_n["nfp"]], rv_nfp[g_n["sin_nfp"]]),
              "rv_sesion_NY_nfp_vs_sin_nfp": ratio_ci(sess_rv[g_n["nfp"]], sess_rv[g_n["sin_nfp"]]),
              "rv_sesion_NY_nfp_vs_viernes_sin_nfp": ratio_ci(sess_rv[g_n["nfp_viernes"]], sess_rv[g_n["viernes_sin_nfp"]])}
        for kind, fn in (("DIR", b_orb.orb_dir), ("BRK", b_orb.orb_brk)):
            t = b_orb.add_costs(fn(bb, s, n), bb, s)
            r = np.where(t.valid.to_numpy(), t.gross_R.to_numpy(), np.nan)
            o2[f"ORB_{kind}_bruto_R"] = {"nfp": cm.summ(r[g_n["nfp"]]), "sin_nfp": cm.summ(r[g_n["sin_nfp"]]),
                                         "nfp_menos_sin_nfp": diff_ci(r[g_n["nfp"]], r[g_n["sin_nfp"]]),
                                         "nfp_viernes_menos_viernes_sin_nfp": diff_ci(r[g_n["nfp_viernes"]], r[g_n["viernes_sin_nfp"]])}
        o2["M1_bruto_pb"] = {"nfp": cm.summ(g1[g_n["nfp"]]), "sin_nfp": cm.summ(g1[g_n["sin_nfp"]]),
                             "nfp_menos_sin_nfp": diff_ci(g1[g_n["nfp"]], g1[g_n["sin_nfp"]]),
                             "nfp_viernes_menos_viernes_sin_nfp": diff_ci(g1[g_n["nfp_viernes"]], g1[g_n["viernes_sin_nfp"]])}
        out["NFP"] = o2
        res["simbolos"][sym] = out
    cm.save_json(res, "p5_h27_vencimientos.json")
    write_md(res)
    print(checks)


def write_md(res: dict) -> None:
    c = res["comprobacion_fechas"]
    L = ["# H27 (cripto) · Días de vencimiento de CME y Deribit frente al resto (descriptivo, sin ensayos)", "",
         "Grupos de sesiones de NYSE: `venc_mensual` (día de vencimiento del futuro de BTC del CME, que coincide con el "
         "vencimiento mensual de Deribit salvo festivos), `venc_trimestral` (los de marzo, junio, septiembre y diciembre), "
         "`otros_viernes` (control por día de la semana) y `resto`. IC95 bootstrap por sesión.", "",
         f"Fechas por regla frente a `config/calendars/expiries.csv`: CME, diferencias {c['cme_regla_propia_vs_archivo'] or 'ninguna'}; "
         f"Deribit, diferencias {c['deribit_regla_propia_vs_archivo'] or 'ninguna'}. Vencimientos del CME adelantados por festivo: "
         f"{'; '.join(c['cme_desplazados_por_festivo']) or 'ninguno'}. Si la regla se leyera con 'y' (hábil en los dos países), "
         f"cambiaría: {'; '.join(c['cme_lectura_y_difiere_en']) or 'nada'}.", ""]
    for sym, o in res["simbolos"].items():
        L += [f"## {sym}", "", f"Sesiones por grupo: {o['n']}; trimestrales: {o['n_trimestral']}.", "",
              "| Volatilidad (cociente frente a…) | venc. mensual / resto | venc. trimestral / resto | venc. mensual / otros viernes |",
              "|---|---|---|---|"]
        for lab, name in (("rv_sesion_NY", "Sesión de NY (09:30-cierre)"), ("rv_deribit_0730_0800_utc", "Liquidación de Deribit (07:30-08:00 UTC)"),
                          ("rv_cme_1500_1600_londres", "Liquidación del CME (15:00-16:00 Londres)")):
            v = o[lab]
            cell = lambda r: f"×{r['ratio']:.2f} [{r['lo']:.2f}; {r['hi']:.2f}] (n {r['n_a']} / {r['n_b']})"  # noqa: E731
            L.append(f"| {name} | {cell(v['venc_mensual_vs_resto'])} | {cell(v['venc_trimestral_vs_resto'])} | {cell(v['venc_mensual_vs_otros_viernes'])} |")
        L += ["", "| Setup (bruto) | venc. mensual | venc. trimestral | otros viernes | resto | mensual − resto | mensual − otros viernes |",
              "|---|---|---|---|---|---|---|"]
        for k, nd in (("ORB_DIR_bruto_R", 3), ("ORB_BRK_bruto_R", 3), ("M1_bruto_pb", 1)):
            v = o[k]
            f = lambda s: cm.fmt(s, nd=nd)  # noqa: E731
            d = lambda r: f"{r['diff']:+.{nd}f} [{r['lo']:+.{nd}f}; {r['hi']:+.{nd}f}]"  # noqa: E731
            L.append(f"| {k} | {f(v['venc_mensual'])} | {f(v['venc_trimestral'])} | {f(v['otros_viernes'])} | {f(v['resto'])} | "
                     f"{d(v['mensual_menos_resto'])} | {d(v['mensual_menos_otros_viernes'])} |")
        L.append("")
        q = o["NFP"]
        cell = lambda r: f"×{r['ratio']:.2f} [{r['lo']:.2f}; {r['hi']:.2f}] (n {r['n_a']} / {r['n_b']})"  # noqa: E731
        L += [f"### {sym} · días de NFP (informe de empleo, 08:30 ET; `config/calendars/us_events.csv`)", "",
              f"Sesiones: {q['n']}.", "",
              f"- Volatilidad de 08:30 a 09:00 ET, NFP / sin NFP: {cell(q['rv_0830_0900_et_nfp_vs_sin_nfp'])}.",
              f"- Volatilidad de la sesión de NY, NFP / sin NFP: {cell(q['rv_sesion_NY_nfp_vs_sin_nfp'])}; "
              f"NFP en viernes / otros viernes sin NFP: {cell(q['rv_sesion_NY_nfp_vs_viernes_sin_nfp'])}.", "",
              "| Setup (bruto) | NFP | sin NFP | NFP − sin NFP | NFP en viernes − viernes sin NFP |", "|---|---|---|---|---|"]
        for k, nd in (("ORB_DIR_bruto_R", 3), ("ORB_BRK_bruto_R", 3), ("M1_bruto_pb", 1)):
            v = q[k]
            f = lambda s: cm.fmt(s, nd=nd)  # noqa: E731
            d = lambda r: f"{r['diff']:+.{nd}f} [{r['lo']:+.{nd}f}; {r['hi']:+.{nd}f}]"  # noqa: E731
            L.append(f"| {k} | {f(v['nfp'])} | {f(v['sin_nfp'])} | {d(v['nfp_menos_sin_nfp'])} | {d(v['nfp_viernes_menos_viernes_sin_nfp'])} |")
        L.append("")
    (cm.RESULTS / "p5_h27_vencimientos.md").write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
