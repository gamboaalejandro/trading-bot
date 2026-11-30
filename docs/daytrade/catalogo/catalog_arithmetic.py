"""Reproducible arithmetic behind the figures labelled [CÁLCULO] in CATALOGO_ESTRATEGIAS.md.

Nothing here is a backtest. It is arithmetic on:
  * reference cost schedules (task brief / PLAN §5.4 / docs/research/04_futuros.md),
  * published results already committed in the repo
    (docs/daytrade/research/09_cripto/results/b_orb.json),
  * figures transcribed from docs/daytrade/RESUMEN_INVESTIGACION.md and
    docs/daytrade/research/03_metatrader5.md (marked SRC_* below).

Outputs: results/catalog_arithmetic.json and results/catalog_arithmetic.md
Run:     python3 docs/daytrade/catalogo/catalog_arithmetic.py   (stdlib only)
"""

from __future__ import annotations

import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORB_JSON = HERE.parent / "research" / "09_cripto" / "results" / "b_orb.json"
OUT_DIR = HERE / "results"

# --- 1. Round-trip cost scenarios in basis points (pb) of notional --------------------
# Fees per side: Binance spot 0.10% (0.075% with BNB); USDT-M futures 0.02% maker /
# 0.05% taker (VIP0, to be verified with /fapi/v1/commissionRate). Slippage: 2 pb per
# taker side (PLAN §5.4, liquidity tier A = BTC/ETH). CFD US100: 0.35-0.64 pb round trip
# (RESUMEN §3, spread-based, 1.6 pb on FOMC days).
SLIP_TAKER_PB = 2.0
COST_SCENARIOS_PB = {
    "binance_usdm_maker_maker": 2.0 + 2.0,
    "binance_usdm_mixed_maker_in_taker_out": 2.0 + 5.0 + SLIP_TAKER_PB,
    "binance_usdm_taker_taker": 5.0 + 5.0 + 2 * SLIP_TAKER_PB,
    "binance_spot_bnb_taker": 7.5 + 7.5 + 2 * SLIP_TAKER_PB,
    "binance_spot_taker": 10.0 + 10.0 + 2 * SLIP_TAKER_PB,
    "cfd_us100_low": 0.35,
    "cfd_us100_high": 0.64,
    "cfd_us100_fomc_day": 1.6,
}
COST_GATE_R = 0.10  # MT5 playbook gate: cost / R <= 0.10 (RESUMEN §6)

# --- 2. Transcribed figures (SRC_*) ----------------------------------------------------
# RESUMEN §3: US100 cost 0.35-0.64 pb == 0.011-0.020 R with the ORB-5 stop.
SRC_US100_COST_R = {"cfd_us100_low": 0.011, "cfd_us100_high": 0.020}
# RESUMEN §2: SPY 1m 2000-2026, 6 250 sessions; ORB-5 subsets (mean R, t, n).
SRC_SPY_SESSIONS = 6250
SRC_SPY_SETUPS = {
    "SPY ORB-5 |gap|>=0.25 ATR": {"mean_R": 0.172, "t": 3.92, "n": 3064},
    "SPY ORB-5 inside day": {"mean_R": 0.361, "t": 3.37, "n": 631},
    "SPY Open Drive 10:00": {"mean_R": 0.206, "t": 4.47, "n": 998},
}
NYSE_SESSIONS_PER_YEAR = 252  # convention for "per year" conversions
# 03_metatrader5 §9.3 (estimate, broker spec to verify): US100 ~28 200, 1 USD/point/lot.
SRC_US100_NOTIONAL_001_LOT_USD = 282.0
# FINAL_REPORT §7(b) / 09 §7.3 [VERIFICAR with exchangeInfo]: BTCUSDT perp MIN_NOTIONAL.
SRC_BTCUSDT_PERP_MIN_NOTIONAL = 100.0
# Constitution I: execution-validation exception, up to 100 USD per market, no leverage.
EXCEPTION_EQUITY_USD = 100.0
RISK_LEVELS = (0.0020, 0.0025)  # 0.20 % (US100 core) and 0.25 % (cap) per trade
RISK_CODE_CEILING = 0.005  # 0.5 % hard ceiling in code
DEMO_TRADES_4W = 20  # ~1 trade per NYSE session over 4 weeks


