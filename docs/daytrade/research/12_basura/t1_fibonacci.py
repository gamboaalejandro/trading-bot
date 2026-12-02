"""H30: Fibonacci retracements (FIB-RET) and extensions (FIB-EXT) as reaction zones, BTCUSDT 1h.

Rules, data, metric, placebo and criteria: prereg.py (family FIB), written and pushed before the first run. The two
trials are registered in data/trials/daytrade/ta_minorista.jsonl BEFORE the market data are loaded.

Design (mirrors the level placebo of catalogo/verificacion/A/verify_open_setups.py): the swings come from a causal ATR
zigzag; each Fibonacci level of a swing is compared with nearby NON-Fibonacci fractions of the SAME swing, measured
with the SAME procedure (fresh level, first touch, reaction after h bars in ATR units). If the Fibonacci numbers were
special, their reaction would beat the placebo fractions.

Run: python3 -I docs/daytrade/research/12_basura/t1_fibonacci.py
Outputs: results/t1_fibonacci.json, results/t1_fibonacci.md; metrics appended to the trials log.
"""
from __future__ import annotations

import itertools
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import common12 as cm
import prereg as pr

N_SETS = 300
WIN, H1, H2, HOLD_WIN = 240, 6, 24, 48
K_REV, MIN_ATR = 2.0, 6.0
RET_F = np.array([0.382, 0.5, 0.618])
EXT_E = np.array([1.272, 1.618])


def scan(b: int, i_ref: int, ref: float, tau: int, levels: np.ndarray, h, l, n: int) -> np.ndarray:
    """First touch bar of each level after tau (or -1), with freshness and invalidation.

    b = +1: the level lies below price and is touched by a low (expected reaction: up); the setup is invalidated if a
    high exceeds ``ref`` first (same bar = invalid). b = -1: mirror. A level already touched between i_ref and tau
    (both included) is not fresh and gives -1.
    """
    out = np.full(len(levels), -1)
    s, e = tau + 1, min(tau + WIN, n - 1 - H2)
    if e < s:
        return out
    pre = l[i_ref:tau + 1].min() if b == 1 else h[i_ref:tau + 1].max()
    fresh = levels < pre if b == 1 else levels > pre
    w = np.arange(s, e + 1)
    inv = (h[w] > ref) if b == 1 else (l[w] < ref)
    if inv.any():
        w = w[:int(np.argmax(inv))]
    if len(w) == 0:
        return out
    t = (l[w][None, :] <= levels[:, None]) if b == 1 else (h[w][None, :] >= levels[:, None])
    hit = t.any(axis=1) & fresh
    k = w[t.argmax(axis=1)]
    out[hit] = k[hit]
    return out


def hold_outcome(b: int, k: int, lev: float, h, l, a, n: int) -> int:
    """1 = moves 1 ATR in the expected direction before 1 ATR against; 0 = the opposite; -1 = ambiguous or neither."""
    x = a[k]
    if (b == 1 and l[k] <= lev - x) or (b == -1 and h[k] >= lev + x):
        return 0
    for j in range(k + 1, min(k + HOLD_WIN, n - 1) + 1):
        good = h[j] >= lev + x if b == 1 else l[j] <= lev - x
        bad = l[j] <= lev - x if b == 1 else h[j] >= lev + x
        if good and bad:
            return -1
        if good:
            return 1
        if bad:
            return 0
    return -1


def setups(piv, a, kind: str) -> list[dict]:
    """Swings for retracements (two pivots) or A-B-C patterns for extensions (three pivots)."""
    out = []
    if kind == "ret":
        for j in range(len(piv) - 1):
            (_, p0, _, _), (i1, p1, k1, c1) = piv[j], piv[j + 1]
            size = abs(p1 - p0)
            if np.isfinite(a[i1]) and size >= MIN_ATR * a[i1]:
                b = 1 if k1 == 1 else -1
                out.append({"id": j, "b": b, "i_ref": i1, "ref": p1, "tau": c1, "S": size, "base": p1})
    else:
        for j in range(len(piv) - 2):
            (_, pa, ka, _), (ib, pb, _, _), (ic, pc, _, cc) = piv[j], piv[j + 1], piv[j + 2]
            size = abs(pb - pa)
            if not (np.isfinite(a[ib]) and size >= MIN_ATR * a[ib]):
                continue
            if ka == -1 and pc > pa:      # up pattern: A low, B high, C higher low -> target above, fade down
                b = -1
            elif ka == 1 and pc < pa:     # down pattern: A high, B low, C lower high -> target below, fade up
                b = 1
            else:
                continue
            out.append({"id": j, "b": b, "i_ref": ic, "ref": pc, "tau": cc, "S": size, "base": pc})
    return out


