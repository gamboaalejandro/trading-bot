"""H32 (crypto part): 95 % intervals for the crypto figures of the catalog that were given without one.

Descriptive: no trial is registered (README §4: confidence intervals of figures already computed are arithmetic on
registered trials). Three kinds of rows:
1. lookups: the interval already exists in a committed JSON of 09 or of verifiers B and C (percentile bootstrap over
   sessions or trades, 2 000 resamples), but the catalog printed only the mean or the t;
2. recomputations from the local 15m data with the unchanged 09 / verifier B code, when the JSON kept no interval
   (tail statistics, medians, per-session expectations of the maker variants);
3. proportions with a Wilson interval (fill rates, stop exits, ambiguous bars, funding at 0.01 %, notional > 1x, CME).
Plus the daily BTC volatility-target benchmark of verifier B (Sharpe 0.521, MaxDD 23.5 %): iid and moving-block
bootstrap over days (block 21 days [OPINIÓN: about one month, keeps volatility clustering]).
Outputs: results/p4_h32_ic.json and results/p4_h32_ic.md.
Run: python3 -I docs/daytrade/research/11_cripto_pendientes/p4_h32_ic.py
"""
from __future__ import annotations

import importlib.util
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import common11 as cm

R09 = cm.STUDY09 / "results"
VB = cm.REPO / "docs/daytrade/catalogo/verificacion/B"
VC = cm.REPO / "docs/daytrade/catalogo/verificacion/C"
FILES = ["futures/BTCUSDT_15m.csv", "futures/ETHUSDT_15m.csv", "futures/BTCUSDT_1d.csv", "funding/BTCUSDT.csv",
         "funding/ETHUSDT.csv"]
BLOCK = 21


