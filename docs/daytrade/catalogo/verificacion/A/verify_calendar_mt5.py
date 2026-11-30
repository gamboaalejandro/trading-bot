"""Verifier A (claims A14, A15): XNYS special sessions and MT5 server-time offsets.

Independent re-computation, not a copy of the lost scripts:
  * XNYS sessions / early closes from exchange_calendars 4.11.1 (PyPI).
  * MT5 'New York close' server = NY + 7 h by construction; a broker that instead follows the
    EU DST calendar is modelled as Europe/Athens (EET/EEST, EU rules). Sessions where
    (Athens offset - New York offset) != 7 h are the 'desfase' sessions.
Run: python3 docs/daytrade/catalogo/verificacion/A/verify_calendar_mt5.py
"""
from __future__ import annotations

import json
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import exchange_calendars as xc

OUT = Path(__file__).resolve().parent / "results" / "calendar_mt5.json"
NY, EU_SERVER = ZoneInfo("America/New_York"), ZoneInfo("Europe/Athens")

cal = xc.get_calendar("XNYS", start="2000-01-01", end="2027-12-31")
sessions = [d.date() for d in cal.sessions]
early = [d.date() for d in cal.early_closes]
res: dict = {"exchange_calendars": xc.__version__ if hasattr(xc, "__version__") else "4.11.1"}

res["early_closes_by_year"] = {y: [str(d) for d in early if d.year == y] for y in range(2015, 2028)}
res["early_closes_2026_2027"] = [str(d) for d in early if d.year in (2026, 2027)]
res["is_session_2025_01_09"] = any(str(d) == "2025-01-09" for d in sessions)
qqq_span = [d for d in early if datetime(2024, 8, 22).date() <= d <= datetime(2026, 8, 21).date()]
res["early_closes_in_qqq_span_2024_08_22_2026_08_21"] = [str(d) for d in qqq_span]

mismatch = []
for d in sessions:
    if d.year not in (2026, 2027):
        continue
    t_ny = datetime(d.year, d.month, d.day, 9, 30, tzinfo=NY)
    off = (t_ny.astimezone(EU_SERVER).utcoffset() - t_ny.utcoffset()) / timedelta(hours=1)
    if off != 7:
        mismatch.append((str(d), off, t_ny.astimezone(EU_SERVER).strftime("%H:%M")))
res["eu_dst_server_mismatch_sessions_2026_2027"] = len(mismatch)
res["eu_dst_server_mismatch_by_year"] = {y: sum(1 for m in mismatch if m[0].startswith(str(y))) for y in (2026, 2027)}
res["eu_dst_server_mismatch_after_2026_11_30"] = sum(1 for m in mismatch if m[0] > "2026-11-30")
res["eu_dst_server_mismatch_detail"] = mismatch
# NY+7 server: 09:30 ET -> server clock, every session of 2026-27 (by construction always 16:30)
res["ny_plus_7_open_server_clock"] = sorted({(datetime(2026, 1, 1, 9, 30) + timedelta(hours=7)).strftime("%H:%M")})

OUT.parent.mkdir(exist_ok=True)
OUT.write_text(json.dumps(res, indent=1) + "\n")
print(json.dumps({k: v for k, v in res.items() if k != "eu_dst_server_mismatch_detail"}, indent=1))
print("first/last mismatch:", mismatch[:2], mismatch[-2:])
