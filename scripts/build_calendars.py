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
# Release day of the CPI news release and of The Employment Situation (NFP), both at 08:30 ET.
# bls.gov answers 403 to this container (also with a headless browser, one attempt on 2026-12-02), so:
#   * past dates (<= 2026-08-21, the end of the local intraday data) are checked against SPY/QQQ 1-minute bars
#     (``verify-0830``; result in evidence_0830.csv). Status 'verificado' only when the data show the 08:30 spike;
#   * later dates come from web-search snippets of the BLS schedule pages or from same-day news: 'verificar'.
# Value: (reference period, note). Candidate dates up to 2026-08 come from the previous research calendar
# (09_cripto/build_calendars.py, CPI) and from the regular BLS pattern (NFP); every one is checked with data.
CPI: dict[str, tuple[str, str]] = {
    "2020-09-11": ("2020-08", ""), "2020-10-13": ("2020-09", ""), "2020-11-12": ("2020-10", ""),
    "2020-12-10": ("2020-11", ""),
    "2021-01-13": ("2020-12", ""), "2021-02-10": ("2021-01", ""), "2021-03-10": ("2021-02", ""),
    "2021-04-13": ("2021-03", ""), "2021-05-12": ("2021-04", ""), "2021-06-10": ("2021-05", ""),
    "2021-07-13": ("2021-06", ""), "2021-08-11": ("2021-07", ""), "2021-09-14": ("2021-08", ""),
    "2021-10-13": ("2021-09", ""), "2021-11-10": ("2021-10", ""), "2021-12-10": ("2021-11", ""),
    "2022-01-12": ("2021-12", ""), "2022-02-10": ("2022-01", ""), "2022-03-10": ("2022-02", ""),
    "2022-04-12": ("2022-03", ""), "2022-05-11": ("2022-04", ""), "2022-06-10": ("2022-05", ""),
    "2022-07-13": ("2022-06", ""), "2022-08-10": ("2022-07", ""), "2022-09-13": ("2022-08", ""),
    "2022-10-13": ("2022-09", ""), "2022-11-10": ("2022-10", ""), "2022-12-13": ("2022-11", ""),
    "2023-01-12": ("2022-12", ""), "2023-02-14": ("2023-01", ""), "2023-03-14": ("2023-02", ""),
    "2023-04-12": ("2023-03", ""), "2023-05-10": ("2023-04", ""), "2023-06-13": ("2023-05", ""),
    "2023-07-12": ("2023-06", ""), "2023-08-10": ("2023-07", ""), "2023-09-13": ("2023-08", ""),
    "2023-10-12": ("2023-09", ""), "2023-11-14": ("2023-10", ""), "2023-12-12": ("2023-11", ""),
    "2024-01-11": ("2023-12", ""), "2024-02-13": ("2024-01", ""), "2024-03-12": ("2024-02", ""),
    "2024-04-10": ("2024-03", ""), "2024-05-15": ("2024-04", ""), "2024-06-12": ("2024-05", ""),
    "2024-07-11": ("2024-06", ""), "2024-08-14": ("2024-07", ""), "2024-09-11": ("2024-08", ""),
    "2024-10-10": ("2024-09", ""), "2024-11-13": ("2024-10", ""), "2024-12-11": ("2024-11", ""),
    "2025-01-15": ("2024-12", ""), "2025-02-12": ("2025-01", ""), "2025-03-12": ("2025-02", ""),
    "2025-04-10": ("2025-03", ""), "2025-05-13": ("2025-04", ""), "2025-06-11": ("2025-05", ""),
    "2025-07-15": ("2025-06", ""), "2025-08-12": ("2025-07", ""), "2025-09-11": ("2025-08", ""),
    "2025-10-24": ("2025-09", "retrasado por el cierre del Gobierno (1-oct a 12-nov-2025)"),
    "2025-12-18": ("2025-11", "el IPC de octubre de 2025 no se publicó (cierre del Gobierno)"),
    "2026-01-13": ("2025-12", ""),
    "2026-02-13": ("2026-01", "movido del 11-feb por el cierre parcial del Gobierno de feb-2026"),
    "2026-03-11": ("2026-02", ""), "2026-04-10": ("2026-03", ""), "2026-05-12": ("2026-04", ""),
    "2026-06-10": ("2026-05", ""), "2026-07-14": ("2026-06", ""), "2026-08-12": ("2026-07", ""),
    "2026-09-11": ("2026-08", "archivo BLS cpi_09112026"),
    "2026-10-14": ("2026-09", "noticias del mismo día (3.7 % interanual)"),
    "2026-11-10": ("2026-10", "noticias del mismo día (+0.4 % mensual; sin tasa interanual)"),
    "2026-12-10": ("2026-11", "programado"),
    "2027-01-13": ("2026-12", "programado"), "2027-02-11": ("2027-01", "programado"),
    "2027-03-10": ("2027-02", "programado"), "2027-04-13": ("2027-03", "programado"),
    "2027-05-12": ("2027-04", "programado"), "2027-06-10": ("2027-05", "programado"),
    "2027-07-14": ("2027-06", "programado"), "2027-08-11": ("2027-07", "programado"),
    "2027-09-14": ("2027-08", "programado"),
    "2027-10-14": ("2027-09", "programado; un resumen del buscador decía 19-oct: comprobar"),
    "2027-11-10": ("2027-10", "programado"), "2027-12-10": ("2027-11", "programado"),
}
NFP: dict[str, tuple[str, str]] = {
    "2020-09-04": ("2020-08", ""), "2020-10-02": ("2020-09", ""), "2020-11-06": ("2020-10", ""),
    "2020-12-04": ("2020-11", ""),
    "2021-01-08": ("2020-12", ""), "2021-02-05": ("2021-01", ""), "2021-03-05": ("2021-02", ""),
    "2021-04-02": ("2021-03", "Viernes Santo: NYSE cerrada, sin datos de SPY"),
    "2021-05-07": ("2021-04", ""), "2021-06-04": ("2021-05", ""), "2021-07-02": ("2021-06", ""),
    "2021-08-06": ("2021-07", ""), "2021-09-03": ("2021-08", ""), "2021-10-08": ("2021-09", ""),
    "2021-11-05": ("2021-10", ""), "2021-12-03": ("2021-11", ""),
    "2022-01-07": ("2021-12", ""), "2022-02-04": ("2022-01", ""), "2022-03-04": ("2022-02", ""),
    "2022-04-01": ("2022-03", ""), "2022-05-06": ("2022-04", ""), "2022-06-03": ("2022-05", ""),
    "2022-07-08": ("2022-06", ""), "2022-08-05": ("2022-07", ""), "2022-09-02": ("2022-08", ""),
    "2022-10-07": ("2022-09", ""), "2022-11-04": ("2022-10", ""), "2022-12-02": ("2022-11", ""),
    "2023-01-06": ("2022-12", ""), "2023-02-03": ("2023-01", ""), "2023-03-10": ("2023-02", ""),
    "2023-04-07": ("2023-03", "Viernes Santo: NYSE cerrada, sin datos de SPY"),
    "2023-05-05": ("2023-04", ""), "2023-06-02": ("2023-05", ""), "2023-07-07": ("2023-06", ""),
    "2023-08-04": ("2023-07", ""), "2023-09-01": ("2023-08", ""), "2023-10-06": ("2023-09", ""),
    "2023-11-03": ("2023-10", ""), "2023-12-08": ("2023-11", ""),
    "2024-01-05": ("2023-12", ""), "2024-02-02": ("2024-01", ""), "2024-03-08": ("2024-02", ""),
    "2024-04-05": ("2024-03", ""), "2024-05-03": ("2024-04", ""), "2024-06-07": ("2024-05", ""),
    "2024-07-05": ("2024-06", ""), "2024-08-02": ("2024-07", ""), "2024-09-06": ("2024-08", ""),
    "2024-10-04": ("2024-09", ""), "2024-11-01": ("2024-10", ""), "2024-12-06": ("2024-11", ""),
    "2025-01-10": ("2024-12", ""), "2025-02-07": ("2025-01", ""), "2025-03-07": ("2025-02", ""),
    "2025-04-04": ("2025-03", ""), "2025-05-02": ("2025-04", ""), "2025-06-06": ("2025-05", ""),
    "2025-07-03": ("2025-06", "jueves: el 4 de julio caía en viernes"),
    "2025-08-01": ("2025-07", ""), "2025-09-05": ("2025-08", ""),
    "2025-11-20": ("2025-09", "retrasado por el cierre del Gobierno (1-oct a 12-nov-2025)"),
    "2025-12-16": ("2025-10/2025-11", "octubre (solo encuesta de empresas) y noviembre juntos, tras el cierre"),
    "2026-01-09": ("2025-12", ""),
    "2026-02-11": ("2026-01", "movido del 6-feb por el cierre parcial del Gobierno de feb-2026"),
    "2026-03-06": ("2026-02", ""),
    "2026-04-03": ("2026-03", "Viernes Santo: NYSE cerrada, sin datos de SPY"),
    "2026-05-08": ("2026-04", ""), "2026-06-05": ("2026-05", ""),
    "2026-07-02": ("2026-06", "jueves: el 3 de julio es festivo observado"),
    "2026-08-07": ("2026-07", ""),
    "2026-09-04": ("2026-08", "noticias del mismo día (+162 000)"),
    "2026-10-02": ("2026-09", "noticias del mismo día (+29 000)"),
    "2026-11-06": ("2026-10", "noticias del mismo día (+165 000)"),
    "2026-12-04": ("2026-11", "programado"),
    "2027-01-08": ("2026-12", "programado"), "2027-02-05": ("2027-01", "programado"),
    "2027-03-05": ("2027-02", "programado"), "2027-04-02": ("2027-03", "programado"),
    "2027-05-07": ("2027-04", "programado"), "2027-06-04": ("2027-05", "programado"),
    "2027-07-02": ("2027-06", "programado"), "2027-08-06": ("2027-07", "programado"),
    "2027-09-03": ("2027-08", "programado"), "2027-10-08": ("2027-09", "programado"),
    "2027-11-05": ("2027-10", "programado"), "2027-12-03": ("2027-11", "programado"),
}
# Source URL of the rows not checked with data (search snippets of these pages or same-day news).
CPI_URL = {"2026-09-11": "https://www.bls.gov/news.release/archives/cpi_09112026.htm",
           "2026-10-14": "https://www.dol.gov/newsroom/economicdata/cpi_10142026.pdf"}
