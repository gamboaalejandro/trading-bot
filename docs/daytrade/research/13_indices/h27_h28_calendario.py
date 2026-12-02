"""H27 and H28 (equity part): how the session range and the ORB-15 with the gap filter (C11 rules) change on calendar
days in US100 (Dukascopy CFD, 15 min, 2013-09 to 2023-09) and QQQ (1 min, 2024-08 to 2026-08).

DESCRIPTIVE, NO TRIALS (data/trials/daytrade/README.md §4: descriptive cuts that do not become a rule are not trials;
they are context multiplicity, counted in the output). No rule is created here; a veto that came out of these cuts
would need its own preregistration and data it has not seen.

Preregistered measurement (written and committed before running):
- Day types (all ex ante, from the calendar):
  OPEX = 3rd Friday of the month, or the previous NYSE session if that Friday is a holiday
         (same rule as scripts/build_calendars.py; cross-checked against config/calendars/expiries.csv from 2020);
  CUADRUPLE = OPEX of March, June, September and December;
  FIN_MES / INICIO_MES = last / first NYSE session of the month; CAMBIO_MES = either of them;
  VISPERA = the next weekday is an NYSE holiday (definition of pre_holiday in config/calendars/xnys_sessions.csv);
  IPC and NFP: config/calendars/us_events.csv from 2020-09 (canonical). For the CFD before 2020-09 (extension,
  [VERIFICAR]): CPI release dates read from bls.gov archive file names through the search engine (bls.gov answers 403
  to this container, also with Chromium: one attempt on 2026-12-02), and NFP by rule (first Friday; if that day shows
  no 08:30 spike in the CFD, the second Friday if it does). An extended date counts only if the CFD 08:30-08:45 bar
  range is >= 3 x the median range of the 06:00-08:15 bars of the same day ("pico"); extended dates without the
  spike are left out of the event AND of the baseline (ambiguous).
  FOMC days (statement day) are excluded from every group: canonical calendar from 2020-09, federalreserve.gov
  historical pages for 2013-09..2020-08 (FOMC_HIST below).
- Baseline: full sessions with none of the day types above and no FOMC. Half days are left out everywhere.
- Metrics per day type and instrument, against the baseline:
  RTH range / ATR14(D-1) (ratio of means, bootstrap IC95 resampling sessions of each group);
  |gap| / ATR14 and the share of sessions with |gap| >= 0.25 (Wilson);
  opening-range (09:30-09:45) size / ATR14;
  for IPC and NFP, the 08:30-08:45 range relative to the same bar on baseline days (the data lands before the open);
  ORB-15 breakout with |gap| >= 0.25 ATR (C11 rules: US100 with verify_cfd_megacaps.orb15; QQQ with the same rules on
  1-min bars, exit at the 15:55 open as in verify_open_setups): mean R gross and net 0.64 bp on event days with gap
  versus baseline days with gap (difference with bootstrap IC95).
Output: results/h27_h28_calendario.json and .md, and results/calendario_extendido_2013_2020.csv (dates, source,
status and 08:30 check). The engine never reads that CSV; config/calendars/ is the only source of truth from 2020.

Run: python3 -I docs/daytrade/research/13_indices/h27_h28_calendario.py
"""
from __future__ import annotations

import datetime as dt
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common13 as cm  # noqa: E402

SPIKE_X = 3.0
DAY_TYPES = ("OPEX", "CUADRUPLE", "FIN_MES", "INICIO_MES", "CAMBIO_MES", "VISPERA", "IPC", "NFP")

