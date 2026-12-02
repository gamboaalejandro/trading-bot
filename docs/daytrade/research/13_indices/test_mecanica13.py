"""Mechanics tests for 13_indices with small deterministic fixtures (constitution II: fixtures only in tests).

Run: python3 -m pytest -q docs/daytrade/research/13_indices/test_mecanica13.py
They check the arithmetic of the strategy code (positions, costs, placebo, statistics), never market results.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common13 as cm  # noqa: E402
import h29_h31_ensayos as hx  # noqa: E402


def fake_grid(nd: int, path_fn, vol: float = 100.0) -> dict:
    """nd full sessions of 390 one-minute bars; close(d, m) = path_fn(d, m); open = previous close."""
    c = np.array([[path_fn(d, m) for m in range(390)] for d in range(nd)], dtype=float)
    o = np.c_[c[:, :1], c[:, :-1]]
    h, low = np.fmax(o, c) + 0.01, np.fmin(o, c) - 0.01
    v = np.full_like(c, vol)
    dates = pd.bdate_range("2021-01-04", periods=nd)
    return {"g": {"o": o, "h": h, "l": low, "c": c, "v": v}, "nd": nd, "dates": dates,
            "full_day": np.ones(nd, bool), "cidx": np.full(nd, 390), "consec": np.r_[False, np.ones(nd - 1, bool)],
            "coverage": np.ones(nd), "E": np.full(nd, 385)}


def test_ffill_rows():
    a = np.array([[np.nan, 1.0, np.nan, 3.0, np.nan], [2.0, np.nan, np.nan, np.nan, 5.0]])
    out = hx._ffill_rows(a)
    assert np.isnan(out[0, 0])
    assert out[0].tolist()[1:] == [1.0, 1.0, 3.0, 3.0]
    assert out[1].tolist() == [2.0, 2.0, 2.0, 2.0, 5.0]


def test_gao_sign_and_return():
    # day 1 rises from the previous close to 10:00 and keeps rising in the last half hour
    b = fake_grid(2, lambda d, m: 100.0 + d * 1.0 + (0.01 * m if d == 1 else 0.0))
    r = hx.gao(b, "1m")
    assert not r["ok"][0] and r["ok"][1]
    assert r["P"][1, 0] == 1.0
    expected = (b["g"]["c"][1, 389] / b["g"]["o"][1, 360] - 1) * 1e4
    assert abs(r["gross"][1] - expected) < 1e-9
    assert r["turnover"][1] == 2.0


def test_vwap_trend_long_all_day_on_rising_path():
    b = fake_grid(1, lambda d, m: 100.0 + 0.01 * m)
    r = hx.vwap_trend(b)
    assert r["ok"][0]
    P = r["P"][0]
    # the 09:30 bar closes exactly at its VWAP in this fixture (a tie): no position until the next close
    assert P[0] == 0.0 and (P[1:] == 1.0).all()   # then always above the VWAP on a monotone rise
    assert r["turnover"][0] == 2.0                # one entry and one exit at 15:59
    o = b["g"]["o"][0]
    expected = sum((o[k + 1] / o[k] - 1) for k in range(2, 389)) * 1e4
    assert abs(r["gross"][0] - expected) < 1e-9
    assert r["flips"][0] == 0


def test_vwap_trend_flip_counts_two_sides():
    # up for 100 minutes, then down: the position flips from +1 to -1 once
    b = fake_grid(1, lambda d, m: 100.0 + (0.02 * m if m < 100 else 2.0 - 0.02 * (m - 100)))
    r = hx.vwap_trend(b)
    assert r["flips"][0] == 1
    assert r["turnover"][0] == 2.0 + 2.0 * r["flips"][0]   # entry + exit + 2 sides per reversal


def test_noise_area_breakout_goes_long():
    # 20 quiet days, then a day that trends up strongly from the open
    def path(d, m):
        if d < 20:
            return 100.0 + 0.05 * np.sin(m / 10.0)
        return 100.0 + 0.02 * m
    b = fake_grid(21, path)
    r = hx.noise_area(b, "1m")
    assert r["ok"][20]
    assert (r["P"][20] == 1.0).all()
    assert r["turnover"][20] == 2.0
    assert r["gross"][20] > 0


def test_perm_placebo_detects_informative_signal():
    rng = np.random.default_rng(1)
    R = rng.normal(0, 1, (400, 1))
    P = np.sign(R)                                # perfect foresight: the placebo must never reach it
    out = cm.perm_placebo(P, R, n_perm=200, seed=3)
    assert out["p"] <= 1 / 201 + 1e-4
    P2 = rng.choice([-1.0, 1.0], (400, 1))        # uninformative signal
    out2 = cm.perm_placebo(P2, R, n_perm=200, seed=3)
    assert out2["p"] > 0.01


def test_net_block_costs_per_side():
    gross = np.array([10.0, -5.0])
    turnover = np.array([2.0, 4.0])
    nets = cm.net_block(gross, turnover, np.array([500.0, 500.0]), etf=True)
    assert np.allclose(nets["neto_0.64pb"], gross - turnover * 0.32)
    assert np.allclose(nets["neto_2.0pb"], gross - turnover * 1.0)
    assert np.allclose(nets["neto_0.01usd_accion_lado"], gross - turnover * 0.2)


def test_holm_and_wilson():
    h = cm.holm({"a": 0.01, "b": 0.04, "c": 0.03})
    assert h == {"a": 0.03, "c": 0.06, "b": 0.06}
    w = cm.wilson(50, 100)
    assert w["lo"] < 0.5 < w["hi"]


def test_cluster_summ_groups_by_session():
    vals = np.array([1.0, 1.0, -1.0, -1.0, 1.0, 1.0])
    groups = np.array([0, 0, 1, 1, 2, 2])
    s = cm.cluster_summ(vals, groups, n_boot=500)
    assert s["sesiones"] == 3 and s["n"] == 6
    assert abs(s["mean"] - 1 / 3) < 1e-4


def fake_grid15(nd: int, path_fn) -> dict:
    """nd full sessions of 26 fifteen-minute bars (09:30 ... 15:45)."""
    c = np.array([[path_fn(d, k) for k in range(26)] for d in range(nd)], dtype=float)
    o = np.c_[c[:, :1], c[:, :-1]]
    return {"g15": {"o": o, "h": np.fmax(o, c) + 0.01, "l": np.fmin(o, c) - 0.01, "c": c}, "nd": nd,
            "dates": pd.bdate_range("2021-01-04", periods=nd), "full_day": np.ones(nd, bool),
            "cidx": np.full(nd, 390), "nbars": np.full(nd, 26), "consec": np.r_[False, np.ones(nd - 1, bool)]}


def test_gao_15m_uses_10am_and_last_half_hour():
    b = fake_grid15(2, lambda d, k: 100.0 if d == 0 else 99.5 - 0.1 * k)
    r = hx.gao(b, "15m")
    assert r["ok"][1] and r["P"][1, 0] == -1.0      # 10:00 below the previous close -> short
    expected = -(b["g15"]["c"][1, 25] / b["g15"]["o"][1, 24] - 1) * 1e4
    assert abs(r["gross"][1] - expected) < 1e-9 and r["gross"][1] > 0


def test_noise_area_15m_breakdown_goes_short():
    b = fake_grid15(21, lambda d, k: 100.0 + (0.05 * np.sin(k) if d < 20 else -0.2 * k))
    r = hx.noise_area(b, "15m")
    assert r["ok"][20] and (r["P"][20] == -1.0).all() and r["gross"][20] > 0


def test_level_fade_idx_matches_verifier_function():
    b = fake_grid(30, lambda d, m: 100.0 + 0.5 * np.sin(m / 40.0 + d))
    b["o0"] = b["g"]["o"][:, 0]
    b["atr_prev"] = np.full(30, 1.0)
    level = b["o0"] + 0.3
    f, i = hx.level_fade_idx(b, level, +1)
    ref = cm.vos.level_fade(b, level, +1)
    assert len(f) == len(ref) > 0 and np.allclose(f, ref)
    assert (np.diff(i) > 0).all()


def test_pivot_levels_pick_nearest_above_and_below_the_open():
    b = {"h1": np.array([110.0]), "l1": np.array([90.0]), "prev_cl": np.array([100.0]), "o0": np.array([101.0])}
    res, sup = hx.pivot_levels(b)                    # P 100, R1 110, S1 90, R2 120, S2 80
    assert res[0] == 110.0 and sup[0] == 100.0
    h3, l3 = hx.camarilla_levels(b)
    assert abs(h3[0] - 105.5) < 1e-12 and abs(l3[0] - 94.5) < 1e-12
