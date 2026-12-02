"""Didactic arithmetic for "how to recognise a bot or a method that empties your account" (gap H30). NOT trials.

1. Martingale ruin: exact probabilities for a doubling martingale (closed form), and the price-space martingale of
   the DCA bot of prereg.py (average price, break-even and loss after every DCA order).
2. Grid in a trend: closed-form value of the prereg.py grid (+/-15 %, 50 geometric grids, 0.10 % fee) when the price
   leaves the range downwards or upwards, against holding BTC or the initial allocation.
3. Copy-trading leaderboard placebo: 10 000 traders WITHOUT skill (random direction, heterogeneous leverage) on the
   REAL daily BTCUSDT path; who reaches the top 10 of a 30-day leaderboard, how many are liquidated, and what copying
   the top 10 for the next 30 days returns. It is a null benchmark with random entries on real prices (PLAN §2.11),
   not synthetic market data, and it is not a trial: nothing in it can be selected as a strategy.
4. Front-running of a signal channel: arithmetic of who buys from whom when the admin buys before posting.

Items 1, 2 and 4 are formulas evaluated on stated hypotheses (labelled as such in the report); item 3 uses
futures/BTCUSDT_1d.csv (sha256 checked).

Run: python3 -I docs/daytrade/research/12_basura/d1_didactica.py
Outputs: results/d1_didactica.json, results/d1_didactica.md.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import common12 as cm

FEE_SPOT = 0.001


# ------------------------------------------------------------------------------------------------ 1. martingale
def martingale_table() -> list[dict]:
    """Doubling after each loss, base stake 1, capital 2^n - 1 (n losses in a row = ruin).

    Per cycle (until the first win or n losses): P(ruin) = q^n; E[gain] = (1 - q^n) * 1 - q^n * (2^n - 1) = 1 - (2q)^n.
    P(ruin within N cycles) = 1 - (1 - q^n)^N.
    """
    rows = []
    for p_win in (0.5, 0.49, 0.486):
        q = 1 - p_win
        for n in (5, 7, 10):
            K = 2 ** n - 1
            pr_cycle = q ** n
            rows.append({"p_win": p_win, "n_doublings": n, "capital_units": K,
                         "p_ruin_per_cycle": pr_cycle, "expected_gain_per_cycle": 1 - (2 * q) ** n,
                         "p_ruin_100_cycles": 1 - (1 - pr_cycle) ** 100, "p_ruin_1000_cycles": 1 - (1 - pr_cycle) ** 1000,
                         "gain_if_1000_cycles_without_ruin": 1000, "loss_at_ruin": K})
    return rows


def dca_bot_arithmetic() -> list[dict]:
    """The prereg.py DCA bot: base 1 + DCA 1, 2, 4, 8, 16 at -2 ... -10 %; TP +1.5 % over the average price."""
    sizes = [1.0, 1.0, 2.0, 4.0, 8.0, 16.0]
    drops = [0.0, 0.02, 0.04, 0.06, 0.08, 0.10]
    rows, spent, coins = [], 0.0, 0.0
    for k, (s, d) in enumerate(zip(sizes, drops)):
        spent += s
        coins += s / (1 - d)
        avg = spent / coins
        rows.append({"orders_filled": k + 1, "price_vs_first": -d, "quote_invested": spent, "share_of_capital": spent / 32,
                     "avg_price_vs_first": avg - 1, "tp_price_vs_first": avg * 1.015 - 1,
                     "loss_if_price_falls_20pct_vs_first_share_of_capital": (coins * 0.80 - spent) / 32,
                     "loss_if_price_falls_50pct_vs_first_share_of_capital": (coins * 0.50 - spent) / 32})
    return rows


# ------------------------------------------------------------------------------------------------ 2. grid in a trend
def grid_trend() -> dict:
    """Closed form of the prereg.py grid with P0 = 1 (prices relative to the start)."""
    n, w = 50, 0.15
    lv = (1 - w) * ((1 + w) / (1 - w)) ** (np.arange(n + 1) / n)
    q = (1.0 / n) / lv[:-1]
    above = lv[:-1] > 1.0
    cash0 = 1.0 - q[above].sum() * (1 + FEE_SPOT)
    base0 = q[above].sum()
    spacing = lv[1] / lv[0] - 1
    out = {"spacing_pct": spacing * 100, "profit_per_round_trip_pct_of_grid": (spacing - 2 * FEE_SPOT) * 100,
           "initial_btc_share": base0 / (cash0 + base0)}
    # (a) falls straight below the range: every buy order fills at its level, nothing is sold
    buys = ~above
    cash_dn = cash0 - (q[buys] * lv[:-1][buys]).sum() * (1 + FEE_SPOT)
    base_dn = q.sum()
    avg_cost = (q[above].sum() * (1 + FEE_SPOT) + (q[buys] * lv[:-1][buys]).sum() * (1 + FEE_SPOT)) / base_dn
    scen = {}
    for p1 in (0.85, 0.70, 0.50):
        scen[f"falls_to_{p1:.2f}"] = {"grid_return": cash_dn + base_dn * p1 - 1, "btc_return": p1 - 1,
                                      "initial_allocation_return": cash0 + base0 * p1 - 1, "btc_share_end": 1.0,
                                      "avg_cost_vs_start": avg_cost - 1}
    # (b) rises straight above the range: every initial coin is sold one level up, the buy orders never fill
    cash_up = cash0 + (q[above] * lv[1:][above]).sum() * (1 - FEE_SPOT)
    for p1 in (1.15, 1.30, 1.50):
        scen[f"rises_to_{p1:.2f}"] = {"grid_return": cash_up - 1, "btc_return": p1 - 1,
                                      "initial_allocation_return": cash0 + base0 * p1 - 1, "btc_share_end": 0.0}
    # (c) range: round trips needed to repay a fall to the range floor and back
    loss_floor = cash_dn + base_dn * 0.85 - 1
    out["scenarios"] = scen
    out["round_trips_to_repay_floor_loss"] = -loss_floor / ((spacing - 2 * FEE_SPOT) / n)
    return out


# ------------------------------------------------------------------------------------------------ 3. copy trading
def leaderboard_placebo(seed: int = cm.SEED + 99) -> dict:
    """Random traders on the real BTC daily path; see module docstring."""
    d = cm.load_perp("BTCUSDT", "1d")
    o, h, l, c = (d[x].to_numpy() for x in ("open", "high", "low", "close"))
    rng = np.random.default_rng(seed)
    M, LEVS, P_FLIP, FEE, MMR, TOPN = 10_000, np.array([2, 5, 10, 20, 50]), 0.2, 0.0005, 0.004, 10

    def simulate(start: int, days: int, lev: np.ndarray, s0: np.ndarray, fees: bool) -> tuple[np.ndarray, np.ndarray]:
        eq = np.ones(len(lev))
        alive = np.ones(len(lev), bool)
        s = s0.copy()
        if fees:
            eq -= FEE * lev
        for t in range(start, start + days):
            if t > start:
                flip = rng.random(len(lev)) < P_FLIP
                s = np.where(flip, -s, s)
                if fees:
                    eq = np.where(flip & alive, eq * (1 - 2 * FEE * lev), eq)
            adverse = np.where(s > 0, l[t] / o[t] - 1, -(h[t] / o[t] - 1))
            liq = alive & (adverse <= -(1.0 / lev - MMR))
            eq = np.where(liq, 0.0, eq * (1 + s * lev * (c[t] / o[t] - 1)))
            alive &= ~liq
            eq = np.where(alive, eq, 0.0)
        return eq - 1.0, alive

    rows = []
    starts = [i for i in range(len(d)) if d.index[i].day == 1 and i + 60 < len(d)]
    for fees in (False, True):
        agg = []
        for st in starts:
            lev = rng.choice(LEVS, size=M)
            s0 = rng.choice([-1.0, 1.0], size=M)
            roi, alive = simulate(st, 30, lev, s0, fees)
            top = np.argsort(np.where(alive, roi, -np.inf))[-TOPN:]
            s_next = rng.choice([-1.0, 1.0], size=TOPN)
            roi_next, alive_next = simulate(st + 30, 30, lev[top], s_next, fees)
            follower = roi_next - 0.10 * np.maximum(roi_next, 0.0)
            agg.append({"liquidated_share": 1 - alive.mean(),
                        "liquidated_share_by_lev": {int(x): float(1 - alive[lev == x].mean()) for x in LEVS},
                        "median_roi_survivors": float(np.median(roi[alive])), "top10_roi_mean": float(roi[top].mean()),
                        "top10_lev_mean": float(lev[top].mean()), "top10_next_roi_mean": float(roi_next.mean()),
                        "top10_next_follower_roi_mean": float(follower.mean()),
                        "top10_next_liquidated_share": float(1 - alive_next.mean())})
        a = pd.DataFrame(agg)
        rows.append({"fees_and_profit_share": fees, "n_windows": len(a),
                     "liquidated_share_30d": cm.summ(a.liquidated_share),
                     "liquidated_share_by_leverage": {int(x): float(np.mean([r[int(x)] for r in a.liquidated_share_by_lev]))
                                                      for x in LEVS},
                     "median_roi_survivors": cm.summ(a.median_roi_survivors), "top10_roi": cm.summ(a.top10_roi_mean),
                     "top10_leverage_mean": float(a.top10_lev_mean.mean()),
                     "copy_top10_next_30d_roi": cm.summ(a.top10_next_roi_mean),
                     "copy_top10_next_30d_follower_roi_after_10pct_profit_share": cm.summ(a.top10_next_follower_roi_mean),
                     "top10_liquidated_next_30d": cm.summ(a.top10_next_liquidated_share)})
    return {"traders": M, "leverages": LEVS.tolist(), "p_flip_per_day": P_FLIP, "fee_per_side": FEE, "mmr": MMR,
            "windows_start": "día 1 de cada mes, 2020-09 a 2026-07", "results": rows}


# ------------------------------------------------------------------------------------------------ 4. front-running
def front_running() -> list[dict]:
    """Admin buys at P0, posts; followers buy in a wave that lifts the price linearly to P0 (1 + x); the admin sells
    into the wave at the top; the price then returns to P0 (1 + r). Follower k of N buys at P0 (1 + x k / N)."""
    rows = []
    for x in (0.05, 0.10, 0.20, 0.50):
        for r in (0.0, x / 4):
            n = 1000
            k = np.arange(1, n + 1)
            entry = 1 + x * k / n
            ret = (1 + r) / entry - 1 - 2 * FEE_SPOT
            rows.append({"push_x": x, "residual_r": r, "follower_mean_return": float(ret.mean()),
                         "share_of_followers_losing": float((ret < 0).mean()), "first_decile_return": float(ret[:100].mean()),
                         "last_decile_return": float(ret[-100:].mean()), "admin_return": x - 2 * FEE_SPOT})
    return rows


def main() -> None:
    prov = cm.provenance(["futures/BTCUSDT_1d.csv"])
    out = {"provenance": prov, "martingale": martingale_table(), "dca_bot": dca_bot_arithmetic(), "grid": grid_trend(),
           "copy_trading_placebo": leaderboard_placebo(), "front_running": front_running()}
    cm.save_json(out, "d1_didactica.json")
    L = ["# d1 · Aritmética para reconocer un bot o un método que vacía la cuenta", "",
         "## Martingala de doblar tras cada pérdida (apuesta base 1)", "",
         "| P(ganar) | Dobles | Capital | P(ruina) por ciclo | Ganancia esperada por ciclo | P(ruina) en 100 ciclos | en 1 000 |",
         "|---|---|---|---|---|---|---|"]
    for r in out["martingale"]:
        L.append(f"| {r['p_win']} | {r['n_doublings']} | {r['capital_units']} | {r['p_ruin_per_cycle']:.4f} | "
                 f"{r['expected_gain_per_cycle']:+.3f} | {100 * r['p_ruin_100_cycles']:.1f} % | {100 * r['p_ruin_1000_cycles']:.1f} % |")
    L += ["", "## Bot DCA con multiplicador 2 (el de prereg.py)", "",
          ("| Órdenes llenas | Precio frente a la 1.ª | Invertido (de 32) | Precio medio | Precio de la toma de beneficio | "
          "Pérdida si cae un 20 % | si cae un 50 % |"), "|---|---|---|---|---|---|---|"]
    for r in out["dca_bot"]:
        L.append(f"| {r['orders_filled']} | {100 * r['price_vs_first']:+.0f} % | {r['quote_invested']:.0f} "
                 f"({100 * r['share_of_capital']:.0f} %) | {100 * r['avg_price_vs_first']:+.2f} % | "
                 f"{100 * r['tp_price_vs_first']:+.2f} % | {100 * r['loss_if_price_falls_20pct_vs_first_share_of_capital']:+.1f} % | "
                 f"{100 * r['loss_if_price_falls_50pct_vs_first_share_of_capital']:+.1f} % |")
    g = out["grid"]
    L += ["", (f"## Grid ±15 %, 50 rejillas: separación {g['spacing_pct']:.3f} %, beneficio por ida y vuelta "
          f"{g['profit_per_round_trip_pct_of_grid']:.3f} % de la rejilla; BTC al inicio {100 * g['initial_btc_share']:.0f} %"), "",
          "| Escenario | Grid | BTC | Asignación inicial sin tocar | % en BTC al final |", "|---|---|---|---|---|"]
    for k, v in g["scenarios"].items():
        L.append(f"| {k} | {100 * v['grid_return']:+.1f} % | {100 * v['btc_return']:+.1f} % | "
                 f"{100 * v['initial_allocation_return']:+.1f} % | {100 * v['btc_share_end']:.0f} % |")
    L += ["", (f"Idas y vueltas completas necesarias para recuperar la pérdida de bajar al suelo del rango: "
          f"{g['round_trips_to_repay_floor_loss']:.0f}."), "", "## Placebo del ranking de copy trading (BTC diario real)", ""]
    for r in out["copy_trading_placebo"]["results"]:
        tag = "con comisiones y 10 % de reparto" if r["fees_and_profit_share"] else "sin comisiones"
        L.append(f"- {tag} ({r['n_windows']} ventanas): liquidados en 30 días {cm.fmt(r['liquidated_share_30d'], 3)}; "
                 f"top 10 en la ventana de ranking {cm.fmt(r['top10_roi'], 2)} (apalancamiento medio "
                 f"{r['top10_leverage_mean']:.0f}x); copiarlos los 30 días siguientes "
                 f"{cm.fmt(r['copy_top10_next_30d_follower_roi_after_10pct_profit_share'], 3)}; liquidados en esos 30 días "
                 f"{cm.fmt(r['top10_liquidated_next_30d'], 3)}.")
    L += ["", "## Front-running de un canal de señales", "",
          "| Empuje | Residuo | Seguidor medio | Seguidores que pierden | Primer 10 % | Último 10 % | Administrador |",
          "|---|---|---|---|---|---|---|"]
    for r in out["front_running"]:
        L.append(f"| {100 * r['push_x']:.0f} % | {100 * r['residual_r']:.1f} % | {100 * r['follower_mean_return']:+.1f} % | "
                 f"{100 * r['share_of_followers_losing']:.0f} % | {100 * r['first_decile_return']:+.1f} % | "
                 f"{100 * r['last_decile_return']:+.1f} % | {100 * r['admin_return']:+.1f} % |")
    (cm.RESULTS / "d1_didactica.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
