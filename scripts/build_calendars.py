#!/usr/bin/env python
"""Build and check the canonical calendars of config/calendars/ (single source of truth, principle V).

The engine reads ONLY config/calendars/. The CSVs are generated: never edit them by hand. To change a date,
edit the tables of this script (with its source URL and status), rerun ``build`` and commit the CSVs together
with meta.json. docs/daytrade/research/09_cripto/{calendar_xnys,events_us}.csv are a frozen snapshot of that
research and are NOT read by the engine.

Files (all times in UTC unless the column name says ``_et``; America/New_York with DST for ET):
  xnys_sessions.csv  NYSE sessions 2020-01-01..2027-12-31 from exchange_calendars==4.11.1 (XNYS): open and
                     close in UTC and ET, half days (early_close) and pre/post-holiday flags.
  us_events.csv      FOMC decision days (statement 14:00 ET, SEP flag), CPI and Employment Situation (NFP)
                     releases at 08:30 ET, 2020-09..2027-12. Every row has its source URL and a status:
                     'verificado' or 'verificar'.
  expiries.csv       Rule-based expiries: US monthly options expiration (3rd Friday, preceding business day
                     if holiday), quadruple witching, last session of the month; CME Bitcoin futures (last
                     Friday, 16:00 London) and Deribit (Fridays 08:00 UTC; monthly/quarterly = last Friday).
  evidence_0830.csv  Data check of the CPI/NFP dates with SPY (2020-09..2026-04) and QQQ (2024-08..2026-08)
                     1-minute bars: 08:30-08:34 ET range against the pre-release minutes of the same day.
  meta.json          valid_until, generator version, coverage and sha256 of every file.

Usage:
  python3 -I scripts/build_calendars.py verify-0830   # needs the local SPY/QQQ files (not in git)
  python3 -I scripts/build_calendars.py build         # writes the CSVs and meta.json
  python3 -I scripts/build_calendars.py check [--today YYYY-MM-DD]
        # exit 0 only if every sha256 matches meta.json AND today <= valid_until (fail-safe rule)
"""
from __future__ import annotations

import argparse
import calendar as pycal
import datetime as dt
import hashlib
import json
import sys
from pathlib import Path

import pandas as pd

GENERATOR_VERSION = "1.0.0"
REPO = Path(__file__).resolve().parents[1]
OUT = REPO / "config" / "calendars"
NY = "America/New_York"
START, END = dt.date(2020, 1, 1), dt.date(2027, 12, 31)
EVENTS_START = dt.date(2020, 9, 1)
XC_VERSION = "4.11.1"

# ------------------------------------------------------------------------------------------ sources (URLs)
FED_CAL = "https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm"
FED_2020 = "https://www.federalreserve.gov/monetarypolicy/fomchistorical2020.htm"
FED_2027 = "https://www.federalreserve.gov/newsevents/pressreleases/monetary20261112a.htm"
FED_2PM = "https://www.federalreserve.gov/newsevents/pressreleases/monetary20250905a.htm"
BLS_CPI_ARCHIVE = "https://www.bls.gov/bls/news-release/cpi.htm"
BLS_CPI_SCHED = "https://www.bls.gov/schedule/news_release/cpi.htm"
BLS_EMP_ARCHIVE = "https://www.bls.gov/bls/news-release/empsit.htm"
BLS_EMP_SCHED = "https://www.bls.gov/schedule/news_release/empsit.htm"
BLS_2027 = "https://www.bls.gov/schedule/2027/home.htm"
NYSE_HOL = "https://ir.theice.com/press/news-details/2025/NYSE-Group-Announces-2026-2027-and-2028-Holiday-and-Early-Closings-Calendar/default.aspx"
XC_URL = f"https://pypi.org/project/exchange-calendars/{XC_VERSION}/"
OPEX_URL = "https://res-certification.cboe.com/resources/regulation/circulars/regulatory/RG00-039.pdf"
OPEX_RULE_URL = "https://www.sec.gov/rules-regulations/self-regulatory-organization-rulemaking/sr-occ-2013-802"
CME_URL = "https://www.cmegroup.com/rulebook/CME/IV/350/350.pdf"
DERIBIT_URL = "https://support.deribit.com/hc/en-us/articles/25944688876957-Contract-Introduction-Policy"

