"""H35: keep the M1 winners of ETH and BTC beyond the New York close with a chandelier trailing stop (one trial).

PREREG (below) was written and pushed to git before the first run. The script registers the trial in
data/trials/daytrade/cripto_intradia.jsonl (family M1_OPER) BEFORE loading market data, then computes it.

Policies compared on the same bars:
- B0: M1 exactly as in the 09 study (c_momentum.py): full NYSE days, entry at the close of the first hour, exit at the
  NYSE close, no stop; costs per trade and funding as in 09.
- H1: the same entries; a trade that is a winner at the NYSE close is not closed: a chandelier stop (3 x ATR14 of the
  1h bars below the highest high since entry, mirrored for shorts) trails it, updated at each 1h close and only in its
  favour, until hit or until 120 h after the entry. While a hold is open, no new M1 entry in that symbol.
H1 - B0 = sum over winners of (extension P&L - funding of the extension - net P&L of the B0 trades blocked by the hold).

Outputs: results/p3_h35_hold_winners.json, .md and trades_H35_hold_{ETH,BTC}USDT.csv.
Correction R09 of the v0.3 review (same trial M1_OPER-02, N unchanged): B0 takes its funding from
common11.funding_between (one time unit). Before, B0 paid no funding while the extension did (Bars.funding), a bias of
a few hundredths of a pb per session in favour of H1. The gross difference and its p do not change.
Run: python3 -I docs/daytrade/research/11_cripto_pendientes/p3_h35_hold_winners.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import common11 as cm
from trials_daytrade import AGENT, TAG_PREREG, open_log, record_once

SYMBOLS = ("ETHUSDT", "BTCUSDT")
TRAIL_ATR = 3.0
ATR_N = 14
MAX_HOLD = pd.Timedelta(hours=120)
H = pd.Timedelta(hours=1)
FILES = [f"{k}/{s}{suf}" for s in SYMBOLS for k, suf in (("futures", "_15m.csv"), ("futures", "_1h.csv"), ("funding", ".csv"))]

PREREG = {
    "id": "H35-mantener-ganadoras-M1",
    "hueco": "H35",
    "hipotesis": ("En cripto el mercado no cierra. Si M1 va ganando al cierre de NYSE, mantener esa posición con un "
                  "trailing (chandelier de 3 ATR de 1 h) en vez de cerrarla rinde más que cerrar siempre al cierre."),
    "mecanismo": ("[OPINIÓN] El momentum de cripto también existe a horizonte de días (Liu y Tsyvinski 2021); S3 corta "
                  "esa cola. Kaminski y Lo (2014): un stop solo suma si hay autocorrelación positiva."),
    "universo": "ETHUSDT y BTCUSDT; un solo ensayo con métrica primaria conjunta (las dos monedas con el mismo nocional)",
    "datos": {"fuente": cm.DATA_SOURCE, "archivos": FILES, "periodo": "2020-09-01 a 2026-09-09 (todo el histórico local)",
              "sha256": "comprobados contra docs/daytrade/catalogo/DATOS_REGENERADOS.md al ejecutar",
              "calendario": "docs/daytrade/research/09_cripto/calendar_xnys.csv"},
    "base_B0": ("M1 de 09 sin cambios (c_momentum.py): días completos de NYSE, sin vetos; lado = signo del retorno "
                "logarítmico de la primera hora; entrada al cierre de la vela de 10:15-10:30 ET; salida al cierre de NYSE; "
                "sin stop; funding en las liquidaciones cruzadas"),
    "regla_H1": {
        "ganadora": "retorno bruto de la operación de M1 > 0 al cierre de NYSE",
        "trailing": ("largo: stop = máximo de las velas de 15 min desde la entrada - 3 x ATR14 de las velas de 1 h; corto: "
                     "mínimo + 3 x ATR14. Se fija al cierre de NYSE y se recalcula al cierre de cada vela de 1 h (en punto "
                     "UTC) con la última vela de 1 h cerrada; solo se mueve a favor"),
        "atr_1h": ("ATR14 de Wilder sobre las velas de 1 h del perpetuo (UTC): TR = max(H, C_ant) - min(L, C_ant); semilla "
                   "= media de los 14 primeros TR; luego ATR = ATR_ant + (TR - ATR_ant)/14; las horas que faltan se saltan"),
        "ejecucion_del_stop": "STOP_MARKET: se llena en el nivel, o en la apertura si la vela abre más allá (peor caso)",
        "si_ya_cruzado": "si al cierre de NYSE el precio ya está al otro lado del trailing, se cierra al cierre como en B0",
        "maximo": "120 h desde la entrada de M1: cierre a mercado al cierre de la vela de 15 min de ese momento",
        "una_posicion": "mientras dura la extensión no se abre ningún M1 nuevo en esa moneda (S11)",
        "costes": ("la extensión no añade comisión (la salida taker solo se desplaza); paga el funding de cada liquidación "
                   "00/08/16 UTC que cruce; las operaciones de B0 bloqueadas ahorran su coste de ida y vuelta")},
    "costes_ida_vuelta_pb": {"maker": 4.0, "mixto": 9.0, "taker": 14.0},
    "metrica_primaria": ("diferencia H1 - B0 por sesión de NYSE, en pb del nocional (suma de ETH y BTC), escenario mixto, "
                         "con IC95 bootstrap por sesión; cada extensión se asigna a la sesión en que empieza"),
    "p_para_holm": "p bilateral (normal) de la diferencia bruta H1 - B0 por sesión",
    "criterios": {
        "apoya": ("la diferencia neta mixta por sesión > 0 con IC95 que excluye 0, p de Holm de la diferencia bruta en la "
                  "familia ampliada < 0.05 y mismo signo en 2020-21, 2022-23 y 2024-26 -> S4 en cripto pasa a ⚠️ con "
                  "evidencia propia (no ✅: una sola prueba histórica, sin réplica)"),
        "debil": "diferencia > 0 pero IC95 incluye el 0 -> la hipótesis sigue ⚠️ sin evidencia",
        "no_aporta": "diferencia <= 0 -> mantener ganadoras con este trailing es 🗑️ para M1"},
    "robustez": ["costes x2", "funding x2", "sin el 1 % mejor de las sesiones", "por moneda y por subperiodo (descriptivo)"],
    "cuenta_como_ensayos": 1,
    "familia": "M1_OPER",
}


def load_1h(sym: str) -> pd.DataFrame:
    df = pd.read_csv(cm.DATA_ROOT / "futures" / f"{sym}_1h.csv")
    df.index = pd.to_datetime(df.pop("timestamp"), unit="ms", utc=True)
    return df.reindex(pd.date_range(df.index[0], df.index[-1], freq="1h", tz="UTC"))


def wilder_atr(df: pd.DataFrame, n: int = ATR_N) -> pd.Series:
    """Wilder ATR(n) on the rows of df (open-time index); NaN rows skipped; value known at the row's close."""
    out = np.full(len(df), np.nan)
    prev_c, atr, trs = np.nan, np.nan, []
    hi, lo, cl = (df[k].to_numpy(float) for k in ("high", "low", "close"))
    for i in range(len(df)):
        if not np.isfinite(cl[i]):
            continue
        tr = hi[i] - lo[i] if not np.isfinite(prev_c) else max(hi[i], prev_c) - min(lo[i], prev_c)
        prev_c = cl[i]
        if not np.isfinite(atr):
            trs.append(tr)
            if len(trs) == n:
                atr = float(np.mean(trs))
                out[i] = atr
            continue
        atr += (tr - atr) / n
        out[i] = atr
    return pd.Series(out, index=df.index)