DATA_END = dt.date(2026, 8, 21)   # last day with local 1-minute equity data (QQQ); SPY ends 2026-04-09

# ------------------------------------------------------------------------------------------ 08:30 data check
# Fixed BEFORE looking at the results (2026-12-02). For each weekday with pre-market bars:
#   event   = bars 08:30-08:34 ET; base = the 18 five-minute blocks 07:00-08:29 ET of the same day;
#   ratio_range = (max high - min low of the event) / median block range; ratio_vol = volumes alike;
#   pct60 = percentile of ratio_range among the 60 previous days with data.
# Verdict: 'pico' if ratio_range >= 3 AND ratio_vol >= 3 AND pct60 >= 80; 'debil' if ratio_range >= 2 OR
# ratio_vol >= 2; 'sin_pico' otherwise; 'sin_datos' with < 3 event bars or < 6 base blocks.
# It confirms that a large release hit the tape at 08:30 that day; it cannot tell CPI from another 08:30 release.
SPY_RAW = Path("/home/user/harness/data/raw/spy/data/candles_1m.csv.gz")
QQQ_1M = Path("/home/user/harness/data/intraday/QQQ_1m.csv")
EVIDENCE = OUT / "evidence_0830.csv"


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


# ------------------------------------------------------------------------------------------ 08:30 data check
def load_premarket(source: str) -> pd.DataFrame:
    """Bars 07:00-08:34 ET of every day: columns day, m (minute of day ET), high, low, close, volume."""
    if source == "SPY":
        df = pd.read_csv(SPY_RAW, compression="gzip")
        df = df[df.timestamp >= str(EVENTS_START - dt.timedelta(days=120))].drop_duplicates()
        ts = pd.to_datetime(df.timestamp, format="%Y-%m-%d %H:%M:%S")          # America/New_York, naive
    else:
        df = pd.read_csv(QQQ_1M)
        ts = pd.to_datetime(df.timestamp, unit="ms", utc=True).dt.tz_convert(NY).dt.tz_localize(None)
    df = df.assign(ts=ts).sort_values("ts").drop_duplicates("ts", keep="last")
    df["m"] = df.ts.dt.hour * 60 + df.ts.dt.minute
    df["day"] = df.ts.dt.date
    return df[(df.m >= 420) & (df.m <= 514)][["day", "m", "high", "low", "close", "volume"]]