# FOMC statement days 2013-09 .. 2020-08 read from https://www.federalreserve.gov/monetarypolicy/fomchistorical{Y}.htm
# on 2026-12-02 (headings "Month d1-d2 Meeting - Y"; the statement is released on the last day). sha256 of the copies
# that were parsed (the pages carry dynamic parts, so a new download can differ byte by byte):
FOMC_HIST_SHA256 = {
    2013: "1c1b753e1059b43e848cd12a4f5578b3a7d66f2fba885d0a67ec0addc674057d",
    2014: "15d557bcd734b291ccd06a114ffd9efbc825f5a01bac05855aeacb094d54fd56",
    2015: "33c1502c7150b4d9ba6d83be5c286bd5bd8b464d942832d37731edc60b6b7776",
    2016: "a20d10a14bf3809921377a11dc59444d2a77d1d1d5940e455b724cd03d1b828a",
    2017: "ef366956c676f8500edfe95d2fe80b0c053294b5680c79adacc3ddc9800d6310",
    2018: "9f862ddc37639bd6ed8a50f872fac67cf4ca565b6ee8b8c75d86c7516d7822fe",
    2019: "ea9bf6bc2cb239f599b5dfdeff7beb10f3ef10b8ff857fef8b6810553c87a129",
    2020: "d94f7a2d2b94b77d7f1b4b203a0ce884ea7b52d71ee503d432d02ffd9cea37e1",
}
FOMC_HIST = """
2013-09-18 2013-10-30 2013-12-18
2014-01-29 2014-03-19 2014-04-30 2014-06-18 2014-07-30 2014-09-17 2014-10-29 2014-12-17
2015-01-28 2015-03-18 2015-04-29 2015-06-17 2015-07-29 2015-09-17 2015-10-28 2015-12-16
2016-01-27 2016-03-16 2016-04-27 2016-06-15 2016-07-27 2016-09-21 2016-11-02 2016-12-14
2017-02-01 2017-03-15 2017-05-03 2017-06-14 2017-07-26 2017-09-20 2017-11-01 2017-12-13
2018-01-31 2018-03-21 2018-05-02 2018-06-13 2018-08-01 2018-09-26 2018-11-08 2018-12-19
2019-01-30 2019-03-20 2019-05-01 2019-06-19 2019-07-31 2019-09-18 2019-10-30 2019-12-11
2020-01-29 2020-03-02 2020-03-03 2020-04-29 2020-06-10 2020-07-29
""".split()
# 2020-03-02/03: unscheduled meeting ("March 2 (unscheduled)"); the cut was announced on 2020-03-03. Both days are
# excluded from the baseline [VERIFICAR the exact release day in the statement page].

# CPI release dates 2013-10 .. 2020-08 found through the search engine as bls.gov archive files
# (https://www.bls.gov/news.release/archives/cpi_MMDDYYYY.htm|pdf) or bls.gov schedule snippets. [VERIFICAR]
# Months not found are NOT filled: 2013-12, 2014-01, 2014-06, 2016-01, 2017-09, 2018-01, 2018-02, 2018-12, 2019-01,
# 2020-01, 2020-06. 2013-10-30 and 2013-11-20 are the post-shutdown dates of bls.gov/bls/updated_release_schedule.htm.
CPI_EXT = """
2013-10-30 2013-11-20
2014-02-20 2014-03-18 2014-04-15 2014-05-15 2014-07-22 2014-08-19 2014-09-17 2014-10-22 2014-11-20 2014-12-17
2015-01-16 2015-02-26 2015-03-24 2015-04-17 2015-05-22 2015-06-18 2015-07-17 2015-08-19 2015-09-16 2015-10-15
2015-11-17 2015-12-15
2016-02-19 2016-03-16 2016-04-14 2016-05-17 2016-06-16 2016-07-15 2016-08-16 2016-09-16 2016-10-18 2016-11-17
2016-12-15
2017-01-18 2017-02-15 2017-03-15 2017-04-14 2017-05-12 2017-06-14 2017-07-14 2017-08-11 2017-10-13 2017-11-15
2017-12-13
2018-03-13 2018-04-11 2018-05-10 2018-06-12 2018-07-12 2018-08-10 2018-09-13 2018-10-11 2018-11-14
2019-02-13 2019-03-12 2019-04-10 2019-05-10 2019-06-12 2019-07-11 2019-08-13 2019-09-12 2019-10-10 2019-11-13
2019-12-11
2020-02-13 2020-03-11 2020-04-10 2020-05-12 2020-07-14 2020-08-12
""".split()