def base_trades(b: cm.Bars, sym: str, cal: pd.DataFrame) -> pd.DataFrame:
    """B0 = M1 of 09 (c_momentum.build rules), with bar indices to simulate the extension."""
    c_momentum = cm.import_c_momentum()  # R09: funding with one time unit
    g, c = b.grid, b.c
    full = cal[(~cal.early_close) & (cal.open_utc >= g[0] + pd.Timedelta(days=2)) & (cal.close_utc <= g[-1])]
    op, cl = full.open_utc, full.close_utc
    pa = c_momentum.price_at
    x = np.log(pa(c, g, op + H) / pa(c, g, op))
    pe, px = pa(c, g, op + H), pa(c, g, cl)
    fund = c_momentum.funding_between(g, cm.c09.load_funding(sym), op + H, cl)
    t = pd.DataFrame({"x": x, "pe": pe, "px": px, "fund": fund, "entry_ts": (op + H).to_numpy(), "close_ts": cl.to_numpy(),
                      "entry_bar": b.idx(op + H), "last_bar": b.idx(cl) - 1}, index=pd.DatetimeIndex(full.index))
    t = t[np.isfinite(t.x) & np.isfinite(t.pe) & np.isfinite(t.px) & np.isfinite(t.fund)]
    t["side"] = np.sign(t.x).astype(int)
    t["gross_bp"] = t.side * np.log(t.px / t.pe) * 1e4
    t["fund_bp"] = t.side * t.fund * 1e4
    return t