def run_kind(kind: str, piv, h, l, c, a, idx: pd.DatetimeIndex, rng) -> dict:
    n = len(c)
    base = RET_F if kind == "ret" else EXT_E
    lo_u, hi_u = (0.04, 0.10) if kind == "ret" else (0.05, 0.15)
    st = setups(piv, a, kind)
    m = len(base)
    sgn = rng.choice([-1.0, 1.0], size=(N_SETS, len(st), m))
    u = rng.uniform(lo_u, hi_u, size=(N_SETS, len(st), m))
    frac_pl = base[None, None, :] + sgn * u
    act_r6, act_r24, act_leg, act_lvl, act_ts, holds = [], [], [], [], [], []
    pl_sum6 = np.zeros(N_SETS)
    pl_cnt = np.zeros(N_SETS)
    prof_f, prof_r = [], []
    for si, s in enumerate(st):
        fr = np.r_[base, frac_pl[:, si, :].ravel()]
        lev = s["base"] - s["b"] * fr * s["S"]
        k = scan(s["b"], s["i_ref"], s["ref"], s["tau"], lev, h, l, n)
        ok = k >= 0
        r6 = np.full(len(lev), np.nan)
        r6[ok] = s["b"] * (c[k[ok] + H1] - lev[ok]) / a[k[ok]]
        for j in range(m):
            if ok[j]:
                act_r6.append(r6[j])
                act_r24.append(s["b"] * (c[k[j] + H2] - lev[j]) / a[k[j]])
                act_leg.append(s["id"])
                act_lvl.append(float(base[j]))
                act_ts.append(k[j])
                holds.append(hold_outcome(s["b"], int(k[j]), float(lev[j]), h, l, a, n))
        pr6 = r6[m:].reshape(N_SETS, m)
        pok = np.isfinite(pr6)
        pl_sum6 += np.where(pok, pr6, 0.0).sum(axis=1)
        pl_cnt += pok.sum(axis=1)
        prof_f.append(frac_pl[:, si, :][pok])
        prof_r.append(pr6[pok])
    act_r6 = np.array(act_r6)
    pl_means = pl_sum6 / np.maximum(pl_cnt, 1)
    res = {"n_setups": len(st), "n_events": len(act_r6),
           "R6_atr": cm.cluster_summ(act_r6, act_leg), "R24_atr": cm.cluster_summ(np.array(act_r24), act_leg),
           "placebo_R6": cm.placebo_p(float(act_r6.mean()), pl_means),
           "placebo_events_per_set_median": float(np.median(pl_cnt))}
    hv = np.array(holds)
    res["hold_1atr"] = cm.wilson(int((hv == 1).sum()), int((hv >= 0).sum()))
    res["hold_ambiguous_or_none"] = int((hv < 0).sum())
    lv = np.array(act_lvl)
    res["by_level"] = {f"{x:g}": {"R6_atr": cm.cluster_summ(act_r6[lv == x], np.array(act_leg)[lv == x]),
                                  "hold_1atr": cm.wilson(int((hv[lv == x] == 1).sum()), int((hv[lv == x] >= 0).sum()))}
                       for x in base}
    ets = idx[np.asarray(act_ts, int)]
    res["subperiods_R6"] = {sp: cm.cluster_summ(act_r6[cm.subperiod_mask(ets, sp)],
                                                np.asarray(act_leg)[cm.subperiod_mask(ets, sp)])
                            for sp in cm.SUBPERIODS_CRYPTO}
    # depth profile of the placebo fractions: mean R6 by fraction bin (shows whether anything peaks at Fibonacci)
    pf, prr = np.concatenate(prof_f), np.concatenate(prof_r)
    edges = np.round(np.arange(base.min() - hi_u, base.max() + hi_u + 1e-9, 0.02), 3)
    prof = {}
    for lo_e, hi_e in itertools.pairwise(edges):
        sel = (pf >= lo_e) & (pf < hi_e)
        if sel.sum() >= 50:
            prof[f"[{lo_e:.2f},{hi_e:.2f})"] = {"n_events_all_sets": int(sel.sum()), "R6_mean": float(prr[sel].mean())}
    res["placebo_depth_profile"] = prof
    return res


