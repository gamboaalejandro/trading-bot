"""H30: cross-sectional strategies the PLAN discarded with a 1.9 score: top-k momentum rotation (XS-TOPK), long/short
momentum (XS-LS) and weekly cross-sectional reversal (XS-REV), on USDT-M perpetual daily bars.

Rules, data, metric, placebo and criteria: prereg.py (family TRANSVERSAL), written and pushed before the first run.
The three trials are registered in data/trials/daytrade/ta_minorista.jsonl BEFORE the market data are loaded.

Universe: the 18 symbols of the project's daily research (docs/research/DATA.md, fixed on 2026-10-15). It is a
SURVIVOR universe; the robustness run adds LUNAUSDT, FTTUSDT and SRMUSDT (same rules, not a new trial). Data: official
daily klines and funding from data.binance.vision (fetch_vision.py), 2020-01 .. 2026-08.

Run: python3 -I docs/daytrade/research/12_basura/t6_transversal.py
Outputs: results/t6_transversal.json, results/t6_transversal.md; metrics appended to the trials log.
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

N_SETS = 500
K, MIN_ELIG = 3, 7
SIDE_BP = 7.0                      # taker 5 bp + 2 bp slippage per side (09 common: 14 bp round trip)
U18 = ["BTCUSDT", "ETHUSDT", "BNBUSDT", "XRPUSDT", "DOGEUSDT", "ADAUSDT", "LINKUSDT", "DOTUSDT", "TRXUSDT", "LTCUSDT",
       "BCHUSDT", "SOLUSDT", "AVAXUSDT", "NEARUSDT", "OPUSDT", "APTUSDT", "ARBUSDT", "SUIUSDT"]
DEAD = ["LUNAUSDT", "FTTUSDT", "SRMUSDT"]
FIRST, LAST = "2020-01", "2026-08"


def panel(symbols: list[str]):
    o, c, f = {}, {}, {}
    for s in symbols:
        k = cm.load_vision_klines(s, "1d", FIRST, LAST)
        o[s], c[s] = k.open, k.close
        f[s] = cm.load_vision_funding(s, FIRST, LAST)
    days = pd.date_range("2020-01-01", "2026-08-31", freq="D", tz="UTC")
    O = pd.DataFrame(o).reindex(days)
    C = pd.DataFrame(c).reindex(days)
    return O, C, f


def weekly_funding(f: dict, starts: pd.DatetimeIndex, symbols: list[str]) -> pd.DataFrame:
    """Sum of funding settlements s with start < s <= start + 7 days, per symbol and week (fraction)."""
    out = pd.DataFrame(0.0, index=starts, columns=symbols)
    for s in symbols:
        x = f[s]
        if len(x) == 0:
            continue
        cs = np.r_[0.0, np.cumsum(x.to_numpy())]
        xi = x.index.as_unit("ns").asi8                   # same time unit on both sides (pandas 3 mixes ms and us)
        a = np.searchsorted(xi, starts.as_unit("ns").asi8, side="right")
        b = np.searchsorted(xi, (starts + pd.Timedelta(days=7)).as_unit("ns").asi8, side="right")
        out[s] = cs[b] - cs[a]
    return out


def build_weeks(O: pd.DataFrame, C: pd.DataFrame, lookback: int, delay_days: int = 0) -> dict:
    """Signals (Sunday close) and holding returns (open of rebalance day to open 7 days later) per Monday."""
    days = O.index
    mondays = days[(days.weekday == 0) & (days >= days[0] + pd.Timedelta(days=lookback + 1))]
    mondays = mondays[mondays + pd.Timedelta(days=7 + delay_days) <= days[-1]]
    cv = C.to_numpy()
    ov = O.to_numpy()
    sig, ret, elig = [], [], []
    for m in mondays:
        i = days.get_loc(m)
        win = cv[i - lookback - 1:i]                     # closes m-lookback-1 .. m-1
        ok_hist = np.isfinite(win).all(axis=0)
        e0 = i + delay_days
        entry = ov[e0]
        exitp = ov[e0 + 7].copy()
        wk = cv[e0:e0 + 7]                               # if the next open is missing (delisting), last close of the week
        for j in np.flatnonzero(~np.isfinite(exitp)):
            col = wk[:, j]
            fin = np.flatnonzero(np.isfinite(col))
            exitp[j] = col[fin[-1]] if len(fin) else np.nan
        ok = ok_hist & np.isfinite(entry) & np.isfinite(exitp)
        s = win[-1] / win[0] - 1.0
        sig.append(np.where(ok, s, np.nan))
        ret.append(np.where(ok, exitp / entry - 1.0, np.nan))
        elig.append(ok)
    return {"mondays": mondays, "sig": np.array(sig), "ret": np.array(ret), "elig": np.array(elig)}


def weights(sig: np.ndarray, elig: np.ndarray, kind: str) -> np.ndarray:
    w = np.zeros_like(sig)
    for t in range(len(sig)):
        idx = np.flatnonzero(elig[t])
        if len(idx) < MIN_ELIG:
            continue
        order = idx[np.argsort(sig[t, idx], kind="stable")]
        lo, hi = order[:K], order[-K:]
        if kind == "TOPK":
            w[t, hi] = 1.0 / K
        elif kind == "LS":
            w[t, hi], w[t, lo] = 1.0 / K, -1.0 / K
        else:   # REV: long the losers, short the winners
            w[t, lo], w[t, hi] = 1.0 / K, -1.0 / K
    return w


def evaluate(wk: dict, F: pd.DataFrame, kind: str, side_bp: float = SIDE_BP) -> dict:
    w = weights(wk["sig"], wk["elig"], kind)
    traded = np.abs(w).sum(axis=1) > 0
    r = np.nan_to_num(wk["ret"])
    gross = (w * r).sum(axis=1) * 1e4
    prev = np.vstack([np.zeros(w.shape[1]), w[:-1]])
    turn = np.abs(w - prev).sum(axis=1)
    turn[-1] += np.abs(w[-1]).sum()                     # close everything at the end
    fund = (w * np.nan_to_num(F.to_numpy())).sum(axis=1) * 1e4
    net = gross - turn * side_bp - fund
    g, nt = gross[traded], net[traded]
    out = {"n_weeks": int(traded.sum()), "gross_bp_week": cm.summ(g), "net_bp_week": cm.summ(nt),
           "sharpe_net_annual": float(nt.mean() / nt.std(ddof=1) * math.sqrt(52)) if len(nt) > 2 else None,
           "turnover_mean": float(turn[traded].mean()), "funding_bp_week_mean": float(fund[traded].mean()),
           "mean_eligible": float(wk["elig"][traded].sum(axis=1).mean())}
    yrs = wk["mondays"][traded].year
    out["by_period_gross_bp_week"] = {p: cm.summ(g[(yrs >= a) & (yrs <= b)]) for p, (a, b) in
                                      {"2020-21": (2020, 2021), "2022-23": (2022, 2023), "2024-26": (2024, 2026)}.items()}
    out["_gross"], out["_traded"] = gross, traded
    return out


def placebo(wk: dict, kind: str, traded: np.ndarray, rng) -> np.ndarray:
    r = np.nan_to_num(wk["ret"])
    elig = wk["elig"]
    rows = np.flatnonzero(traded)
    out = np.empty(N_SETS)
    for i in range(N_SETS):
        tot = 0.0
        for t in rows:
            idx = np.flatnonzero(elig[t])
            if kind == "TOPK":
                pick = rng.choice(idx, K, replace=False)
                tot += r[t, pick].mean()
            else:
                pick = rng.choice(idx, 2 * K, replace=False)
                tot += r[t, pick[:K]].mean() - r[t, pick[K:]].mean()
        out[i] = tot / len(rows) * 1e4
    return out


def main() -> None:
    ids = pr.register("t6_transversal.py")                 # BEFORE loading market data
    files = []
    for s in U18 + DEAD:
        files += cm.vision_kline_files(s, "1d", FIRST, LAST) + cm.vision_funding_files(s, FIRST, LAST)
    prov = cm.vision_provenance(files)
    O, C, f = panel(U18 + DEAD)
    out = {"trial_ids": ids, "provenance": prov}
    for uni, syms in (("U18", U18), ("U18_mas_muertas", U18 + DEAD)):
        for name, kind, lb, off in (("XS-TOPK", "TOPK", 28, 13), ("XS-LS", "LS", 28, 14), ("XS-REV", "REV", 7, 15)):
            wk = build_weeks(O[syms], C[syms], lb)
            F = weekly_funding(f, wk["mondays"], syms)
            r = evaluate(wk, F, kind)
            gross, traded = r.pop("_gross"), r.pop("_traded")
            if uni == "U18":
                r["placebo"] = cm.placebo_p(float(gross[traded].mean()), placebo(wk, kind, traded,
                                                                               np.random.default_rng(cm.SEED + off)))
                r["costs_x2"] = {k: v for k, v in evaluate(wk, F, kind, 2 * SIDE_BP).items() if not k.startswith("_")}
                wk1 = build_weeks(O[syms], C[syms], lb, delay_days=1)
                F1 = weekly_funding(f, wk1["mondays"] + pd.Timedelta(days=1), syms)
                r1 = evaluate(wk1, F1, kind)
                r["delay_1day"] = {"gross_bp_week": r1["gross_bp_week"], "net_bp_week": r1["net_bp_week"]}
                if kind == "TOPK":
                    elig = wk["elig"]
                    ew = np.array([np.nanmean(np.where(elig[t], wk["ret"][t], np.nan)) if elig[t].sum() else np.nan
                                   for t in range(len(elig))])
                    r["benchmark_cesta_igual_gross_bp_week"] = cm.summ(ew[traded] * 1e4)
            out.setdefault(uni, {})[name] = r
    cm.save_json(out, "t6_transversal.json")
    for name in ("XS-TOPK", "XS-LS", "XS-REV"):
        r = out["U18"][name]
        g = r["gross_bp_week"]
        pr.record_once(ids[name], cm.clean({
            "metrica_primaria": "retorno_semanal_bruto_medio_pb", "unidad": "pb por semana", "n": g["n"], "media": g["mean"],
            "ic95": [g["lo"], g["hi"]], "p": g["p"], "sharpe": g["sharpe_obs"], "sharpe_unidad": "por_semana",
            "p_placebo": r["placebo"]["p_ge"], "placebo": r["placebo"], "neto_bp_semana": r["net_bp_week"],
            "costes_x2": r["costs_x2"]["net_bp_week"], "un_dia_retraso": r["delay_1day"],
            "subperiodos_bruto": r["by_period_gross_bp_week"],
            "universo_con_monedas_muertas": out["U18_mas_muertas"][name]["gross_bp_week"],
            "nota": ("sustituye al registro de métricas anterior, cuyo neto tenía funding 0 por un error de unidades de "
                     "tiempo (ms frente a us) en weekly_funding; el bruto, el placebo y el IC del bruto no cambian"),
            "resultados": "12_basura/results/t6_transversal.json"}))
    lines = ["# t6 · Momentum y reversión transversal (perpetuos USDT-M, semanal)", "",
             ("| Ensayo | Semanas | Bruto, pb/semana [IC95] | Placebo: media y p | Neto, pb/semana [IC95] | Sharpe neto anual | "
             "Costes x2, neto | 1 día de retraso, neto | Con LUNA, FTT y SRM, bruto |"), "|---|---|---|---|---|---|---|---|---|"]
    for name in ("XS-TOPK", "XS-LS", "XS-REV"):
        r = out["U18"][name]
        lines.append(f"| {name} ({ids[name]}) | {r['n_weeks']} | {cm.fmt(r['gross_bp_week'])} | "
                     f"{r['placebo']['placebo_mean']:+.1f}; p = {r['placebo']['p_ge']:.3f} | {cm.fmt(r['net_bp_week'])} | "
                     f"{r['sharpe_net_annual']:+.2f} | {cm.fmt(r['costs_x2']['net_bp_week'])} | "
                     f"{cm.fmt(r['delay_1day']['net_bp_week'])} | {cm.fmt(out['U18_mas_muertas'][name]['gross_bp_week'])} |")
    b = out["U18"]["XS-TOPK"]["benchmark_cesta_igual_gross_bp_week"]
    lines += ["", f"Cesta de todas las elegibles con peso igual (benchmark de XS-TOPK): {cm.fmt(b)} pb/semana.", "",
              "Subperiodos (bruto, pb/semana):", ""]
    for name in ("XS-TOPK", "XS-LS", "XS-REV"):
        lines.append(f"- {name}: " + "; ".join(f"{k} {cm.fmt(v)}" for k, v in out["U18"][name]["by_period_gross_bp_week"].items()))
    (cm.RESULTS / "t6_transversal.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
