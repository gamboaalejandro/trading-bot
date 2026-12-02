"""Retroactive backfill of the day-trading trials logs (gap H07). Reads only committed result files: no market data.

Writes, with tag 'retroactivo' (data/trials/daytrade/README.md §3-§5):
- cripto_intradia.jsonl
  - the 78 tests of the 09 study (docs/daytrade/research/09_cripto/results/e_summary.json): families ORB_NY,
    ORB_UTC, MOM, FUND, CME and SHOCK, with their gross/maker/mixed/taker figures and the Holm p of that family;
  - verifier B maker-entry variants (C4b: limit at the opening-range close; C4: limit at the broken level), BTC and
    ETH (catalogo/verificacion/B/results/verify_b_crypto.json): family ORB_NY_EJEC;
  - verifier C exit variants of the NY ORB (targets of 1/2/3/5/10 R, time exits after 1/2/4 h, breakeven at 1 R),
    BTC and ETH, DIR and BRK (catalogo/verificacion/C/results/verify_c_risk_exits.json): family ORB_NY_SALIDAS.
- us100_acciones.jsonl
  - verifier A (catalogo/verificacion/A/results/open_setups.json and cfd_megacaps.json): ORB_INDICE, OPEN_DRIVE,
    NIVELES and ORB_ACCION;
  - verifier C FOMC (catalogo/verificacion/C/results/verify_c_fomc_spy.json): EVENTO_FOMC;
  - one 'perdido-aprox' summary of the lost stock research (docs/daytrade/RESUMEN_INVESTIGACION.md): PERDIDO.

Not registered (README §4): robustness of the same configuration (1-bar delay, exit one bar earlier, touch fill,
cost levels), benchmarks (BTC with volatility target, buy and hold against the kill-switch), descriptive cuts (day
types, years, stop quintiles, gap fill table) and arithmetic (Kelly, break-even cost, power). Robustness figures go
inside the metrics of the trial they belong to.

Idempotent: the same (family, params) returns the same id and identical metrics are not appended twice.
Run: python3 -I docs/daytrade/research/11_cripto_pendientes/t0_backfill_trials.py
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from common11 import REPO, wilson
from trials_daytrade import (
    AGENT,
    TAG_LOST,
    TAG_RETRO,
    open_log,
    p_two_sided,
    record_once,
)

D09 = "docs/daytrade/research/09_cripto"
VB = "docs/daytrade/catalogo/verificacion/B"
VC = "docs/daytrade/catalogo/verificacion/C"
VA = "docs/daytrade/catalogo/verificacion/A"
CRYPTO_DATA = ("Perpetuos USDT-M de Binance, 15m, 2020-09-01 a 2026-09-09: github.com/kbsingh1399/Backtesting_Data@"
               "735eb87ffafb5c431162d7fec0d9bb3bf88d6d47; sha256 de cada CSV en docs/daytrade/catalogo/DATOS_REGENERADOS.md")
SPY_DATA = ("SPY 1m 2000-2026: github.com/prsdro/spy@36c18e584a32cd3b4f119a15ef786e3a023fdcb7 data/candles_1m.csv.gz, "
            "sha256 371ed38b698322bd0119f2de34a984da524145b356c4dc8578dedc4db9406dc8")
QQQ_DATA = ("QQQ 1m SIP 2024-08-22 a 2026-08-21: github.com/ramires666/rtharb@3c95880f5b9977f84e042a4076b96669f2f8f895 "
            "data_cache/QQQ_1m.parquet (sha256 65058e81354645b79c4990f004e1d19ad586a9f28634cbfdf983135d855f8a96); "
            "CSV normalizado sha256 4a2931526ea75c6f44eb3bc7939ed0d6106f0bf7dda0075390c0c3439d0422e0")
CFD_DATA = ("CFD US100 Dukascopy 15m 2013-09 a 2023-09: github.com/TheSnowGuru/Financial-Time-Series-Data-Features@"
            "5fa48d39fd20858d6591db25e6eeee5de45ce6fd indices/nasdaq100/USATECHIDXUSD_M15.csv, sha256 "
            "d6ba6a7ba074555213697f4077994325a1420ad6e069772b46ddf019791e2db3")
MEGA_DATA = ("Megacaps 1m 2024-2026: github.com/ramires666/rtharb@3c95880f5b9977f84e042a4076b96669f2f8f895 "
             "data_cache/{SYM}_1m.parquet; sha256 en docs/daytrade/catalogo/verificacion/A/results/inputs_provenance.json")


def load(rel: str) -> dict:
    return json.loads((REPO / rel).read_text(encoding="utf-8"))


def st(d: dict | None) -> dict | None:
    """Normalise a statistic block to {n, mean, lo, hi, t, p, sharpe}. p is two-sided normal from t."""
    if not d:
        return None
    n = d.get("n")
    mean = d.get("mean")
    lo, hi = d.get("lo"), d.get("hi")
    if "ci95" in d:
        lo, hi = d["ci95"]
    t = d.get("t")
    approx = False
    if t is None and None not in (lo, hi, mean) and hi > lo:
        t = mean / ((hi - lo) / (2 * 1.959964))  # only when the source gives no t: approximate from the CI
        approx = True
    out = {"n": n, "mean": mean, "lo": lo, "hi": hi, "t": t,
           "p": d.get("p") if d.get("p") is not None else (p_two_sided(t) if t is not None else None)}
    if t is not None and n:
        out["sharpe"] = t / math.sqrt(n)
    if approx:
        out["t_aprox_desde_ic"] = True
    return {k: (round(v, 6) if isinstance(v, float) and math.isfinite(v) else (None if isinstance(v, float) else v))
            for k, v in out.items()}


def primary(m: dict, key: str, unit: str, extra: dict | None = None) -> dict:
    """Metrics payload with the primary statistic copied to top-level fields used by the DSR (README §3)."""
    s = m[key]
    out = {"metrica_primaria": key, "unidad": unit, "n": s["n"], "p": s["p"], "sharpe": s.get("sharpe"),
           "sharpe_unidad": "por_operacion", **m}
    if extra:
        out.update(extra)
    return out


# ------------------------------------------------------------------------------------------ cripto intradía
def crypto_09(log) -> list[str]:
    e = load(f"{D09}/results/e_summary.json")
    ids = []
    for i, r in enumerate(e["rows"]):
        test = r["test"]
        if test.startswith("ORB-"):
            fam = "ORB_NY" if " NY" in test else "ORB_UTC"
            rules = f"{D09}/b_orb.py"
        elif test.startswith("MOM"):
            fam, rules = "MOM", f"{D09}/c_momentum.py"
        elif test.startswith("FUND"):
            fam, rules = "FUND", f"{D09}/d_funding_weekend.py"
        elif test.startswith("CME"):
            fam, rules = "CME", f"{D09}/d_funding_weekend.py"
        else:
            fam, rules = "SHOCK", f"{D09}/d_funding_weekend.py"
        params = {"origen": "09_cripto (Holm de 78 pruebas)", "prueba": test, "simbolo": r["sym"], "unidad": r["unit"],
                  "fuente": f"{D09}/results/e_summary.json#rows[{i}]", "commit_resultado": "4cc6dce",
                  "fecha_calculo": "2026-11-30", "reglas": f"{rules} (docstring preregistrado)", "datos": CRYPTO_DATA}
        tid = log.register(fam, params, agent=AGENT, tag=TAG_RETRO)
        m = {"bruto": st(r["gross"]), "neto_maker": st(r["maker"]), "neto_mixto": st(r["mixed"]),
             "neto_taker": st(r["taker"])}
        extra = {"p_holm_familia_78": round(r["p_holm"], 6), "placebo": r["placebo"],
                 "signo_subperiodos_2020-21/2022-23/2024-26": r["subs"]}
        if "risk_bp" in r:
            extra["stop_mediano_pb"] = round(r["risk_bp"], 2)
        record_once(log, tid, primary(m, "bruto", r["unit"], extra))
        ids.append(tid)
    return ids


def crypto_verifier_b(log) -> list[str]:
    b = load(f"{VB}/results/verify_b_crypto.json")["orb"]
    ids = []
    for sym in ("BTCUSDT", "ETHUSDT"):
        d = b[sym]["DIR"]
        s, t = d["maker_limit_at_OR_close_strict"], d["maker_limit_at_OR_close_touch"]
        n_sess = s["filled_gross_R"]["n"] + s["unfilled_gross_R"]["n"]
        params = {"origen": "verificador B", "prueba": "C4b: ORB-DIR NY con límite post-only al cierre del rango",
                  "simbolo": sym, "unidad": "R",
                  "reglas": ("ORB-DIR de 09 (b_orb.py); límite post-only al cierre de la vela de 09:30-09:45 ET, válido 1 vela; "
                             "se llena solo si la vela siguiente atraviesa el precio (llenado estricto); sin vetos; salida al cierre"),
                  "fuente": f"{VB}/results/verify_b_crypto.json#orb.{sym}.DIR.maker_limit_at_OR_close_strict",
                  "commit_resultado": "d247620", "fecha_calculo": "2026-11-30", "script": f"{VB}/verify_b_crypto.py",
                  "datos": CRYPTO_DATA}
        tid = log.register("ORB_NY_EJEC", params, agent=AGENT, tag=TAG_RETRO)
        m = {"bruto_llenadas": st(s["filled_gross_R"]), "neto_mixto_llenadas": st(s["filled_mixed_R"]),
             "bruto_no_llenadas": st(s["unfilled_gross_R"])}
        extra = {"tasa_llenado_wilson": wilson(s["filled_gross_R"]["n"], n_sess),
                 "neto_mixto_por_sesion_R": s["expected_mixed_R_per_session"], "sesiones": n_sess,
                 "robustez_llenado_tocando": {"tasa_llenado": t["fill_rate"],
                                              "neto_mixto_llenadas": st(t["filled_mixed_R"]),
                                              "neto_mixto_por_sesion_R": t["expected_mixed_R_per_session"]}}
        record_once(log, tid, primary(m, "bruto_llenadas", "R", extra))
        ids.append(tid)
    for sym in ("BTCUSDT", "ETHUSDT"):
        d = b[sym]["BRK"]
        s, t = d["maker_limit_after_break_strict"], d["maker_limit_after_break_touch"]
        params = {"origen": "verificador B", "prueba": "C4: ORB-BRK NY con límite post-only en el nivel roto",
                  "simbolo": sym, "unidad": "R",
                  "reglas": ("ORB-BRK de 09 (b_orb.py); tras el primer toque no ambiguo, límite post-only en el nivel roto en la "
                             "apertura de la vela siguiente, válido 1 vela, solo si el mercado sigue más allá del nivel; llenado "
                             "estricto; stop al otro lado del rango; salida al cierre"),
                  "fuente": f"{VB}/results/verify_b_crypto.json#orb.{sym}.BRK.maker_limit_after_break_strict",
                  "commit_resultado": "d247620", "fecha_calculo": "2026-11-30", "script": f"{VB}/verify_b_crypto.py",
                  "datos": CRYPTO_DATA}
        tid = log.register("ORB_NY_EJEC", params, agent=AGENT, tag=TAG_RETRO)
        m = {"bruto_llenadas": st(s["filled_gross_R"]), "neto_mixto_llenadas": st(s["filled_mixed_R"])}
        extra = {"tasa_llenado_wilson": wilson(s["filled"], s["sessions"]), "sesiones": s["sessions"],
                 "ordenes_colocables": s["postable"], "pct_stop_en_llenadas": s["filled_stopped_pct"],
                 "neto_mixto_por_sesion_R": s["expected_mixed_R_per_session"],
                 "robustez_llenado_tocando": {"tasa_llenado": t["fill_rate_of_sessions"],
                                              "neto_mixto_llenadas": st(t["filled_mixed_R"]),
                                              "neto_mixto_por_sesion_R": t["expected_mixed_R_per_session"]}}
        record_once(log, tid, primary(m, "bruto_llenadas", "R", extra))
        ids.append(tid)
    return ids


EXIT_VARIANTS = {"target_1R": "objetivo fijo de 1R", "target_2R": "objetivo fijo de 2R", "target_3R": "objetivo fijo de 3R",
                 "target_5R": "objetivo fijo de 5R", "target_10R": "objetivo fijo de 10R",
                 "time_exit_after_1h": "salida por tiempo 1 h tras la entrada",
                 "time_exit_after_2h": "salida por tiempo 2 h tras la entrada",
                 "time_exit_after_4h": "salida por tiempo 4 h tras la entrada",
                 "breakeven_at_1R": "stop a la entrada (breakeven) al tocar +1R"}


def crypto_verifier_c(log) -> list[str]:
    c = load(f"{VC}/results/verify_c_risk_exits.json")["crypto_orb_ny"]
    ids = []
    for key in ("BTCUSDT|NY|DIR", "BTCUSDT|NY|BRK", "ETHUSDT|NY|DIR", "ETHUSDT|NY|BRK"):
        sym, _, kind = key.split("|")
        ev = c[key]["exit_variants"]
        for var, desc in EXIT_VARIANTS.items():
            v = ev[var]
            params = {"origen": "verificador C", "prueba": f"ORB-{kind} NY con {desc}", "simbolo": sym, "unidad": "R",
                      "reglas": ("ORB de 09 (b_orb.py) con la salida modificada; si stop y objetivo caen en la misma vela, "
                                 "cuenta el stop; el objetivo se llena en el nivel"),
                      "fuente": f"{VC}/results/verify_c_risk_exits.json#crypto_orb_ny.{key}.exit_variants.{var}",
                      "commit_resultado": "c8abe67", "fecha_calculo": "2026-11-30", "script": f"{VC}/verify_c_risk_exits.py",
                      "datos": CRYPTO_DATA,
                      "nota": ("El verificador C lo llamó diagnóstico; cuenta como ensayo porque el catálogo lo usó para "
                               "decidir S3, S5 y S6 (H07)")}
            tid = log.register("ORB_NY_SALIDAS", params, agent=AGENT, tag=TAG_RETRO)
            m = {"bruto": st(v["gross"]), "neto_mixto": st(v["net_mixed"]), "neto_taker": st(v["net_taker"])}
            extra = {"pct_salidas_por_stop": v["stopped_pct"], "pct_objetivo_tocado": v["target_hit_pct"],
                     "referencia_sin_objetivo_bruto": st(ev["base_no_target_exit_at_close"]["gross"])}
            record_once(log, tid, primary(m, "bruto", "R", extra))
            ids.append(tid)
    return ids


# ------------------------------------------------------------------------------------------ US100 y acciones
def us_orb_index(log) -> list[str]:
    a = load(f"{VA}/results/open_setups.json")
    ids = []
    ctxs = {"all_days": "todos los días", "gap": "solo |gap| >= 0.25 ATR", "inside": "solo tras inside day",
            "inside_without_gap": "inside day sin gap", "gap_or_inside": "gap o inside day (contexto de C1)"}
    for inst, data, years in (("SPY_2001_2026", SPY_DATA, "2001-2026"), ("QQQ_2024_2026", QQQ_DATA, "2024-2026")):
        for setup in ("ORB5_BRK", "ORB5_DIR"):
            blk = a[inst][setup]
            for ctx, desc in ctxs.items():
                params = {"origen": "verificador A", "prueba": f"{setup.replace('ORB5_', 'ORB-5 ')} {desc}",
                          "instrumento": inst.split("_")[0], "periodo": years, "unidad": "R",
                          "reglas": f"{VA}/verify_open_setups.py (docstring)",
                          "fuente": f"{VA}/results/open_setups.json#{inst}.{setup}.{ctx}", "commit_resultado": "83991fc",
                          "fecha_calculo": "2026-11-30", "datos": data}
                tid = log.register("ORB_INDICE", params, agent=AGENT, tag=TAG_RETRO)
                x = blk[ctx]
                if "gross" in x:
                    m = {"bruto": st(x["gross"]), "bruto_pb": st(x.get("gross_pb")),
                         "neto_cfd_0.64pb": st(x.get("net_cfd_0.64pb_rt")), "neto_cfd_1.6pb": st(x.get("net_cfd_1.6pb_rt")),
                         "neto_2pb": st(x.get("net_2pb_rt")), "neto_0.01usd_accion_lado": st(x.get("net_0.01usd_per_share_side"))}
                else:
                    m = {"bruto": st(x)}
                extra = {}
                if ctx == "gap":
                    extra["p_placebo_filtro"] = blk.get("p_filter_gap")
                if ctx == "inside":
                    extra["p_placebo_filtro"] = blk.get("p_filter_inside")
                if f"{ctx}_sub" in blk:
                    extra["subperiodos"] = {k: st(v.get("gross", v)) for k, v in blk[f"{ctx}_sub"].items()}
                record_once(log, tid, primary({k: v for k, v in m.items() if v}, "bruto", "R", extra))
                ids.append(tid)
    cfd = load(f"{VA}/results/cfd_megacaps.json")["US100_CFD_2013_2023"]
    for setup in ("ORB15_BRK", "ORB15_DIR"):
        blk = cfd[setup]
        for ctx, desc in (("all", "todos los días"), ("gap", "solo |gap| >= 0.25 ATR"), ("inside", "solo tras inside day"),
                          ("inside_without_gap", "inside day sin gap")):
            params = {"origen": "verificador A", "prueba": f"{setup.replace('ORB15_', 'ORB-15 ')} {desc}",
                      "instrumento": "CFD US100", "periodo": "2013-2023", "unidad": "R",
                      "reglas": f"{VA}/verify_cfd_megacaps.py (docstring)",
                      "fuente": f"{VA}/results/cfd_megacaps.json#US100_CFD_2013_2023.{setup}.{ctx}",
                      "commit_resultado": "dae7632", "fecha_calculo": "2026-11-30", "datos": CFD_DATA}
            tid = log.register("ORB_INDICE", params, agent=AGENT, tag=TAG_RETRO)
            x = blk[ctx]
            if "gross" in x:
                m = {"bruto": st(x["gross"]), "bruto_pb": st(x.get("gross_pb")), "neto_0.35pb": st(x.get("net_0.35pb")),
                     "neto_0.64pb": st(x.get("net_0.64pb"))}
                extra = {"stop_mediano_pb": x.get("median_stop_pb")}
            else:
                m, extra = {"bruto": st(x)}, {}
            if ctx == "gap":
                extra["p_placebo_filtro"] = blk.get("p_filter_gap")
                extra["subperiodos"] = {k: st(v.get("gross", v)) for k, v in blk["gap_sub"].items()}
                extra["pct_dias_ambiguos"] = blk.get("ambiguous_share")
            if ctx == "inside":
                extra["p_placebo_filtro"] = blk.get("p_filter_inside")
            record_once(log, tid, primary(m, "bruto", "R", extra))
            ids.append(tid)
    return ids


def us_open_drive_levels(log) -> list[str]:
    a = load(f"{VA}/results/open_setups.json")
    ids = []
    for inst, data, years in (("SPY_2001_2026", SPY_DATA, "2001-2026"), ("QQQ_2024_2026", QQQ_DATA, "2024-2026")):
        od = a[inst]["open_drive"]
        for ctx, desc in (("gross", "todos los días"), ("without_gap_or_inside", "sin gap ni inside day (su uso en C1)")):
            params = {"origen": "verificador A", "prueba": f"Open drive a las 10:00, {desc}", "instrumento": inst.split("_")[0],
                      "periodo": years, "unidad": "R", "reglas": f"{VA}/verify_open_setups.py (docstring)",
                      "fuente": f"{VA}/results/open_setups.json#{inst}.open_drive.{ctx}", "commit_resultado": "83991fc",
                      "fecha_calculo": "2026-11-30", "datos": data}
            tid = log.register("OPEN_DRIVE", params, agent=AGENT, tag=TAG_RETRO)
            if ctx == "gross":
                m = {"bruto": st(od["gross"]), "bruto_pb": st(od["gross_pb"]), "neto_2pb": st(od["net_2pb_rt"]),
                     "neto_cfd_0.64pb": st(od["net_cfd_0.64pb_rt"]), "neto_cfd_1.6pb": st(od["net_cfd_1.6pb_rt"])}
                extra = {"subperiodos": {k: st(v) for k, v in od["sub"].items()}, "stop_mediano_pb": od["median_stop_pb"],
                         "frecuencia": od["share_of_sessions"]}
            else:
                m, extra = {"bruto": st(od[ctx])}, {}
            record_once(log, tid, primary(m, "bruto", "R", extra))
            ids.append(tid)
        for lvl, desc in (("level_PDH_PDL", "máximo/mínimo del día previo"), ("level_premarket_HL", "máximo/mínimo del pre-market")):
            x = a[inst][lvl]
            params = {"origen": "verificador A", "prueba": f"Fade del primer toque del {desc} tras las 09:35 frente a 300 niveles placebo",
                      "instrumento": inst.split("_")[0], "periodo": years, "unidad": "ATR a 30 min",
                      "reglas": f"{VA}/verify_open_setups.py (level_test)",
                      "fuente": f"{VA}/results/open_setups.json#{inst}.{lvl}", "commit_resultado": "83991fc",
                      "fecha_calculo": "2026-11-30", "datos": data}
            tid = log.register("NIVELES", params, agent=AGENT, tag=TAG_RETRO)
            m = {"metrica_primaria": "p_placebo", "unidad": "ATR", "n": x["n_events"], "p": x["p_placebo_ge_actual"],
                 "p_tipo": "unilateral, p(placebo >= real) con 300 conjuntos de niveles al azar", "sharpe": None,
                 "fade_medio_atr": x["fade_mean_atr"], "pct_reversiones": x["reversal_share"],
                 "media_placebo_atr": x["placebo_mean_of_means"]}
            record_once(log, tid, m)
            ids.append(tid)
    return ids


def us_megacaps(log) -> list[str]:
    mc = load(f"{VA}/results/cfd_megacaps.json")["megacaps_2024_2026"]
    ids = []
    for sym in ("NVDA", "AAPL", "MSFT", "GOOGL", "AMZN", "AVGO", "TSLA", "META", "AMD"):
        for setup in ("BRK", "DIR"):
            x = mc[sym][setup]
            for ctx, desc in (("all", "todos los días"), ("gap", "solo |gap| >= 0.25 ATR")):
                params = {"origen": "verificador A", "prueba": f"ORB-5 {setup} por acción, {desc}", "instrumento": sym,
                          "periodo": "2024-2026", "unidad": "R", "reglas": f"{VA}/verify_cfd_megacaps.py (docstring)",
                          "fuente": f"{VA}/results/cfd_megacaps.json#megacaps_2024_2026.{sym}.{setup}",
                          "commit_resultado": "dae7632", "fecha_calculo": "2026-11-30", "datos": MEGA_DATA}
                tid = log.register("ORB_ACCION", params, agent=AGENT, tag=TAG_RETRO)
                if ctx == "all":
                    m = {"bruto": st(x["gross"]), "neto_4pb": st(x["net_4pb"]), "neto_8pb": st(x["net_8pb"]),
                         "neto_12pb": st(x["net_12pb"])}
                    extra = {"stop_mediano_pb": x["median_stop_pb"]}
                else:
                    m, extra = {"bruto": st(x["gap_gross"]), "neto_8pb": st(x["gap_net_8pb"])}, {}
                record_once(log, tid, primary(m, "bruto", "R", extra))
                ids.append(tid)
    for setup in ("BRK", "DIR"):
        x = mc[f"portfolio_equal_weight_net_8pb_{setup}"]
        params = {"origen": "verificador A", "prueba": f"ORB-5 {setup}: cartera equiponderada de las 9 megacaps (neto 8 pb)",
                  "instrumento": "9 megacaps", "periodo": "2024-2026", "unidad": "R por día",
                  "reglas": f"{VA}/verify_cfd_megacaps.py (docstring)",
                  "fuente": f"{VA}/results/cfd_megacaps.json#megacaps_2024_2026.portfolio_equal_weight_net_8pb_{setup}",
                  "commit_resultado": "dae7632", "fecha_calculo": "2026-11-30", "datos": MEGA_DATA}
        tid = log.register("ORB_ACCION", params, agent=AGENT, tag=TAG_RETRO)
        record_once(log, tid, primary({"neto_8pb": st(x)}, "neto_8pb", "R por día",
                                      {"max_abs_t_accion_individual": mc[f"max_abs_t_single_stock_net_8pb_{setup}"]}))
        ids.append(tid)
    return ids


def us_fomc(log) -> list[str]:
    f = load(f"{VC}/results/verify_c_fomc_spy.json")
    ids = []
    for setup in ("DIR", "BRK"):
        o = f["orb5_fomc"][setup]
        for var, desc, base, diff in (
                ("fomc_exit_close", "días de FOMC, salida a las 15:55", "non_fomc_exit_close", "diff_fomc_minus_non_fomc_exit_close"),
                ("fomc_flat_13h55", "días de FOMC, plano a las 13:55", "non_fomc_flat_13h55_same_rule",
                 "diff_fomc_flat_13h55_minus_non_fomc_exit_close")):
            params = {"origen": "verificador C", "prueba": f"ORB-5 {setup} de SPY en {desc}", "instrumento": "SPY",
                      "periodo": f"{f['first']} a {f['last']}", "unidad": "R", "reglas": f"{VC}/verify_c_fomc_spy.py (docstring)",
                      "fuente": f"{VC}/results/verify_c_fomc_spy.json#orb5_fomc.{setup}.{var}", "commit_resultado": "f31f910",
                      "fecha_calculo": "2026-11-30", "datos": SPY_DATA}
            tid = log.register("EVENTO_FOMC", params, agent=AGENT, tag=TAG_RETRO)
            m = {"bruto": st(o[var]), "resto_de_dias": st(o[base])}
            extra = {"diferencia_frente_al_resto": {"diff": o[diff]["diff"], "ci95": o[diff]["ci95"]}}
            record_once(log, tid, primary(m, "bruto", "R", extra))
            ids.append(tid)
    return ids


# Configurations with their own figure that RESUMEN_INVESTIGACION.md cites (§2-§4 and §6). The count is a lower
# bound: the ~500 KB of lost reports may hold more cuts. Upper bound [OPINIÓN]: levels 5 x 2 instruments = 10; ORB-5
# per stock 9 x 2 versions x 2 contexts = 36; index ORB-5 (SPY) 3 contexts x 2 versions = 6; CFD US100/US500 x
# gap/inside = 4; open drive 1; first-candle 1; FOMC 2; macro surprise 1; composite context 1 -> 62.
LOST_ITEMS = [
    ("§2.1", "ORB-5 SPY con |gap| >= 0.25 ATR (frente a sin gap)"),
    ("§2.1", "ORB-15 CFD US100 con gap frente a sin gap"),
    ("§2.2", "ORB-5 SPY tras inside day"),
    ("§2.2", "Inside day en CFD US100"),
    ("§2.2", "Inside day en CFD US500"),
    ("§2.3", "Open drive SPY"),
    ("§2", "Máximo/mínimo del día previo (placebo)"),
    ("§2", "Máximo/mínimo del pre-market (placebo)"),
    ("§2", "Pivotes clásicos (placebo)"),
    ("§2", "Camarilla (placebo)"),
    ("§2", "Fade de las bandas de VWAP (placebo)"),
    ("§2", "First-candle rule neta de costes"),
    ("§3", "ORB-5 por acción: NVDA"), ("§3", "ORB-5 por acción: AAPL"), ("§3", "ORB-5 por acción: MSFT"),
    ("§3", "ORB-5 por acción: GOOGL"), ("§3", "ORB-5 por acción: AMZN"), ("§3", "ORB-5 por acción: AVGO"),
    ("§3", "ORB-5 por acción: TSLA"), ("§3", "ORB-5 por acción: META"), ("§3", "ORB-5 por acción: AMD"),
    ("§3", "Cartera equiponderada de las 9 acciones"),
    ("§3", "Porcentaje de decisión: índice ORB-5 con gap (modelo jerárquico)"),
    ("§4", "ORB-5 SPY en días de FOMC"),
    ("§4", "Regla de FOMC: sin entradas desde las 13:30 y plano a las 13:55"),
    ("§4", "Dirección de la sorpresa macro como señal"),
    ("§6", "ORB-5 de ruptura con contexto (inside day o gap) + open drive"),
]


def us_lost(log) -> str:
    params = {"origen": "investigación de acciones y US100 de 2026-11-13; scripts e informes perdidos al reciclarse el contenedor",
              "fuente": "docs/daytrade/RESUMEN_INVESTIGACION.md", "commit_fuente": "78bce8d",
              "n_equivalente": len(LOST_ITEMS), "n_cota_superior": 62,
              "metodo": ("n_equivalente = configuraciones con cifra propia que cita el RESUMEN (lista en 'recuento'); "
                         "n_cota_superior = recuento de todas las combinaciones plausibles de esas ideas [OPINIÓN]"),
              "recuento": [f"{sec}: {txt}" for sec, txt in LOST_ITEMS],
              "solape": ("El verificador A repitió parte de estas ideas (ORB-5 con gap, inside day, open drive, niveles, "
                         "megacaps): se cuentan dos veces a propósito, porque un N mayor solo hace el DSR más exigente")}
    tid = log.register("PERDIDO", params, agent=AGENT, tag=TAG_LOST)
    record_once(log, tid, {"metrica_primaria": None, "n": None, "p": None, "sharpe": None,
                           "nota": "Sin cifras reproducibles: las del RESUMEN están marcadas como [CÁLCULO†] en el catálogo"})
    return tid


def main() -> None:
    cr = open_log("cripto_intradia")
    out = {"cripto_intradia": {}, "us100_acciones": {}}
    out["cripto_intradia"]["09"] = crypto_09(cr)
    out["cripto_intradia"]["verif_B"] = crypto_verifier_b(cr)
    out["cripto_intradia"]["verif_C"] = crypto_verifier_c(cr)
    cr.verify()
    us = open_log("us100_acciones")
    out["us100_acciones"]["indices"] = us_orb_index(us)
    out["us100_acciones"]["open_drive_niveles"] = us_open_drive_levels(us)
    out["us100_acciones"]["megacaps"] = us_megacaps(us)
    out["us100_acciones"]["fomc"] = us_fomc(us)
    out["us100_acciones"]["perdido"] = [us_lost(us)]
    us.verify()
    for area, d in out.items():
        print(area, {k: len(v) for k, v in d.items()}, "total", sum(len(v) for v in d.values()))


if __name__ == "__main__":
    main()
