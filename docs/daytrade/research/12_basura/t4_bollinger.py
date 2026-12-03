"""H30: Bollinger mean reversion on BTCUSDT 1h, the YouTube version (BB-SIMPLE-1H) and the MR-Range C1 of
docs/research/02_mean_reversion.md that PLAN §2.12 discarded without a test (MR-RANGE-1H).

Rules, data, metric, placebo and criteria: prereg.py (family BB_1H), written and pushed before the first run. The two
trials are registered in data/trials/daytrade/ta_minorista.jsonl BEFORE the market data are loaded.

Run: python3 -I docs/daytrade/research/12_basura/t4_bollinger.py
Outputs: results/t4_bollinger.json, results/t4_bollinger.md; metrics appended to the trials log.

Correction R10 of the v0.3 review (same trial BB_1H-02, N unchanged): mr_indicators compared the integer timestamps
of the 1 h closes (us) with those of the funding index (ms). searchsorted always returned the last settlement, so
every bar used the funding of 2026-09-09 16:00 (a value from the end of the sample) and the preregistered funding
filter of the short (funding in force >= 0) never acted. Both sides now go to ns before comparing. The corrected
metrics are appended with a "nota"; test_basura12.py checks that the funding in force changes with time.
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
NOTE_R10 = ("corrección R10 (revisión v0.3): sustituye al registro de métricas anterior, en el que todas las velas "
            "usaban el funding del 2026-09-09 16:00 (índice del funding en ms frente a velas en us; un dato del final "
            "de la muestra) y el filtro de funding del corto preregistrado en prereg.py nunca actuaba; mismo ensayo, "
            "N igual; recalculado con t4_bollinger.py")


# ------------------------------------------------------------------------------------------------ BB simple
def bb_simple_positions(c, mid, up, lo, delay: int = 0, tmax: int = 24) -> np.ndarray:
    n = len(c)
    pos = np.zeros(n)
    t = 0
    while t < n - 2 - delay:
        if not (np.isfinite(lo[t]) and np.isfinite(up[t])):
            t += 1
            continue
        if c[t] < lo[t]:
            d = 1.0
        elif c[t] > up[t]:
            d = -1.0
        else:
            t += 1
            continue
        a = t + 1 + delay
        last = min(a + tmax - 1, n - 2 - delay)
        u_exit = last
        for u in range(a, last + 1):
            if (d > 0 and c[u] >= mid[u]) or (d < 0 and c[u] <= mid[u]):
                u_exit = u
                break
        end = min(u_exit + delay, n - 2)
        pos[a:end + 1] = d
        t = end + 1
    return pos


# ------------------------------------------------------------------------------------------------ MR-Range
def adx_wilder(h, l, c, n: int = 14) -> np.ndarray:
    up = np.r_[np.nan, h[1:] - h[:-1]]
    dn = np.r_[np.nan, l[:-1] - l[1:]]
    pdm = np.where((up > dn) & (up > 0), up, 0.0)
    mdm = np.where((dn > up) & (dn > 0), dn, 0.0)
    tr = cm.true_range(h, l, c)
    out = np.full(len(c), np.nan)
    atr_ = cm.wilder(tr[1:], n)
    pdi = 100 * cm.wilder(pdm[1:], n) / atr_
    mdi = 100 * cm.wilder(mdm[1:], n) / atr_
    with np.errstate(invalid="ignore", divide="ignore"):
        dx = 100 * np.abs(pdi - mdi) / (pdi + mdi)
    v = np.flatnonzero(np.isfinite(dx))
    if len(v) >= n:
        s = v[0]
        adx = cm.wilder(dx[s:], n)
        out[1 + s:] = adx
    return out


def mr_indicators(d1: pd.DataFrame, d4: pd.DataFrame, fund: pd.Series) -> dict:
    o, h, l, c = (d1[x].to_numpy() for x in ("open", "high", "low", "close"))
    mid, _up, _lo, sd = cm.bollinger(c, 20, 2.0)
    with np.errstate(invalid="ignore", divide="ignore"):
        z = (c - mid) / sd
    rsi = cm.rsi_wilder(c, 14)
    atr1 = cm.atr(h, l, c, 14)
    absd = np.abs(np.diff(c, prepend=np.nan))
    er = np.abs(c - np.r_[np.full(20, np.nan), c[:-20]]) / pd.Series(absd).rolling(20).sum().to_numpy()
    bbw = 4 * sd / mid
    bbw_pct = pd.Series(bbw).rolling(181).apply(lambda w: 100.0 * np.mean(w[:-1] < w[-1]), raw=True).to_numpy()
    h4, l4, c4 = (d4[x].to_numpy() for x in ("high", "low", "close"))
    adx4 = adx_wilder(h4, l4, c4, 14)
    e200 = cm.ema(c4, 200).copy()
    e200[:200] = np.nan
    slope4 = e200 / np.r_[np.full(20, np.nan), e200[:-20]] - 1.0
    # R10: one time unit (ns) on both sides of every searchsorted; pandas 3 mixes ms and us
    close1 = (d1.index + pd.Timedelta(hours=1)).as_unit("ns").asi8
    close4 = (d4.index + pd.Timedelta(hours=4)).as_unit("ns").asi8
    j = np.searchsorted(close4, close1, side="right") - 1
    ok4 = j >= 0
    adx_m = np.where(ok4, adx4[np.clip(j, 0, None)], np.nan)
    slope_m = np.where(ok4, slope4[np.clip(j, 0, None)], np.nan)
    jf = np.searchsorted(pd.DatetimeIndex(fund.index).as_unit("ns").asi8, close1, side="right") - 1
    fund_last = np.where(jf >= 0, fund.to_numpy()[np.clip(jf, 0, None)], np.nan)
    with np.errstate(invalid="ignore"):
        regime = (adx_m < 22) & (er < 0.30) & (np.abs(slope_m) < 0.02) & (bbw_pct >= 20) & (bbw_pct <= 80)
        long_sig = (z <= -2) & (rsi <= 30) & regime
        short_sig = (z >= 2) & (rsi >= 70) & regime & (fund_last >= 0)
    return {"o": o, "h": h, "l": l, "c": c, "z": z, "atr1": atr1, "adx4": adx_m, "regime": regime,
            "long": long_sig, "short": short_sig, "fund_last": fund_last}


def mr_trade(a: int, d: int, x: dict, delay: int = 0, tmax: int = 24) -> tuple[int, float, str, int]:
    """Trade entered at the open of bar a. Returns (bar index used for funding end, exit price, reason, exit bar)."""
    o, h, l, z, adx = x["o"], x["h"], x["l"], x["z"], x["adx4"]
    n = len(o)
    entry = o[a]
    stop = entry - d * 2.0 * x["atr1"][a - 1]
    last = min(a + tmax - 1, n - 2 - delay)
    for u in range(a, last + 1):
        if d == 1:
            if u > a and o[u] <= stop:
                return u, o[u], "stop_hueco", u
            if l[u] <= stop:
                return u, stop, "stop", u
        else:
            if u > a and o[u] >= stop:
                return u, o[u], "stop_hueco", u
            if h[u] >= stop:
                return u, stop, "stop", u
        zz, ax = z[u], adx[u]
        if (d == 1 and (zz >= 0 or zz <= -3.5)) or (d == -1 and (zz <= 0 or zz >= 3.5)) or (np.isfinite(ax) and ax > 30):
            e = u + 1 + delay
            return e, o[e], "regla_cierre", e
    e = last + 1 + delay
    return e, o[e], "tiempo", e


def mr_run(x: dict, fb: np.ndarray, delay: int = 0) -> pd.DataFrame:
    o, c = x["o"], x["c"]
    n = len(o)
    cf = np.r_[0.0, np.cumsum(fb)]
    rows = []
    t = 200
    while t < n - 3 - delay:
        if x["long"][t]:
            d = 1
        elif x["short"][t]:
            d = -1
        else:
            t += 1
            continue
        if (d == 1 and c[t] > o[t]) or (d == -1 and c[t] < o[t]):
            a = t + 1
        elif (d == 1 and c[t + 1] > c[t]) or (d == -1 and c[t + 1] < c[t]):
            a = t + 2
        else:
            t += 1
            continue
        a += delay
        if a >= n - 2:
            break
        fend, px, why, ex = mr_trade(a, d, x, delay)
        rows.append({"a": a, "d": d, "exit_bar": ex, "reason": why, "gross_bp": d * (px / o[a] - 1) * 1e4,
                     "fund_bp": d * (cf[fend] - cf[a]) * 1e4, "bars": ex - a + (1 if why.startswith("stop") else 0)})
        t = ex
    return pd.DataFrame(rows)


def mr_placebo(x: dict, tr: pd.DataFrame, rng) -> np.ndarray:
    o = x["o"]
    n = len(o)
    cand = np.flatnonzero(x["regime"][:n - 30])
    cand = cand[cand >= 200]
    d = tr.d.to_numpy(int)
    out = np.empty(N_SETS)
    for i in range(N_SETS):
        sig = rng.choice(cand, size=len(d))
        g = []
        for s, dd in zip(sig, d):
            a = int(s) + 1
            _, px, _, _ = mr_trade(a, int(dd), x)
            g.append(dd * (px / o[a] - 1) * 1e4)
        out[i] = np.mean(g)
    return out


def trade_block(gross: np.ndarray, fund: np.ndarray, ts: pd.DatetimeIndex) -> dict:
    out = {"gross_bp": cm.summ(gross)}
    for k, v in cm.COSTS_FUT_RT_BP.items():
        out[f"net_{k}_bp"] = cm.summ(gross - v - fund)
    out["net_taker_x2_bp"] = cm.summ(gross - 2 * TAKER - fund)
    out["win_rate_gross"] = cm.wilson(int((gross > 0).sum()), len(gross))
    out["subperiods_gross_bp"] = {sp: cm.summ(gross[cm.subperiod_mask(ts, sp)]) for sp in cm.SUBPERIODS_CRYPTO}
    return out


def main() -> None:
    ids = pr.register("t4_bollinger.py")                   # BEFORE loading market data
    prov = cm.provenance(["futures/BTCUSDT_1h.csv", "futures/BTCUSDT_4h.csv", "funding/BTCUSDT.csv"])
    fund = cm.load_funding_local("BTCUSDT")
    d1 = cm.load_perp("BTCUSDT", "1h")
    d4 = cm.load_perp("BTCUSDT", "4h")
    o, _h, _l, c = (d1[x].to_numpy() for x in ("open", "high", "low", "close"))
    out = {"trial_ids": ids, "provenance": prov, "n_bars_1h": len(d1)}

    mid, up, lo, _ = cm.bollinger(c, 20, 2.0)
    res = cm.run_positions(bb_simple_positions(c, mid, up, lo), o, d1.index, fund)
    tr = res["trades"]
    r = {"n_trades": len(tr), "exposure": res["exposure"], "mean_bars": float(tr.bars.mean())}
    r.update(trade_block(tr.gross_bp.to_numpy(), tr.fund_bp.to_numpy(), pd.DatetimeIndex(tr.entry_ts)))
    r["sharpe_net_taker"] = cm.sharpe_daily(cm.daily_pnl(res, TAKER))
    r["sharpe_gross"] = cm.sharpe_daily(cm.daily_pnl(res, 0.0, funding=False))
    _, means = cm.placebo_positions(res, N_SETS, np.random.default_rng(cm.SEED + 9), tile=False)
    r["placebo_trade_mean"] = cm.placebo_p(float(tr.gross_bp.mean()), means)
    res1 = cm.run_positions(bb_simple_positions(c, mid, up, lo, delay=1), o, d1.index, fund)
    r["delay_1bar"] = {"gross_bp": cm.summ(res1["trades"].gross_bp),
                       "net_taker_bp": cm.summ(res1["trades"].gross_bp - TAKER - res1["trades"].fund_bp)}
    out["BB-SIMPLE-1H"] = r

    x = mr_indicators(d1, d4, fund)
    fb = cm.funding_per_bar(d1.index, fund)
    mt = mr_run(x, fb)
    ets = d1.index[mt.a.to_numpy(int)]
    m = {"n_trades": len(mt), "n_long": int((mt.d > 0).sum()), "n_short": int((mt.d < 0).sum()),
         "regime_share_of_bars": float(np.mean(x["regime"])), "exit_reasons": mt.reason.value_counts().to_dict(),
         "mean_bars": float(mt.bars.mean()) if len(mt) else None}
    m.update(trade_block(mt.gross_bp.to_numpy(), mt.fund_bp.to_numpy(), ets))
    if len(mt) >= 5:
        m["placebo_trade_mean"] = cm.placebo_p(float(mt.gross_bp.mean()), mr_placebo(x, mt, np.random.default_rng(cm.SEED + 10)))
    mt1 = mr_run(x, fb, delay=1)
    m["delay_1bar"] = {"gross_bp": cm.summ(mt1.gross_bp), "net_taker_bp": cm.summ(mt1.gross_bp - TAKER - mt1.fund_bp)}
    out["MR-RANGE-1H"] = m

    cm.save_json(out, "t4_bollinger.json")
    for name in ("BB-SIMPLE-1H", "MR-RANGE-1H"):
        r = out[name]
        g = r["gross_bp"]
        pl = r.get("placebo_trade_mean", {})
        payload = {
            "metrica_primaria": "bruto_medio_por_operacion_pb", "unidad": "pb", "n": g["n"], "media": g.get("mean"),
            "ic95": [g.get("lo"), g.get("hi")], "p": g.get("p"), "sharpe": g.get("sharpe_obs"),
            "sharpe_unidad": "por_operacion", "p_placebo": pl.get("p_ge"), "placebo": pl,
            "neto_taker_bp": r["net_taker_bp"], "neto_mixto_bp": r["net_mixed_bp"], "neto_taker_x2_bp": r["net_taker_x2_bp"],
            "una_vela_retraso": r["delay_1bar"], "subperiodos_bruto_bp": r["subperiods_gross_bp"],
            "resultados": "12_basura/results/t4_bollinger.json"}
        if name == "MR-RANGE-1H":
            payload["nota"] = NOTE_R10       # BB-SIMPLE-1H does not use the funding filter: its record does not change
        pr.record_once(ids[name], cm.clean(payload))
    lines = ["# t4 · Reversión con Bollinger en 1 h (BTCUSDT)", "",
             ("| Ensayo | Operaciones | Bruto por operación, pb [IC95] | Placebo: media y p | Neto taker, pb [IC95] | "
             "Neto mixto, pb | 1 vela de retraso, neto taker | Acierto bruto |"), "|---|---|---|---|---|---|---|---|"]
    for name in ("BB-SIMPLE-1H", "MR-RANGE-1H"):
        r = out[name]
        pl = r.get("placebo_trade_mean", {"placebo_mean": float("nan"), "p_ge": float("nan")})
        lines.append(f"| {name} ({ids[name]}) | {r['n_trades']} | {cm.fmt(r['gross_bp'])} | {pl['placebo_mean']:+.1f}; "
                     f"p = {pl['p_ge']:.3f} | {cm.fmt(r['net_taker_bp'])} | {cm.fmt(r['net_mixed_bp'])} | "
                     f"{cm.fmt(r['delay_1bar']['net_taker_bp'])} | {cm.fmt_w(r['win_rate_gross'])} |")
    lines += ["", "Subperiodos (bruto, pb):", ""]
    for name in ("BB-SIMPLE-1H", "MR-RANGE-1H"):
        for sp, v in out[name]["subperiods_gross_bp"].items():
            lines.append(f"- {name} {sp}: {cm.fmt(v)}")
    lines += ["", (f"MR-Range: el filtro de régimen se cumple en el {100 * out['MR-RANGE-1H']['regime_share_of_bars']:.1f} % "
              f"de las velas; salidas: {out['MR-RANGE-1H']['exit_reasons']}.")]
    (cm.RESULTS / "t4_bollinger.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
