"""Build the two calendars the study reads (committed as CSV so the analysis needs no extra deps).

- calendar_xnys.csv: NYSE sessions 2020-08..2026-10 (open/close in UTC, early closes included)
  from exchange_calendars==4.11.1 (XNYS). Run once with: pip install exchange_calendars==4.11.1
- events_us.csv: FOMC statement days (14:00 ET) and CPI release days (08:30 ET).
  Sources: federalreserve.gov/monetarypolicy/fomccalendars.htm and bls.gov/schedule (CPI).
  Dates marked "search" were confirmed through web-search snippets of those pages on 2026-11-30;
  the rest are "verify" (the pages could not be opened from the container). Every date is also
  checked against the data by a_seasonality.py (volatility spike in the release bar).
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent

FOMC = {  # statement day (second day of the meeting)
    "2020": ["09-16", "11-05", "12-16"],
    "2021": ["01-27", "03-17", "04-28", "06-16", "07-28", "09-22", "11-03", "12-15"],
    "2022": ["01-26", "03-16", "05-04", "06-15", "07-27", "09-21", "11-02", "12-14"],
    "2023": ["02-01", "03-22", "05-03", "06-14", "07-26", "09-20", "11-01", "12-13"],
    "2024": ["01-31", "03-20", "05-01", "06-12", "07-31", "09-18", "11-07", "12-18"],
    "2025": ["01-29", "03-19", "05-07", "06-18", "07-30", "09-17", "10-29", "12-10"],
    "2026": ["01-28", "03-18", "04-29", "06-17", "07-29"],
}
FOMC_SEARCH = {"2022-12-14", "2023-02-01", "2024-01-31"} | {
    f"2025-{d}" for d in FOMC["2025"]} | {f"2026-{d}" for d in FOMC["2026"]}

CPI = {  # release day of the CPI news release
    "2020": ["09-11", "10-13", "11-12", "12-10"],
    "2021": ["01-13", "02-10", "03-10", "04-13", "05-12", "06-10", "07-13", "08-11", "09-14",
             "10-13", "11-10", "12-10"],
    "2022": ["01-12", "02-10", "03-10", "04-12", "05-11", "06-10", "07-13", "08-10", "09-13",
             "10-13", "11-10", "12-13"],
    "2023": ["01-12", "02-14", "03-14", "04-12", "05-10", "06-13", "07-12", "08-10", "09-13",
             "10-12", "11-14", "12-12"],
    "2024": ["01-11", "02-13", "03-12", "04-10", "05-15", "06-12", "07-11", "08-14", "09-11",
             "10-10", "11-13", "12-11"],
    # 2025: October CPI was cancelled (funding lapse); September CPI moved to 10-24.
    "2025": ["01-15", "02-12", "03-12", "04-10", "05-13", "06-11", "07-15", "08-12", "09-11",
             "10-24", "12-18"],
    "2026": ["01-13", "02-13", "03-11", "04-10", "05-12", "06-10", "07-14", "08-12"],
}
CPI_SEARCH = {"2024-01-11", "2024-02-13", "2024-03-12", "2024-12-11", "2026-02-13", "2026-03-11",
              "2026-04-10", "2026-05-12", "2026-06-10", "2026-07-14", "2026-08-12"}


def build_events() -> pd.DataFrame:
    rows = []
    for kind, table, confirmed, t_et in (("FOMC", FOMC, FOMC_SEARCH, "14:00"),
                                         ("CPI", CPI, CPI_SEARCH, "08:30")):
        for y, days in table.items():
            for d in days:
                date = f"{y}-{d}"
                rows.append({"date": date, "event": kind, "time_et": t_et,
                             "status": "search" if date in confirmed else "verify"})
    ev = pd.DataFrame(rows).sort_values(["date", "event"])
    assert ev.date.is_unique or ev.duplicated(["date", "event"]).sum() == 0
    return ev


def build_calendar() -> pd.DataFrame:
    import exchange_calendars as xc  # only needed to rebuild the CSV

    cal = xc.get_calendar("XNYS", start="2020-08-01", end="2026-10-31")
    s = cal.schedule[["open", "close"]].copy()
    out = pd.DataFrame({"date": s.index.strftime("%Y-%m-%d"),
                        "open_utc": s.open.dt.strftime("%Y-%m-%d %H:%M:%S+00:00"),
                        "close_utc": s.close.dt.strftime("%Y-%m-%d %H:%M:%S+00:00")})
    out["early_close"] = (s.close - s.open).dt.total_seconds().to_numpy() < 6.5 * 3600
    # self-check: the open is 09:30 New York time on every session (DST handled by tz rules)
    ny = s.open.dt.tz_convert("America/New_York")
    assert ((ny.dt.hour == 9) & (ny.dt.minute == 30)).all()
    return out


if __name__ == "__main__":
    build_events().to_csv(HERE / "events_us.csv", index=False)
    try:
        build_calendar().to_csv(HERE / "calendar_xnys.csv", index=False)
    except ImportError:
        print("exchange_calendars not installed: calendar_xnys.csv left unchanged")
    print("ok")