def main() -> None:
    ids = pr.register("t1_fibonacci.py")                   # BEFORE loading market data
    prov = cm.provenance(["futures/BTCUSDT_1h.csv"])
    df = cm.load_perp("BTCUSDT", "1h")
    h, l, c = (df[x].to_numpy() for x in ("high", "low", "close"))
    a = cm.atr(h, l, c, 14)
    piv = cm.zigzag(h, l, a, K_REV)
    out = {"trial_ids": ids, "provenance": prov, "n_bars": len(df), "first": df.index[0], "last": df.index[-1],
           "n_pivots": len(piv)}
    for kind, name, off in (("ret", "FIB-RET", 1), ("ext", "FIB-EXT", 2)):
        rng = np.random.default_rng(cm.SEED + off)
        out[name] = run_kind(kind, piv, h, l, c, a, df.index, rng)
    cm.save_json(out, "t1_fibonacci.json")
    for name in ("FIB-RET", "FIB-EXT"):
        r = out[name]
        g = r["R6_atr"]
        pr.record_once(ids[name], cm.clean({
            "metrica_primaria": "R6_medio_en_ATR_por_evento", "unidad": "ATR14", "n": g["n"], "n_tramos": g.get("n_clusters"),
            "media": g["mean"], "ic95": [g["lo"], g["hi"]], "p": g["p"], "sharpe": g["mean"] / g["sd"],
            "sharpe_unidad": "por_evento", "p_placebo": r["placebo_R6"]["p_ge"], "placebo": r["placebo_R6"],
            "R24_atr": r["R24_atr"], "aguante_1atr": r["hold_1atr"], "subperiodos_R6": r["subperiods_R6"],
            "resultados": "12_basura/results/t1_fibonacci.json"}))
    write_md(out)
    print((cm.RESULTS / "t1_fibonacci.md").read_text(encoding="utf-8"))


def write_md(out: dict) -> None:
    lines = ["# t1 · Fibonacci como zonas de reacción (BTCUSDT 1h)", "",
             f"Velas: {out['n_bars']} ({out['first']} → {out['last']}); pivotes del zigzag: {out['n_pivots']}.", "",
             ("| Ensayo | Tramos | Eventos | R6 medio en ATR [IC95] | Placebo: media y p(placebo ≥ real) | "
             "Aguante 1 ATR (Wilson) |"), "|---|---|---|---|---|---|"]
    for name in ("FIB-RET", "FIB-EXT"):
        r = out[name]
        p = r["placebo_R6"]
        lines.append(f"| {name} ({out['trial_ids'][name]}) | {r['n_setups']} | {r['n_events']} | "
                     f"{cm.fmt(r['R6_atr'], 3)} | {p['placebo_mean']:+.3f}; p = {p['p_ge']:.3f} | "
                     f"{cm.fmt_w(r['hold_1atr'])} |")
    lines += ["", "Por nivel (actual):", ""]
    for name in ("FIB-RET", "FIB-EXT"):
        for lv, v in out[name]["by_level"].items():
            lines.append(f"- {name} {lv}: R6 {cm.fmt(v['R6_atr'], 3)}; aguante {cm.fmt_w(v['hold_1atr'])}")
    lines += ["", "Subperiodos (R6 medio en ATR):", ""]
    for name in ("FIB-RET", "FIB-EXT"):
        for sp, v in out[name]["subperiods_R6"].items():
            lines.append(f"- {name} {sp}: {cm.fmt(v, 3)}")
    (cm.RESULTS / "t1_fibonacci.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