def spike_table(bars: pd.DataFrame) -> pd.DataFrame:
    ev = bars[bars.m >= 510]
    base = bars[bars.m < 510].assign(block=lambda d: (d.m - 420) // 5)
    ref = base.sort_values("m").groupby("day").close.last()
    e = ev.groupby("day").agg(n_event=("m", "size"), hi=("high", "max"), lo=("low", "min"), vol=("volume", "sum"))
    b = base.groupby(["day", "block"]).agg(hi=("high", "max"), lo=("low", "min"), vol=("volume", "sum"))
    b["rng"] = b.hi - b.lo
    bb = b.groupby("day").agg(n_blocks=("rng", "size"), rng=("rng", "median"), vol=("vol", "median"))
    t = e.join(bb, how="inner", rsuffix="_b").join(ref.rename("ref"), how="inner")
    t["event_range_bp"] = (t.hi - t.lo) / t.ref * 1e4
    t["base_range_bp"] = t.rng / t.ref * 1e4
    t["ratio_range"] = (t.hi - t.lo) / t.rng.where(t.rng > 0)
    t["ratio_vol"] = t.vol / t.vol_b.where(t.vol_b > 0)
    t = t.sort_index()
    r = t.ratio_range.to_numpy()
    pct = [float("nan")] * len(t)
    for i in range(len(t)):
        past = r[max(0, i - 60):i]
        past = past[pd.notna(past)]
        if len(past) >= 20 and pd.notna(r[i]):
            pct[i] = 100.0 * float((past < r[i]).mean())
    t["pct60"] = pct
    return t


def verdict(row) -> str:
    if row is None or row.n_event < 3 or row.n_blocks < 6 or pd.isna(row.ratio_range):
        return "sin_datos"
    if row.ratio_range >= 3 and row.ratio_vol >= 3 and row.pct60 >= 80:
        return "pico"
    if row.ratio_range >= 2 or row.ratio_vol >= 2:
        return "debil"
    return "sin_pico"


def cmd_verify(_: argparse.Namespace) -> None:
    rows = []
    for source in ("SPY", "QQQ"):
        t = spike_table(load_premarket(source))
        days = list(t.index)
        pos = {d: i for i, d in enumerate(days)}
        first, last = days[0], days[-1]
        for kind, table in (("CPI", CPI), ("NFP", NFP)):
            for ds in table:
                d = dt.date.fromisoformat(ds)
                if not first <= d <= last:
                    continue
                row = t.loc[d] if d in pos else None
                nb = [t.ratio_range.iloc[j] for j in (pos.get(d, -9) - 1, pos.get(d, -9) + 1) if 0 <= j < len(t)]
                rows.append({
                    "date": ds, "event": kind, "source": source,
                    "n_event_bars": int(row.n_event) if row is not None else 0,
                    "n_base_blocks": int(row.n_blocks) if row is not None else 0,
                    "event_range_bp": round(float(row.event_range_bp), 2) if row is not None else None,
                    "base_range_bp": round(float(row.base_range_bp), 2) if row is not None else None,
                    "ratio_range": round(float(row.ratio_range), 2) if row is not None else None,
                    "ratio_vol": round(float(row.ratio_vol), 2) if row is not None else None,
                    "pct60": round(float(row.pct60), 1) if row is not None and pd.notna(row.pct60) else None,
                    "neighbors_max_ratio": round(float(max(nb)), 2) if nb and row is not None else None,
                    "verdict": verdict(row),
                })
    ev = pd.DataFrame(rows).sort_values(["date", "event", "source"])
    ev.to_csv(EVIDENCE, index=False)
    print(ev.groupby(["event", "source"]).verdict.value_counts().unstack(fill_value=0))


# ------------------------------------------------------------------------------------------ events
def build_events(sessions: pd.DataFrame) -> pd.DataFrame:
    nyse = set(sessions.date)
    evidence = pd.read_csv(EVIDENCE) if EVIDENCE.exists() else pd.DataFrame(columns=["date", "event", "verdict"])
    found: dict[tuple[str, str], list[tuple[str, str]]] = {}
    for r in evidence.itertuples():
        txt = (f"{r.source}: sin barras a las 08:30 (mercado cerrado)" if r.verdict == "sin_datos" else
               f"{r.source} 08:30: rango x{r.ratio_range}, volumen x{r.ratio_vol}, p{r.pct60} ({r.verdict})")
        found.setdefault((r.date, r.event), []).append((r.verdict, txt))
    best = {}
    for key, items in found.items():
        picos = [t for v, t in items if v == "pico"]
        best[key] = ("pico", "; ".join(picos)) if picos else (items[0][0], "; ".join(t for _, t in items))
    rows = []
    for ds, sep in FOMC.items():
        future = ds > "2026-12-02"
        src = FED_2027 if ds.startswith("2027") else FED_2020 if ds.startswith("2020") else FED_CAL
        rows.append({"date": ds, "event": "FOMC", "time_et": "14:00", "time_utc": et_to_utc(ds, "14:00")[11:16],
                     "ref_period": "", "sep": {True: "si", False: "no", None: "desconocido"}[sep],
                     "source_url": src, "status": "verificado", "method": "federalreserve.gov (lectura directa)",
                     "note": "fecha tentativa hasta la reunión anterior (Fed)" if future else ""})
    for ds in FOMC_STRATEGY:
        rows.append({"date": ds, "event": "FOMC_ESTRATEGIA", "time_et": "", "time_utc": "", "ref_period": "",
                     "sep": "desconocido", "source_url": FED_2027, "status": "verificado",
                     "method": "federalreserve.gov (lectura directa)",
                     "note": "reunión solo de estrategia: sin decisión de política (anuncio del 2026-11-12)"})
    for kind, table in (("CPI", CPI), ("NFP", NFP)):
        for ds, (ref, note) in table.items():
            d = dt.date.fromisoformat(ds)
            v, txt = best.get((ds, kind), (None, ""))
            if d <= DATA_END:
                status = "verificado" if v == "pico" else "verificar"
                method = txt or "sin datos intradía ese día"
                url = BLS_CPI_ARCHIVE if kind == "CPI" else BLS_EMP_ARCHIVE
            else:
                status, method = "verificar", "buscador (bls.gov bloqueado desde el contenedor)"
                url = CPI_URL.get(ds) or ((BLS_2027 if ds.startswith("2027") else BLS_CPI_SCHED) if kind == "CPI"
                                         else (BLS_2027 if ds.startswith("2027") else BLS_EMP_SCHED))
            rows.append({"date": ds, "event": kind, "time_et": "08:30", "time_utc": et_to_utc(ds, "08:30")[11:16],
                         "ref_period": ref, "sep": "", "source_url": url, "status": status, "method": method,
                         "note": note})
    ev = pd.DataFrame(rows).sort_values(["date", "event"]).reset_index(drop=True)
    # self-checks
    assert not ev.duplicated(["date", "event"]).any()
    days = pd.to_datetime(ev.date)
    assert (days.dt.weekday < 5).all(), "an event on a weekend"
    assert ((ev.date >= EVENTS_START.isoformat()) & (ev.date <= END.isoformat())).all()
    fomc = ev[ev.event == "FOMC"]
    assert fomc.date.isin(nyse).all(), "a FOMC decision day that is not a NYSE session"
    return ev


# ------------------------------------------------------------------------------------------ meta and check
AS_OF = dt.date(2026, 12, 2)          # day the sources were read; fixed so that a rebuild is byte-identical
REVIEW_DAYS = 31                      # soft review: re-check reschedules (shutdowns) at least monthly
FILES = ["xnys_sessions.csv", "us_events.csv", "expiries.csv", "evidence_0830.csv"]


def build_meta(sessions: pd.DataFrame, events: pd.DataFrame, expiries: pd.DataFrame) -> dict:
    cover = {
        "xnys_sessions": [sessions.date.min(), sessions.date.max()],
        "fomc": [EVENTS_START.isoformat(), END.isoformat()],          # 2027 schedule complete (next: 2028-01-26)
        "cpi": [EVENTS_START.isoformat(), END.isoformat()],           # 12 releases of 2027 listed
        "nfp": [EVENTS_START.isoformat(), END.isoformat()],           # 12 releases of 2027 listed
        "expiries": [expiries.date.min(), expiries.date.max()],
    }
    valid_until = min(c[1] for c in cover.values())
    last_verified = {k: events[(events.event == k) & (events.status == "verificado")].date.max()
                     for k in ("FOMC", "CPI", "NFP")}
    files = {}
    for f in FILES:
        p = OUT / f
        with open(p, encoding="utf-8") as fh:
            n_rows = sum(1 for _ in fh) - 1
        files[f] = {"sha256": sha256_file(p), "rows": n_rows}
    return {
        "generator": "scripts/build_calendars.py",
        "generator_version": GENERATOR_VERSION,
        "generator_sha256": sha256_file(Path(__file__).resolve()),   # audit only; not checked by check()
        "exchange_calendars": XC_VERSION,
        "as_of": AS_OF.isoformat(),
        "valid_until": valid_until,
        "review_by": (AS_OF + dt.timedelta(days=REVIEW_DAYS)).isoformat(),
        "fail_safe_rule": "si hoy > valid_until, o si un sha256 no coincide, no se opera",
        "sources": {
            "xnys_sessions": [XC_URL, NYSE_HOL],
            "fomc": [FED_CAL, FED_2020, FED_2027, FED_2PM],
            "cpi": [BLS_CPI_ARCHIVE, BLS_CPI_SCHED, BLS_2027],
            "nfp": [BLS_EMP_ARCHIVE, BLS_EMP_SCHED, BLS_2027],
            "expiries": [OPEX_URL, OPEX_RULE_URL, CME_URL, DERIBIT_URL],
        },
        "coverage": cover,
        "last_verified_event": last_verified,
        "status_counts": {k: {s: int(n) for s, n in g.status.value_counts().items()}
                          for k, g in events.groupby("event")},
        "files": files,
    }


def cmd_build(_: argparse.Namespace) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    sessions = build_sessions()
    sessions.to_csv(OUT / "xnys_sessions.csv", index=False)
    expiries = build_expiries(sessions)
    expiries.to_csv(OUT / "expiries.csv", index=False)
    if not EVIDENCE.exists():
        sys.exit("evidence_0830.csv is missing: run `verify-0830` first (needs the local SPY/QQQ files)")
    events = build_events(sessions)
    events.to_csv(OUT / "us_events.csv", index=False)
    meta = build_meta(sessions, events, expiries)
    (OUT / "meta.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({k: meta[k] for k in ("valid_until", "review_by", "status_counts")}, ensure_ascii=False))


def check(today: dt.date, out: Path = OUT) -> tuple[bool, list[str]]:
    """Fail-safe gate for the engine: (ok, messages). ok is False if a file changed or today > valid_until."""
    msgs, ok = [], True
    try:
        meta = json.loads((out / "meta.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return False, [f"BLOQUEO: meta.json ilegible ({exc})"]
    for f, info in meta.get("files", {}).items():
        p = out / f
        if not p.exists() or sha256_file(p) != info.get("sha256"):
            ok = False
            msgs.append(f"BLOQUEO: {f} no coincide con meta.json (editado a mano o incompleto)")
    if today.isoformat() > meta.get("valid_until", "0000-00-00"):
        ok = False
        msgs.append(f"BLOQUEO: hoy {today} > valid_until {meta.get('valid_until')}: regenerar los calendarios")
    if ok and today.isoformat() > meta.get("review_by", "9999-12-31"):
        msgs.append(f"AVISO: revisión vencida ({meta.get('review_by')}): comprobar cambios de fecha en BLS y la Fed")
    if ok:
        msgs.append(f"OK: calendarios válidos hasta {meta['valid_until']}")
    return ok, msgs


def cmd_check(args: argparse.Namespace) -> None:
    today = dt.date.fromisoformat(args.today) if args.today else dt.datetime.now(dt.timezone.utc).date()
    ok, msgs = check(today)
    print("\n".join(msgs))
    sys.exit(0 if ok else 1)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("verify-0830").set_defaults(fn=cmd_verify)
    sub.add_parser("build").set_defaults(fn=cmd_build)
    c = sub.add_parser("check")
    c.add_argument("--today", help="YYYY-MM-DD (default: today in UTC)")
    c.set_defaults(fn=cmd_check)
    args = ap.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
