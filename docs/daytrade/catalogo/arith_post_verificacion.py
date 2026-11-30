"""Post-verification arithmetic for the catalog v0.2 (no new tests, no new data).

Reads only the committed verifier outputs (verificacion/A and C) and derives:
- net R at other round-trip costs (cost in R is linear in the cost in bp for a fixed
  set of stops, so net(c) = gross - (gross - net_0.64) * c / 0.64);
- break-even round-trip cost (bp) at which the mean net R is zero;
- trades needed for t = 2 and t = 3 and the years that takes at the observed frequency;
- the P4 ceiling (quarter Kelly on half the edge, f* = mu / sigma^2 in R units) at the
  mean and at the lower 95 % bound of the net R at 0.64 bp.

It also derives, for M1 on ETH (verificacion/B), the P4 ceiling expressed as notional / equity
(f* = mu / sigma^2 on per-session returns in bp of notional) and the capital needed to reach the
20 USDT ETHUSDT minimum notional for a given risk and stop distance (pure arithmetic).

Usage: python docs/daytrade/catalogo/arith_post_verificacion.py
Writes docs/daytrade/catalogo/results/arith_post_verificacion.json and prints a table.
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
A = json.loads((HERE / "verificacion/A/results/open_setups.json").read_text())
CFD = json.loads((HERE / "verificacion/A/results/cfd_megacaps.json").read_text())
SESSIONS_PER_YEAR = 252


def versions() -> dict[str, dict]:
    spy, us100 = A["SPY_2001_2026"], CFD["US100_CFD_2013_2023"]
    out = {}
    for name, block, share in (
        ("US100 CFD ORB-15 BRK gap (2013-23)", us100["ORB15_BRK"]["gap"], us100["share_abs_gap_ge_0.25"]),
        ("US100 CFD ORB-15 DIR gap (2013-23)", us100["ORB15_DIR"]["gap"], us100["share_abs_gap_ge_0.25"]),
        ("SPY ORB-5 BRK gap (2001-26)", spy["ORB5_BRK"]["gap"], spy["share_sessions_abs_gap_ge_0.25"]),
        ("SPY ORB-5 DIR gap (2001-26)", spy["ORB5_DIR"]["gap"], spy["share_sessions_abs_gap_ge_0.25"]),
    ):
        net_key = "net_0.64pb" if "net_0.64pb" in block else "net_cfd_0.64pb_rt"
        out[name] = {"gross": block["gross"], "net064": block[net_key],
                     "median_stop_pb": block.get("median_stop_pb"), "share": share}
    return out


def derive(v: dict) -> dict:
    g, n64 = v["gross"], v["net064"]
    mu, sd, n = g["mean"], g["sd"], g["n"]
    cost_r_064 = mu - n64["mean"]
    per_year = v["share"] * SESSIONS_PER_YEAR
    res = {
        "n": n, "gross_R": round(mu, 4), "t_gross": g["t"], "median_stop_pb": v["median_stop_pb"],
        "trades_per_year": round(per_year, 1), "gross_R_per_year": round(mu * per_year, 1),
        "breakeven_round_trip_pb": round(0.64 * mu / cost_r_064, 2),
    }
    for c in (0.35, 0.64, 1.0, 1.6, 2.0):
        net = mu - cost_r_064 * c / 0.64
        res[f"net_R_{c}pb"] = round(net, 4)
        res[f"t_net_{c}pb"] = round(net / (sd / n ** 0.5), 2)
        res[f"cost_R_per_year_{c}pb"] = round(cost_r_064 * c / 0.64 * per_year, 1)
    res["t_after_4_weeks_gross"] = round(mu / (sd / (20 * v["share"]) ** 0.5), 2)  # ~20 sessions
    for z in (2, 3):
        for label, m in (("gross", mu), ("net_0.64pb", n64["mean"])):
            need = (z * sd / m) ** 2 if m > 0 else float("inf")
            res[f"trades_for_t{z}_{label}"] = round(need)
            res[f"years_for_t{z}_{label}"] = round(need / per_year, 1)
    var = n64["sd"] ** 2
    lo = n64["ci95"][0]
    res["P4_risk_pct_at_mean_net_0.64pb"] = round(100 * 0.25 * 0.5 * n64["mean"] / var, 3)
    res["P4_risk_pct_at_lower_ci_net_0.64pb"] = round(100 * 0.25 * 0.5 * lo / var, 3)
    return res


def m1_eth() -> dict:
    b = json.loads((HERE / "verificacion/B/results/verify_b_crypto.json").read_text())["m1"]["ETHUSDT"]
    out = {}
    for scen in ("gross", "mixed", "taker"):
        x = b["base"][scen]
        sd = x["mean"] / x["t"] * x["n"] ** 0.5 / 1e4          # per-session sd, fraction of notional
        for label, m in (("mean", x["mean"]), ("lower_ci", x["lo"])):
            f_star = (m / 1e4) / sd ** 2                       # Kelly notional / equity
            out[f"P4_notional_x_{scen}_{label}"] = round(0.25 * 0.5 * f_star, 3)
        out[f"sd_per_session_bp_{scen}"] = round(sd * 1e4, 1)
    for scen in ("gross", "mixed"):
        x = b["base"][scen]
        sd_bp = x["mean"] / x["t"] * x["n"] ** 0.5
        out[f"t_after_4_weeks_{scen}"] = round(x["mean"] / (sd_bp / 20 ** 0.5), 2)
        need = (3 * sd_bp / x["mean"]) ** 2
        out[f"trades_for_t3_{scen}"] = round(need)
        out[f"years_for_t3_{scen}"] = round(need / SESSIONS_PER_YEAR, 1)
    for stop_pct in (2, 3, 4, 5):
        for risk_pct in (0.10, 0.20):
            out[f"capital_for_20usdt_min_stop{stop_pct}pct_risk{risk_pct}pct"] = round(20 * stop_pct / risk_pct)
    return out


def orbdir_eth_maker() -> dict:
    """Power of C4b: ETH ORB-DIR with a post-only limit at the range close (verifier B fill model)."""
    b = json.loads((HERE / "verificacion/B/results/verify_b_crypto.json").read_text())
    x = b["orb"]["ETHUSDT"]["DIR"]["maker_limit_at_OR_close_strict"]
    f = x["filled_mixed_R"]
    sd = f["mean"] / f["t"] * f["n"] ** 0.5
    need = (3 * sd / f["mean"]) ** 2
    return {"fill_rate": x["fill_rate"], "filled_mixed_R": f["mean"], "t": f["t"], "sd_R": round(sd, 2),
            "expected_mixed_R_per_session": x["expected_mixed_R_per_session"],
            "t_after_4_weeks": round(f["mean"] / (sd / 20 ** 0.5), 2),
            "trades_for_t3": round(need), "years_for_t3": round(need / SESSIONS_PER_YEAR, 1)}


def main() -> None:
    results = {k: derive(v) for k, v in versions().items()}
    results["M1 ETH (sizing)"] = m1_eth()
    results["C4b ETH ORB-DIR maker (power)"] = orbdir_eth_maker()
    path = HERE / "results/arith_post_verificacion.json"
    path.write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n")
    cols = ["gross_R", "t_gross", "t_after_4_weeks_gross", "median_stop_pb", "breakeven_round_trip_pb", "net_R_0.64pb",
            "t_net_0.64pb", "net_R_1.6pb", "t_net_1.6pb", "trades_per_year", "gross_R_per_year",
            "cost_R_per_year_0.64pb", "cost_R_per_year_1.6pb", "trades_for_t3_gross",
            "years_for_t3_gross", "trades_for_t2_net_0.64pb", "years_for_t2_net_0.64pb",
            "P4_risk_pct_at_mean_net_0.64pb", "P4_risk_pct_at_lower_ci_net_0.64pb"]
    print("| version | " + " | ".join(cols) + " |")
    print("|---" * (len(cols) + 1) + "|")
    for k, r in results.items():
        if k.startswith(("M1", "C4b")):
            continue
        print(f"| {k} | " + " | ".join(str(r[c]) for c in cols) + " |")
    print("\nM1 ETH sizing:", json.dumps(results["M1 ETH (sizing)"], indent=1))
    print("C4b power:", json.dumps(results["C4b ETH ORB-DIR maker (power)"]))
    print(f"\nwritten: {path.relative_to(HERE.parents[2])}")


if __name__ == "__main__":
    main()