def sd_from_t(mean: float, t: float, n: int) -> float:
    """Per-trade standard deviation implied by a mean, its t statistic and n."""
    return mean * math.sqrt(n) / t


def power_rows(label: str, mean: float, sd: float, trades_per_year: float) -> dict:
    ratio = mean / sd
    n_t2 = (2.0 * sd / mean) ** 2
    n_t3 = (3.0 * sd / mean) ** 2
    return {
        "setup": label,
        "mean_R": round(mean, 3),
        "sd_R": round(sd, 2),
        "t_after_4w_demo": round(ratio * math.sqrt(DEMO_TRADES_4W * trades_per_year / NYSE_SESSIONS_PER_YEAR), 2),
        "trades_for_t2": round(n_t2),
        "trades_for_t3": round(n_t3),
        "trades_per_year": round(trades_per_year, 1),
        "years_for_t3": round(n_t3 / trades_per_year, 1),
    }


def main() -> None:
    out: dict = {}

    # 1) costs: minimum stop distance that passes cost/R <= 0.10
    out["costs"] = [
        {
            "scenario": k,
            "round_trip_pb": round(v, 2),
            "min_stop_pb_for_costR_0.10": round(v / COST_GATE_R, 1),
        }
        for k, v in COST_SCENARIOS_PB.items()
    ]
    # implied US100 ORB-5 stop distance from RESUMEN (cost pb / cost R)
    out["us100_implied_stop_pb"] = {
        k: round(COST_SCENARIOS_PB[k] / r, 1) for k, r in SRC_US100_COST_R.items()
    }

    # 2) cost in R at the median crypto ORB stop (09_cripto/b_orb.json), notional needed,
    #    and the yearly edge-vs-cost budget. With fixed-risk sizing the notional changes
    #    with each stop, so the average cost in R is (gross - net), not cost/median stop.
    orb = json.loads(ORB_JSON.read_text())
    crypto_rows, budget_rows, power = [], [], []
    for key in ("BTCUSDT|NY|DIR", "ETHUSDT|NY|DIR", "SOLUSDT|NY|DIR",
                "BTCUSDT|NY|BRK", "ETHUSDT|NY|BRK", "SOLUSDT|NY|BRK"):
        allc = orb[key]["contexts"]["all"]
        stop = allc["risk_bp_median"]
        row = {"setup": key, "median_stop_pb": round(stop, 1),
               "notional_x_equity_at_0.20pct_risk": round(RISK_LEVELS[0] / (stop / 1e4), 2),
               "notional_x_equity_at_0.25pct_risk": round(RISK_LEVELS[1] / (stop / 1e4), 2)}
        for scen in ("binance_usdm_maker_maker", "binance_usdm_mixed_maker_in_taker_out",
                     "binance_usdm_taker_taker", "binance_spot_taker"):
            row[f"costR_{scen}"] = round(COST_SCENARIOS_PB[scen] / stop, 3)
        crypto_rows.append(row)
        g = allc["gross"]
        if key.split("|")[0] in ("BTCUSDT", "ETHUSDT"):
            brow = {"setup": key, "trades_per_year": NYSE_SESSIONS_PER_YEAR,
                    "gross_R_per_year": round(g["mean"] * NYSE_SESSIONS_PER_YEAR, 1)}
            for scen in ("maker", "mixed", "taker"):
                cost_r = g["mean"] - allc[scen]["mean"]  # average cost (+funding) in R
                brow[f"cost_R_per_year_{scen}"] = round(cost_r * NYSE_SESSIONS_PER_YEAR, 1)
            brow["gross_pct_equity_per_year_at_0.25pct"] = round(
                g["mean"] * RISK_LEVELS[1] * NYSE_SESSIONS_PER_YEAR * 100, 1)
            brow["taker_cost_pct_equity_per_year_at_0.25pct"] = round(
                (g["mean"] - allc["taker"]["mean"]) * RISK_LEVELS[1] * NYSE_SESSIONS_PER_YEAR * 100, 1)
            budget_rows.append(brow)
            sd = sd_from_t(g["mean"], g["t"], g["n"])
            power.append(power_rows(f"{key} gross", g["mean"], sd, NYSE_SESSIONS_PER_YEAR))
            mixed = allc["mixed"]["mean"]
            if mixed > 0:
                power.append(power_rows(f"{key} net mixed 9 pb (same sd)", mixed, sd, NYSE_SESSIONS_PER_YEAR))
    # day-type frequencies on NYSE sessions (share of the 'all' sample of NY ORB-DIR)
    freq_rows = []
    for key in ("BTCUSDT|NY|DIR", "ETHUSDT|NY|DIR"):
        n_all = orb[key]["contexts"]["all"]["n"]
        row = {"setup": key, "n_sessions": n_all}
        for grp in ("contexts", "daytypes"):
            for name, v in orb[key][grp].items():
                if name != "all":
                    row[f"{name}_pct"] = round(100 * v["n"] / n_all, 1)
        freq_rows.append(row)
    out["crypto_daytype_share_pct"] = freq_rows
    out["crypto_cost_in_R"] = crypto_rows
    out["crypto_yearly_edge_vs_cost"] = budget_rows

    # US100 / SPY-gap proxy: gross 0.172 R on ~49 % of sessions, cost 0.011-0.020 R
    gap = SRC_SPY_SETUPS["SPY ORB-5 |gap|>=0.25 ATR"]
    tpy = gap["n"] / SRC_SPY_SESSIONS * NYSE_SESSIONS_PER_YEAR
    out["us100_yearly_edge_vs_cost"] = {
        "trades_per_year": round(tpy, 1),
        "gross_R_per_year_spy_proxy": round(gap["mean_R"] * tpy, 1),
        "cost_R_per_year_low": round(SRC_US100_COST_R["cfd_us100_low"] * tpy, 1),
        "cost_R_per_year_high": round(SRC_US100_COST_R["cfd_us100_high"] * tpy, 1),
        "notional_x_equity_at_0.20pct_risk_implied_stop": round(
            RISK_LEVELS[0] / (out["us100_implied_stop_pb"]["cfd_us100_low"] / 1e4), 2),
    }

    # 3) statistical power of demo vs history (SPY subsets: frequency from n / sessions)
    freq = {}
    for label, s in SRC_SPY_SETUPS.items():
        share = s["n"] / SRC_SPY_SESSIONS
        freq[label] = round(100 * share, 1)
        sd = sd_from_t(s["mean_R"], s["t"], s["n"])
        power.append(power_rows(label, s["mean_R"], sd, share * NYSE_SESSIONS_PER_YEAR))
    out["spy_context_share_pct_of_sessions"] = freq
    out["power"] = power

    # 4) minimum sizes vs the 100 USD exception
    sizing = []
    for key in ("BTCUSDT|NY|DIR", "BTCUSDT|NY|BRK"):
        stop = orb[key]["contexts"]["all"]["risk_bp_median"] / 1e4
        for risk in RISK_LEVELS:
            sizing.append({
                "case": f"{key} min notional {SRC_BTCUSDT_PERP_MIN_NOTIONAL:.0f} USDT, risk {risk:.2%}",
                "equity_needed_usdt": round(SRC_BTCUSDT_PERP_MIN_NOTIONAL * stop / risk),
            })
        sizing.append({
            "case": f"{key} with {EXCEPTION_EQUITY_USD:.0f} USDT equity at min notional",
            "risk_pct_of_equity": round(100 * SRC_BTCUSDT_PERP_MIN_NOTIONAL * stop / EXCEPTION_EQUITY_USD, 2),
            "exceeds_code_ceiling_0.5pct": SRC_BTCUSDT_PERP_MIN_NOTIONAL * stop / EXCEPTION_EQUITY_USD > RISK_CODE_CEILING,
        })
    for key in ("ETHUSDT|NY|DIR", "ETHUSDT|NY|BRK"):
        stop = orb[key]["contexts"]["all"]["risk_bp_median"] / 1e4
        sizing.append({
            "case": f"{key} with {EXCEPTION_EQUITY_USD:.0f} USDT equity, risk 0.25% at median stop",
            "notional_needed_usdt": round(EXCEPTION_EQUITY_USD * RISK_LEVELS[1] / stop, 1),
            "note": "fits only if ETHUSDT perp MIN_NOTIONAL is below this [VERIFICAR exchangeInfo]",
        })
    sizing.append({
        "case": "US100 0.01 lot (~282 USD notional) on 100 USD equity",
        "effective_leverage_x": round(SRC_US100_NOTIONAL_001_LOT_USD / EXCEPTION_EQUITY_USD, 2),
        "fits_no_leverage_exception": SRC_US100_NOTIONAL_001_LOT_USD <= EXCEPTION_EQUITY_USD,
    })
    out["sizing_vs_exception"] = sizing

    OUT_DIR.mkdir(exist_ok=True)
    (OUT_DIR / "catalog_arithmetic.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    (OUT_DIR / "catalog_arithmetic.md").write_text(render_md(out))
    print(render_md(out))


def table(rows: list[dict]) -> list[str]:
    keys = list(rows[0].keys())
    lines = ["| " + " | ".join(keys) + " |", "|" + "---|" * len(keys)]
    lines += ["| " + " | ".join(str(r.get(k, "")) for k in keys) + " |" for r in rows]
    return lines


def render_md(out: dict) -> str:
    L = ["# Aritmética del catálogo (generado por `catalog_arithmetic.py`)", "",
         "Aritmética sobre costes de referencia, resultados commiteados (`09_cripto/results/b_orb.json`) y cifras",
         "transcritas de `RESUMEN_INVESTIGACION.md` y `research/03_metatrader5.md`. No es un backtest.", "",
         "## 1. Coste de ida y vuelta y stop mínimo para coste/R ≤ 0.10", ""]
    L += table(out["costs"])
    L += ["", f"Stop implícito del ORB-5 de US100 (pb) = coste pb / coste R: {out['us100_implied_stop_pb']}", "",
          "## 2. Coste en R con el stop mediano del ORB de la apertura de NY (cripto)", ""]
    L += table(out["crypto_cost_in_R"])
    L += ["", "Frecuencia de cada tipo de día (% de las sesiones de NYSE con ORB-DIR; los terciles excluyen el primer año sin historia):", ""]
    L += table(out["crypto_daytype_share_pct"])
    L += ["", "## 3. Presupuesto anual: edge bruto frente a coste medio (R/año y % de equity)", "",
          "Coste medio en R = bruto − neto de cada escenario (incluye el funding). 252 operaciones/año.", ""]
    L += table(out["crypto_yearly_edge_vs_cost"])
    L += ["", f"US100 (proxy SPY con gap): {out['us100_yearly_edge_vs_cost']}", "",
          "## 4. Potencia: t esperado tras 4 semanas de demo y operaciones necesarias", "",
          f"Frecuencia de los contextos de SPY (% de sesiones): {out['spy_context_share_pct_of_sessions']}", ""]
    L += table(out["power"])
    L += ["", "## 5. Tamaños mínimos frente a la excepción de 100 USD", ""]
    for r in out["sizing_vs_exception"]:
        L.append(f"- {r}")
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    main()