def extend(b: cm.Bars, atr1h: pd.Series, row) -> dict:
    """Chandelier extension of one winner from the NYSE close; returns exit time, price, reason and log P&L."""
    o, h, l, c = b.o, b.h, b.l, b.c
    side, z = int(row.side), int(row.last_bar)
    j0 = int(row.entry_bar)
    extreme = np.nanmax(h[j0:z + 1]) if side > 0 else np.nanmin(l[j0:z + 1])
    t_close = pd.Timestamp(row.close_ts)
    a = atr1h.get(t_close - H, np.nan)
    if not np.isfinite(a):
        return {"extended": False, "reason": "sin_atr"}
    stop = extreme - side * TRAIL_ATR * a
    if (c[z] <= stop) if side > 0 else (c[z] >= stop):
        return {"extended": False, "reason": "ya_cruzado"}
    deadline = pd.Timestamp(row.entry_ts) + MAX_HOLD
    k = z + 1
    while k < len(c):
        ts = b.grid[k]
        if ts.minute == 0 and ts > t_close:  # a 1h bar just closed: ratchet the stop with the latest ATR
            a = atr1h.get(ts - H, np.nan)
            if np.isfinite(a):
                new = extreme - side * TRAIL_ATR * a
                stop = max(stop, new) if side > 0 else min(stop, new)
        if np.isfinite(o[k]):
            hit = l[k] <= stop if side > 0 else h[k] >= stop
            if hit:
                px = min(stop, o[k]) if side > 0 else max(stop, o[k])
                return {"extended": True, "reason": "trailing", "exit_bar": k, "exit_ts": ts + cm.BAR, "exit_px": px}
            extreme = max(extreme, h[k]) if side > 0 else min(extreme, l[k])
        if ts + cm.BAR >= deadline:
            kk = k
            while kk > z and not np.isfinite(c[kk]):
                kk -= 1
            return {"extended": True, "reason": "maximo_120h", "exit_bar": kk, "exit_ts": ts + cm.BAR, "exit_px": c[kk]}
        k += 1
    return {"extended": False, "reason": "fin_de_datos"}