# ---------------------------------------------------------------------------------------------------- calendar
def xnys_sessions(cal, start: str, end: str) -> list[dt.date]:
    # cal.sessions_in_range() rejects second-resolution Timestamps under pandas 3 (it compares .value): filter instead
    s = cal.sessions
    s = s[(s >= pd.Timestamp(start)) & (s <= pd.Timestamp(end))]
    return [d.date() for d in s]


def opex_rule(sessions: set[dt.date], y: int, m: int) -> dt.date | None:
    first = dt.date(y, m, 1)
    fri = [first + dt.timedelta(days=i) for i in range(31)
           if (first + dt.timedelta(days=i)).month == m and (first + dt.timedelta(days=i)).weekday() == 4]
    d = fri[2]
    while d not in sessions:
        d -= dt.timedelta(days=1)
        if d < first:
            return None
    return d


def build_calendar(cal, start: str, end: str) -> pd.DataFrame:
    sess = xnys_sessions(cal, "2000-01-03", "2027-12-31")
    sset = set(sess)
    rows = []
    s_in = [d for d in sess if pd.Timestamp(start).date() <= d <= pd.Timestamp(end).date()]
    by_month: dict[tuple[int, int], list[dt.date]] = {}
    for d in sess:
        by_month.setdefault((d.year, d.month), []).append(d)
    opex = {opex_rule(sset, y, m) for (y, m) in by_month}
    for d in s_in:
        nxt = d + dt.timedelta(days=1)
        while nxt.weekday() >= 5:
            nxt += dt.timedelta(days=1)
        ms = by_month[(d.year, d.month)]
        rows.append({"date": pd.Timestamp(d), "OPEX": d in opex, "CUADRUPLE": d in opex and d.month in (3, 6, 9, 12),
                     "FIN_MES": d == ms[-1], "INICIO_MES": d == ms[0], "VISPERA": nxt not in sset})
    out = pd.DataFrame(rows).set_index("date")
    out["CAMBIO_MES"] = out["FIN_MES"] | out["INICIO_MES"]
    return out


def check_against_canonical(calx: pd.DataFrame) -> dict:
    """The rule must reproduce config/calendars/ where both exist (principle V: one source of truth)."""
    exp = pd.read_csv(cm.CAL_DIR / "expiries.csv")
    exp = exp[exp["market"] == "us_equity"]
    sess = pd.read_csv(cm.CAL_DIR / "xnys_sessions.csv", parse_dates=["date"]).set_index("date")
    rng = calx.index[(calx.index >= "2020-01-01")]
    out = {}
    for ev, col in (("opex_mensual", "OPEX"), ("cuadruple_hechiceria", "CUADRUPLE"), ("fin_de_mes", "FIN_MES")):
        canon = set(pd.to_datetime(exp.loc[exp["event"].isin([ev] + (["cuadruple_hechiceria"] if ev == "opex_mensual"
                                                                     else [])), "date"]))
        mine = set(rng[calx.loc[rng, col].to_numpy()])
        canon = {d for d in canon if d in set(rng)}
        out[col] = {"iguales": mine == canon, "solo_regla": len(mine - canon), "solo_canonico": len(canon - mine)}
    pre = sess["pre_holiday"].astype(str).str.lower() == "true"
    common = rng.intersection(sess.index)
    out["VISPERA"] = {"iguales": bool((calx.loc[common, "VISPERA"].to_numpy() == pre.loc[common].to_numpy()).all()),
                      "dias_comparados": int(len(common))}
    return out


def events_canonical() -> pd.DataFrame:
    ev = pd.read_csv(cm.CAL_DIR / "us_events.csv", parse_dates=["date"])
    return ev[["date", "event", "status", "source_url"]]


# ---------------------------------------------------------------------------------------------------- market data
def premarket_ratio_cfd(df: pd.DataFrame) -> pd.Series:
    """Range of the 08:30-08:45 bar / median range of the 06:00-08:15 bars, per New York date (CFD 15 min)."""
    t = df["ts"]
    mins = t.dt.hour * 60 + t.dt.minute
    day = t.dt.normalize()
    rng = df["high"] - df["low"]
    pre = (mins >= 360) & (mins <= 495)
    med = rng[pre].groupby(day[pre]).median()
    bar = rng[mins == 510].groupby(day[mins == 510]).first()
    return (bar / med).rename("ratio_0830")


