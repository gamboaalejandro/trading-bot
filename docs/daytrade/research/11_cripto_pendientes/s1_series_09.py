"""Trade series of the 09 setups (M1, ORB-DIR and ORB-BRK at the New York open) for the profitability agent.

No new trial: these are the trades of trials already in the log (09 study and H13), produced with the unchanged 09
functions (b_orb.py and c_momentum.py). One row per trade with date, side, R, bp and costs per scenario. M1 has no
stop, so it has no R and no fixed-fractional size (C13 is its operable version: trades_C13_ETHUSDT.csv).
Correction R09 of the v0.3 review: c_momentum comes through common11.import_c_momentum (funding with one time unit),
so funding_pb of M1 is no longer 0 in every row. The ORB files do not change (b_orb already used the bar index).
Outputs: results/trades_{M1,ORB-DIR,ORB-BRK}_{SYMBOL}.csv and results/s1_series_09.json (counts and sha256).
Run: python3 -I docs/daytrade/research/11_cripto_pendientes/s1_series_09.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import common11 as cm

SYMBOLS = ("BTCUSDT", "ETHUSDT", "BNBUSDT", "XRPUSDT")
RISK, LEV_CAP = 0.0010, 1.5
FILES = [f"{k}/{s}{suf}" for s in SYMBOLS for k, suf in (("futures", "_15m.csv"), ("funding", ".csv"))]
COSTS = {"maker": cm.COSTS_RT_BP["maker"], "mixto": cm.COSTS_RT_BP["mixed"], "taker": cm.COSTS_RT_BP["taker"]}


def write(df: pd.DataFrame, name: str) -> dict:
    path = cm.RESULTS / name
    path.write_text(df.to_csv(index=False, lineterminator="\n"), encoding="utf-8")
    return {"filas": len(df), "sha256": cm.sha256(path)}


def orb_series(sym: str, cal: pd.DataFrame) -> dict:
    import b_orb
    df = cm.c09.load_15m(sym)
    b = b_orb.Bars(df, cm.c09.load_funding(sym))
    st = b_orb.sessions("NY", df.index, cal)
    st = st[(st.s >= 0) & (st.n > 2)].reset_index(drop=True)
    s, n = st.s.to_numpy(), st.n.to_numpy()
    out = {}
    for kind, fn in (("DIR", b_orb.orb_dir), ("BRK", b_orb.orb_brk)):
        r = fn(b, s, n)
        t = b_orb.add_costs(r, b, s)
        v = t.valid.to_numpy()
        a = (s + r["entry_col"])[v]
        z = (s + r["last_col"])[v]
        t = t[v].reset_index(drop=True)
        fund_bp = t.fund_R * t.risk_bp
        d = pd.DataFrame({"fecha": [x.strftime("%Y-%m-%d") for x in pd.DatetimeIndex(st.date)[v]], "simbolo": sym,
                          "combinacion": f"ORB-{kind} NY (reglas de 09)", "lado": t.dir.astype(int),
                          "vela_entrada_utc": [df.index[i].isoformat() for i in a],
                          "vela_salida_utc": [df.index[i].isoformat() for i in z],
                          "motivo_salida": np.where(t.amb, "ambigua_-1R", np.where(t.stopped, "stop", "tiempo")),
                          "stop_pb": t.risk_bp.round(4), "R_bruto": t.gross_R.round(5), "pb_bruto": t.gross_bp.round(4),
                          "funding_pb": fund_bp.round(4)})
        notional = np.minimum(RISK / (t.risk_bp / 1e4), LEV_CAP)
        for k, c in COSTS.items():
            net = t.gross_bp - c - fund_bp
            d[f"coste_ida_vuelta_pb_{k}"] = c
            d[f"pb_neto_{k}"] = net.round(4)
            d[f"R_neto_{k}"] = (net / t.risk_bp).round(5)
        d["nocional_x_P1_0.10_P3_1.5"] = notional.round(5)
        for k in COSTS:
            d[f"capital_pb_{k}"] = (notional * d[f"pb_neto_{k}"]).round(5)
        out[f"ORB-{kind}"] = write(d, f"trades_ORB-{kind}_{sym}.csv")
    return out


def m1_series(sym: str, cal: pd.DataFrame) -> dict:
    c_momentum = cm.import_c_momentum()  # R09: funding with one time unit
    t = c_momentum.build(sym, cal)["M1"]
    full = cal.loc[t.index]
    side = np.sign(t.x.to_numpy()).astype(int)
    gross = side * t.y.to_numpy() * 1e4
    fund_bp = side * t.fund.to_numpy() * 1e4
    d = pd.DataFrame({"fecha": [x.strftime("%Y-%m-%d") for x in pd.DatetimeIndex(t.index)], "simbolo": sym,
                      "combinacion": "M1 (reglas de 09, sin stop)", "lado": side,
                      "entrada_utc": [(x + pd.Timedelta(hours=1)).isoformat() for x in full.open_utc],
                      "salida_utc": [x.isoformat() for x in full.close_utc],
                      "pb_bruto": np.round(gross, 4), "funding_pb": np.round(fund_bp, 4)})
    for k, c in COSTS.items():
        d[f"coste_ida_vuelta_pb_{k}"] = c
        d[f"pb_neto_{k}"] = np.round(gross - c - fund_bp, 4)
    return {"M1": write(d, f"trades_M1_{sym}.csv")}


def main() -> None:
    np.seterr(divide="ignore", invalid="ignore")
    prov = cm.provenance(FILES)
    cal = cm.c09.load_calendar()
    res = {"provenance": prov, "series": {}}
    for sym in SYMBOLS:
        res["series"][sym] = {**orb_series(sym, cal), **m1_series(sym, cal)}
    cm.save_json(res, "s1_series_09.json")
    print({s: {k: v["filas"] for k, v in d.items()} for s, d in res["series"].items()})


if __name__ == "__main__":
    main()