def simulate(sym: str, cal: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    b = cm.Bars(sym)
    atr1h = wilder_atr(load_1h(sym))
    t = base_trades(b, sym, cal)
    events, busy_until, cur = [], pd.Timestamp("1970-01-01", tz="UTC"), None
    t["blocked"] = False
    for d, row in t.iterrows():
        if pd.Timestamp(row.entry_ts) < busy_until:
            t.loc[d, "blocked"] = True
            cur["blocked_dates"].append(d)
            continue
        if row.gross_bp <= 0:
            continue
        e = extend(b, atr1h, row)
        ev = {"date": d, "symbol": sym, "side": int(row.side), "m1_gross_bp": row.gross_bp, "blocked_dates": [], **e}
        if e["extended"]:
            ev["ext_gross_bp"] = row.side * np.log(e["exit_px"] / row.px) * 1e4
            ev["ext_fund_bp"] = row.side * b.funding(int(row.last_bar), int(e["exit_bar"])) * 1e4
            ev["hours"] = (e["exit_ts"] - pd.Timestamp(row.close_ts)) / H
            busy_until = e["exit_ts"]
        else:
            ev["ext_gross_bp"], ev["ext_fund_bp"], ev["hours"] = 0.0, 0.0, 0.0
        events.append(ev)
        cur = ev
    return t, pd.DataFrame(events)


def deltas(t: pd.DataFrame, ev: pd.DataFrame, cost_bp: float, fund_mult: float = 1.0) -> pd.Series:
    """H1 - B0 per winner event (bp of notional): extension minus the B0 trades it blocked."""
    net_b0 = t.gross_bp - cost_bp - fund_mult * t.fund_bp if cost_bp is not None else t.gross_bp
    out = []
    for _, e in ev.iterrows():
        blocked = net_b0.reindex(e.blocked_dates).sum() if e.blocked_dates else 0.0
        ext = e.ext_gross_bp - (fund_mult * e.ext_fund_bp if cost_bp is not None else 0.0)
        out.append(ext - blocked)
    return pd.Series(out, index=ev.index)


def main() -> None:
    log = open_log("cripto_intradia")
    tid = log.register("M1_OPER", PREREG, agent=AGENT, tag=TAG_PREREG)  # before any market data
    prov = cm.provenance(FILES)
    cal = cm.c09.load_calendar()
    c_momentum = cm.import_c_momentum()
    res = {"trial_id": tid, "provenance": prov, "por_moneda": {}}
    per_sess = {}
    E = []
    for sym in SYMBOLS:
        t, ev = simulate(sym, cal)
        ref = c_momentum.build(sym, cal)["M1"]
        g09 = np.sign(ref.x.to_numpy()) * ref.y.to_numpy() * 1e4
        assert len(ref) == len(t) and abs(g09.mean() - t.gross_bp.mean()) < 1e-6, "B0 must reproduce 09 M1"
        ev["d_gross"] = deltas(t, ev, None)
        for k, cbp in cm.COSTS_RT_BP.items():
            if k != "gross":
                ev[f"d_{k}"] = deltas(t, ev, cbp)
        ev["d_mixed_costx2"] = deltas(t, ev, 2 * cm.COSTS_RT_BP["mixed"])
        ev["d_mixed_fundx2"] = deltas(t, ev, cm.COSTS_RT_BP["mixed"], fund_mult=2.0)
        ev["n_blocked"] = ev.blocked_dates.apply(len)
        x = ev[ev.extended]
        res["por_moneda"][sym] = {
            "sesiones_B0": len(t), "ganadoras_al_cierre": len(ev), "extendidas": int(ev.extended.sum()),
            "motivo_no_extendida": ev[~ev.extended].reason.value_counts().to_dict(),
            "motivo_salida": x.reason.value_counts().to_dict(), "horas_mediana": float(x.hours.median()),
            "horas_p90": float(x.hours.quantile(0.9)), "bloqueadas_B0": int(t.blocked.sum()),
            "extension_bruta_pb_por_ganadora": cm.summ(ev.ext_gross_bp), "funding_extension_pb_media": float(ev.ext_fund_bp.mean()),
            "delta_por_ganadora": {k: cm.summ(ev[f"d_{k}"]) for k in ("gross", "maker", "mixed", "taker")},
            "B0_net_mixed_bp_por_sesion": cm.summ(t.gross_bp - cm.COSTS_RT_BP["mixed"] - t.fund_bp)}
        for k in ("gross", "maker", "mixed", "taker", "mixed_costx2", "mixed_fundx2"):
            s = pd.Series(0.0, index=t.index)
            s = s.add(ev.groupby("date")[f"d_{k}"].sum(), fill_value=0.0)
            per_sess.setdefault(k, []).append(s)
        b0 = (t.gross_bp - cm.COSTS_RT_BP["mixed"] - t.fund_bp)
        per_sess.setdefault("B0_mixed", []).append(b0)
        E.append(ev.assign(symbol=sym))
        write_trades(sym, t, ev)
    # pooled per NYSE session (sum of both symbols; a session missing in one symbol counts 0 there)
    S = {k: pd.concat(v, axis=1).fillna(0.0).sum(axis=1).sort_index() for k, v in per_sess.items()}
    res["sesiones"] = len(S["mixed"])
    res["delta_por_sesion"] = {k: cm.summ(S[k]) for k in ("gross", "maker", "mixed", "taker", "mixed_costx2", "mixed_fundx2")}
    x = np.sort(S["mixed"].to_numpy())
    res["delta_por_sesion"]["mixed_sin_top1pct"] = cm.summ(x[:-max(1, round(0.01 * len(x)))])
    res["B0_mixed_por_sesion"] = cm.summ(S["B0_mixed"])
    res["H1_mixed_por_sesion"] = cm.summ(S["B0_mixed"] + S["mixed"])
    sp = cm.subperiod_of(S["mixed"].index)
    res["delta_por_subperiodo"] = {p: {"gross": cm.summ(S["gross"][sp == p]), "mixed": cm.summ(S["mixed"][sp == p])}
                                   for p in cm.SUBPERIODS}
    EV = pd.concat(E, ignore_index=True)
    res["delta_por_ganadora_conjunto"] = {k: cm.summ(EV[f"d_{k}"]) for k in ("gross", "mixed", "taker")}
    prim, gross = res["delta_por_sesion"]["mixed"], res["delta_por_sesion"]["gross"]
    res["criterios"] = {"ic95_mixto_excluye_0": bool(prim["lo"] > 0), "media_mixta_positiva": bool(prim["mean"] > 0),
                        "mismo_signo_3_subperiodos": bool(all(res["delta_por_subperiodo"][p]["mixed"]["mean"] > 0
                                                              for p in cm.SUBPERIODS)),
                        "p_bruto": gross["p"], "holm": "p9_holm_familia.py"}
    record_once(log, tid, cm.clean({
        "metrica_primaria": "delta_H1_menos_B0_mixto_por_sesion_pb", "unidad": "pb", "n": prim["n"], "p": gross["p"],
        "p_definicion": PREREG["p_para_holm"], "sharpe": gross.get("sharpe_obs"), "sharpe_unidad": "por_sesion",
        "delta_mixto_por_sesion_pb": prim, "delta_bruto_por_sesion_pb": gross,
        "delta_taker_por_sesion_pb": res["delta_por_sesion"]["taker"], "B0_mixto_por_sesion_pb": res["B0_mixed_por_sesion"],
        "ganadoras": {s: res["por_moneda"][s]["ganadoras_al_cierre"] for s in SYMBOLS},
        "nota": ("corrección R09 (revisión v0.3): sustituye al registro de métricas anterior, en el que B0 no pagaba "
                 "funding por un error de unidades de tiempo (ms frente a us) en 09_cripto/c_momentum.funding_between; "
                 "mismo ensayo, N igual; la diferencia bruta, su p y el criterio no cambian"),
        "resultados": "docs/daytrade/research/11_cripto_pendientes/results/p3_h35_hold_winners.json"}))
    log.verify()
    cm.save_json(res, "p3_h35_hold_winners.json")
    write_md(res)
    print("delta mixed per session:", cm.fmt(prim), "| gross:", cm.fmt(gross))


def write_trades(sym: str, t: pd.DataFrame, ev: pd.DataFrame) -> None:
    rows = ev.copy()
    out = pd.DataFrame({
        "fecha": [d.strftime("%Y-%m-%d") for d in rows.date], "simbolo": sym, "combinacion": "H35 extensión de ganadoras de M1",
        "lado": rows.side.astype(int), "extendida": rows.extended, "motivo": rows.reason,
        "horas_extension": rows.hours.round(2), "pb_bruto_M1_hasta_cierre": rows.m1_gross_bp.round(4),
        "pb_bruto_extension": rows.ext_gross_bp.round(4), "funding_extension_pb": rows.ext_fund_bp.round(4),
        "sesiones_M1_bloqueadas": rows.n_blocked, "delta_pb_bruto": rows.d_gross.round(4),
        "delta_pb_mixto": rows.d_mixed.round(4), "delta_pb_taker": rows.d_taker.round(4)})
    (cm.RESULTS / f"trades_H35_hold_{sym}.csv").write_text(out.to_csv(index=False, lineterminator="\n"), encoding="utf-8")


def write_md(res: dict) -> None:
    f = cm.fmt
    L = ["# H35 · Mantener las ganadoras de M1 más allá del cierre de NY (chandelier de 3 ATR de 1 h)", "",
         f"Ensayo `{res['trial_id']}`. Diferencia H1 − B0 en pb del nocional; celdas: media [IC95 bootstrap por sesión] (t, n).", "",
         "| Métrica (ETH + BTC, por sesión de NYSE) | Valor |", "|---|---|"]
    for k, lab in (("gross", "Diferencia bruta"), ("maker", "Diferencia neta maker"), ("mixed", "Diferencia neta mixta (primaria)"),
                   ("taker", "Diferencia neta taker"), ("mixed_costx2", "Mixta con costes x2"), ("mixed_fundx2", "Mixta con funding x2"),
                   ("mixed_sin_top1pct", "Mixta sin el 1 % mejor de las sesiones")):
        L.append(f"| {lab} | {f(res['delta_por_sesion'][k])} |")
    L += [f"| B0 (M1 de 09) neto mixto por sesión | {f(res['B0_mixed_por_sesion'])} |",
          f"| H1 neto mixto por sesión | {f(res['H1_mixed_por_sesion'])} |", "",
          "| Subperiodo | Diferencia bruta | Diferencia mixta |", "|---|---|---|"]
    for p, v in res["delta_por_subperiodo"].items():
        L.append(f"| {p} | {f(v['gross'])} | {f(v['mixed'])} |")
    L += ["", "| Moneda | Ganadoras al cierre | Extendidas | Horas (mediana / p90) | Salida | M1 bloqueadas | Diferencia mixta por ganadora |",
          "|---|---|---|---|---|---|---|"]
    for s, v in res["por_moneda"].items():
        L.append(f"| {s} | {v['ganadoras_al_cierre']} | {v['extendidas']} | {v['horas_mediana']:.1f} / {v['horas_p90']:.1f} | "
                 f"{v['motivo_salida']} | {v['bloqueadas_B0']} | {f(v['delta_por_ganadora']['mixed'])} |")
    (cm.RESULTS / "p3_h35_hold_winners.md").write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