def premarket_ratio_1m(df: pd.DataFrame) -> pd.Series:
    """Range of 08:30-08:44 / median range of the 15-min blocks of 06:00-08:14 (1-min data with pre-market)."""
    t = df["ts"]
    mins = (t.dt.hour * 60 + t.dt.minute).to_numpy()
    day = t.dt.normalize()
    blk = (mins - 360) // 15
    sel = (mins >= 360) & (mins < 525)
    d = pd.DataFrame({"day": day[sel].to_numpy(), "blk": blk[sel], "h": df["high"].to_numpy()[sel],
                      "l": df["low"].to_numpy()[sel]})
    g = d.groupby(["day", "blk"]).agg(h=("h", "max"), l=("l", "min"))
    g["r"] = g["h"] - g["l"]
    g = g.reset_index()
    med = g[g["blk"] < 9].groupby("day")["r"].median()
    bar = g[g["blk"] == 10].set_index("day")["r"]
    return (bar / med).rename("ratio_0830")


def orb15_1m(b: dict) -> pd.DataFrame:
    """C11 rules on 1-min bars: range 09:30-09:44, stop entries from 09:45, first trigger, stop on the other side,
    same-minute double trigger = -1 R, exit at the 15:55 open (verify_open_setups conventions)."""
    vos = cm.vos
    g, nd, E = b["g"], b["nd"], b["E"]
    rng_ok = ~np.isnan(g["h"][:, :15]).any(axis=1) & ~np.isnan(b["o0"])
    orh, orl = np.nanmax(g["h"][:, :15], axis=1), np.nanmin(g["l"][:, :15], axis=1)
    rows = np.arange(nd)
    hcol = np.nan_to_num(g["h"], nan=-np.inf)
    lcol = np.nan_to_num(g["l"], nan=np.inf)
    i = vos.first_true(hcol >= orh[:, None], 15, E)
    j = vos.first_true(lcol <= orl[:, None], 15, E)
    trade = rng_ok & (np.minimum(i, j) < E) & (orh > orl)
    direction = np.where(i < j, 1, -1)
    amb = trade & (i == j)
    o_in = g["o"][rows, np.minimum(np.minimum(i, j), 389)]
    o_in = np.where(np.isnan(o_in), np.where(direction > 0, orh, orl), o_in)
    entry = np.where(direction > 0, np.fmax(orh, o_in), np.fmin(orl, o_in))
    stop = np.where(direction > 0, orl, orh)
    k_stop = np.where(direction > 0, j, i)
    hit = k_stop < E
    exit_px = np.where(hit, vos.stop_exit(g, rows, np.minimum(k_stop, 389), stop, direction), b["ex"])
    risk = np.abs(entry - stop)
    r = np.where(amb, -1.0, direction * (exit_px - entry) / risk)
    out = pd.DataFrame({"date": b["dates"], "R": r, "entry": entry, "risk": risk, "gap": b["gap"]})
    return out[trade & np.isfinite(r) & (risk > 0)].reset_index(drop=True)


def session_table(b: dict, kind: str) -> pd.DataFrame:
    """Per-session RTH range, |gap| and opening-range size, all in ATR14(D-1) units."""
    a = b["atr_prev"]
    if kind == "15m":
        orh, orl = b["g15"]["h"][:, 0], b["g15"]["l"][:, 0]
    else:
        orh, orl = np.nanmax(b["g"]["h"][:, :15], axis=1), np.nanmin(b["g"]["l"][:, :15], axis=1)
    return pd.DataFrame({"range_atr": (b["hi"] - b["lo"]) / a, "range_pb": (b["hi"] - b["lo"]) / b["o0"] * 1e4,
                         "absgap_atr": np.abs(b["gap"]), "or15_atr": (orh - orl) / a,
                         "full": b["full_day"]}, index=b["dates"])