def J(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def get(d: dict, *keys):
    for k in keys:
        d = d[k]
    return d


ROWS: list[dict] = []


def add(seccion: str, cifra: str, s: dict, unidad: str, fuente: str, tipo: str = "consulta") -> None:
    ROWS.append({"seccion": seccion, "cifra_catalogo": cifra, "unidad": unidad, "n": s.get("n"), "media": s.get("mean"),
                 "lo": s.get("lo"), "hi": s.get("hi"), "t": s.get("t"), "fuente": fuente, "tipo": tipo})


def addw(seccion: str, cifra: str, k: int, n: int, fuente: str) -> None:
    w = cm.wilson(k, n)
    ROWS.append({"seccion": seccion, "cifra_catalogo": cifra, "unidad": "proporción", "n": n, "media": w["p"], "lo": w["lo"],
                 "hi": w["hi"], "t": None, "fuente": fuente, "tipo": "Wilson"})


def lookups() -> None:
    b, c, d, e = J(R09 / "b_orb.json"), J(R09 / "c_momentum.json"), J(R09 / "d_funding_weekend.json"), J(R09 / "e_summary.json")
    vb, vc = J(VB / "results/verify_b_crypto.json"), J(VC / "results/verify_c_risk_exits.json")
    rows = e["rows"]
    fb, fvb, fvc, fe = "09/results/b_orb.json", "verif. B", "verif. C", "09/results/e_summary.json"
    # E3: NY ORB
    add("E3", "ORB-DIR BTC con 1 vela de retraso: −0.165 R neto taker (t −2.05)", get(vb, "orb", "BTCUSDT", "DIR", "entry_delay_1bar", "taker"), "R", fvb)
    add("E3", "ORB-DIR ETH con 1 vela de retraso: −0.005 R neto mixto", get(vb, "orb", "ETHUSDT", "DIR", "entry_delay_1bar", "mixed"), "R", fvb)
    add("E3", "BTC BRK en 2025: +0.075 R (t 0.65)", get(vb, "orb", "BTCUSDT", "BRK", "by_year_gross_R", "2025"), "R", fvb)
    add("E3", "BTC DIR en 2025: +0.165 R (t 0.85)", get(vb, "orb", "BTCUSDT", "DIR", "by_year_gross_R", "2025"), "R", fvb)
    add("E3", "ETH BRK en 2024: +0.084 R (t 0.65)", get(vb, "orb", "ETHUSDT", "BRK", "by_year_gross_R", "2024"), "R", fvb)
    add("E3", "ORB-DIR BTC en 2024-26: +0.197 R bruto (t 1.84)", get(b, "BTCUSDT|NY|DIR", "subperiods", "all", "2024-26", "gross"), "R", fb)
    add("E3", "ORB-DIR BTC en 2024-26: −0.139 R neto taker", get(b, "BTCUSDT|NY|DIR", "subperiods", "all", "2024-26", "taker"), "R", fb)
    add("E3", "SOL dirección: +0.078 R (t 1.08)", rows[27]["gross"], "R", fe)
    add("E3", "SOL ruptura: +0.139 R bruto (Holm 0.871)", rows[24]["gross"], "R", fe)
    add("E3", "Órdenes DIR no llenadas, ETH: +1.4 R de media", get(vb, "orb", "ETHUSDT", "DIR", "maker_limit_at_OR_close_strict", "unfilled_gross_R"), "R", fvb)
    add("E3", "Órdenes DIR no llenadas, BTC: +2.0 R de media", get(vb, "orb", "BTCUSDT", "DIR", "maker_limit_at_OR_close_strict", "unfilled_gross_R"), "R", fvb)
    # E4: M1
    add("E4", "M1 ETH con 1 vela de retraso: +20.2 pb (t 3.59)", get(vb, "m1", "ETHUSDT", "entry_delay_1bar", "gross"), "pb", fvb)
    add("E4", "M1 ETH saliendo 1 vela antes: +20.5 pb", get(vb, "m1", "ETHUSDT", "exit_one_bar_early", "gross"), "pb", fvb)
    add("E4", "M1 BTC en 2025: 0.0 pb", get(vb, "m1", "BTCUSDT", "base", "by_year_gross_bp", "2025"), "pb", fvb)
    add("E4", "M1 BTC neto mixto: +3.0 pb (t 0.63)", rows[36]["mixed"], "pb",
        fe + " (sin funding por el error R09; la fila recalculada está más abajo)")
    for y in ("2020", "2021", "2022", "2023", "2024", "2025", "2026"):
        add("E4", f"M1 ETH 'positivo todos los años': {y}", get(vb, "m1", "ETHUSDT", "base", "by_year_gross_bp", y), "pb", fvb)
    # day types
    add("B2", "FOMC, ETH BRK: −0.145 R (t −0.41)", get(b, "ETHUSDT|NY|BRK", "daytypes", "fomc", "gross"), "R", fb)
    add("B2", "FOMC, BTC DIR: +0.331 R", get(b, "BTCUSDT|NY|DIR", "daytypes", "fomc", "gross"), "R", fb)
    add("B3", "IPC, M1 BTC: −23.2 pb (t −0.91)", get(c, "BTCUSDT", "M1", "daytypes", "cpi", "gross"), "pb", "09/results/c_momentum.json")
    add("B3", "IPC, M1 ETH: −43.0 pb (t −1.43)", get(c, "ETHUSDT", "M1", "daytypes", "cpi", "gross"), "pb", "09/results/c_momentum.json")
    add("B3", "IPC, ORB-DIR BTC: +0.366 R", get(b, "BTCUSDT|NY|DIR", "daytypes", "cpi", "gross"), "R", fb)
    for sym, lab in (("BTCUSDT", "BTC"), ("ETHUSDT", "ETH")):
        add("B5/C5", f"M1 {lab} en días bajistas (SMA50)", get(c, sym, "M1", "daytypes", "trend_down", "gross"), "pb", "09/results/c_momentum.json")
        add("B5/C5", f"M1 {lab} en días alcistas (SMA50)", get(c, sym, "M1", "daytypes", "trend_up", "gross"), "pb", "09/results/c_momentum.json")
    add("D5", "ORB-DIR BTC, tercil bajo: +0.420 R (t 2.88)", get(b, "BTCUSDT|NY|DIR", "daytypes", "vol_low", "gross"), "R", fb)
    add("D5", "ORB-DIR BTC, tercil alto: +0.183 R", get(b, "BTCUSDT|NY|DIR", "daytypes", "vol_high", "gross"), "R", fb)
    add("B4", "M1 ETH, tercil alto: 19.1 pb", get(c, "ETHUSDT", "M1", "daytypes", "vol_high", "gross"), "pb", "09/results/c_momentum.json")
    add("B4", "M1 ETH, tercil bajo: 16.6 pb", get(c, "ETHUSDT", "M1", "daytypes", "vol_low", "gross"), "pb", "09/results/c_momentum.json")
    add("B6", "Inside day, ORB-DIR BTC: +0.546 R", rows[4]["gross"], "R", fe)
    add("B6", "Inside day, ORB-DIR ETH: +0.618 R", rows[16]["gross"], "R", fe)
    add("B7", "Sin gap, ORB-DIR BTC: +0.505 R (p de filtro 0.021)", get(b, "BTCUSDT|NY|DIR", "contexts", "gap_small", "gross"), "R", fb)
    for key in ("BTCUSDT|UTC|DIR", "BTCUSDT|UTC|BRK", "ETHUSDT|UTC|DIR", "ETHUSDT|UTC|BRK", "SOLUSDT|UTC|DIR", "SOLUSDT|UTC|BRK"):
        add("B8", f"ORB UTC en fin de semana, {key.replace('|UTC|', ' ')}: bruto", get(b, key, "daytypes", "weekend", "gross"), "R", fb)
    for sym, lab in (("BTCUSDT", "BTC +8.1 pb (t 1.81)"), ("ETHUSDT", "ETH +13.9 pb (t 2.49)"), ("SOLUSDT", "SOL +22.7 pb (t 2.82)")):
        add("B9", f"Hora siguiente a un funding >= 0.03 %: {lab}", get(d, sym, "funding", "by_bucket", "F>=0.03%", "post"), "pb", "09/results/d_funding_weekend.json")
    sh = get(d, "SOLUSDT", "shocks")
    add("B10/E8", "SOL rebote a 4 h en 2024-26: +51 pb (t 2.2)", sh["4h"]["after_down"]["by_sub"]["2024-26"], "pb", "09/results/d_funding_weekend.json")
    add("B10/E8", "SOL rebote a 4 h en 2022-23: +18 pb (t 0.42)", sh["4h"]["after_down"]["by_sub"]["2022-23"], "pb", "09/results/d_funding_weekend.json")
    add("B10/E8", "SOL rebote a 24 h en 2022-23: −116 pb", sh["24h"]["after_down"]["by_sub"]["2022-23"], "pb", "09/results/d_funding_weekend.json")
    for sym, lab in (("BTCUSDT", "BTC"), ("ETHUSDT", "ETH")):
        for p in ("2020-21", "2022-23"):
            add("D9", f"Fade de subida extrema a 24 h, {lab}, {p}", get(d, sym, "shocks", "24h", "after_up", "by_sub", p), "pb", "09/results/d_funding_weekend.json")
    a = J(R09 / "a_seasonality.json")
    for sym in ("BTCUSDT", "ETHUSDT", "SOLUSDT"):
        add("§4.7", f"Efecto lunes {sym} (t <= 1.07)", get(a, sym, "weekday", "by_weekday", "0", "ret_bp"), "pb", "09/results/a_seasonality.json")
    # S3/S5/S6 exits (verifier C, BTC DIR and ETH BRK)
    ex = get(vc, "crypto_orb_ny")
    for key, var, lab in (("BTCUSDT|NY|DIR", "time_exit_after_1h", "salida a 1 h: +0.089 R"), ("BTCUSDT|NY|DIR", "time_exit_after_2h", "salida a 2 h: +0.146 R"),
                          ("BTCUSDT|NY|DIR", "time_exit_after_4h", "salida a 4 h: +0.243 R"), ("BTCUSDT|NY|DIR", "target_10R", "objetivo 10R: +0.244 R"),
                          ("BTCUSDT|NY|DIR", "target_5R", "objetivo 5R: +0.159 R"), ("BTCUSDT|NY|DIR", "target_3R", "objetivo 3R: +0.085 R"),
                          ("BTCUSDT|NY|DIR", "target_2R", "objetivo 2R: +0.055 R"), ("BTCUSDT|NY|DIR", "target_1R", "objetivo 1R: −0.014 R"),
                          ("BTCUSDT|NY|DIR", "breakeven_at_1R", "breakeven: +0.257 R"), ("ETHUSDT|NY|BRK", "target_3R", "objetivo 3R: +0.127 R"),
                          ("ETHUSDT|NY|BRK", "breakeven_at_1R", "breakeven: +0.207 R")):
        add("S3/S5/S6", f"{key.replace('|NY|', ' ')} {lab}", ex[key]["exit_variants"][var]["gross"], "R", fvc)
    # proportions
    for key in ("BTCUSDT|NY|DIR", "ETHUSDT|NY|DIR", "BTCUSDT|NY|BRK", "ETHUSDT|NY|BRK"):
        g = b[key]["contexts"]["all"]
        addw("E3/B07", f"{key.replace('|NY|', ' ')}: operaciones que salen por stop", round(g["stopped_pct"] / 100 * g["n"]), g["n"], fb)
    for key in ("BTCUSDT|NY|BRK", "ETHUSDT|NY|BRK", "BTCUSDT|UTC|BRK", "ETHUSDT|UTC|BRK"):
        g = b[key]["contexts"]["all"]
        addw("C30", f"{key.replace('|', ' ')}: vela ambigua contada como −1 R", round(g["amb_pct"] / 100 * g["n"]), g["n"], fb)
    for sym in ("BTCUSDT", "ETHUSDT"):
        s = vb["orb"][sym]["DIR"]["maker_limit_at_OR_close_strict"]
        n = s["filled_gross_R"]["n"] + s["unfilled_gross_R"]["n"]
        addw("H2/C4b", f"Llenado de la DIR con límite al cierre del rango (atravesando), {sym}", s["filled_gross_R"]["n"], n, fvb)
        t = vb["orb"][sym]["DIR"]["maker_limit_at_OR_close_touch"]
        addw("H2/C4b", f"Llenado de la DIR con límite al cierre del rango (tocando), {sym}", t["filled_gross_R"]["n"],
             t["filled_gross_R"]["n"] + t["unfilled_gross_R"]["n"], fvb)
        m = vb["orb"][sym]["BRK"]["maker_limit_after_break_strict"]
        addw("H2/C4", f"Llenado de la BRK con límite en el nivel roto (atravesando), {sym}", m["filled"], m["sessions"], fvb)
        addw("H2/C4", f"Órdenes BRK que se pueden colocar (el precio sigue más allá del nivel), {sym}", m["postable"], m["sessions"], fvb)
        addw("H2/C4", f"Llenadas de la BRK con límite que salen por stop, {sym}", round(m["filled_stopped_pct"] / 100 * m["filled"]), m["filled"], fvb)
    for sym in ("BTCUSDT", "ETHUSDT", "SOLUSDT"):
        dd = vb["data"][sym]
        addw("B32/D8", f"Funding exactamente en 0.0100 %, {sym}", round(dd["funding_share_eq_0.01pct"] * dd["funding_rows"]), dd["funding_rows"], fvb)
    for key in ("BTCUSDT|NY|DIR", "ETHUSDT|NY|DIR"):
        nb = b[key]["contexts"]["all"]["n"]
        for lvl in ("risk_0.20%", "risk_0.25%"):
            sh_ = ex[key]["notional_over_equity"][lvl]["share_gt_1x"]
            addw("P1/C13b", f"{key.replace('|NY|', ' ')}: nocional > 1x con {lvl.replace('risk_', '')} de riesgo sin tope", round(sh_ * nb), nb, fvc)
        for lvl in ("maker", "mixed", "taker"):
            sh_ = ex[key]["costs"][lvl]["share_passing_F1_cost_over_R_le_0.10"]
            addw("F1/C10", f"{key.replace('|NY|', ' ')}: sesiones que pasan F1 (coste/R <= 0.10) con coste {lvl}", round(sh_ * nb), nb, fvc)
    cme = d["BTCUSDT"]["cme"]
    for bucket, lab in (("lt0.25", "< 0.25 ATR"), ("0.25-0.5", "0.25-0.5 ATR"), ("ge0.5", ">= 0.5 ATR")):
        w, pl = cme["weekend"][bucket], cme["placebo_tue_thu"][bucket]
        addw("§1.4/B21", f"Hueco del CME de BTC {lab}: se rellena (fin de semana)", round(w["filled_any"] * w["n"]), w["n"], "09/results/d_funding_weekend.json")
        addw("§1.4/B21", f"Hueco placebo martes-jueves de BTC {lab}: se rellena", round(pl["filled_any"] * pl["n"]), pl["n"], "09/results/d_funding_weekend.json")
        addw("§1.4/B21", f"Hueco del CME de BTC {lab}: el stop simétrico salta antes", round(w["stop_first"] * w["n"]), w["n"], "09/results/d_funding_weekend.json")


def load_module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def boot_stat(x: np.ndarray, fn, seed: int = cm.SEED, n_boot: int = cm.N_BOOT) -> dict:
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(x), size=(n_boot, len(x)))
    bs = np.array([fn(x[i]) for i in idx])
    lo, hi = np.percentile(bs, [2.5, 97.5])
    return {"n": len(x), "mean": float(fn(x)), "lo": float(lo), "hi": float(hi), "t": None}


