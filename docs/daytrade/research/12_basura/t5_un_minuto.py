"""H31 (Bollinger and RSI part): Bollinger (20, 2) + RSI14 scalping on 1-minute bars, SPY (RTH) and BTCUSDT perpetual.

Rules, data, metric, placebo and criteria: prereg.py (family UN_MINUTO), written and pushed before the first run. The
two trials are registered in data/trials/daytrade/ta_minorista.jsonl BEFORE the market data are loaded.

SPY sessions are built with the grid of catalogo/verificacion/A/verify_open_setups.py (exchange_calendars XNYS, RTH
09:30-16:00 ET, exact duplicates removed); indicators restart every session and run on the minutes that exist.
Primary metric: mean gross bp per trade, CI with a bootstrap over sessions (UTC days for BTC); placebo: every trade
moved to a random minute of its own session with the same duration and direction.

Run: python3 -I docs/daytrade/research/12_basura/t5_un_minuto.py
Outputs: results/t5_un_minuto.json, results/t5_un_minuto.md; metrics appended to the trials log.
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

sys.path.insert(0, str(cm.REPO / "docs" / "daytrade" / "catalogo" / "verificacion" / "A"))
N_SETS = 300
TMAX = 30
SPY_SUB = {"2001-09": (2001, 2009), "2010-19": (2010, 2019), "2020-26": (2020, 2026)}


def signals(c: np.ndarray):
    mid, up, lo, _ = cm.bollinger(c, 20, 2.0)
    rsi = cm.rsi_wilder(c, 14)
    with np.errstate(invalid="ignore"):
        lsig = (c < lo) & (rsi < 30)
        ssig = (c > up) & (rsi > 70)
    return mid, lsig, ssig


def trades_one(o, c, mid, lsig, ssig, last_sig: int, j_end: int, delay: int = 0):
    """Trades on one contiguous series. Entry at the open after the signal (+delay); exit at the open after the first
    close on the other side of the SMA20 (+delay), after TMAX bars, or at the open of j_end at the latest.
    Returns lists (entry index, exit index, direction)."""
    A, X, D = [], [], []
    t = 0
    while t <= last_sig:
        if lsig[t]:
            d = 1
        elif ssig[t]:
            d = -1
        else:
            t += 1
            continue
        a = t + 1 + delay
        if a >= j_end:
            break
        x = min(a + TMAX, j_end)
        for u in range(a, min(a + TMAX, j_end)):
            if (d == 1 and c[u] >= mid[u]) or (d == -1 and c[u] <= mid[u]):
                x = min(u + 1 + delay, j_end)
                break
        A.append(a)
        X.append(x)
        D.append(d)
        t = x
    return A, X, D


# ------------------------------------------------------------------------------------------------ SPY
def spy_trades(delay: int = 0):
    import exchange_calendars as xc
    import verify_open_setups as voa
    df = voa.load_spy(str(cm.SPY_RAW))
    cal = xc.get_calendar("XNYS", start="2000-01-01", end="2027-12-31")
    b = voa.build(df, cal)
    g, dates, E = b["g"], b["dates"], b["E"]
    keep = (b["coverage"] >= 0.95) & np.isfinite(g["o"][np.arange(b["nd"]), np.minimum(E, 389)]) & (dates.year >= 2001)
    flat_o, sess, offs, jends = [], [], [], []
    trades = []
    pos0 = 0
    for i in np.flatnonzero(keep):
        mins = np.flatnonzero(np.isfinite(g["o"][i]) & np.isfinite(g["c"][i]) & (np.arange(390) <= E[i]))
        o, c = g["o"][i][mins], g["c"][i][mins]
        if E[i] not in mins:
            continue
        j_end = int(np.searchsorted(mins, E[i]))
        last_sig = int(np.searchsorted(mins, E[i] - 11, side="right")) - 1
        mid, ls, ss = signals(c)
        A, X, D = trades_one(o, c, mid, ls, ss, last_sig, j_end, delay)
        for a, x, d in zip(A, X, D):
            trades.append((i, pos0 + a, pos0 + x, d, d * (o[x] / o[a] - 1) * 1e4, o[a]))
        flat_o.append(o)
        sess.append(i)
        offs.append(pos0)
        jends.append(j_end)
        pos0 += len(o)
    t = pd.DataFrame(trades, columns=["sess", "a", "x", "d", "gross_bp", "entry_px"])
    meta = {"O": np.concatenate(flat_o), "sess_rows": np.array(sess), "offs": np.array(offs), "jend": np.array(jends),
            "dates": dates, "n_sessions": len(sess)}
    return t, meta


def spy_placebo(t: pd.DataFrame, meta: dict, rng) -> np.ndarray:
    O = meta["O"]
    row_to_k = {r: k for k, r in enumerate(meta["sess_rows"])}
    k = np.array([row_to_k[s] for s in t.sess])
    off, jend = meta["offs"][k], meta["jend"][k]
    D = (t.x - t.a).to_numpy()
    d = t.d.to_numpy(float)
    lo = off + 20
    span = (off + jend - D) - lo + 1
    ok = span > 0
    out = np.empty(N_SETS)
    for i in range(N_SETS):
        s = lo[ok] + np.floor(rng.random(ok.sum()) * span[ok]).astype(int)
        out[i] = (d[ok] * (O[s + D[ok]] / O[s] - 1) * 1e4).mean()
    return out


# ------------------------------------------------------------------------------------------------ BTC
def btc_trades(delay: int = 0):
    df = cm.load_vision_klines("BTCUSDT", "1m", "2023-09", "2026-08")
    o, c = df.open.to_numpy(), df.close.to_numpy()
    mid, ls, ss = signals(c)
    n = len(o)
    A, X, D = trades_one(o, c, mid, ls, ss, n - 3 - delay, n - 1, delay)
    A, X, D = np.array(A), np.array(X), np.array(D, float)
    t = pd.DataFrame({"a": A, "x": X, "d": D, "gross_bp": D * (o[X] / o[A] - 1) * 1e4})
    t["day"] = df.index[A].floor("D")
    return t, df


def btc_placebo(t: pd.DataFrame, df: pd.DataFrame, rng) -> np.ndarray:
    o = df.open.to_numpy()
    n = len(o)
    day = df.index.floor("D")
    codes, uniq = pd.factorize(day)
    first = np.searchsorted(codes, np.arange(len(uniq)), side="left")
    last = np.searchsorted(codes, np.arange(len(uniq)), side="right") - 1
    k = codes[t.a.to_numpy()]
    D = (t.x - t.a).to_numpy()
    d = t.d.to_numpy(float)
    lo = np.maximum(first[k], 20)
    hi = np.minimum(last[k], n - 1 - D)
    span = hi - lo + 1
    ok = span > 0
    out = np.empty(N_SETS)
    for i in range(N_SETS):
        s = lo[ok] + np.floor(rng.random(ok.sum()) * span[ok]).astype(int)
        out[i] = (d[ok] * (o[s + D[ok]] / o[s] - 1) * 1e4).mean()
    return out


def btc_funding(t: pd.DataFrame, df: pd.DataFrame, fund: pd.Series) -> np.ndarray:
    fb = cm.funding_per_bar(df.index, fund)
    cf = np.r_[0.0, np.cumsum(fb)]
    return t.d.to_numpy(float) * (cf[t.x.to_numpy()] - cf[t.a.to_numpy()]) * 1e4


# ------------------------------------------------------------------------------------------------ main
def block(gross: np.ndarray, groups, costs: dict, fund: np.ndarray | None = None) -> dict:
    f = np.zeros(len(gross)) if fund is None else fund
    out = {"gross_bp": cm.cluster_summ(gross, groups)}
    for k, v in costs.items():
        out[f"net_{k}_bp"] = cm.cluster_summ(gross - v - f, groups)
    hi = max(costs.values())
    out["net_x2_highest_cost_bp"] = cm.cluster_summ(gross - 2 * hi - f, groups)
    out["win_rate_gross"] = cm.wilson(int((gross > 0).sum()), len(gross))
    return out


def main() -> None:
    ids = pr.register("t5_un_minuto.py")                   # BEFORE loading market data
    prov = cm.provenance(["raw/spy/data/candles_1m.csv.gz"])
    vis = cm.vision_provenance(cm.vision_kline_files("BTCUSDT", "1m", "2023-09", "2026-08")
                               + cm.vision_funding_files("BTCUSDT", "2023-09", "2026-08"))
    out = {"trial_ids": ids, "provenance": {"spy": prov, "binance_vision": vis}}

    t, meta = spy_trades()
    years = meta["dates"][t.sess.to_numpy()].year
    r = {"n_sessions": meta["n_sessions"], "n_trades": len(t), "trades_per_session": len(t) / meta["n_sessions"],
         "mean_minutes": float((t.x - t.a).mean()), "share_long": float((t.d > 0).mean())}
    r.update(block(t.gross_bp.to_numpy(), t.sess.to_numpy(), cm.COSTS_SPY_RT_BP))
    r["net_0.01usd_per_share_side_bp"] = cm.cluster_summ(t.gross_bp - 0.02 / t.entry_px * 1e4, t.sess)
    r["placebo"] = cm.placebo_p(float(t.gross_bp.mean()), spy_placebo(t, meta, np.random.default_rng(cm.SEED + 11)))
    r["subperiods_gross_bp"] = {k: cm.cluster_summ(t.gross_bp[(years >= a) & (years <= b)], t.sess[(years >= a) & (years <= b)])
                                for k, (a, b) in SPY_SUB.items()}
    t1, _ = spy_trades(delay=1)
    r["delay_1bar"] = {"gross_bp": cm.cluster_summ(t1.gross_bp, t1.sess),
                       "net_etf_2_bp": cm.cluster_summ(t1.gross_bp - 2.0, t1.sess)}
    out["BBRSI-1M-SPY"] = r

    tb, df = btc_trades()
    fund = cm.load_vision_funding("BTCUSDT", "2023-09", "2026-08")
    fb = btc_funding(tb, df, fund)
    q = {"n_bars": len(df), "first": df.index[0], "last": df.index[-1], "n_trades": len(tb),
         "trades_per_day": len(tb) / df.index.floor("D").nunique(), "mean_minutes": float((tb.x - tb.a).mean()),
         "share_long": float((tb.d > 0).mean())}
    q.update(block(tb.gross_bp.to_numpy(), tb.day.to_numpy(), cm.COSTS_FUT_RT_BP, fb))
    q["placebo"] = cm.placebo_p(float(tb.gross_bp.mean()), btc_placebo(tb, df, np.random.default_rng(cm.SEED + 12)))
    yrs = pd.DatetimeIndex(tb.day).year
    q["by_year_gross_bp"] = {int(y): cm.cluster_summ(tb.gross_bp[yrs == y], tb.day[yrs == y]) for y in sorted(set(yrs))}
    tb1, _ = btc_trades(delay=1)
    q["delay_1bar"] = {"gross_bp": cm.cluster_summ(tb1.gross_bp, tb1.day),
                       "net_taker_bp": cm.cluster_summ(tb1.gross_bp - cm.COSTS_FUT_RT_BP["taker"], tb1.day)}
    out["BBRSI-1M-BTC"] = q

    cm.save_json(out, "t5_un_minuto.json")
    for name, real in (("BBRSI-1M-SPY", "net_etf_2_bp"), ("BBRSI-1M-BTC", "net_taker_bp")):
        r = out[name]
        g = r["gross_bp"]
        pr.record_once(ids[name], cm.clean({
            "metrica_primaria": "bruto_medio_por_operacion_pb", "unidad": "pb", "n": g["n"], "n_sesiones": g["n_clusters"],
            "media": g["mean"], "ic95": [g["lo"], g["hi"]], "p": g["p"], "sharpe": g["mean"] / g["sd"],
            "sharpe_unidad": "por_operacion", "p_placebo": r["placebo"]["p_ge"], "placebo": r["placebo"],
            "neto_coste_realista_bp": r[real], "neto_x2_bp": r["net_x2_highest_cost_bp"],
            "una_vela_retraso": r["delay_1bar"], "resultados": "12_basura/results/t5_un_minuto.json"}))
    lines = ["# t5 · Bollinger + RSI en velas de 1 minuto", "",
             ("| Ensayo | Operaciones (por sesión) | Bruto, pb [IC95] | Placebo: media y p | Neto realista, pb [IC95] | "
             "Neto con coste x2 | 1 vela de retraso, bruto | Acierto bruto |"), "|---|---|---|---|---|---|---|---|"]
    for name, real in (("BBRSI-1M-SPY", "net_etf_2_bp"), ("BBRSI-1M-BTC", "net_taker_bp")):
        r = out[name]
        per = r.get("trades_per_session", r.get("trades_per_day"))
        lines.append(f"| {name} ({ids[name]}) | {r['n_trades']} ({per:.1f}) | {cm.fmt(r['gross_bp'], 2)} | "
                     f"{r['placebo']['placebo_mean']:+.2f}; p = {r['placebo']['p_ge']:.3f} | {cm.fmt(r[real], 2)} | "
                     f"{cm.fmt(r['net_x2_highest_cost_bp'], 2)} | {cm.fmt(r['delay_1bar']['gross_bp'], 2)} | "
                     f"{cm.fmt_w(r['win_rate_gross'])} |")
    lines += ["", "SPY por subperiodo (bruto, pb): " + "; ".join(f"{k} {cm.fmt(v, 2)}" for k, v in
                                                              out["BBRSI-1M-SPY"]["subperiods_gross_bp"].items()),
              "", "BTC por año (bruto, pb): " + "; ".join(f"{k} {cm.fmt(v, 2)}" for k, v in
                                                       out["BBRSI-1M-BTC"]["by_year_gross_bp"].items()),
              "", (f"SPY con 0.01 USD por acción y lado: {cm.fmt(out['BBRSI-1M-SPY']['net_0.01usd_per_share_side_bp'], 2)}; "
              f"con 0.64 pb (CFD optimista): {cm.fmt(out['BBRSI-1M-SPY']['net_cfd_0.64_bp'], 2)}.")]
    (cm.RESULTS / "t5_un_minuto.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