# ---------------------------------------------------------------------------------------------------- analysis
def compare(tab: pd.DataFrame, orb: pd.DataFrame, labels: pd.DataFrame, baseline: pd.Series, extra_0830: bool) -> dict:
    out = {}
    orb = orb.set_index("date")
    orb_net = orb["R"] - 0.64e-4 * orb["entry"] / orb["risk"]
    gapday = orb["gap"].abs() >= 0.25
    base_days = baseline[baseline].index
    for col in DAY_TYPES:
        if col not in labels:
            continue
        ev_days = labels.index[labels[col].to_numpy()]
        t_ev, t_b = tab.loc[tab.index.intersection(ev_days)], tab.loc[tab.index.intersection(base_days)]
        res = {"sesiones": int(len(t_ev)), "sesiones_base": int(len(t_b))}
        for m in ("range_atr", "absgap_atr", "or15_atr"):
            res[f"{m}_ratio"] = cm.boot_ratio(t_ev[m].to_numpy(), t_b[m].to_numpy())
        res["range_pb_media"] = {"evento": round(float(np.nanmean(t_ev["range_pb"])), 1),
                                 "base": round(float(np.nanmean(t_b["range_pb"])), 1)}
        res["dias_con_gap"] = {"evento": cm.wilson(int((t_ev["absgap_atr"] >= 0.25).sum()),
                                                   int(t_ev["absgap_atr"].notna().sum())),
                               "base": cm.wilson(int((t_b["absgap_atr"] >= 0.25).sum()),
                                                 int(t_b["absgap_atr"].notna().sum()))}
        if extra_0830 and col in ("IPC", "NFP") and "ratio_0830" in tab:
            res["rango_0830_ratio"] = cm.boot_ratio(t_ev["ratio_0830"].to_numpy(), t_b["ratio_0830"].to_numpy())
        o_ev = orb.index.isin(ev_days) & gapday.to_numpy()
        o_b = orb.index.isin(base_days) & gapday.to_numpy()
        res["orb15_gap_R_evento"] = cm.summ(orb.loc[o_ev, "R"].to_numpy())
        res["orb15_gap_R_base"] = cm.summ(orb.loc[o_b, "R"].to_numpy())
        res["orb15_gap_R_diferencia"] = cm.boot_diff(orb.loc[o_ev, "R"].to_numpy(), orb.loc[o_b, "R"].to_numpy())
        res["orb15_gap_neto064_evento"] = cm.summ(orb_net[o_ev].to_numpy())
        out[col] = res
    return out


