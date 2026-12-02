"""H30: Heikin-Ashi vs normal candles (BTCUSDT 4h), Ichimoku cloud (BTCUSDT 1d) and Keltner breakout (BTCUSDT 1h).

Rules, data, metric, placebo and criteria: prereg.py (families VELAS and CANALES), written and pushed before the first
run. The four trials are registered in data/trials/daytrade/ta_minorista.jsonl BEFORE the market data are loaded.

Primary metric of each: annualised Sharpe (sqrt 365) of the daily GROSS P&L, against the episode-permutation placebo
(same trades, same lengths and directions, random places; PLAN §2.11). Net figures use taker 14 bp (mixed 9 bp as the
optimistic case) plus the funding of the local file. Robustness: costs x2 and one bar of delay.

Run: python3 -I docs/daytrade/research/12_basura/t3_velas_canales.py
Outputs: results/t3_velas_canales.json, results/t3_velas_canales.md; metrics appended to the trials log.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import common12 as cm
import prereg as pr

N_SETS = 300
TAKER, MIXED = cm.COSTS_FUT_RT_BP["taker"], cm.COSTS_FUT_RT_BP["mixed"]


# ------------------------------------------------------------------------------------------------ signals
def heikin_ashi(o, h, l, c):
    hc = (o + h + l + c) / 4.0
    ho = np.empty(len(o))
    ho[0] = (o[0] + c[0]) / 2.0
    for t in range(1, len(o)):
        ho[t] = (ho[t - 1] + hc[t - 1]) / 2.0
    return ho, hc


def colour_signal(op, cl) -> np.ndarray:
    """+1 green, -1 red, unchanged when equal (0 until the first coloured bar)."""
    sig = np.zeros(len(op))
    state = 0.0
    for t in range(len(op)):
        if cl[t] > op[t]:
            state = 1.0
        elif cl[t] < op[t]:
            state = -1.0
        sig[t] = state
    return sig


def ichimoku_signal(h, l, c) -> np.ndarray:
    hs, ls = pd.Series(h), pd.Series(l)
    tenkan = (hs.rolling(9).max() + ls.rolling(9).min()) / 2
    kijun = (hs.rolling(26).max() + ls.rolling(26).min()) / 2
    span_a = ((tenkan + kijun) / 2).shift(26).to_numpy()
    span_b = ((hs.rolling(52).max() + ls.rolling(52).min()) / 2).shift(26).to_numpy()
    top, bot = np.fmax(span_a, span_b), np.fmin(span_a, span_b)
    ok = np.isfinite(span_a) & np.isfinite(span_b)
    sig = np.where(c > top, 1.0, np.where(c < bot, -1.0, 0.0))
    return np.where(ok, sig, 0.0)


def keltner_signal(h, l, c, n_ema: int = 20, n_atr: int = 10, k: float = 2.0, warm: int = 60) -> np.ndarray:
    mid = cm.ema(c, n_ema)
    x = cm.atr(h, l, c, n_atr)
    up, lo = mid + k * x, mid - k * x
    sig = np.zeros(len(c))
    state = 0.0
    for t in range(len(c)):
        if t >= warm and np.isfinite(x[t]):
            if state == 0:
                state = 1.0 if c[t] > up[t] else (-1.0 if c[t] < lo[t] else 0.0)
            elif state == 1:
                state = -1.0 if c[t] < lo[t] else (0.0 if c[t] < mid[t] else 1.0)
            else:
                state = 1.0 if c[t] > up[t] else (0.0 if c[t] > mid[t] else -1.0)
        sig[t] = state
    return sig


# ------------------------------------------------------------------------------------------------ evaluation
def evaluate(df: pd.DataFrame, sig: np.ndarray, funding: pd.Series, rng, tile: bool) -> dict:
    o = df.open.to_numpy()
    res = cm.run_positions(cm.positions_from_signal(sig), o, df.index, funding)
    tr = res["trades"]
    g = cm.daily_pnl(res, 0.0, funding=False)
    out = {"n_trades": len(tr), "exposure": res["exposure"], "long_share": res["long_share"],
           "mean_bars_per_trade": float(tr.bars.mean()) if len(tr) else None,
           "sharpe_gross": cm.sharpe_daily(g), "sharpe_net_taker": cm.sharpe_daily(cm.daily_pnl(res, TAKER)),
           "sharpe_net_mixed": cm.sharpe_daily(cm.daily_pnl(res, MIXED)),
           "sharpe_net_taker_x2": cm.sharpe_daily(cm.daily_pnl(res, 2 * TAKER)),
           "trade_gross_bp": cm.summ(tr.gross_bp), "trade_net_taker_bp": cm.summ(tr.gross_bp - TAKER - tr.fund_bp),
           "funding_total_bp": float(res["fund_bar"].sum()), "maxdd_net_taker_bp": cm.max_drawdown_bp(cm.daily_pnl(res, TAKER)),
           "total_net_taker_bp": float(cm.daily_pnl(res, TAKER).sum())}
    out["subperiods_sharpe_gross"] = {sp: cm.sharpe_daily(g[cm.subperiod_mask(g.index, sp)]) for sp in cm.SUBPERIODS_CRYPTO}
    res1 = cm.run_positions(cm.positions_from_signal(sig, delay=1), o, df.index, funding)
    out["delay_1bar"] = {"sharpe_gross": cm.sharpe_daily(cm.daily_pnl(res1, 0.0, funding=False)),
                         "sharpe_net_taker": cm.sharpe_daily(cm.daily_pnl(res1, TAKER))}
    if rng is not None and len(tr) > 5:
        sh, means = cm.placebo_positions(res, N_SETS, rng, tile=tile)
        out["placebo_sharpe"] = cm.placebo_p(out["sharpe_gross"]["sharpe"], sh)
        out["placebo_trade_mean"] = cm.placebo_p(float(tr.gross_bp.mean()), means)
    out["_res"] = res
    return out


def record(tid: str, r: dict) -> None:
    s = r["sharpe_gross"]
    pr.record_once(tid, cm.clean({
        "metrica_primaria": "sharpe_anual_PL_diario_bruto", "unidad": "Sharpe anual (raiz 365)", "n": s["n_days"],
        "n_operaciones": r["n_trades"], "media": s["sharpe"], "ic95": [s["lo"], s["hi"]],
        "p_placebo": r["placebo_sharpe"]["p_ge"], "placebo": r["placebo_sharpe"], "p": r["placebo_sharpe"]["p_ge"],
        "sharpe": s["sharpe"] / np.sqrt(365.0), "sharpe_unidad": "por_dia",
        "sharpe_neto_taker": r["sharpe_net_taker"], "sharpe_neto_mixto": r["sharpe_net_mixed"],
        "sharpe_neto_taker_x2": r["sharpe_net_taker_x2"], "operacion_bruto_bp": r["trade_gross_bp"],
        "operacion_neto_taker_bp": r["trade_net_taker_bp"], "una_vela_retraso": r["delay_1bar"],
        "subperiodos_sharpe_bruto": r["subperiods_sharpe_gross"], "resultados": "12_basura/results/t3_velas_canales.json"}))


def main() -> None:
    ids = pr.register("t3_velas_canales.py")               # BEFORE loading market data
    prov = cm.provenance(["futures/BTCUSDT_4h.csv", "futures/BTCUSDT_1d.csv", "futures/BTCUSDT_1h.csv",
                          "funding/BTCUSDT.csv"])
    fund = cm.load_funding_local("BTCUSDT")
    out = {"trial_ids": ids, "provenance": prov}

    d4 = cm.load_perp("BTCUSDT", "4h")
    o, h, l, c = (d4[x].to_numpy() for x in ("open", "high", "low", "close"))
    ho, hc = heikin_ashi(o, h, l, c)
    sig_ha = colour_signal(ho, hc)
    sig_nc = colour_signal(o, c)
    out["HEIKIN-ASHI"] = evaluate(d4, sig_ha, fund, np.random.default_rng(cm.SEED + 5), tile=True)
    out["VELAS-NORMALES"] = evaluate(d4, sig_nc, fund, np.random.default_rng(cm.SEED + 6), tile=True)
    # naive backtest on a Heikin-Ashi chart: fills at the synthetic HA open of the next bar (diagnostic only)
    pos = cm.positions_from_signal(sig_ha)
    naive = cm.run_positions(pos, ho, d4.index, fund)
    out["HEIKIN-ASHI"]["diagnostico_backtest_ingenuo_precios_HA"] = {
        "sharpe_gross": cm.sharpe_daily(cm.daily_pnl(naive, 0.0, funding=False)),
        "sharpe_net_taker": cm.sharpe_daily(cm.daily_pnl(naive, TAKER)),
        "trade_gross_bp": cm.summ(naive["trades"].gross_bp)}
    a = cm.daily_pnl(out["HEIKIN-ASHI"]["_res"], TAKER)
    b = cm.daily_pnl(out["VELAS-NORMALES"]["_res"], TAKER)
    out["HA_menos_normales_neto_taker_bp_dia"] = cm.summ((a - b.reindex(a.index)).to_numpy())

    d1 = cm.load_perp("BTCUSDT", "1d")
    o1, h1, l1, c1 = (d1[x].to_numpy() for x in ("open", "high", "low", "close"))
    out["ICHIMOKU"] = evaluate(d1, ichimoku_signal(h1, l1, c1), fund, np.random.default_rng(cm.SEED + 7), tile=False)
    bh = cm.run_positions(np.r_[np.ones(len(o1) - 1), 0.0], o1, d1.index, fund)
    out["ICHIMOKU"]["benchmark_comprar_y_mantener"] = {
        "sharpe_gross": cm.sharpe_daily(cm.daily_pnl(bh, 0.0, funding=False)),
        "sharpe_net": cm.sharpe_daily(cm.daily_pnl(bh, TAKER)),
        "maxdd_bp": cm.max_drawdown_bp(cm.daily_pnl(bh, TAKER))}
    sig_long = np.clip(ichimoku_signal(h1, l1, c1), 0.0, None)
    lo_res = cm.run_positions(cm.positions_from_signal(sig_long), o1, d1.index, fund)
    out["ICHIMOKU"]["pata_larga_sola"] = {"sharpe_net_taker": cm.sharpe_daily(cm.daily_pnl(lo_res, TAKER)),
                                          "maxdd_net_taker_bp": cm.max_drawdown_bp(cm.daily_pnl(lo_res, TAKER)),
                                          "exposure": lo_res["exposure"]}

    dh = cm.load_perp("BTCUSDT", "1h")
    _oh, hh, lh, ch = (dh[x].to_numpy() for x in ("open", "high", "low", "close"))
    out["KELTNER"] = evaluate(dh, keltner_signal(hh, lh, ch), fund, np.random.default_rng(cm.SEED + 8), tile=False)

    for name in ("HEIKIN-ASHI", "VELAS-NORMALES", "ICHIMOKU", "KELTNER"):
        out[name].pop("_res")
    cm.save_json(out, "t3_velas_canales.json")
    for name in ("HEIKIN-ASHI", "VELAS-NORMALES", "ICHIMOKU", "KELTNER"):
        record(ids[name], out[name])
    write_md(out, ids)


def write_md(out: dict, ids: dict) -> None:
    f2 = lambda s: f"{s['sharpe']:+.2f} [{s['lo']:+.2f}; {s['hi']:+.2f}]"
    lines = ["# t3 · Heikin-Ashi, velas normales, Ichimoku y Keltner (BTCUSDT)", "",
             ("| Ensayo | Operaciones | Exposición | Sharpe bruto [IC95] | Placebo: p (Sharpe) | Sharpe neto taker [IC95] | "
             "Neto taker x2 | 1 vela de retraso, neto | Bruto por operación, pb |"), "|---|---|---|---|---|---|---|---|---|"]
    for name in ("HEIKIN-ASHI", "VELAS-NORMALES", "ICHIMOKU", "KELTNER"):
        r = out[name]
        lines.append(f"| {name} ({ids[name]}) | {r['n_trades']} | {100 * r['exposure']:.0f} % | {f2(r['sharpe_gross'])} | "
                     f"{r['placebo_sharpe']['p_ge']:.3f} | {f2(r['sharpe_net_taker'])} | "
                     f"{r['sharpe_net_taker_x2']['sharpe']:+.2f} | {r['delay_1bar']['sharpe_net_taker']['sharpe']:+.2f} | "
                     f"{cm.fmt(r['trade_gross_bp'])} |")
    nv = out["HEIKIN-ASHI"]["diagnostico_backtest_ingenuo_precios_HA"]
    lines += ["", (f"Backtest ingenuo de Heikin-Ashi llenado a precios HA: Sharpe bruto {f2(nv['sharpe_gross'])}, "
              f"neto taker {f2(nv['sharpe_net_taker'])}, bruto por operación {cm.fmt(nv['trade_gross_bp'])}."),
              f"HA menos velas normales (neto taker, pb por día): {cm.fmt(out['HA_menos_normales_neto_taker_bp_dia'], 2)}.",
              (f"Ichimoku frente a comprar y mantener: Sharpe neto B&H "
              f"{f2(out['ICHIMOKU']['benchmark_comprar_y_mantener']['sharpe_net'])}; pata larga sola "
              f"{f2(out['ICHIMOKU']['pata_larga_sola']['sharpe_net_taker'])}."), "", "Subperiodos (Sharpe bruto):", ""]
    for name in ("HEIKIN-ASHI", "VELAS-NORMALES", "ICHIMOKU", "KELTNER"):
        sp = out[name]["subperiods_sharpe_gross"]
        lines.append(f"- {name}: " + "; ".join(f"{k} {f2(v)}" for k, v in sp.items() if "sharpe" in v))
    (cm.RESULTS / "t3_velas_canales.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