def recompute() -> dict:
    import b_orb
    c_momentum = cm.import_c_momentum()  # R09: funding with one time unit (09's version charged none)
    vbm = load_module(VB / "verify_b_crypto.py", "verify_b_crypto")
    cal = cm.c09.load_calendar()
    out = {}
    for sym in ("BTCUSDT", "ETHUSDT"):
        df = cm.c09.load_15m(sym)
        b = b_orb.Bars(df, cm.c09.load_funding(sym))
        st = b_orb.sessions("NY", df.index, cal)
        st = st[(st.s >= 0) & (st.n > 2)].reset_index(drop=True)
        s, n = st.s.to_numpy(), st.n.to_numpy()
        for kind, fn in (("DIR", b_orb.orb_dir), ("BRK", b_orb.orb_brk)):
            t = b_orb.add_costs(fn(b, s, n), b, s)
            t = t[t.valid]
            x = np.sort(t.gross_R.to_numpy())
            k1 = max(1, round(0.01 * len(x)))
            lo, hi = np.percentile(x, [1, 99])
            add("E3", f"ORB-{kind} {sym}: sin el 1 % mejor de las operaciones", cm.summ(x[:-k1]), "R", "recálculo con b_orb.py", "recálculo")
            add("E3", f"ORB-{kind} {sym}: media winsorizada 1-99", cm.summ(np.clip(x, lo, hi)), "R", "recálculo con b_orb.py", "recálculo")
            k5 = max(1, round(0.05 * len(x)))
            add("C26", f"ORB-{kind} {sym}: sin el 5 % mejor de las operaciones", cm.summ(x[:-k5]), "R", "recálculo con b_orb.py", "recálculo")
        # per-session expectation of the maker variants exactly as verifier B defined them
        base = b_orb.orb_dir(b, s, n)
        tdir = b_orb.add_costs(base, b, s)
        o, h, l, c = b.window(s, 2)
        d = np.sign(c[:, 0] - o[:, 0])
        fill = np.where(d > 0, l[:, 1] < c[:, 0], h[:, 1] > c[:, 0])
        ok = base["valid"]
        per = np.where(fill[ok], tdir.net_mixed_R.to_numpy()[ok], 0.0)
        add("E3/C4b", f"C4b (verif. B) {sym}: neto mixto por sesión", cm.summ(per), "R", "recálculo con verify_b_crypto.py", "recálculo")
        mk = vbm.brk_maker(b, s, n, True)
        tm = b_orb.add_costs(mk, b, s)
        filled = tm.net_mixed_R.to_numpy()[mk["valid"]]
        per = np.concatenate([filled, np.zeros(mk["sessions"] - len(filled))])
        add("E3/C4", f"C4 (verif. B) {sym}: neto mixto por sesión", cm.summ(per), "R", "recálculo con verify_b_crypto.py", "recálculo")
        # M1 tails and median
        m = c_momentum.build(sym, cal)["M1"]
        g = np.sort(np.sign(m.x.to_numpy()) * m.y.to_numpy() * 1e4)
        k1 = max(1, round(0.01 * len(g)))
        lo, hi = np.percentile(g, [1, 99])
        add("E4", f"M1 {sym}: sin el 1 % mejor de las sesiones", cm.summ(g[:-k1]), "pb", "recálculo con c_momentum.py", "recálculo")
        add("E4", f"M1 {sym}: media winsorizada 1-99", cm.summ(np.clip(g, lo, hi)), "pb", "recálculo con c_momentum.py", "recálculo")
        add("E4", f"M1 {sym}: mediana", boot_stat(g, np.median), "pb", "recálculo con c_momentum.py (bootstrap de la mediana)", "recálculo")
        side = np.sign(m.x.to_numpy())
        net = side * m.y.to_numpy() * 1e4 - cm.COSTS_RT_BP["mixed"] - side * m.fund.to_numpy() * 1e4
        add("E4", f"M1 {sym}: neto mixto con el funding de cada liquidación (corrección R09)", cm.summ(net), "pb",
            "recálculo con c_momentum.py y common11.funding_between", "recálculo")
    out["voltarget"] = voltarget()
    return out


