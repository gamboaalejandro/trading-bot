"""H12: the two untested pieces of combination C13 (ETH "M1 with catastrophe stop") and C4b under equal conditions.

PREREG (below) is the preregistration, written and pushed to git before this script was first run. The script
registers the trial in data/trials/daytrade/cripto_intradia.jsonl (family M1_OPER) BEFORE loading any market data,
then computes and appends the metrics. The C4b recomputation under the template conditions is robustness of the
already registered C4b trial (ORB_NY_EJEC, verifier B) and is appended as metrics of that trial, not as a new one.

Outputs (results/): p1_c13_c4b.json, p1_c13_c4b.md, trades_C13_ETHUSDT.csv, trades_C13taker_ETHUSDT.csv,
trades_C4b_ETHUSDT.csv, trades_C4btaker_ETHUSDT.csv, sessions_C13_C4b_ETHUSDT.csv.
Run: python3 -I docs/daytrade/research/11_cripto_pendientes/p1_c13_catstop_fill.py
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

SYMBOL = "ETHUSDT"
RISK = 0.0010        # P1: 0.10 % of equity at the stop (C13 and C4b templates)
LEV_CAP = 1.5        # P3: notional / equity <= 1.5 in BTC/ETH (config/risk_limits.yml), size reduced
STOP_ATR = 1.0       # C13 catastrophe stop in ATR14(D-1)
FILES = [f"futures/{SYMBOL}_15m.csv", f"futures/{SYMBOL}_1d.csv", f"funding/{SYMBOL}.csv"]

PREREG = {
    "id": "C13-historico-H12",
    "hueco": "H12",
    "plantilla": "docs/daytrade/catalogo/ejemplos/binance_futures_eth_m1_catstop.yaml",
    "hipotesis": ("M1 de ETH conserva un neto mixto positivo por sesión con la entrada post-only real (modelo de "
                  "llenado) y con un stop de catástrofe a 1.0 ATR14 diario de D-1."),
    "datos": {"simbolo": SYMBOL, "fuente": cm.DATA_SOURCE, "archivos": FILES,
              "sha256": "comprobados contra docs/daytrade/catalogo/DATOS_REGENERADOS.md al ejecutar",
              "periodo": "2020-09-01 a 2026-09-09: todo el histórico local; NO es fuera de muestra",
              "calendario": "docs/daytrade/research/09_cripto/calendar_xnys.csv (exchange_calendars XNYS)",
              "eventos": "docs/daytrade/research/09_cripto/events_us.csv (FOMC e IPC; fechas no confirmadas una a una)"},
    "sesiones": ("días hábiles completos de NYSE (sin medias jornadas), sin FOMC ni IPC, con todas las velas de 15 min "
                 "de 09:30 a 15:45 ET y con ATR14 de D-1 definido; las mismas sesiones para C13 y C4b"),
    "senal": "r = cierre de la vela de 10:15-10:30 ET / apertura de la vela de 09:30 ET - 1; lado = signo(r); r = 0 no opera",
    "entrada": ("límite post-only al precio L = cierre de la vela de 10:15-10:30, válido en la vela de 10:30-10:45; se "
                "llena solo si esa vela atraviesa L (mínimo < L en largos, máximo > L en cortos); si no se llena no se "
                "opera y la sesión cuenta 0"),
    "atr": ("ATR14 de Wilder sobre las velas diarias UTC del perpetuo: TR = max(H, C_ant) - min(L, C_ant); semilla = "
            "media simple de los 14 primeros TR; después ATR = ATR_ant + (TR - ATR_ant)/14; las velas diarias que faltan "
            "se saltan sin rellenar; se usa el valor de la vela del día UTC anterior a la sesión (D-1); si falta, no se opera"),
    "stop": ("STOP_MARKET reduceOnly a L - lado x 1.0 x ATR14(D-1), activo desde la vela del llenado (si esa vela toca "
             "el stop, cuenta como stop: peor caso); si una vela abre más allá del stop, se llena en la apertura"),
    "salida": "por tiempo al cierre de la vela de 15:30-15:45 ET; sin objetivo y sin breakeven",
    "costes_ida_vuelta_pb": {"maker": 4.0, "mixto": 9.0, "taker": 14.0},
    "escenarios": {"maker": "modelo de llenado, 4 pb (cota inalcanzable: las salidas son taker)",
                   "mixto": "modelo de llenado, 9 pb = 2 maker + 5 taker + 2 de slippage",
                   "taker": "entrada a mercado en L en todas las sesiones (sin modelo de llenado), 14 pb"},
    "funding": "se cobra en cada liquidación 00/08/16 UTC con la posición abierta (signo: el largo paga el positivo)",
    "metrica_primaria": "neto mixto medio por sesión operable, en pb del nocional, IC95 bootstrap por sesión",
    "p_para_holm": "p bilateral (normal) del bruto medio por sesión operable, con stop y modelo de llenado",
    "descomposicion_preregistrada": {
        "D0": "M1 con las reglas de 09 (todos los días completos de NYSE, salida al cierre): debe reproducir 21.8 pb",
        "D1": "condiciones de la plantilla (sesiones, señal, salida 15:45), entrada a mercado en L, sin stop",
        "D2": "D1 con el modelo de llenado post-only, sin stop",
        "D3": "D2 con el stop de catástrofe = C13 (el ensayo)"},
    "criterios": {
        "a_stop": ("pasa si el neto mixto por sesión de D3 >= 2/3 del de D2 (mismas sesiones y llenado), cuando D2 > 0; "
                   "si no, la pieza 'stop a 1 ATR' queda refutada para M1 (refuted_if de la plantilla)"),
        "b_llenado": "descriptivo: tasa de llenado (Wilson) y selección adversa = bruto de las no llenadas frente a las llenadas",
        "nivel_C13": ("✅ propuesto (pendiente de reproducción independiente) si: IC95 del neto mixto por sesión > 0, "
                      "p de Holm del bruto en la familia ampliada < 0.05, mismo signo del bruto en 2020-21, 2022-23 y "
                      "2024-26, y (a) pasa. ⚠️ si el neto mixto medio > 0 pero falla alguna de las otras. 🗑️ si el neto "
                      "mixto medio <= 0 o (a) falla."),
        "comparacion_C4b": ("diferencia pareada por sesión del rendimiento sobre el capital (P1 0.10 % de riesgo al stop, "
                            "P3 nocional <= 1.5x, coste mixto) y del Sharpe por sesión; una domina solo si el IC95 "
                            "bootstrap pareado de la diferencia excluye el 0; si no, ninguna domina")},
    "C4b_mismas_condiciones": ("vela de 09:30-09:45 ET; lado = color; límite post-only en su cierre, válido en la vela de "
                               "09:45-10:00, llenado estricto; stop en el extremo opuesto del rango; mismas sesiones, salida, "
                               "costes, funding y tamaño. Es robustez del ensayo C4b ya registrado (ORB_NY_EJEC), no un ensayo nuevo"),
    "robustez": ["costes x2 (mixto 18 pb)", "llenado tocando (<= / >=)", "una vela de retraso", "funding x2",
                 "sin el 1 % mejor de las sesiones", "subperiodos y años"],
    "tamano": {"riesgo_por_operacion": RISK, "tope_apalancamiento": LEV_CAP, "stop_atr": STOP_ATR},
    "cuenta_como_ensayos": 1,
    "familia": "M1_OPER",
}


# ------------------------------------------------------------------------------------------ simulation
def run_c13(b: cm.Bars, s: int, m: int, atr: float, fill_model: bool, use_stop: bool, strict: bool = True,
            delay: int = 0) -> dict | None:
    """One C13 session. s = bar of 09:30 ET, m = bar of 15:30-15:45 ET (exit at its close)."""
    o, h, l, c = b.o, b.h, b.l, b.c
    r = c[s + 3] / o[s] - 1.0
    side = int(np.sign(r))
    if side == 0:
        return {"side": 0, "traded": False}
    j = s + 4 + delay
    L = c[j - 1]
    if fill_model:
        filled = (l[j] < L if strict else l[j] <= L) if side > 0 else (h[j] > L if strict else h[j] >= L)
    else:
        filled = True
    out = {"side": side, "signal_r": r, "L": L, "entry_bar": j, "atr": atr, "stop_bp": atr / L * 1e4, "filled": bool(filled)}
    if not filled:
        out["traded"] = False
        out["unfilled_gross_bp"] = side * (c[m] - L) / L * 1e4  # what the missed trade would have made (no stop)
        return out
    exit_bar, exit_px, reason = m, c[m], "time"
    if use_stop:
        S = L - side * STOP_ATR * atr
        k = cm.first_hit(l if side > 0 else h, S, side, j, m)
        if k >= 0:
            exit_bar, reason = k, "stop"
            exit_px = min(S, o[k]) if side > 0 else max(S, o[k])
        out["stop_px"] = S
    gross_bp = side * (exit_px - L) / L * 1e4
    fund_bp = side * b.funding(j, exit_bar) * 1e4
    out.update({"traded": True, "exit_bar": exit_bar, "exit_px": exit_px, "reason": reason, "gross_bp": gross_bp,
                "fund_bp": fund_bp, "R": gross_bp / out["stop_bp"]})
    return out


def run_c4b(b: cm.Bars, s: int, m: int, fill_model: bool, strict: bool = True, delay: int = 0) -> dict | None:
    """One C4b session. Range bar = s (09:30-09:45 ET); stop at its opposite extreme; exit at the close of bar m."""
    o, h, l, c = b.o, b.h, b.l, b.c
    side = int(np.sign(c[s] - o[s]))
    if side == 0:
        return {"side": 0, "traded": False}
    S = l[s] if side > 0 else h[s]
    j = s + 1 + delay
    L = c[j - 1]
    if delay > 0:  # the stop must not be touched between the range close and the delayed order
        pre = cm.first_hit(l if side > 0 else h, S, side, s + 1, j - 1)
        if pre >= 0 or side * (L - S) <= 0:
            return {"side": side, "traded": False, "skipped_stop_before_entry": True}
    risk_bp = side * (L - S) / L * 1e4
    if fill_model:
        filled = (l[j] < L if strict else l[j] <= L) if side > 0 else (h[j] > L if strict else h[j] >= L)
    else:
        filled = True
    out = {"side": side, "L": L, "entry_bar": j, "stop_px": S, "stop_bp": risk_bp, "filled": bool(filled)}
    if not filled:
        out["traded"] = False
        out["unfilled_gross_bp"] = side * (c[m] - L) / L * 1e4
        return out
    k = cm.first_hit(l if side > 0 else h, S, side, j, m)
    if k >= 0:
        exit_bar, reason = k, "stop"
        exit_px = min(S, o[k]) if side > 0 else max(S, o[k])
    else:
        exit_bar, exit_px, reason = m, c[m], "time"
    gross_bp = side * (exit_px - L) / L * 1e4
    fund_bp = side * b.funding(j, exit_bar) * 1e4
    out.update({"traded": True, "exit_bar": exit_bar, "exit_px": exit_px, "reason": reason, "gross_bp": gross_bp,
                "fund_bp": fund_bp, "R": gross_bp / risk_bp})
    return out


def session_frame(b: cm.Bars, sess: pd.DataFrame, rows: list[dict], cost_bp: float, fund_mult: float = 1.0) -> pd.DataFrame:
    """Per-session table: traded sessions carry their net values; untraded ones count 0 (per-session metric)."""
    t = pd.DataFrame(rows, index=sess.index)
    t["traded"] = t["traded"].fillna(False).astype(bool)
    for col in ("gross_bp", "fund_bp", "R", "stop_bp"):
        if col not in t:
            t[col] = np.nan
    t["net_bp"] = np.where(t.traded, t.gross_bp - cost_bp - fund_mult * t.fund_bp, 0.0)
    t["gross_bp_sess"] = np.where(t.traded, t.gross_bp, 0.0)
    t["R_net"] = np.where(t.traded, t.net_bp / t.stop_bp, 0.0)
    t["R_gross"] = np.where(t.traded, t.R, 0.0)
    notional = np.minimum(RISK / (t.stop_bp / 1e4), LEV_CAP)
    t["notional_x"] = np.where(t.traded, notional, 0.0)
    t["equity_bp"] = np.where(t.traded, notional * t.net_bp, 0.0)  # bp of equity
    return t


def block(t: pd.DataFrame) -> dict:
    """Per-session and per-trade statistics of one scenario."""
    tr = t[t.traded]
    out = {"sessions": int(len(t)), "trades": int(len(tr)),
           "per_session": {"gross_bp": cm.summ(t.gross_bp_sess), "net_bp": cm.summ(t.net_bp),
                           "R_net": cm.summ(t.R_net), "R_gross": cm.summ(t.R_gross), "equity_bp": cm.summ(t.equity_bp)},
           "per_trade": {"gross_bp": cm.summ(tr.gross_bp), "net_bp": cm.summ(tr.net_bp), "R_gross": cm.summ(tr.R),
                         "R_net": cm.summ(tr.R_net), "fund_bp_mean": float(tr.fund_bp.mean()) if len(tr) else None,
                         "stop_bp_median": float(tr.stop_bp.median()) if len(tr) else None,
                         "notional_x_mean": float(tr.notional_x.mean()) if len(tr) else None,
                         "notional_x_capped_share": float((tr.notional_x >= LEV_CAP - 1e-12).mean()) if len(tr) else None}}
    if "reason" in tr:
        out["stops"] = cm.wilson(int((tr.reason == "stop").sum()), len(tr))
        st = tr[tr.reason == "stop"]
        out["stopped_R_gross"] = cm.summ(st.R) if len(st) >= 5 else {"n": int(len(st)), "mean": float(st.R.mean()) if len(st) else None}
    years = pd.DatetimeIndex(t.index).year
    out["per_session_by_year_gross_bp"] = {int(y): cm.summ(t.gross_bp_sess[years == y]) for y in sorted(set(years))}
    sp = cm.subperiod_of(t.index)
    out["per_session_by_subperiod"] = {p: {"gross_bp": cm.summ(t.gross_bp_sess[sp == p]), "net_bp": cm.summ(t.net_bp[sp == p])}
                                       for p in cm.SUBPERIODS}
    x = np.sort(t.net_bp.to_numpy())
    k1 = max(1, int(round(0.01 * len(x))))
    out["net_bp_without_top1pct_sessions"] = cm.summ(x[:-k1])
    out["sharpe_session_annual"] = (float(t.equity_bp.mean() / t.equity_bp.std(ddof=1) * np.sqrt(252))
                                    if t.equity_bp.std(ddof=1) > 0 else None)
    return out


def sharpe_diff_boot(a: np.ndarray, b: np.ndarray, seed: int = cm.SEED, n_boot: int = cm.N_BOOT) -> dict:
    """Paired bootstrap over sessions of Sharpe(a) - Sharpe(b) (per session, annualised with sqrt(252))."""
    rng = np.random.default_rng(seed)
    n = len(a)
    idx = rng.integers(0, n, size=(n_boot, n))
    sa = a[idx].mean(1) / a[idx].std(1, ddof=1)
    sb = b[idx].mean(1) / b[idx].std(1, ddof=1)
    d = (sa - sb) * np.sqrt(252)
    obs = (a.mean() / a.std(ddof=1) - b.mean() / b.std(ddof=1)) * np.sqrt(252)
    lo, hi = np.nanpercentile(d, [2.5, 97.5])
    return {"n": n, "diff": float(obs), "lo": float(lo), "hi": float(hi)}


def trades_csv(b: cm.Bars, t: pd.DataFrame, name: str, combo: str, costs: dict) -> None:
    tr = t[t.traded].copy()
    out = pd.DataFrame({
        "fecha": [d.strftime("%Y-%m-%d") for d in tr.index], "simbolo": SYMBOL, "combinacion": combo,
        "lado": tr.side.astype(int), "vela_entrada_utc": [b.grid[int(j)].isoformat() for j in tr.entry_bar],
        "vela_salida_utc": [b.grid[int(k)].isoformat() for k in tr.exit_bar],
        "precio_entrada": tr.L, "precio_salida": tr.exit_px, "motivo_salida": tr.reason, "stop_pb": tr.stop_bp.round(3),
        "R_bruto": tr.R.round(5), "pb_bruto": tr.gross_bp.round(4), "funding_pb": tr.fund_bp.round(4)})
    for k, c in costs.items():
        out[f"coste_ida_vuelta_pb_{k}"] = c
        out[f"pb_neto_{k}"] = (tr.gross_bp - c - tr.fund_bp).round(4).to_numpy()
        out[f"R_neto_{k}"] = ((tr.gross_bp - c - tr.fund_bp) / tr.stop_bp).round(5).to_numpy()
    out["nocional_x_P1_0.10_P3_1.5"] = np.minimum(RISK / (tr.stop_bp / 1e4), LEV_CAP).round(5).to_numpy()
    for k in costs:
        out[f"capital_pb_{k}"] = (out["nocional_x_P1_0.10_P3_1.5"] * out[f"pb_neto_{k}"]).round(5)
    (cm.RESULTS / name).write_text(out.to_csv(index=False, lineterminator="\n"), encoding="utf-8")


# ------------------------------------------------------------------------------------------ main
def main() -> None:
    log = open_log("cripto_intradia")
    tid = log.register("M1_OPER", PREREG, agent=AGENT, tag=TAG_PREREG)  # before touching any market data
    c4b_id = next(r["id"] for r in log.trials("ORB_NY_EJEC")
                  if r["params"]["simbolo"] == SYMBOL and r["params"]["prueba"].startswith("C4b"))
    prov = cm.provenance(FILES)
    b = cm.Bars(SYMBOL)
    atr = cm.wilder_atr_daily(SYMBOL)
    sess = cm.nyse_sessions(veto_events=True, full_days_only=True)
    s_idx = b.idx(sess.open_utc)
    m_idx = b.idx(sess.close_utc - 2 * cm.BAR)   # bar 15:30-15:45 ET
    atr_prev = atr.reindex(sess.index - pd.Timedelta(days=1)).to_numpy()
    ok = np.array([s >= 0 and m >= 0 and b.complete(s, m) for s, m in zip(s_idx, m_idx)]) & np.isfinite(atr_prev)
    excl = {"sesiones_calendario_sin_eventos": int(len(sess)), "fuera_de_datos_o_incompletas": int((~ok).sum())}
    sess, s_idx, m_idx, atr_prev = sess[ok], s_idx[ok], m_idx[ok], atr_prev[ok]

    def c13(fill, stop, strict=True, delay=0):
        return [run_c13(b, s, m, a, fill, stop, strict, delay) for s, m, a in zip(s_idx, m_idx, atr_prev)]

    def c4b(fill, strict=True, delay=0):
        return [run_c4b(b, s, m, fill, strict, delay) for s, m in zip(s_idx, m_idx)]

    C = cm.COSTS_RT_BP
    res = {"preregistro_trial_id": tid, "c4b_trial_id": c4b_id, "provenance": prov, "sesiones": excl,
           "sesiones_operables": int(len(sess)), "periodo": [str(sess.index.min().date()), str(sess.index.max().date())]}

    # D0: replica of 09 M1 (all full NYSE days, exit at the close) as a sanity check
    import c_momentum  # noqa: E402
    d0 = c_momentum.build(SYMBOL, c_momentum.load_calendar())["M1"]
    g0 = np.sign(d0.x.to_numpy()) * d0.y.to_numpy() * 1e4
    res["D0_replica_09_gross_bp"] = cm.summ(g0)

    rows = {"D1": c13(False, False), "D2": c13(True, False), "D3": c13(True, True), "D3_taker": c13(False, True),
            "D3_touch": c13(True, True, strict=False), "D3_delay1": c13(True, True, delay=1)}
    T = {"D1_taker": session_frame(b, sess, rows["D1"], C["taker"]),
         "D1_mixed_all_filled": session_frame(b, sess, rows["D1"], C["mixed"]),
         "D2_maker": session_frame(b, sess, rows["D2"], C["maker"]),
         "D2_mixed": session_frame(b, sess, rows["D2"], C["mixed"]),
         "C13_maker": session_frame(b, sess, rows["D3"], C["maker"]),
         "C13_mixed": session_frame(b, sess, rows["D3"], C["mixed"]),
         "C13_taker": session_frame(b, sess, rows["D3_taker"], C["taker"]),
         "C13_mixed_costx2": session_frame(b, sess, rows["D3"], 2 * C["mixed"]),
         "C13_mixed_fundingx2": session_frame(b, sess, rows["D3"], C["mixed"], fund_mult=2.0),
         "C13_mixed_touch": session_frame(b, sess, rows["D3_touch"], C["mixed"]),
         "C13_mixed_delay1": session_frame(b, sess, rows["D3_delay1"], C["mixed"])}
    res["C13"] = {k: block(v) for k, v in T.items()}

    # (a) stop: D3 vs D2 on the same sessions and fill model
    d2, d3 = T["D2_mixed"].net_bp.mean(), T["C13_mixed"].net_bp.mean()
    res["a_stop"] = {"D2_mixed_net_bp_per_session": float(d2), "D3_mixed_net_bp_per_session": float(d3),
                     "ratio_D3_over_D2": float(d3 / d2) if d2 > 0 else None,
                     "diff_D3_minus_D2": cm.boot_paired_diff(T["C13_mixed"].net_bp, T["D2_mixed"].net_bp),
                     "passes_two_thirds": bool(d2 > 0 and d3 >= 2 / 3 * d2)}
    # (b) fill model: fill rate and adverse selection
    f = pd.DataFrame([r for r in rows["D2"]], index=sess.index)
    tradable = f.side != 0
    filled = f.filled.fillna(False).astype(bool) & tradable
    unf = f[tradable & ~filled]
    res["b_fill"] = {"fill_rate": cm.wilson(int(filled.sum()), int(tradable.sum())),
                     "filled_gross_bp_no_stop": cm.summ(T["D2_mixed"].gross_bp[filled]),
                     "unfilled_gross_bp_no_stop": cm.summ(unf.unfilled_gross_bp),
                     "catalog_assumption_all_maker_mixed_net_bp_per_session": cm.summ(T["D1_mixed_all_filled"].net_bp),
                     "fill_model_mixed_net_bp_per_session": cm.summ(T["D2_mixed"].net_bp)}
    tf = pd.DataFrame([r for r in rows["D3_touch"]], index=sess.index)
    res["b_fill"]["fill_rate_touch"] = cm.wilson(int((tf.filled.fillna(False).astype(bool) & (tf.side != 0)).sum()),
                                                 int((tf.side != 0).sum()))

    # C4b under the same conditions (robustness of the registered C4b trial)
    r4 = {"fill": c4b(True), "taker": c4b(False), "touch": c4b(True, strict=False), "delay1": c4b(True, delay=1)}
    T4 = {"C4b_maker": session_frame(b, sess, r4["fill"], C["maker"]),
          "C4b_mixed": session_frame(b, sess, r4["fill"], C["mixed"]),
          "C4b_taker": session_frame(b, sess, r4["taker"], C["taker"]),
          "C4b_mixed_costx2": session_frame(b, sess, r4["fill"], 2 * C["mixed"]),
          "C4b_mixed_touch": session_frame(b, sess, r4["touch"], C["mixed"]),
          "C4b_mixed_delay1": session_frame(b, sess, r4["delay1"], C["mixed"])}
    res["C4b"] = {k: block(v) for k, v in T4.items()}
    g4 = pd.DataFrame(r4["fill"], index=sess.index)
    trad4 = g4.side != 0
    fil4 = g4.filled.fillna(False).astype(bool) & trad4
    res["C4b_fill"] = {"fill_rate": cm.wilson(int(fil4.sum()), int(trad4.sum())),
                       "unfilled_gross_bp": cm.summ(g4[trad4 & ~fil4].unfilled_gross_bp)}

    # equal-conditions comparison: same sessions, same costs (mixed), same sizing
    a, c4 = T["C13_mixed"], T4["C4b_mixed"]
    res["comparacion"] = {
        "equity_bp_per_session": {"C13": cm.summ(a.equity_bp), "C4b": cm.summ(c4.equity_bp),
                                  "diff_C13_minus_C4b": cm.boot_paired_diff(a.equity_bp, c4.equity_bp)},
        "sesiones_por_ano": float(len(a) / ((sess.index.max() - sess.index.min()).days / 365.25)),
        "sharpe_annual": {"C13": res["C13"]["C13_mixed"]["sharpe_session_annual"],
                          "C4b": res["C4b"]["C4b_mixed"]["sharpe_session_annual"],
                          "diff_C13_minus_C4b": sharpe_diff_boot(a.equity_bp.to_numpy(), c4.equity_bp.to_numpy())},
        "notional_x_mean_traded": {"C13": res["C13"]["C13_mixed"]["per_trade"]["notional_x_mean"],
                                   "C4b": res["C4b"]["C4b_mixed"]["per_trade"]["notional_x_mean"]},
        "correlation_equity_sessions": float(np.corrcoef(a.equity_bp, c4.equity_bp)[0, 1])}
    spy = res["comparacion"]["sesiones_por_ano"]
    res["comparacion"]["pct_equity_per_year"] = {
        "C13": cm.summ(a.equity_bp * spy / 100), "C4b": cm.summ(c4.equity_bp * spy / 100),
        "nota": "media por sesión x sesiones operables por año / 100 (% del capital al año, sin capitalizar)"}

    # NOT preregistered (added after seeing the results): the same rules without the FOMC/CPI vetoes, to measure how
    # much of the in-sample figure comes from leaving out event days whose M1 result was already known (09, B3).
    sess_all = cm.nyse_sessions(veto_events=False, full_days_only=True)
    sa, ma = b.idx(sess_all.open_utc), b.idx(sess_all.close_utc - 2 * cm.BAR)
    aa = atr.reindex(sess_all.index - pd.Timedelta(days=1)).to_numpy()
    oka = np.array([s >= 0 and m >= 0 and b.complete(s, m) for s, m in zip(sa, ma)]) & np.isfinite(aa)
    sess_all, sa, ma, aa = sess_all[oka], sa[oka], ma[oka], aa[oka]
    ev = sess_all.fomc | sess_all.cpi
    c13_all = session_frame(b, sess_all, [run_c13(b, s, m, x, True, True) for s, m, x in zip(sa, ma, aa)], C["mixed"])
    c4b_all = session_frame(b, sess_all, [run_c4b(b, s, m, True) for s, m in zip(sa, ma)], C["mixed"])
    res["post_hoc_sin_vetos"] = {
        "nota": "no preregistrado: añadido tras ver los resultados; mide el efecto de los vetos FOMC/IPC en esta muestra",
        "sesiones": int(len(sess_all)), "sesiones_con_evento": int(ev.sum()),
        "C13_mixed_net_bp_all_days": cm.summ(c13_all.net_bp), "C13_mixed_net_bp_event_days": cm.summ(c13_all.net_bp[ev.to_numpy()]),
        "C4b_mixed_R_all_days": cm.summ(c4b_all.R_net), "C4b_mixed_R_event_days": cm.summ(c4b_all.R_net[ev.to_numpy()])}

    # criteria
    prim = res["C13"]["C13_mixed"]["per_session"]["net_bp"]
    gross = res["C13"]["C13_mixed"]["per_session"]["gross_bp"]
    subs = res["C13"]["C13_mixed"]["per_session_by_subperiod"]
    res["criterios"] = {"net_mixed_ci_excludes_0": bool(prim["lo"] > 0), "net_mixed_mean_positive": bool(prim["mean"] > 0),
                        "same_sign_gross_3_subperiods": bool(all(subs[p]["gross_bp"]["mean"] > 0 for p in cm.SUBPERIODS)),
                        "a_stop_passes": res["a_stop"]["passes_two_thirds"],
                        "p_gross_per_session": gross["p"],
                        "holm": "se calcula en p9_holm_familia.py sobre la familia ampliada"}

    # metrics into the log
    record_once(log, tid, cm.clean({
        "metrica_primaria": "neto_mixto_por_sesion_pb", "unidad": "pb", "n": prim["n"], "p": gross["p"],
        "p_definicion": PREREG["p_para_holm"], "sharpe": gross.get("sharpe_obs"), "sharpe_unidad": "por_sesion",
        "neto_mixto_por_sesion_pb": prim, "bruto_por_sesion_pb": gross,
        "neto_maker_por_sesion_pb": res["C13"]["C13_maker"]["per_session"]["net_bp"],
        "neto_taker_por_sesion_pb": res["C13"]["C13_taker"]["per_session"]["net_bp"],
        "tasa_llenado": res["b_fill"]["fill_rate"], "tasa_stop": res["C13"]["C13_mixed"]["stops"],
        "a_stop": {k: res["a_stop"][k] for k in ("ratio_D3_over_D2", "passes_two_thirds")},
        "capital_pb_por_sesion": res["comparacion"]["equity_bp_per_session"]["C13"],
        "resultados": "docs/daytrade/research/11_cripto_pendientes/results/p1_c13_c4b.json"}))
    p4 = res["C4b"]["C4b_mixed"]["per_session"]
    record_once(log, c4b_id, cm.clean({
        "metrica_primaria": None, "tipo": "robustez: condiciones de la plantilla (H12)",
        "condiciones": PREREG["C4b_mismas_condiciones"], "n": p4["R_net"]["n"],
        "neto_mixto_por_sesion_R": p4["R_net"], "bruto_por_sesion_R": p4["R_gross"],
        "neto_taker_por_sesion_R": res["C4b"]["C4b_taker"]["per_session"]["R_net"],
        "tasa_llenado": res["C4b_fill"]["fill_rate"], "capital_pb_por_sesion": res["comparacion"]["equity_bp_per_session"]["C4b"],
        "resultados": "docs/daytrade/research/11_cripto_pendientes/results/p1_c13_c4b.json"}))
    log.verify()

    cm.save_json(res, "p1_c13_c4b.json")
    costs3 = {"maker": C["maker"], "mixto": C["mixed"]}
    trades_csv(b, T["C13_mixed"], "trades_C13_ETHUSDT.csv", "C13", costs3)
    trades_csv(b, T["C13_taker"], "trades_C13taker_ETHUSDT.csv", "C13 (entrada taker)", {"taker": C["taker"]})
    trades_csv(b, T4["C4b_mixed"], "trades_C4b_ETHUSDT.csv", "C4b", costs3)
    trades_csv(b, T4["C4b_taker"], "trades_C4btaker_ETHUSDT.csv", "C4b (entrada taker)", {"taker": C["taker"]})
    ss = pd.DataFrame({"fecha": [d.strftime("%Y-%m-%d") for d in sess.index],
                       "C13_lado": a.side.fillna(0).astype(int).to_numpy(), "C13_operada": a.traded.to_numpy(),
                       "C13_capital_pb_mixto": a.equity_bp.round(5).to_numpy(),
                       "C4b_lado": c4.side.fillna(0).astype(int).to_numpy(), "C4b_operada": c4.traded.to_numpy(),
                       "C4b_capital_pb_mixto": c4.equity_bp.round(5).to_numpy()})
    (cm.RESULTS / "sessions_C13_C4b_ETHUSDT.csv").write_text(ss.to_csv(index=False, lineterminator="\n"), encoding="utf-8")
    write_md(res)
    print("C13 mixed per session:", cm.fmt(prim), "| C4b R per session:", cm.fmt(p4["R_net"], nd=3))


def write_md(res: dict) -> None:
    f, f3 = cm.fmt, (lambda s: cm.fmt(s, nd=3))
    C, K = res["C13"], res["C4b"]
    L = ["# H12 · C13 (M1 de ETH con stop de catástrofe) y C4b en igualdad de condiciones", "",
         f"Ensayo `{res['preregistro_trial_id']}` (preregistro en `p1_c13_catstop_fill.py`). Sesiones operables: "
         f"{res['sesiones_operables']} ({res['periodo'][0]} a {res['periodo'][1]}). Celdas: media [IC95 bootstrap por sesión] (t, n).", "",
         f"Réplica de M1 de 09 (sanidad): {f(res['D0_replica_09_gross_bp'])} pb.", "",
         "## Descomposición (pb del nocional por sesión operable; 0 si no hay operación)", "",
         "| Paso | Bruto | Neto |", "|---|---|---|"]
    for k, lab in (("D1_taker", "D1 plantilla, entrada a mercado, sin stop (taker 14 pb)"),
                   ("D1_mixed_all_filled", "D1 suponiendo todas las entradas maker (mixto 9 pb; supuesto del catálogo)"),
                   ("D2_mixed", "D2 con modelo de llenado, sin stop (mixto)"),
                   ("C13_maker", "D3 = C13, maker 4 pb (cota)"), ("C13_mixed", "D3 = C13, mixto 9 pb (métrica primaria)"),
                   ("C13_taker", "C13 con entrada taker 14 pb (todas las sesiones)")):
        p = C[k]["per_session"]
        L.append(f"| {lab} | {f(p['gross_bp'])} | {f(p['net_bp'])} |")
    a = res["a_stop"]
    L += ["", f"**(a) Stop a 1 ATR:** D3/D2 = {a['ratio_D3_over_D2'] if a['ratio_D3_over_D2'] is None else round(a['ratio_D3_over_D2'], 3)}; "
          f"diferencia D3 − D2 {f(a['diff_D3_minus_D2'])}; pasa el criterio de 2/3: **{a['passes_two_thirds']}**. "
          f"Salidas por stop: {cm.fmt_w(C['C13_mixed']['stops'])}.",
          f"**(b) Llenado:** {cm.fmt_w(res['b_fill']['fill_rate'])} (tocando: {cm.fmt_w(res['b_fill']['fill_rate_touch'])}). "
          f"Bruto de las llenadas sin stop {f(res['b_fill']['filled_gross_bp_no_stop'])}; de las no llenadas "
          f"{f(res['b_fill']['unfilled_gross_bp_no_stop'])}.", "",
          "## Robustez de C13 (neto por sesión, pb)", "", "| Variante | Neto por sesión |", "|---|---|"]
    for k in ("C13_mixed_costx2", "C13_mixed_fundingx2", "C13_mixed_touch", "C13_mixed_delay1"):
        L.append(f"| {k} | {f(C[k]['per_session']['net_bp'])} |")
    L.append(f"| sin el 1 % mejor de las sesiones (mixto) | {f(C['C13_mixed']['net_bp_without_top1pct_sessions'])} |")
    L += ["", "| Subperiodo | Bruto por sesión | Neto mixto por sesión |", "|---|---|---|"]
    for p, v in C["C13_mixed"]["per_session_by_subperiod"].items():
        L.append(f"| {p} | {f(v['gross_bp'])} | {f(v['net_bp'])} |")
    L += ["", "## C4b en las mismas condiciones (R por sesión operable)", "", "| Escenario | Bruto R | Neto R |", "|---|---|---|"]
    for k in ("C4b_maker", "C4b_mixed", "C4b_taker", "C4b_mixed_costx2", "C4b_mixed_touch", "C4b_mixed_delay1"):
        p = K[k]["per_session"]
        L.append(f"| {k} | {f3(p['R_gross'])} | {f3(p['R_net'])} |")
    L.append(f"\nLlenado de C4b: {cm.fmt_w(res['C4b_fill']['fill_rate'])}.")
    ph = res["post_hoc_sin_vetos"]
    L += ["", "## Sin los vetos de FOMC e IPC (no preregistrado, añadido tras ver los resultados)", "",
          f"Sesiones: {ph['sesiones']} ({ph['sesiones_con_evento']} con evento). C13 neto mixto por sesión: "
          f"{f(ph['C13_mixed_net_bp_all_days'])} pb; solo días con evento: {f(ph['C13_mixed_net_bp_event_days'])} pb. "
          f"C4b neto mixto por sesión: {f3(ph['C4b_mixed_R_all_days'])} R; solo días con evento: {f3(ph['C4b_mixed_R_event_days'])} R."]
    cp = res["comparacion"]
    L += ["", "## Comparación en igualdad de condiciones (coste mixto, P1 0.10 %, P3 ≤ 1.5x)", "",
          "| Métrica | C13 | C4b | C13 − C4b |", "|---|---|---|---|",
          f"| pb del capital por sesión | {f(cp['equity_bp_per_session']['C13'], nd=3)} | {f(cp['equity_bp_per_session']['C4b'], nd=3)} | {f(cp['equity_bp_per_session']['diff_C13_minus_C4b'], nd=3)} |",
          f"| % del capital al año | {f(cp['pct_equity_per_year']['C13'], nd=2)} | {f(cp['pct_equity_per_year']['C4b'], nd=2)} | |",
          f"| Sharpe anualizado por sesión | {cp['sharpe_annual']['C13']:.2f} | {cp['sharpe_annual']['C4b']:.2f} | "
          f"{cp['sharpe_annual']['diff_C13_minus_C4b']['diff']:+.2f} [{cp['sharpe_annual']['diff_C13_minus_C4b']['lo']:+.2f}; {cp['sharpe_annual']['diff_C13_minus_C4b']['hi']:+.2f}] |",
          f"| Nocional medio (x capital) | {cp['notional_x_mean_traded']['C13']:.3f} | {cp['notional_x_mean_traded']['C4b']:.3f} | |",
          "", f"Correlación por sesión entre los dos: {cp['correlation_equity_sessions']:.2f}. Sesiones operables por año: {cp['sesiones_por_ano']:.0f}.", ""]
    (cm.RESULTS / "p1_c13_c4b.md").write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