def main() -> None:
    cal = cm.xnys()
    prov = cm.provenance(["qqq_1m", "us100_15m"])
    canon = events_canonical()
    fomc_c = set(canon.loc[canon["event"] == "FOMC", "date"])
    cpi_c = set(canon.loc[canon["event"] == "CPI", "date"])
    nfp_c = set(canon.loc[canon["event"] == "NFP", "date"])
    fomc_h = {pd.Timestamp(d) for d in FOMC_HIST}
    cut = pd.Timestamp("2020-09-01")
    results = {"procedencia": prov, "commit_codigo": cm.git_head()}

    # ---------------- US100 CFD
    raw = cm.load_us100()
    b = cm.build_15m(raw, cal)
    tab = session_table(b, "15m")
    ratio = premarket_ratio_cfd(raw)
    tab["ratio_0830"] = ratio.reindex(tab.index)
    calx = build_calendar(cal, str(b["dates"][0].date()), str(b["dates"][-1].date()))
    results["contraste_regla_vs_config_calendars"] = check_against_canonical(build_calendar(cal, "2020-01-01",
                                                                                             "2023-12-31"))
    labels = calx.reindex(tab.index).fillna(False).astype(bool)
    # IPC / NFP: canonical from 2020-09; extension before (with the 08:30 spike check)
    ext_rows = []
    cpi_ext_ok, nfp_ext_ok, ambiguous = set(), set(), set()
    cpi_all = {pd.Timestamp(d) for d in CPI_EXT}
    for d in CPI_EXT:
        ts = pd.Timestamp(d)
        r = tab["ratio_0830"].get(ts, np.nan)
        insess = ts in tab.index
        ok = insess and np.isfinite(r) and r >= SPIKE_X
        ext_rows.append({"date": d, "event": "CPI", "source": f"https://www.bls.gov/news.release/archives/cpi_"
                         f"{ts:%m%d%Y}.htm (vía buscador)", "status": "verificar", "sesion_nyse": insess,
                         "ratio_0830_cfd": round(float(r), 2) if np.isfinite(r) else None,
                         "pico": bool(ok)})
        (cpi_ext_ok if ok else ambiguous).add(ts)
    months = sorted({(d.year, d.month) for d in tab.index if d < cut})
    for (y, m) in months:
        fr = [pd.Timestamp(y, m, dd) for dd in range(1, 15) if pd.Timestamp(y, m, dd).weekday() == 4][:2]
        chosen = None
        for k, f in enumerate(fr):
            r = tab["ratio_0830"].get(f, np.nan)
            if f in tab.index and np.isfinite(r) and r >= SPIKE_X:
                chosen = (f, k, r)
                break
        if chosen:
            nfp_ext_ok.add(chosen[0])
        elif fr:
            ambiguous.add(fr[0])          # presumed NFP day without the spike: out of the event and of the baseline
        ext_rows.append({"date": str((chosen[0] if chosen else fr[0]).date()), "event": "NFP",
                         "source": "regla: primer viernes; si no hay pico a las 08:30 en el CFD, segundo viernes",
                         "status": "verificar", "sesion_nyse": bool((chosen[0] if chosen else fr[0]) in tab.index),
                         "ratio_0830_cfd": round(float(chosen[2]), 2) if chosen else None,
                         "pico": chosen is not None, "viernes": (chosen[1] + 1) if chosen else None})
    pd.DataFrame(ext_rows).to_csv(cm.RESULTS / "calendario_extendido_2013_2020.csv", index=False)
    labels["IPC"] = [(d in cpi_c) if d >= cut else (d in cpi_ext_ok) for d in labels.index]
    labels["NFP"] = [(d in nfp_c) if d >= cut else (d in nfp_ext_ok) for d in labels.index]
    fomc = [(d in fomc_c) if d >= cut else (d in fomc_h) for d in labels.index]
    keep = tab["full"].to_numpy() & ~np.array(fomc)
    amb = labels.index.isin(sorted(ambiguous)) & (labels.index < cut)
    any_ev = labels[list(DAY_TYPES)].any(axis=1).to_numpy()
    baseline = pd.Series(keep & ~any_ev & ~amb, index=labels.index)
    labels = labels.apply(lambda col: col & keep)
    orb = cm.vcm.orb15(b, "BRK")
    results["US100"] = {
        "muestra": [str(b["dates"][0].date()), str(b["dates"][-1].date())],
        "fomc_excluidos": int(np.sum(np.array(fomc) & tab["full"].to_numpy())),
        "ambiguos_excluidos": int(amb.sum()),
        "ampliado_2013_2023": compare(tab, orb, labels, baseline, True),
        "canonico_2020_09_2023": compare(tab, orb, labels[labels.index >= cut], baseline[baseline.index >= cut], True),
        "extension_ipc": {"fechas": len(CPI_EXT), "con_pico": len(cpi_ext_ok)},
        # sensitivity added AFTER seeing that the spike check keeps only 16 of the 72 pre-2020 CPI dates (labelled as
        # post hoc in the report): every BLS archive date counts as CPI, without the 08:30 check
        "sensibilidad_ipc_sin_filtro_de_pico": compare(
            tab, orb, pd.DataFrame({"IPC": [bool(k) and ((d in cpi_c) if d >= cut else (d in cpi_all))
                                            for d, k in zip(labels.index, keep)]}, index=labels.index),
            pd.Series(baseline.to_numpy() & ~labels.index.isin(sorted(cpi_all)), index=labels.index), True),
        "extension_nfp": {"meses": len(months), "con_pico": len(nfp_ext_ok)},
    }
    print("US100 done", flush=True)

    # ---------------- QQQ
    rawq = cm.load_qqq()
    bq = cm.build_1m(rawq, cal)
    tq = session_table(bq, "1m")
    tq["ratio_0830"] = premarket_ratio_1m(rawq).reindex(tq.index)
    lq = build_calendar(cal, str(bq["dates"][0].date()), str(bq["dates"][-1].date())).reindex(tq.index)
    lq = lq.fillna(False).astype(bool)
    lq["IPC"] = lq.index.isin(sorted(cpi_c))
    lq["NFP"] = lq.index.isin(sorted(nfp_c))
    fq = lq.index.isin(sorted(fomc_c))
    keepq = tq["full"].to_numpy() & ~fq
    baseq = pd.Series(keepq & ~lq[list(DAY_TYPES)].any(axis=1).to_numpy(), index=lq.index)
    lq = lq.apply(lambda col: col & keepq)
    orbq = orb15_1m(bq)
    results["QQQ"] = {"muestra": [str(bq["dates"][0].date()), str(bq["dates"][-1].date())],
                      "fomc_excluidos": int((fq & tq["full"].to_numpy()).sum()),
                      "canonico": compare(tq, orbq, lq, baseq, True),
                      "orb15_todos_los_dias_con_gap": cm.summ(orbq.loc[orbq["gap"].abs() >= 0.25, "R"].to_numpy())}
    n_cuts = sum(len(v) for blk in ("ampliado_2013_2023", "canonico_2020_09_2023")
                 for v in [results["US100"][blk]]) + len(results["QQQ"]["canonico"])
    results["multiplicidad_de_contexto"] = {"cortes_tipo_de_dia": n_cuts, "metricas_por_corte": 7,
                                            "nota": "descriptivo, no son ensayos (README §4 y §7)"}
    cm.save_json(results, "h27_h28_calendario.json")
    write_md(results)