def maxdd(x: np.ndarray) -> float:
    eq = np.cumprod(1 + x)
    return float((1 - eq / np.maximum.accumulate(eq)).max())


def sharpe(x: np.ndarray) -> float:
    return float(x.mean() / x.std(ddof=1) * math.sqrt(365))


def block_indices(n: int, L: int, rng) -> np.ndarray:
    k = math.ceil(n / L)
    starts = rng.integers(0, n, size=k)
    return (starts[:, None] + np.arange(L)[None, :]).ravel()[:n] % n


def voltarget() -> dict:
    """verify_b_crypto.trend_dd_check rebuilt to keep the daily series, then bootstrapped (iid and 21-day blocks)."""
    d = cm.c09.load_1d("BTCUSDT").close.dropna()
    r = np.log(d).diff().dropna()
    w0, w1 = pd.Timestamp("2022-01-01", tz="UTC"), pd.Timestamp("2026-03-09", tz="UTC")
    rr = r[(r.index >= w0) & (r.index <= w1)]
    simple = np.expm1(rr)
    ann = math.sqrt(365)
    sig = (np.expm1(r).rolling(90, min_periods=60).std() * ann).shift(1).reindex(rr.index)
    wt = np.minimum(1.0, 0.15 / sig)
    series = {"BTC_voltarget_15pct": (wt * simple).to_numpy(), "BTC_bh": simple.to_numpy()}
    ref = J(VB / "results/verify_b_crypto.json")["trend_dd"]
    assert abs(sharpe(series["BTC_voltarget_15pct"]) - ref["causal_voltarget_15pct_sigma90"]["sharpe"]) < 1e-3
    assert abs(maxdd(series["BTC_voltarget_15pct"]) - ref["causal_voltarget_15pct_sigma90"]["maxdd"]) < 1e-3
    out = {"ventana": [str(w0.date()), str(w1.date())], "dias": len(rr), "bloque_dias": BLOCK}
    for name, x in series.items():
        rng = np.random.default_rng(cm.SEED)
        iid = [rng.integers(0, len(x), len(x)) for _ in range(cm.N_BOOT)]
        rng = np.random.default_rng(cm.SEED)
        blk = [block_indices(len(x), BLOCK, rng) for _ in range(cm.N_BOOT)]
        res = {"sharpe": sharpe(x), "maxdd": maxdd(x)}
        for lab, idx in (("iid", iid), ("bloques", blk)):
            sh = np.array([sharpe(x[i]) for i in idx])
            dd = np.array([maxdd(x[i]) for i in idx])
            res[f"sharpe_ic95_{lab}"] = [float(v) for v in np.percentile(sh, [2.5, 97.5])]
            res[f"maxdd_ic95_{lab}"] = [float(v) for v in np.percentile(dd, [2.5, 97.5])]
            res[f"maxdd_mediana_{lab}"] = float(np.median(dd))
        out[name] = res
    return out


