"""Mechanics tests for 12_basura (corrections R14 and R10 of the v0.3 review).

No market data (constitution II): the tests use the committed results JSON and trials log, copied to a temporary
directory, and small synthetic series.
Run: python3 -m pytest -q docs/daytrade/research/12_basura/test_basura12.py
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common12 as cm  # noqa: E402
import prereg as pr  # noqa: E402

RESULT_FILES = ("t1_fibonacci.json", "t2_figuras.json", "t3_velas_canales.json", "t4_bollinger.json",
                "t5_un_minuto.json", "t6_transversal.json", "t7_bots.json")


def _lines(path: Path) -> int:
    return len(path.read_text(encoding="utf-8").splitlines())


def test_s0_adds_no_line_to_the_committed_log(tmp_path, monkeypatch):
    """R14: the committed log must be a fixed point of s0_resumen.py (two runs, 0 new lines each)."""
    import s0_resumen
    log_copy = tmp_path / "ta_minorista.jsonl"
    shutil.copy(pr.LOG_PATH, log_copy)
    res = tmp_path / "results"
    res.mkdir()
    for name in RESULT_FILES:
        shutil.copy(cm.RESULTS / name, res / name)
    monkeypatch.setattr(pr, "LOG_PATH", log_copy)
    monkeypatch.setattr(cm, "RESULTS", res)
    before = _lines(log_copy)
    s0_resumen.main()
    after_first = _lines(log_copy)
    s0_resumen.main()
    after_second = _lines(log_copy)
    assert (after_first - before, after_second - after_first) == (0, 0)


def test_strip_note_ignores_only_the_note():
    import s0_resumen
    a = {"p_primario": 0.5, "holm_area_ta_minorista": 1.0, "nota": "x"}
    assert s0_resumen.strip_note(a) == {"p_primario": 0.5, "holm_area_ta_minorista": 1.0}
    assert "nota" in a


def _hourly(n: int, start: str = "2024-01-01") -> pd.DataFrame:
    idx = pd.date_range(start, periods=n, freq="1h", tz="UTC").as_unit("ms")
    c = 100 + np.sin(np.arange(n) / 5.0)
    return pd.DataFrame({"open": c, "high": c + 0.5, "low": c - 0.5, "close": c}, index=idx)


def test_t4_funding_filter_uses_the_funding_in_force():
    """R10: with the funding index in ms and the 1 h closes in us, the last funding of the sample was used for every
    bar (look-ahead). The value in force must change with time and follow the sign of each settlement."""
    import t4_bollinger as t4
    d1 = _hourly(24 * 6)
    d4 = d1.resample("4h").agg({"open": "first", "high": "max", "low": "min", "close": "last"})
    d4.index = d4.index.as_unit("ms")
    fidx = pd.date_range("2024-01-01", periods=18, freq="8h", tz="UTC").as_unit("ms")
    rate = np.where(np.arange(18) % 2 == 0, 1e-4, -1e-4)
    fund = pd.Series(rate, index=fidx)
    x = t4.mr_indicators(d1, d4, fund)
    fl = x["fund_last"]
    close1 = d1.index + pd.Timedelta(hours=1)
    expected = fund.reindex(close1, method="ffill").to_numpy()
    assert np.allclose(fl, expected)
    assert (fl < 0).any() and (fl > 0).any()


def test_t4_same_answer_in_every_time_unit():
    import t4_bollinger as t4
    d1 = _hourly(24 * 6)
    d4 = d1.resample("4h").agg({"open": "first", "high": "max", "low": "min", "close": "last"})
    fidx = pd.date_range("2024-01-01", periods=18, freq="8h", tz="UTC")
    fund = pd.Series(np.linspace(-2e-4, 2e-4, 18), index=fidx)
    ref = t4.mr_indicators(d1.set_axis(d1.index.as_unit("ns")), d4.set_axis(d4.index.as_unit("ns")),
                           fund.set_axis(fund.index.as_unit("ns")))["fund_last"]
    for u1 in ("ms", "us"):
        for uf in ("s", "ms", "us"):
            got = t4.mr_indicators(d1.set_axis(d1.index.as_unit(u1)), d4.set_axis(d4.index.as_unit(u1)),
                                   fund.set_axis(fund.index.as_unit(uf)))["fund_last"]
            assert np.allclose(got, ref, equal_nan=True), (u1, uf)