def write_md(res: dict) -> None:
    def row(name, r):
        rr, gg, oo = r["range_atr_ratio"], r["absgap_atr_ratio"], r["or15_atr_ratio"]
        ge, gb = r["dias_con_gap"]["evento"], r["dias_con_gap"]["base"]
        d = r["orb15_gap_R_diferencia"]
        e = r["orb15_gap_R_evento"]
        x = r.get("rango_0830_ratio")
        f = (lambda s: f"{s['ratio']:.2f} [{s['lo']:.2f}; {s['hi']:.2f}]" if s and "ratio" in s else "—")
        dd = f"{d['diff']:+.3f} [{d['lo']:+.3f}; {d['hi']:+.3f}]" if "diff" in d else "—"
        return (f"| {name} | {r['sesiones']} | {f(rr)} | {f(gg)} | {ge['p']:.2f} vs {gb['p']:.2f} | {f(oo)} | "
                f"{f(x) if x else '—'} | {cm.fmt(e, 3)} | {dd} |")
    L = ["# H27 y H28 en renta variable: días de calendario (generado por h27_h28_calendario.py)", "",
         "Descriptivo, sin ensayos. Ratios = media en el tipo de día / media en los días base (sin ningún tipo de día "
         "ni FOMC), con IC95 por bootstrap de sesiones. ORB-15 = reglas de C11 (ruptura, solo |gap| ≥ 0.25 ATR), "
         "en R.", ""]
    hdr = ("| Tipo de día | Sesiones | Rango RTH (ratio) | \\|gap\\| (ratio) | Días con gap (evento vs base) | "
           "Rango de 09:30-09:45 (ratio) | Rango 08:30-08:45 (ratio) | ORB-15 con gap en el evento (R) | "
           "Diferencia con la base (R) |")
    for inst, blk in (("US100 CFD 2013-2023 (ampliado)", res["US100"]["ampliado_2013_2023"]),
                      ("US100 CFD 2020-09 a 2023-09 (calendario canónico)", res["US100"]["canonico_2020_09_2023"]),
                      ("QQQ 2024-08 a 2026-08 (calendario canónico)", res["QQQ"]["canonico"])):
        L += [f"## {inst}", "", hdr, "|---|---|---|---|---|---|---|---|---|"]
        L += [row(k, v) for k, v in blk.items()]
        L.append("")
    (cm.RESULTS / "h27_h28_calendario.md").write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