def main() -> None:
    np.seterr(divide="ignore", invalid="ignore")
    prov = cm.provenance(FILES)
    lookups()
    extra = recompute()
    res = {"provenance": prov, "filas": ROWS, **extra}
    cm.save_json(res, "p4_h32_ic.json")
    vt = extra["voltarget"]
    L = ["# H32 (cripto) · Intervalos de confianza de las cifras que el catálogo daba sin IC", "",
         ("IC95: bootstrap por sesión u operación (percentil, 2 000 remuestreos) o Wilson para proporciones. "
         "'consulta' = el IC ya estaba en un JSON del repo; 'recálculo' = recalculado con el código de 09 o del verificador B."), "",
         "## BTC con volatilidad objetivo del 15 % (verif. B, B27)", "",
         f"Ventana {vt['ventana'][0]} a {vt['ventana'][1]} ({vt['dias']} días). Bootstrap iid por día y por bloques de {vt['bloque_dias']} días.", "",
         "| Serie | Sharpe | IC95 iid | IC95 bloques | MaxDD | Rango 95 % del MaxDD iid | Rango 95 % del MaxDD bloques |", "|---|---|---|---|---|---|---|"]
    for name in ("BTC_voltarget_15pct", "BTC_bh"):
        v = vt[name]
        L.append(f"| {name} | {v['sharpe']:.3f} | [{v['sharpe_ic95_iid'][0]:.2f}; {v['sharpe_ic95_iid'][1]:.2f}] | "
                 f"[{v['sharpe_ic95_bloques'][0]:.2f}; {v['sharpe_ic95_bloques'][1]:.2f}] | {100 * v['maxdd']:.1f} % | "
                 f"[{100 * v['maxdd_ic95_iid'][0]:.1f}; {100 * v['maxdd_ic95_iid'][1]:.1f}] % | "
                 f"[{100 * v['maxdd_ic95_bloques'][0]:.1f}; {100 * v['maxdd_ic95_bloques'][1]:.1f}] % |")
    L += ["", "## Cifras del catálogo", "", "| Sección | Cifra del catálogo | Unidad | Media | IC95 | n | t | Tipo | Fuente |",
          "|---|---|---|---|---|---|---|---|---|"]
    for r in ROWS:
        if r["unidad"] == "proporción":
            v, ci = f"{100 * r['media']:.1f} %", f"[{100 * r['lo']:.1f}; {100 * r['hi']:.1f}] %"
        else:
            nd = 3 if r["unidad"] == "R" else 1
            v = f"{r['media']:+.{nd}f}"
            ci = "—" if r["lo"] is None else f"[{r['lo']:+.{nd}f}; {r['hi']:+.{nd}f}]"
        t = "—" if r["t"] is None or (isinstance(r["t"], float) and not math.isfinite(r["t"])) else f"{r['t']:.2f}"
        L.append(f"| {r['seccion']} | {r['cifra_catalogo']} | {r['unidad']} | {v} | {ci} | {r['n']} | {t} | {r['tipo']} | {r['fuente']} |")
    (cm.RESULTS / "p4_h32_ic.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(len(ROWS), "rows;", vt["BTC_voltarget_15pct"])


if __name__ == "__main__":
    main()
