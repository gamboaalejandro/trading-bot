"""H30: the bots of the Binance app, simulated with real prices: spot grid (GRID-SPOT) and DCA averaging with a x2
multiplier, i.e. a martingale in price (DCA-MARTINGALA).

Rules, data, metric, benchmark and criteria: prereg.py (family BOTS), written and pushed before the first run. The two
trials are registered in data/trials/daytrade/ta_minorista.jsonl BEFORE the market data are loaded.

Price path: BTCUSDT perpetual 15m bars (local, third-party, sha256 checked) as a proxy of the spot price (the
perpetual-spot basis is a few bp, DATOS_REGENERADOS.md §4.1). Inside a bar the path is O->L->H->C if C >= O and
O->H->L->C otherwise; resting limit orders fill at their price. Spot fee 0.10 % per side on every fill.
Simple time DCA (fixed amount every week, the C0 option of the catalog) is NOT this bot: it is shown only as a
reference line and is not a trial.

Run: python3 -I docs/daytrade/research/12_basura/t7_bots.py
Outputs: results/t7_bots.json, results/t7_bots.md; metrics appended to the trials log.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import common12 as cm
import prereg as pr

FEE = 0.001
GRID_N, GRID_W = 50, 0.15
DCA_DEV, DCA_SIZES, DCA_TP = 0.02, (1.0, 2.0, 4.0, 8.0, 16.0), 0.015


def path_points(o, h, l, c) -> tuple:
    return (o, l, h, c) if c >= o else (o, h, l, c)


# ------------------------------------------------------------------------------------------------ grid
def run_grid(bars: pd.DataFrame, fee: float = FEE) -> dict:
    o, h, l, c = (bars[x].to_numpy() for x in ("open", "high", "low", "close"))
    p0 = o[0]
    lv = (1 - GRID_W) * p0 * ((1 + GRID_W) / (1 - GRID_W)) ** (np.arange(GRID_N + 1) / GRID_N)
    q = (1.0 / GRID_N) / lv[:-1]                         # equal quote value per grid at its buy level
    base_state = lv[:-1] > p0                            # True: holding base, sell order at lv[i+1]
    buy_px = np.where(base_state, p0, np.nan)
    base = float(q[base_state].sum())
    cash = 1.0 - base * p0 * (1 + fee)
    cash0, base0 = cash, base
    realized, trips = 0.0, 0
    last = p0
    for t in range(len(o)):
        for y in path_points(o[t], h[t], l[t], c[t]):
            x = last
            if y < x:      # falling: buy levels lv[i] in [y, x)
                i_hi = np.searchsorted(lv, x, side="left") - 1
                i_lo = np.searchsorted(lv, y, side="left")
                for i in range(min(i_hi, GRID_N - 1), i_lo - 1, -1):
                    if i >= 0 and not base_state[i]:
                        cash -= q[i] * lv[i] * (1 + fee)
                        base += q[i]
                        base_state[i] = True
                        buy_px[i] = lv[i] * (1 + fee)
            elif y > x:    # rising: sell levels lv[i+1] in (x, y]
                j_lo = np.searchsorted(lv, x, side="right")
                j_hi = np.searchsorted(lv, y, side="right") - 1
                for j in range(max(j_lo, 1), min(j_hi, GRID_N) + 1):
                    i = j - 1
                    if base_state[i]:
                        cash += q[i] * lv[j] * (1 - fee)
                        base -= q[i]
                        base_state[i] = False
                        realized += q[i] * (lv[j] * (1 - fee) - buy_px[i])
                        trips += 1
            last = y
    end = c[-1]
    equity = cash + base * end
    passive = cash0 + base0 * end
    return {"ret_bp": (equity - 1.0) * 1e4, "passive_bp": (passive - 1.0) * 1e4, "value_added_bp": (equity - passive) * 1e4,
            "grid_profit_bp": realized * 1e4, "round_trips": trips, "btc_ret_bp": (end / p0 - 1) * 1e4,
            "ends_above": bool(end > lv[-1]), "ends_below": bool(end < lv[0]), "min_rel": float(l.min() / p0 - 1),
            "max_rel": float(h.max() / p0 - 1), "base_share_end": float(base * end / equity) if equity > 0 else None}


def grid_windows(df: pd.DataFrame, fee: float = FEE) -> pd.DataFrame:
    rows = []
    for m in pd.date_range("2020-10-01", "2026-08-01", freq="MS", tz="UTC"):
        w = df[(df.index >= m) & (df.index < m + pd.Timedelta(days=30))]
        if len(w) < 0.95 * 30 * 96:
            continue
        r = run_grid(w, fee)
        r["start"] = m
        rows.append(r)
    return pd.DataFrame(rows)


# ------------------------------------------------------------------------------------------------ DCA martingale
def run_dca(df: pd.DataFrame, fee: float = FEE) -> dict:
    o, h, l, c = (df[x].to_numpy() for x in ("open", "high", "low", "close"))
    capital = 1.0 + sum(DCA_SIZES)                       # 32 units
    cash, base, cost = capital, 0.0, 0.0                 # cost = quote spent in the round, fees included
    filled, base_px, in_round = 0, np.nan, False
    rounds, round_pnl, start_bar = [], [], 0
    eq = np.empty(len(o))
    wexp = np.empty(len(o))
    stuck = np.zeros(len(o), bool)
    worst_unreal = 0.0
    pending_entry = True
    for t in range(len(o)):
        if pending_entry:                                # base order at market, at the open
            qty = 1.0 / o[t]
            cash -= 1.0 * (1 + fee)
            base, cost, filled, base_px, in_round = qty, 1.0 * (1 + fee), 0, o[t], True
            pending_entry, start_bar = False, t
        last = o[t]
        for y in path_points(o[t], h[t], l[t], c[t]):
            if not in_round:
                break
            if y < last:
                while filled < len(DCA_SIZES) and y <= base_px * (1 - DCA_DEV * (filled + 1)):
                    px = base_px * (1 - DCA_DEV * (filled + 1))
                    amt = DCA_SIZES[filled]
                    cash -= amt * (1 + fee)
                    base += amt / px
                    cost += amt * (1 + fee)
                    filled += 1
            elif y > last:
                avg = (cost / (1 + fee)) / base          # average entry price (TP measured without fees, as Binance)
                tp = avg * (1 + DCA_TP)
                if y >= tp:
                    proceeds = base * tp * (1 - fee)
                    cash += proceeds
                    round_pnl.append(proceeds - cost)
                    rounds.append(t - start_bar + 1)
                    base, cost, in_round, pending_entry = 0.0, 0.0, False, True
            last = y
        equity = cash + base * c[t]
        eq[t] = equity
        wexp[t] = base * c[t] / equity if equity > 0 else 0.0
        if in_round:
            worst_unreal = min(worst_unreal, (base * c[t] - cost) / capital)
            stuck[t] = filled == len(DCA_SIZES)
    day = df.index.floor("D")
    daily_eq = pd.Series(eq, index=day).groupby(level=0).last()
    return {"equity": daily_eq / capital, "exposure": pd.Series(wexp, index=day).groupby(level=0).mean(), "round_pnl": np.array(round_pnl), "round_bars": np.array(rounds),
            "open_round_unreal": (base * c[-1] - cost) / capital if in_round else 0.0,
            "worst_unrealized_share_of_capital": worst_unreal, "stuck_share_of_bars": float(stuck.mean()),
            "stuck_days": float(stuck.sum() / 96.0), "capital_units": capital}


def sharpe_diff(a: np.ndarray, b: np.ndarray, seed: int = cm.SEED, n_boot: int = cm.N_BOOT) -> dict:
    """Annualised Sharpe of a minus that of b on the same days, with a paired iid bootstrap over days."""
    ok = np.isfinite(a) & np.isfinite(b)
    a, b = a[ok], b[ok]
    n = len(a)
    f = lambda x: x.mean(axis=-1) / x.std(axis=-1, ddof=1) * math.sqrt(365)
    rng = np.random.default_rng(seed)
    bs = np.empty(n_boot)
    for i in range(0, n_boot, 200):
        idx = rng.integers(0, n, size=(min(200, n_boot - i), n))
        bs[i:i + idx.shape[0]] = f(a[idx]) - f(b[idx])
    d = float(f(a) - f(b))
    lo, hi = np.percentile(bs, [2.5, 97.5])
    p = float(min(1.0, 2 * min((bs <= 0).mean(), (bs >= 0).mean())))
    return {"n_days": n, "diff": d, "lo": float(lo), "hi": float(hi), "p_bootstrap": p,
            "sharpe_a": float(f(a)), "sharpe_b": float(f(b))}


def main() -> None:
    ids = pr.register("t7_bots.py")                        # BEFORE loading market data
    prov = cm.provenance(["futures/BTCUSDT_15m.csv"])
    df = cm.load_perp("BTCUSDT", "15m")
    out = {"trial_ids": ids, "provenance": prov, "n_bars": len(df), "first": df.index[0], "last": df.index[-1]}

    gw = grid_windows(df)
    va = gw.value_added_bp.to_numpy()
    g = {"n_windows": len(gw), "value_added_bp": cm.summ(va), "grid_ret_bp": cm.summ(gw.ret_bp),
         "passive_ret_bp": cm.summ(gw.passive_bp), "btc_ret_bp": cm.summ(gw.btc_ret_bp),
         "grid_profit_bp": cm.summ(gw.grid_profit_bp),
         "share_grid_profit_positive": cm.wilson(int((gw.grid_profit_bp > 0).sum()), len(gw)),
         "share_total_return_negative": cm.wilson(int((gw.ret_bp < 0).sum()), len(gw)),
         "share_ends_out_of_range": cm.wilson(int((gw.ends_above | gw.ends_below).sum()), len(gw)),
         "worst_window_ret_bp": float(gw.ret_bp.min()), "best_window_ret_bp": float(gw.ret_bp.max()),
         "round_trips_mean": float(gw.round_trips.mean())}
    absr = np.abs(gw.btc_ret_bp.to_numpy())
    beta = np.polyfit(absr, va, 1)
    g["value_added_vs_abs_btc_move"] = {"slope_bp_per_bp": float(beta[0]), "intercept_bp": float(beta[1]),
                                        "corr": float(np.corrcoef(absr, va)[0, 1])}
    calm = absr < np.median(absr)
    g["value_added_calm_half_bp"] = cm.summ(va[calm])
    g["value_added_trending_half_bp"] = cm.summ(va[~calm])
    gw2 = grid_windows(df, 2 * FEE)
    g["fees_x2_value_added_bp"] = cm.summ(gw2.value_added_bp)
    g["windows"] = gw.assign(start=gw.start.astype(str)).round(2).to_dict(orient="records")
    out["GRID-SPOT"] = g

    d = run_dca(df)
    eq = d["equity"]
    rets = eq.pct_change().dropna()
    w = d["exposure"].reindex(eq.index)
    btc_daily = df.close.groupby(df.index.floor("D")).last().pct_change().reindex(rets.index)
    wbar = float(w.mean())
    bench = wbar * btc_daily
    sd = sharpe_diff(rets.to_numpy(), bench.to_numpy())
    dd = float((eq / eq.cummax() - 1).min())
    bench_eq = (1 + bench.fillna(0)).cumprod()
    m = {"capital_units": d["capital_units"], "mean_exposure": wbar, "total_return": float(eq.iloc[-1] - 1),
         "years": float(len(eq) / 365.0), "cagr": float(eq.iloc[-1] ** (365.0 / len(eq)) - 1),
         "maxdd": dd, "sharpe_daily": cm.sharpe_daily(rets.to_numpy() * 1e4),
         "benchmark_constant_exposure": {"total_return": float(bench_eq.iloc[-1] - 1),
                                         "maxdd": float((bench_eq / bench_eq.cummax() - 1).min()),
                                         "sharpe_daily": cm.sharpe_daily(bench.to_numpy() * 1e4)},
         "sharpe_diff": sd, "rounds_closed": len(d["round_pnl"]),
         "rounds_won": cm.wilson(int((d["round_pnl"] > 0).sum()), len(d["round_pnl"])),
         "mean_round_profit_share_of_capital": float(d["round_pnl"].mean() / d["capital_units"]),
         "median_round_hours": float(np.median(d["round_bars"]) / 4.0),
         "max_round_days": float(d["round_bars"].max() / 96.0),
         "open_round_unrealized_share_of_capital": d["open_round_unreal"],
         "worst_unrealized_share_of_capital": d["worst_unrealized_share_of_capital"],
         "stuck_days_all_dca_filled": d["stuck_days"], "stuck_share_of_time": d["stuck_share_of_bars"]}
    d2 = run_dca(df, 2 * FEE)
    m["fees_x2_total_return"] = float(d2["equity"].iloc[-1] - 1)
    yrs = eq.index.year
    m["by_year_return"] = {int(y): float(eq[yrs == y].iloc[-1] / eq[yrs == y].iloc[0] - 1) for y in sorted(set(yrs))}
    # reference only (not a trial): simple weekly time DCA of the same 32 units, bought every Monday open
    mondays = df[(df.index.weekday == 0) & (df.index.hour == 0) & (df.index.minute == 0)]
    units = 32.0 / len(mondays)
    coins = (units * (1 - FEE) / mondays.open).sum()
    m["referencia_dca_semanal_simple"] = {"buys": len(mondays), "final_value_over_capital": float(coins * df.close.iloc[-1] / 32.0)}
    out["DCA-MARTINGALA"] = m

    cm.save_json(out, "t7_bots.json")
    pr.record_once(ids["GRID-SPOT"], cm.clean({
        "metrica_primaria": "valor_anadido_por_ventana_pb", "unidad": "pb del capital por ventana de 30 dias",
        "n": g["value_added_bp"]["n"], "media": g["value_added_bp"]["mean"],
        "ic95": [g["value_added_bp"]["lo"], g["value_added_bp"]["hi"]], "p": g["value_added_bp"]["p"],
        "sharpe": g["value_added_bp"]["sharpe_obs"], "sharpe_unidad": "por_ventana",
        "beneficio_grid_positivo": g["share_grid_profit_positive"], "retorno_total_negativo": g["share_total_return_negative"],
        "acaba_fuera_de_rango": g["share_ends_out_of_range"], "comision_x2_valor_anadido": g["fees_x2_value_added_bp"],
        "tendencia": g["value_added_vs_abs_btc_move"], "resultados": "12_basura/results/t7_bots.json"}))
    pr.record_once(ids["DCA-MARTINGALA"], cm.clean({
        "metrica_primaria": "sharpe_bot_menos_sharpe_exposicion_constante", "unidad": "Sharpe anual (raiz 365)",
        "n": sd["n_days"], "media": sd["diff"], "ic95": [sd["lo"], sd["hi"]], "p": sd["p_bootstrap"],
        "sharpe": sd["sharpe_a"] / math.sqrt(365), "sharpe_unidad": "por_dia", "sharpe_bot": sd["sharpe_a"],
        "sharpe_benchmark": sd["sharpe_b"], "maxdd": dd, "rondas_ganadas": m["rounds_won"],
        "peor_perdida_latente_sobre_capital": m["worst_unrealized_share_of_capital"],
        "dias_atascado": m["stuck_days_all_dca_filled"], "comision_x2_retorno_total": m["fees_x2_total_return"],
        "resultados": "12_basura/results/t7_bots.json"}))
    lines = ["# t7 · Bots de la app: grid de spot y DCA con martingala (BTC, ruta de 15 min)", "",
             f"## GRID-SPOT ({ids['GRID-SPOT']}): {g['n_windows']} ventanas de 30 días", "",
             f"- Valor añadido frente a mantener la asignación inicial: {cm.fmt(g['value_added_bp'])} pb por ventana.",
             (f"- Retorno del grid: {cm.fmt(g['grid_ret_bp'])} pb; pasivo: {cm.fmt(g['passive_ret_bp'])} pb; BTC: "
             f"{cm.fmt(g['btc_ret_bp'])} pb."),
             (f"- 'Beneficio de grid' realizado (lo que la app destaca): {cm.fmt(g['grid_profit_bp'])} pb; positivo en "
             f"{cm.fmt_w(g['share_grid_profit_positive'])} de las ventanas, mientras el retorno total es negativo en "
             f"{cm.fmt_w(g['share_total_return_negative'])}."),
             f"- Acaba fuera del rango: {cm.fmt_w(g['share_ends_out_of_range'])}; peor ventana {g['worst_window_ret_bp']:+.0f} pb.",
             (f"- Mitad tranquila (|BTC| bajo la mediana): {cm.fmt(g['value_added_calm_half_bp'])}; mitad con tendencia: "
             f"{cm.fmt(g['value_added_trending_half_bp'])} pb."),
             f"- Comisión x2: valor añadido {cm.fmt(g['fees_x2_value_added_bp'])} pb.", "",
             f"## DCA-MARTINGALA ({ids['DCA-MARTINGALA']}): {m['years']:.1f} años continuos", "",
             (f"- Rondas cerradas: {m['rounds_closed']}; ganadoras {cm.fmt_w(m['rounds_won'])}; beneficio medio por ronda "
             f"{100 * m['mean_round_profit_share_of_capital']:.3f} % del capital."),
             (f"- Retorno total {100 * m['total_return']:+.1f} % (CAGR {100 * m['cagr']:+.1f} %), drawdown máximo "
             f"{100 * m['maxdd']:.1f} %, peor pérdida latente {100 * m['worst_unrealized_share_of_capital']:.1f} % del capital; "
             f"{m['stuck_days_all_dca_filled']:.0f} días atascado con todas las DCA llenas."),
             (f"- Exposición media a BTC {100 * m['mean_exposure']:.1f} %; Sharpe del bot {sd['sharpe_a']:+.2f} frente a "
             f"{sd['sharpe_b']:+.2f} de la exposición constante: diferencia {sd['diff']:+.2f} [{sd['lo']:+.2f}; {sd['hi']:+.2f}] "
             f"(p {sd['p_bootstrap']:.3f})."),
             f"- Comisión x2: retorno total {100 * m['fees_x2_total_return']:+.1f} %.",
             (f"- Referencia (no es ensayo): DCA semanal simple de las mismas 32 unidades = "
             f"{m['referencia_dca_semanal_simple']['final_value_over_capital']:.2f} veces el capital al final."),
             "- Por año: " + "; ".join(f"{k} {100 * v:+.1f} %" for k, v in m["by_year_return"].items())]
    (cm.RESULTS / "t7_bots.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
