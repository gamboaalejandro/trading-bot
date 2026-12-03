"""Mechanics tests for the funding of 11_cripto_pendientes (correction R09 of the v0.3 review).

Small deterministic fixtures only (constitution II); no market data.
Run: python3 -m pytest -q docs/daytrade/research/11_cripto_pendientes/test_funding11.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common11 as cm  # noqa: E402


def _funding(unit: str) -> pd.Series:
    """Three days of settlements at 00/08/16 UTC, rate = 1e-4 * (k + 1), index in the given time unit."""
    idx = pd.date_range("2024-01-01", periods=9, freq="8h", tz="UTC").as_unit(unit)
    return pd.Series(1e-4 * (np.arange(9) + 1), index=idx)


def test_crosses_the_16_utc_settlement_with_mixed_units():
    """Funding index in ms (pandas 3 load_funding) and session times in us (NYSE calendar): not 0."""
    fund = _funding("ms")
    a = pd.DatetimeIndex(["2024-01-01 14:30", "2024-01-02 15:30"], tz="UTC").as_unit("us")
    b = pd.DatetimeIndex(["2024-01-01 21:00", "2024-01-02 20:00"], tz="UTC").as_unit("us")
    out = cm.funding_between(None, fund, a, b)
    # 2024-01-01 16:00 is the 3rd settlement (3e-4); 2024-01-02 16:00 is the 6th (6e-4)
    assert np.allclose(out, [3e-4, 6e-4])


def test_same_answer_in_every_unit_combination():
    a = pd.DatetimeIndex(["2024-01-01 07:00", "2024-01-01 15:00"], tz="UTC")
    b = pd.DatetimeIndex(["2024-01-02 01:00", "2024-01-01 17:00"], tz="UTC")
    ref = cm.funding_between(None, _funding("ns"), a.as_unit("ns"), b.as_unit("ns"))
    assert np.allclose(ref, [2e-4 + 3e-4 + 4e-4, 3e-4])
    for fu in ("s", "ms", "us", "ns"):
        for tu in ("s", "ms", "us", "ns"):
            got = cm.funding_between(None, _funding(fu), a.as_unit(tu), b.as_unit(tu))
            assert np.allclose(got, ref), (fu, tu)


def test_settlements_at_the_edges_are_not_counted():
    """a < t < b: a position opened or closed exactly at a settlement does not pay it (09 rule)."""
    a = pd.DatetimeIndex(["2024-01-01 08:00"], tz="UTC").as_unit("us")
    b = pd.DatetimeIndex(["2024-01-01 16:00"], tz="UTC").as_unit("us")
    assert np.allclose(cm.funding_between(None, _funding("ms"), a, b), [0.0])


def test_only_00_08_16_settlements_count():
    idx = pd.DatetimeIndex(["2024-01-01 08:00", "2024-01-01 12:00", "2024-01-01 16:00"], tz="UTC").as_unit("ms")
    fund = pd.Series([1.0, 100.0, 2.0], index=idx)
    a = pd.DatetimeIndex(["2024-01-01 07:00"], tz="UTC").as_unit("us")
    b = pd.DatetimeIndex(["2024-01-01 17:00"], tz="UTC").as_unit("us")
    assert np.allclose(cm.funding_between(None, fund, a, b), [3.0])


def test_import_c_momentum_uses_the_unit_safe_function():
    mod = cm.import_c_momentum()
    assert mod.funding_between is cm.funding_between
