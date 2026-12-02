"""The [CÁLCULO] figures of GATE_INTRADIA.md and DE_LA_MESA_AL_MOTOR.md come from aritmetica_daytrade.py.

If a figure changes (new inputs, or the trials log grows), the documents must change in the same commit.
"""
from __future__ import annotations

import importlib.util
import json
import math
import sys
from pathlib import Path

import pytest
import yaml

REPO = Path(__file__).resolve().parents[2]
CATALOGO = REPO / "docs" / "daytrade" / "catalogo"
GATE = (CATALOGO / "GATE_INTRADIA.md").read_text(encoding="utf-8")
MESA = (CATALOGO / "DE_LA_MESA_AL_MOTOR.md").read_text(encoding="utf-8")


def _load():
    spec = importlib.util.spec_from_file_location("aritmetica_daytrade", Path(__file__).with_name("aritmetica_daytrade.py"))
    module = importlib.util.module_from_spec(spec)
    sys.modules["aritmetica_daytrade"] = module
    spec.loader.exec_module(module)
    return module


ar = _load()


@pytest.fixture(scope="module")
def out():
    return ar.compute()


def _n(x: float) -> str:
    """Integer with a space as thousands separator, as written in the documents."""
    return f"{round(x):,}".replace(",", " ")


def test_obrien_fleming_boundaries(out):
    assert out["obf"]["c1"] == pytest.approx(2.797, abs=0.002)
    assert out["obf"]["c2"] == pytest.approx(1.977, abs=0.002)
    assert out["obf_k"][2]["c1"] == pytest.approx(3.183, abs=0.002)
    assert out["obf_k"][2]["c2"] == pytest.approx(2.250, abs=0.002)
    assert out["obf_k"][3]["c1"] == pytest.approx(3.394, abs=0.002)
    assert out["obf_k"][3]["c2"] == pytest.approx(2.400, abs=0.002)
    for text in ("z ≥ 2.797", "z ≥ 1.977", "z ≥ 3.183", "z ≥ 2.250", "z ≥ 3.394", "z ≥ 2.400"):
        assert text in GATE


def test_boundaries_keep_the_type_one_error(out):
    c1, c2 = out["obf"]["c1"], out["obf"]["c2"]
    assert ar.gs_power(0.0, c1, c2) == pytest.approx(0.025, abs=2e-4)


def test_minimum_n_table_is_quoted_in_the_gate(out):
    for key, r in out["candidates"].items():
        row = (f"| {key} | {r['unit']} | {r['sharpe']:.4f} | {_n(r['n_look1'])} | {r['years_look1']:.1f} | "
               f"{_n(r['n_max'])} | {r['years_max']:.1f} |")
        assert row in GATE, f"GATE_INTRADIA.md §7 no cita la fila calculada: {row}"


def test_two_combinations_at_once_are_quoted(out):
    for key, n in out["obf_k"][2]["n_max"].items():
        years = n / next(c.per_year for c in ar.CANDIDATES if c.key == key)
        assert f"{_n(n)}" in GATE and f"≈{years:.1f} años" in GATE, (key, n, years)


def test_demo_power_range_is_quoted(out):
    powers = [100 * r["power_at_4_weeks"] for r in out["candidates"].values()]
    text = f"{min(powers):.1f}-{max(powers):.1f} %"
    assert text in GATE and text in MESA


def test_inputs_match_the_registered_trials():
    p1 = json.loads((REPO / "docs/daytrade/research/11_cripto_pendientes/results/p1_c13_c4b.json")
                    .read_text(encoding="utf-8"))
    arith = json.loads((CATALOGO / "results" / "arith_post_verificacion.json").read_text(encoding="utf-8"))
    cand = {c.key: c for c in ar.CANDIDATES}
    c13 = p1["C13"]["C13_mixed"]["per_session"]["net_bp"]
    c4b = p1["C4b"]["C4b_mixed"]["per_session"]["R_net"]
    assert cand["C13"].mean == pytest.approx(c13["mean"], abs=1e-5)
    assert cand["C13"].sd == pytest.approx(c13["sd"], abs=1e-5)
    assert cand["C4b"].mean == pytest.approx(c4b["mean"], abs=1e-5)
    assert cand["C4b"].sd == pytest.approx(c4b["sd"], abs=1e-5)
    assert cand["C11"].mean == pytest.approx(arith["US100 CFD ORB-15 BRK gap (2013-23)"]["net_R_0.64pb"], abs=1e-4)
    assert cand["C2"].mean == pytest.approx(arith["SPY ORB-5 BRK gap (2001-26)"]["net_R_0.64pb"], abs=1e-4)
    assert cand["C12"].mean == pytest.approx(arith["SPY ORB-5 DIR gap (2001-26)"]["net_R_0.64pb"], abs=1e-3)
    # The P4 ceilings of the catalog imply the dispersions used here.
    for key, label in (("C11", "US100 CFD ORB-15 BRK gap (2013-23)"), ("C2", "SPY ORB-5 BRK gap (2001-26)"),
                       ("C12", "SPY ORB-5 DIR gap (2001-26)")):
        cap = 100 * 0.25 * 0.5 * arith[label]["net_R_0.64pb"] / cand[key].sd ** 2
        assert cap == pytest.approx(arith[label]["P4_risk_pct_at_mean_net_0.64pb"], abs=0.003), key