# ------------------------------------------------------------------------------------------ FOMC
# Policy decision day = second day of the meeting; statement at 14:00 ET (FED_2PM). '*' on the Fed page marks
# a Summary of Economic Projections (SEP). Read directly from FED_CAL / FED_2020 / FED_2027 on 2026-12-02;
# past days are also the date of the statement press release (monetaryYYYYMMDDa.htm) linked on the page.
FOMC = {  # date: SEP (True/False/None = not announced yet)
    "2020-09-16": True, "2020-11-05": False, "2020-12-16": True,
    "2021-01-27": False, "2021-03-17": True, "2021-04-28": False, "2021-06-16": True,
    "2021-07-28": False, "2021-09-22": True, "2021-11-03": False, "2021-12-15": True,
    "2022-01-26": False, "2022-03-16": True, "2022-05-04": False, "2022-06-15": True,
    "2022-07-27": False, "2022-09-21": True, "2022-11-02": False, "2022-12-14": True,
    "2023-02-01": False, "2023-03-22": True, "2023-05-03": False, "2023-06-14": True,
    "2023-07-26": False, "2023-09-20": True, "2023-11-01": False, "2023-12-13": True,
    "2024-01-31": False, "2024-03-20": True, "2024-05-01": False, "2024-06-12": True,
    "2024-07-31": False, "2024-09-18": True, "2024-11-07": False, "2024-12-18": True,
    "2025-01-29": False, "2025-03-19": True, "2025-05-07": False, "2025-06-18": True,
    "2025-07-30": False, "2025-09-17": True, "2025-10-29": False, "2025-12-10": True,
    "2026-01-28": False, "2026-03-18": True, "2026-04-29": False, "2026-06-17": True,
    "2026-07-29": False, "2026-09-16": True, "2026-10-28": False, "2026-12-09": True,
    # 2027: revised tentative schedule of 2026-11-12 (FED_2027). SEP meetings not marked yet on FED_CAL.
    "2027-01-27": None, "2027-03-17": None, "2027-04-28": None, "2027-06-09": None,
    "2027-07-28": None, "2027-09-15": None, "2027-11-17": None,
}
# 2027-10-26/27 is a strategy-only meeting: "will announce its policy decision as usual on the second day of
# each meeting, except the October 26-27 meeting" (FED_2027). Listed apart, with no 14:00 decision.
FOMC_STRATEGY = ["2027-10-27"]

# ------------------------------------------------------------------------------------------ CPI and NFP
# Filled in after the data check and the web search (see EVENT_SOURCES below and the README).
CPI: dict[str, dict] = {}
NFP: dict[str, dict] = {}


# ------------------------------------------------------------------------------------------ helpers
def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def utc_str(ts: pd.Timestamp) -> str:
    return ts.tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ")


def et_to_utc(day: str, hhmm: str) -> str:
    return utc_str(pd.Timestamp(f"{day} {hhmm}", tz=NY))


def xnys_schedule(start: dt.date, end: dt.date) -> pd.DataFrame:
    import exchange_calendars as xc

    if xc.__version__ != XC_VERSION:
        sys.exit(f"exchange_calendars=={XC_VERSION} is required (found {xc.__version__})")
    return xc.get_calendar("XNYS", start=str(start), end=str(end)).schedule[["open", "close"]]


def xlon_sessions(start: dt.date, end: dt.date) -> set[dt.date]:
    import exchange_calendars as xc

    return {d.date() for d in xc.get_calendar("XLON", start=str(start), end=str(end)).schedule.index}


# ------------------------------------------------------------------------------------------ sessions
def build_sessions() -> pd.DataFrame:
    s = xnys_schedule(START - dt.timedelta(days=10), END + dt.timedelta(days=10))
    sessions = {d.date() for d in s.index}
    rows = []
    for d, r in s.iterrows():
        day = d.date()
        if not START <= day <= END:
            continue
        o, c = r.open.tz_convert(NY), r.close.tz_convert(NY)
        prev_wd = day - dt.timedelta(days=3 if day.weekday() == 0 else 1)
        next_wd = day + dt.timedelta(days=3 if day.weekday() == 4 else 1)
        rows.append({
            "date": day.isoformat(),
            "open_utc": utc_str(r.open), "close_utc": utc_str(r.close),
            "open_et": o.strftime("%H:%M"), "close_et": c.strftime("%H:%M"),
            "early_close": (r.close - r.open) < pd.Timedelta(hours=6, minutes=30),
            "pre_holiday": next_wd not in sessions,
            "post_holiday": prev_wd not in sessions,
        })
    out = pd.DataFrame(rows)
    # self-checks: 09:30 ET open every session; closes at 16:00 or 13:00 ET only
    assert (out.open_et == "09:30").all()
    assert set(out.close_et) <= {"16:00", "13:00"}
    assert (out.early_close == (out.close_et == "13:00")).all()
    return out


