"""H30: chart patterns traded at the breakout, BTCUSDT 1h: head-and-shoulders (HCH) and double top/bottom (DOBLE).

Rules, data, metric, placebo and criteria: prereg.py (family FIGURAS), written and pushed before the first run. The
two trials are registered in data/trials/daytrade/ta_minorista.jsonl BEFORE the market data are loaded.

Pattern definitions follow Lo, Mamaysky and Wang (2000) on consecutive extrema, with the extrema taken from the causal
ATR zigzag of common12 and the tolerances scaled by ATR instead of a fixed 1.5 % (1h crypto is far more volatile than
the daily US stocks of the paper). Primary metric: signed open-to-open return over the 24 bars after the entry,
against random entries with the same direction (placebo).

Run: python3 -I docs/daytrade/research/12_basura/t2_figuras.py
Outputs: results/t2_figuras.json, results/t2_figuras.md; metrics appended to the trials log.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import common12 as cm
import prereg as pr

N_SETS = 300
K_REV, TOL, MIN_H, SEP, WAIT, HOR, PLAN_MAX = 2.0, 0.75, 3.0, 12, 48, 24, 240


def breakout(k0: int, d: int, level: float, inval: float, h, l, c, n: int) -> int:
    """First bar in (k0, k0+WAIT] that CLOSES beyond ``level`` in direction d (-1: below, +1: above); -1 if the
    pattern is invalidated first (d = -1: a high above ``inval``; d = +1: a low below ``inval``) or never breaks."""
    for j in range(k0 + 1, min(k0 + WAIT, n - 2 - HOR) + 1):
        if (d == -1 and h[j] > inval) or (d == 1 and l[j] < inval):
            return -1
        if (d == -1 and c[j] < level) or (d == 1 and c[j] > level):
            return j
    return -1


def plan_r(e: int, d: int, stop: float, target: float, o, h, l, n: int) -> float:
    """Retail plan in R from the entry open o[e]: stop, target, time exit after PLAN_MAX bars; same bar = stop."""
    entry = o[e]
    risk = (stop - entry) * (-d)
    if not risk > 0:
        return float("nan")
    last = min(e + PLAN_MAX - 1, n - 2)
    for j in range(e, last + 1):
        hit_stop = h[j] >= stop if d == -1 else l[j] <= stop
        hit_tgt = l[j] <= target if d == -1 else h[j] >= target
        if hit_stop:
            px = max(stop, o[j]) if d == -1 else min(stop, o[j])
            return d * (px - entry) / risk
        if hit_tgt:
            px = min(target, o[j]) if d == -1 else max(target, o[j])
            return d * (px - entry) / risk
    return d * (o[last + 1] - entry) / risk


def find_events(piv, a, h, l, c, o, n: int) -> dict:
    ev = {"HCH": [], "DOBLE": []}
    for j in range(len(piv) - 4):
        e = piv[j:j + 5]
        (i1, p1, k1, _), (_, p2, _, _), (i3, p3, _, _), (_, p4, _, _), (_i5, p5, _, c5) = e
        x = a[i3]
        if not np.isfinite(x):
            continue
        if k1 == 1:      # top: E1, E3, E5 highs
            ok = p3 > max(p1, p5) and abs(p1 - p5) <= TOL * x and abs(p2 - p4) <= TOL * x and p3 - max(p2, p4) >= MIN_H * x
            d = -1
        else:            # inverse: E1, E3, E5 lows
            ok = p3 < min(p1, p5) and abs(p1 - p5) <= TOL * x and abs(p2 - p4) <= TOL * x and min(p2, p4) - p3 >= MIN_H * x
            d = 1
        if not ok:
            continue
        neck = (p2 + p4) / 2
        k = breakout(c5, d, neck, p3, h, l, c, n)
        if k < 0:
            continue
        target = neck - (p3 - neck) if d == -1 else neck + (neck - p3)
        ev["HCH"].append({"k": k, "d": d, "stop": p5, "target": target, "kind": "techo" if d == -1 else "inverso"})
    for j in range(len(piv) - 2):
        (i1, p1, k1, _), (_, p2, _, _), (i3, p3, _, c3) = piv[j:j + 3]
        x = a[i3]
        if not np.isfinite(x) or i3 - i1 < SEP or abs(p1 - p3) > TOL * x:
            continue
        if k1 == 1:      # double top
            if min(p1, p3) - p2 < MIN_H * x:
                continue
            d, ext = -1, max(p1, p3)
        else:            # double bottom
            if p2 - max(p1, p3) < MIN_H * x:
                continue
            d, ext = 1, min(p1, p3)
        k = breakout(c3, d, p2, ext, h, l, c, n)
        if k < 0:
            continue
        target = p2 - (ext - p2) if d == -1 else p2 + (p2 - ext)
        ev["DOBLE"].append({"k": k, "d": d, "stop": ext, "target": target, "kind": "techo" if d == -1 else "suelo"})
    return {name: dedupe(lst) for name, lst in ev.items()}


def dedupe(events: list[dict]) -> list[dict]:
    """One event per (entry bar, direction), in time order."""
    seen, uniq = set(), []
    for x in sorted(events, key=lambda z: z["k"]):
        if (x["k"], x["d"]) not in seen:
            seen.add((x["k"], x["d"]))
            uniq.append(x)
    return uniq


def evaluate(events: list[dict], o, h, l, ts, fb, rng, delay: int = 0) -> dict:
    n = len(o)
    cr = np.r_[0.0, np.cumsum(np.nan_to_num(cm.open_returns(o)) * 1e4)]
    cf = np.r_[0.0, np.cumsum(fb * 1e4)]
    e = np.array([x["k"] + 1 + delay for x in events], int)
    d = np.array([x["d"] for x in events], float)
    keep = e + HOR <= n - 1
    e, d = e[keep], d[keep]
    gross = d * (cr[e + HOR] - cr[e])
    fund = d * (cf[e + HOR] - cf[e])
    res = {"n": len(e), "n_short": int((d < 0).sum()), "n_long": int((d > 0).sum()),
           "gross_bp": cm.summ(gross)}
    for k, v in cm.COSTS_FUT_RT_BP.items():
        res[f"net_{k}_bp"] = cm.summ(gross - v - fund)
    res["net_taker_x2_bp"] = cm.summ(gross - 2 * cm.COSTS_FUT_RT_BP["taker"] - fund)
    res["by_direction"] = {"corto": cm.summ(gross[d < 0]), "largo": cm.summ(gross[d > 0])}
    ets = ts[e]
    res["subperiods_gross_bp"] = {sp: cm.summ(gross[cm.subperiod_mask(ets, sp)]) for sp in cm.SUBPERIODS_CRYPTO}
    if rng is not None:
        lo, hi = 300, n - 1 - HOR
        pl = np.empty(N_SETS)
        for i in range(N_SETS):
            s = rng.integers(lo, hi, size=len(e))
            pl[i] = (d * (cr[s + HOR] - cr[s])).mean()
        res["placebo"] = cm.placebo_p(float(gross.mean()), pl)
    if delay == 0:
        rr = np.array([plan_r(int(x["k"] + 1), int(x["d"]), x["stop"], x["target"], o, h, l, n) for x in events])
        res["plan_minorista_R"] = cm.summ(rr)
        res["plan_minorista_sin_riesgo_valido"] = int(np.isnan(rr).sum())
        res["_gross"] = gross
    return res


def main() -> None:
    ids = pr.register("t2_figuras.py")                     # BEFORE loading market data
    prov = cm.provenance(["futures/BTCUSDT_1h.csv", "funding/BTCUSDT.csv"])
    df = cm.load_perp("BTCUSDT", "1h")
    o, h, l, c = (df[x].to_numpy() for x in ("open", "high", "low", "close"))
    a = cm.atr(h, l, c, 14)
    piv = cm.zigzag(h, l, a, K_REV)
    fb = cm.funding_per_bar(df.index, cm.load_funding_local("BTCUSDT"))
    ev = find_events(piv, a, h, l, c, o, len(c))
    out = {"trial_ids": ids, "provenance": prov, "n_bars": len(df), "n_pivots": len(piv)}
    for off, name in ((3, "HCH"), (4, "DOBLE")):
        rng = np.random.default_rng(cm.SEED + off)
        r = evaluate(ev[name], o, h, l, df.index, fb, rng)
        r.pop("_gross")
        r["by_kind_n"] = {k: sum(1 for x in ev[name] if x["kind"] == k) for k in {x["kind"] for x in ev[name]}}
        r["delay_1bar"] = evaluate(ev[name], o, h, l, df.index, fb, None, delay=1)
        out[name] = r
    cm.save_json(out, "t2_figuras.json")
    for name in ("HCH", "DOBLE"):
        r = out[name]
        g = r["gross_bp"]
        pr.record_once(ids[name], cm.clean({
            "metrica_primaria": "retorno_firmado_24_velas_bruto_pb", "unidad": "pb", "n": g["n"], "media": g["mean"],
            "ic95": [g["lo"], g["hi"]], "p": g["p"], "sharpe": g.get("sharpe_obs"), "sharpe_unidad": "por_operacion",
            "p_placebo": r["placebo"]["p_ge"], "placebo": r["placebo"], "neto_taker_bp": r["net_taker_bp"],
            "neto_mixto_bp": r["net_mixed_bp"], "neto_taker_x2_bp": r["net_taker_x2_bp"],
            "una_vela_retraso_bruto_bp": r["delay_1bar"]["gross_bp"], "plan_minorista_R": r["plan_minorista_R"],
            "subperiodos_bruto_bp": r["subperiods_gross_bp"], "resultados": "12_basura/results/t2_figuras.json"}))
    lines = ["# t2 · Figuras chartistas en la ruptura (BTCUSDT 1h)", "",
             f"Velas: {out['n_bars']}; pivotes del zigzag: {out['n_pivots']}.", "",
             ("| Ensayo | n (cortos/largos) | Bruto 24 velas, pb [IC95] | Placebo: media y p | Neto taker, pb [IC95] | "
             "Plan minorista, R [IC95] | 1 vela de retraso, bruto |"), "|---|---|---|---|---|---|---|"]
    for name in ("HCH", "DOBLE"):
        r = out[name]
        lines.append(f"| {name} ({ids[name]}) | {r['n']} ({r['n_short']}/{r['n_long']}) | {cm.fmt(r['gross_bp'])} | "
                     f"{r['placebo']['placebo_mean']:+.1f}; p = {r['placebo']['p_ge']:.3f} | {cm.fmt(r['net_taker_bp'])} | "
                     f"{cm.fmt(r['plan_minorista_R'], 3)} | {cm.fmt(r['delay_1bar']['gross_bp'])} |")
    lines += ["", "Subperiodos (bruto, pb):", ""]
    for name in ("HCH", "DOBLE"):
        for sp, v in out[name]["subperiods_gross_bp"].items():
            lines.append(f"- {name} {sp}: {cm.fmt(v)}")
    (cm.RESULTS / "t2_figuras.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