def test_template_kelly_inputs_match_the_trial_results():
    p1 = json.loads((REPO / "docs/daytrade/research/11_cripto_pendientes/results/p1_c13_c4b.json")
                    .read_text(encoding="utf-8"))
    for stem, key in (("binance_futures_eth_m1_catstop", "C13"), ("binance_futures_eth_orbdir_maker", "C4b")):
        doc = yaml.safe_load((CATALOGO / "ejemplos" / f"{stem}.yaml").read_text(encoding="utf-8"))
        kp = doc["sizing"]["kelly_p4"]
        ref = p1[key][f"{key}_mixed"]["per_trade"]["R_net"]
        assert kp["edge_net_mean"] == pytest.approx(ref["mean"], abs=5e-5)
        assert kp["edge_net_sd"] == pytest.approx(ref["sd"], abs=5e-5)
        assert kp["edge_net_ci95_low"] == pytest.approx(ref["lo"], abs=5e-5)
        assert kp["edge_net_ci95_high"] == pytest.approx(ref["hi"], abs=5e-5)
        assert kp["n"] == ref["n"]


def test_level_a_is_out_of_reach_for_the_measured_edges(out):
    """The conclusion of GATE_INTRADIA.md §6.4 holds while SR0 stays above the candidates' Sharpe."""
    sr0 = out["log"]["sr0_emp"]
    for key in ("C11", "C13"):
        assert out["candidates"][key]["sharpe"] < out["log"]["sr0_null"] < sr0
        assert math.isinf(out["candidates"][key]["dsr_n_needed"])


def test_dsr_figures_are_quoted_for_the_current_log(out):
    log = out["log"]
    if f"N = {log['n_log']}" not in GATE:
        pytest.skip(f"El log tiene hoy N = {log['n_log']}: vuelve a correr aritmetica_daytrade.py y actualiza "
                    "GATE_INTRADIA.md §6.4 en el mismo commit")
    for text in (f"{log['sr0_emp']:.4f}", f"{log['sr0_null']:.4f}", f"{log['z_max']:.3f}",
                 f"t ≥ {log['z_max'] + 1.6449:.2f}"):
        assert text in GATE, text
    c11, c13 = out["candidates"]["C11"], out["candidates"]["C13"]
    assert f"{_n(round(c11['dsr_own_n_needed'], -1))} operaciones de C11 (≈{c11['dsr_own_years_needed']:.0f} años)" in GATE
    assert f"{_n(round(c13['dsr_own_n_needed'], -1))} sesiones de C13" in GATE
    assert f"(≈{c13['dsr_own_years_needed']:.0f} años)" in GATE


def test_fill_rate_arithmetic_is_quoted(out):
    f = out["fill"]
    assert f"{f['wilson_low_20_of_20']:.3f}" in MESA
    assert f"{f['sessions_p098_floor090']} sesiones" in MESA
    assert f["power_20_p098_floor090"] < 0.01


def test_demo_durations_and_minimum_capital_are_quoted(out):
    d = out["demo"]
    assert f"≈{d['c11_trades_in_4_weeks']:.1f} operaciones en 4 semanas" in MESA
    assert f"≈{d['weeks_for_20_c11_fills']:.1f} semanas" in MESA
    assert f"≈{round(d['weeks_for_fill_check_c13'])} semanas" in MESA
    assert f"Binance: ≈{d['weeks_for_20_c13_sessions']:.1f} semanas" in MESA
    assert f"{_n(round(d['c13_min_capital_usdt'], -1))} USDT" in MESA
    assert f"unos {_n(d['c11_min_capital_usd_001_lot'])} USD" in MESA
    assert f"unos {_n(round(d['c11_min_capital_usd_01_lot'], -1))} USD" in MESA


def test_retirement_table_is_quoted(out):
    r11, r13 = out["retirement"]["C11"], out["retirement"]["C13R"]
    row11 = (f"| C11 | {r11['floor']:.3f} R | {r11['months_per_block']:.1f} | "
             f"{100 * r11['p_trigger_if_edge_true']:.0f} % | {100 * r11['p_trigger_if_edge_zero']:.0f} % | "
             f"{100 * r11['p_trigger_5_blocks_if_zero']:.0f} % | "
             f"{100 * r11['p_trigger_5_blocks_if_true']:.0f} % |").replace("-", "−")
    row13 = (f"| C13 (en R por operación) | {r13['floor']:.3f} R | {r13['months_per_block']:.1f} | "
             f"{100 * r13['p_trigger_if_edge_true']:.0f} % | {100 * r13['p_trigger_if_edge_zero']:.0f} % | "
             f"{100 * r13['p_trigger_5_blocks_if_zero']:.0f} % | "
             f"{100 * r13['p_trigger_5_blocks_if_true']:.0f} % |").replace("-", "−")
    assert row11 in MESA, row11
    assert row13 in MESA, row13


def test_template_retirement_floors_match_the_arithmetic(out):
    for stem, key in (("mt5_us100_orb15_brk_gap", "C11"), ("binance_futures_eth_m1_catstop", "C13R")):
        doc = yaml.safe_load((CATALOGO / "ejemplos" / f"{stem}.yaml").read_text(encoding="utf-8"))
        assert doc["retirement"]["block_floor_r"] == pytest.approx(out["retirement"][key]["floor"], abs=0.001)


def test_first_looks_with_two_combinations_are_quoted(out):
    years = out["obf_k"][2]["years_look1"]
    for key in ("C11", "C13"):
        text = f"≈{years[key]:.1f}"
        assert text in GATE and text in MESA, (key, text)