# ------------------------------------------------------------------------------------------ expiries
def fridays(year: int, month: int) -> list[dt.date]:
    n = pycal.monthrange(year, month)[1]
    return [dt.date(year, month, k) for k in range(1, n + 1) if dt.date(year, month, k).weekday() == 4]


def prev_business(day: dt.date, ok) -> dt.date:
    d = day - dt.timedelta(days=1)
    while d.weekday() >= 5 or not ok(d):
        d -= dt.timedelta(days=1)
    return d


def build_expiries(sessions: pd.DataFrame) -> pd.DataFrame:
    nyse = set(pd.to_datetime(sessions.date).dt.date)
    xlon = xlon_sessions(START - dt.timedelta(days=10), END)
    rows = []
    for y in range(START.year, END.year + 1):
        for m in range(1, 13):
            fr = fridays(y, m)
            # US monthly options expiration: 3rd Friday; preceding business day if it is an exchange holiday
            third = fr[2]
            exp = third if third in nyse else prev_business(third, lambda d: d in nyse)
            quarterly = m in (3, 6, 9, 12)
            rows.append({
                "date": exp.isoformat(), "market": "us_equity",
                "event": "cuadruple_hechiceria" if quarterly else "opex_mensual", "time_utc": "",
                "rule": ("3.er viernes de mar/jun/sep/dic (vencimiento trimestral de futuros y opciones sobre "
                         "índices y opciones sobre acciones; incluye el opex mensual)" if quarterly else
                         "3.er viernes del mes") + "; si es festivo de NYSE, el día hábil anterior",
                "note": "" if exp == third else f"3.er viernes {third.isoformat()} festivo: se adelanta",
                "source_url": OPEX_URL, "status": "verificar"})
            # last NYSE session of the month
            last = max(d for d in nyse if d.year == y and d.month == m)
            rows.append({
                "date": last.isoformat(), "market": "us_equity", "event": "fin_de_mes", "time_utc": "",
                "rule": "última sesión de NYSE del mes natural (XNYS, exchange_calendars 4.11.1)",
                "note": "", "source_url": XC_URL, "status": "verificado"})
            # CME Bitcoin futures: last Friday, 16:00 London; preceding day if not a business day in UK nor US
            lf = fr[-1]
            cme = lf if (lf in xlon or lf in nyse) else prev_business(lf, lambda d: d in xlon or d in nyse)
            t_utc = utc_str(pd.Timestamp(f"{cme.isoformat()} 16:00", tz="Europe/London"))
            rows.append({
                "date": cme.isoformat(), "market": "crypto", "event": "cme_btc_vencimiento",
                "time_utc": t_utc[11:16],
                "rule": ("último viernes del mes a las 16:00 de Londres; si no es día hábil ni en Reino Unido ni en "
                         "EE. UU., el día anterior (CME Rule 35002.F; días hábiles: XLON y XNYS)"),
                "note": "" if cme == lf else f"último viernes {lf.isoformat()} festivo en ambos: se adelanta",
                "source_url": CME_URL, "status": "verificar"})
            # Deribit: every Friday 08:00 UTC; monthly = last Friday; quarterly = last Friday of a quarter month
            for f in fr:
                kind = ("deribit_trimestral" if f == lf and quarterly else
                        "deribit_mensual" if f == lf else "deribit_semanal")
                rows.append({
                    "date": f.isoformat(), "market": "crypto", "event": kind, "time_utc": "08:00",
                    "rule": {"deribit_semanal": "cada viernes a las 08:00 UTC",
                             "deribit_mensual": "último viernes del mes a las 08:00 UTC (incluye el semanal)",
                             "deribit_trimestral": "último viernes de mar/jun/sep/dic a las 08:00 UTC (incluye "
                                                   "el mensual y el semanal)"}[kind],
                    "note": "", "source_url": DERIBIT_URL, "status": "verificar"})
    out = pd.DataFrame(rows).sort_values(["date", "market", "event"]).reset_index(drop=True)
    assert not out.duplicated(["date", "market", "event"]).any()
    return out


# ------------------------------------------------------------------------------------------ main
def cmd_build(_: argparse.Namespace) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    sessions = build_sessions()
    sessions.to_csv(OUT / "xnys_sessions.csv", index=False)
    build_expiries(sessions).to_csv(OUT / "expiries.csv", index=False)
    print("ok")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("build").set_defaults(fn=cmd_build)
    args = ap.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
