"""Tests of docs/daytrade/catalogo/validar_combinaciones.py (gaps H19 and H20 of CRITICA_v02.md).

- The six example combinations pass, with jsonschema and with the manual fallback.
- Invalid templates fail: a garbage piece, risk above config/daytrade_risk.yml, incoherent costs, prose where a type
  goes, and the other rules the validator enforces.
- The validator reads its levels and limits from niveles.yml and the config files (changing them changes the
  verdict), never from constants.
- The level tables of CATALOGO_ESTRATEGIAS.md match niveles.yml, level by level and in the same order. The catalog
  editor keeps both in sync: a level changed in one place only makes this test fail and say where.
"""
from __future__ import annotations

import copy
import importlib.util
import re
import sys
from pathlib import Path

import pytest
import yaml

REPO = Path(__file__).resolve().parents[2]
CATALOGO_DIR = REPO / "docs" / "daytrade" / "catalogo"
CATALOG_MD = REPO / "docs" / "daytrade" / "CATALOGO_ESTRATEGIAS.md"
EXAMPLES = sorted((CATALOGO_DIR / "ejemplos").glob("*.yaml"))


def _load_validator():
    spec = importlib.util.spec_from_file_location("validar_combinaciones", CATALOGO_DIR / "validar_combinaciones.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules["validar_combinaciones"] = module
    spec.loader.exec_module(module)
    return module


vc = _load_validator()


@pytest.fixture(scope="module")
def ctx():
    return vc.load_context(read_trials=False)


def _example(name: str) -> dict:
    return yaml.safe_load((CATALOGO_DIR / "ejemplos" / f"{name}.yaml").read_text(encoding="utf-8"))


C11, C2, C12 = "mt5_us100_orb15_brk_gap", "mt5_us100_orb5_brk_gap", "mt5_us100_orb5_dir_gap"
C13, C4B, C6 = "binance_futures_eth_m1_catstop", "binance_futures_eth_orbdir_maker", "binance_spot_t3_trend"


def _errors(doc: dict, stem: str, ctx, manual: bool = False) -> list[str]:
    return vc.validate_document(doc, stem, ctx, force_manual=manual).errors


def _has(errors: list[str], *needles: str) -> bool:
    return any(all(n in e for n in needles) for e in errors)


# --------------------------------------------------------------------------- the six examples pass
def test_there_are_six_examples():
    assert len(EXAMPLES) == 6


@pytest.mark.parametrize("path", EXAMPLES, ids=lambda p: p.stem)
def test_example_is_valid(path, ctx):
    res = vc.validate_file(path, ctx)
    assert res.errors == [], res.errors


@pytest.mark.parametrize("path", EXAMPLES, ids=lambda p: p.stem)
def test_example_is_valid_with_manual_fallback(path, ctx):
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert _errors(doc, path.stem, ctx, manual=True) == []


def test_cli_exit_code_is_zero_for_the_examples(capsys):
    assert vc.main([]) == 0
    out = capsys.readouterr().out
    assert "6/6 combinaciones válidas" in out


def test_examples_declare_they_are_preregistration_documents():
    for path in EXAMPLES:
        doc = yaml.safe_load(path.read_text(encoding="utf-8"))
        assert doc["schema_version"] == "2.0"
        if doc["horizon"] == "intraday":
            assert doc["executable_by"] == {"spec": "006", "status": "not_built"}
        assert "DOCUMENTO DE PREREGISTRO" in path.read_text(encoding="utf-8") or doc["platform"] == "binance_spot"


# --------------------------------------------------------------------------- invalid templates fail
def test_garbage_setup_variant_fails(ctx):
    doc = _example(C4B)
    doc["setup"]["variant"] = "E3-BRK-LIMIT-LEVEL"
    doc["setup"]["signal"] = {"range_breakout": {"range_minutes": 15, "require_complete_bars": True,
                                                 "oco": "emulated_cancel_other"}}
    doc["setup"]["entry"]["price"] = "range_extreme"
    errors = _errors(doc, C4B, ctx)
    assert _has(errors, "E3", "basura"), errors


def test_garbage_day_type_fails(ctx):
    doc = _example(C13)
    doc["day_types"].insert(0, {"ref": "B7", "action": "trade", "when": {"gap_atr": {
        "threshold_atr": 0.25, "comparison": "abs_ge", "atr": "atr14_utc_daily_wilder",
        "open_price": "nyse_open_bar_open_15m", "prev_close": "nyse_prev_close_bar_close_15m"}}})
    assert _has(_errors(doc, C13, ctx), "B7", "basura")


def test_garbage_piece_is_only_a_warning_in_shadow_mode(ctx):
    doc = _example(C4B)
    doc["shadow"] = True
    doc["setup"]["variant"] = "E3-BRK-LIMIT-LEVEL"
    doc["setup"]["signal"] = {"range_breakout": {"range_minutes": 15, "require_complete_bars": True,
                                                 "oco": "emulated_cancel_other"}}
    doc["setup"]["entry"]["price"] = "range_extreme"
    res = vc.validate_document(doc, C4B, ctx)
    assert not _has(res.errors, "basura")
    assert _has(res.warnings, "basura", "modo sombra")


def test_fixed_target_below_10r_fails(ctx):
    doc = _example(C11)
    doc["exits"]["take_profit_r"] = 3
    errors = _errors(doc, C11, ctx)
    assert _has(errors, "take_profit_r", "basura")


def test_untestable_veto_event_fails(ctx):
    doc = _example(C11)
    doc["news_vetoes"].append({"event": "US_10AM_DATA", "scope": "window", "window_minutes_before": 5,
                               "window_minutes_after": 10, "fail_safe": True})
    assert _has(_errors(doc, C11, ctx), "US_10AM_DATA", "calendario")


def test_crypto_risk_above_config_fails(ctx):
    doc = _example(C13)
    doc["sizing"]["per_trade_risk_pct"] = 0.15
    assert _has(_errors(doc, C13, ctx), "config/daytrade_risk.yml")


def test_us100_risk_above_config_fails(ctx):
    doc = _example(C11)
    doc["sizing"]["per_trade_risk_pct"] = 0.30
    errors = _errors(doc, C11, ctx)
    assert _has(errors, "máximo de US100", "config/daytrade_risk.yml")


def test_leverage_above_config_fails(ctx):
    doc = _example(C13)
    doc["sizing"]["leverage_cap"]["max_effective"] = 2.0
    assert _has(_errors(doc, C13, ctx), "leverage_cap", "config/daytrade_risk.yml")


def test_risk_above_kelly_p4_at_mean_fails(ctx):
    doc = _example(C12)
    doc["sizing"]["per_trade_risk_pct"] = 0.20     # the P4 ceiling at the mean is 0.181 %
    assert _has(_errors(doc, C12, ctx), "techo P4")


def test_kelly_ceiling_that_does_not_match_its_inputs_fails(ctx):
    doc = _example(C11)
    doc["sizing"]["kelly_p4"]["cap_at_mean_pct"] = 0.90
    assert _has(_errors(doc, C11, ctx), "cap_at_mean_pct", "recalculado")


def test_edge_without_kelly_inputs_fails(ctx):
    doc = _example(C11)
    doc["sizing"]["kelly_p4"] = None
    errors = _errors(doc, C11, ctx)
    assert _has(errors, "kelly_p4")


def test_round_trip_that_is_not_the_sum_of_its_parts_fails(ctx):
    doc = _example(C13)
    doc["costs"]["round_trip_bp"] = 7.0          # 2 + 5 + 2 = 9: the slippage would be dropped
    assert _has(_errors(doc, C13, ctx), "round_trip_bp", "H25")


def test_maker_fee_on_a_taker_exit_fails(ctx):
    doc = _example(C13)
    doc["costs"]["exit"]["commission_bp"] = 2.0
    doc["costs"]["round_trip_bp"] = 6.0
    assert _has(_errors(doc, C13, ctx), "costs/exit", "taker")


def test_mixed_scenario_with_a_market_entry_fails(ctx):
    doc = _example(C13)
    doc["setup"]["entry"]["order"] = "market_next_bar_open"
    errors = _errors(doc, C13, ctx)
    assert _has(errors, "escenario mixto")


def test_us100_cost_more_optimistic_than_the_catalog_fails(ctx):
    doc = _example(C11)
    doc["costs"]["entry"]["spread_bp"] = 0.10
    doc["costs"]["exit"]["spread_bp"] = 0.10
    doc["costs"]["round_trip_bp"] = 0.20
    assert _has(_errors(doc, C11, ctx), "más optimista")


def test_cost_at_or_above_breakeven_fails(ctx):
    doc = _example(C2)
    doc["costs"]["entry"]["slippage_bp"] = 0.8
    doc["costs"]["exit"]["slippage_bp"] = 0.8
    doc["costs"]["round_trip_bp"] = 2.24
    errors = _errors(doc, C2, ctx)
    assert _has(errors, "equilibrio")


def test_measured_condition_looser_than_breakeven_fails(ctx):
    doc = _example(C2)
    doc["costs"]["measured_condition"]["max_round_trip_bp"] = 1.5   # break-even CI starts at 0.7 pb
    assert _has(_errors(doc, C2, ctx), "measured_condition", "equilibrio")


@pytest.mark.parametrize("manual", [False, True], ids=["jsonschema", "manual"])
def test_prose_instead_of_a_detector_fails(ctx, manual):
    doc = _example(C11)
    doc["day_types"][3]["when"] = "gap >= 0.25 ATR de D-1"
    assert _has(_errors(doc, C11, ctx, manual=manual), "day_types/3/when")


@pytest.mark.parametrize("manual", [False, True], ids=["jsonschema", "manual"])
def test_prose_instead_of_a_number_fails(ctx, manual):
    doc = _example(C11)
    doc["day_types"][3]["when"]["gap_atr"]["threshold_atr"] = "0.25 ATR"
    assert _has(_errors(doc, C11, ctx, manual=manual), "threshold_atr")


@pytest.mark.parametrize("manual", [False, True], ids=["jsonschema", "manual"])
def test_prose_instead_of_a_stop_kind_fails(ctx, manual):
    doc = _example(C13)
    doc["exits"]["stop"]["kind"] = "stop de catástrofe a 1 ATR"
    assert _has(_errors(doc, C13, ctx, manual=manual), "exits/stop/kind")


@pytest.mark.parametrize("manual", [False, True], ids=["jsonschema", "manual"])
def test_old_free_text_rule_field_is_rejected(ctx, manual):
    doc = _example(C11)
    doc["filters"][0]["rule"] = "Coste estimado / R > 0.10."
    assert _has(_errors(doc, C11, ctx, manual=manual), "filters/0")


def test_two_detectors_in_one_rule_fail(ctx):
    doc = _example(C13)
    doc["day_types"][0]["when"] = {"weekend_utc": {}, "xnys_closed": {}}
    assert _has(_errors(doc, C13, ctx, manual=True), "day_types/0/when")


def test_us100_gap_with_24h_bars_fails_h15(ctx):
    doc = _example(C11)
    doc["day_types"][3]["when"]["gap_atr"]["atr"] = "atr14_utc_daily_wilder"
    assert _has(_errors(doc, C11, ctx), "H15")


def test_detector_that_does_not_belong_to_the_piece_fails(ctx):
    doc = _example(C11)
    doc["day_types"][0]["when"] = {"weekend_utc": {}}
    assert _has(_errors(doc, C11, ctx), "U10", "detector")


def test_unreachable_rule_after_the_catch_all_fails(ctx):
    doc = _example(C13)
    catch_all = doc["day_types"].pop()          # B1 xnys_session -> trade
    doc["day_types"].insert(2, catch_all)
    assert _has(_errors(doc, C13, ctx), "inalcanzable")


def test_missing_fomc_veto_fails(ctx):
    doc = _example(C11)
    doc["news_vetoes"] = []
    errors = _errors(doc, C11, ctx)
    assert _has(errors, "FOMC")


def test_missing_cpi_veto_in_crypto_fails(ctx):
    doc = _example(C13)
    doc["news_vetoes"] = [v for v in doc["news_vetoes"] if v["event"] != "CPI"]
    assert _has(_errors(doc, C13, ctx), "CPI", "F5")


def test_cpi_full_day_veto_is_flagged_as_stricter_than_f5(ctx):
    res = vc.validate_file(CATALOGO_DIR / "ejemplos" / f"{C13}.yaml", ctx)
    assert _has(res.warnings, "CPI", "más estricto que F5", "H20")


def test_missing_weekend_veto_in_futures_fails(ctx):
    doc = _example(C13)
    doc["day_types"] = [d for d in doc["day_types"] if d["ref"] != "B8"]
    assert _has(_errors(doc, C13, ctx), "B8")


def test_late_time_exit_fails(ctx):
    doc = _example(C13)
    doc["exits"]["time_exit"]["at"] = "15:55"      # crypto: 15:45 at the latest
    assert _has(_errors(doc, C13, ctx), "time_exit", "15:45")


def test_entry_in_the_first_minute_fails(ctx):
    doc = _example(C12)
    doc["setup"]["entry_window"]["start"] = "09:30"
    assert _has(_errors(doc, C12, ctx), "09:31")


def test_uncatalogued_variant_fails(ctx):
    doc = _example(C11)
    doc["setup"]["variant"] = "E1-30R"
    assert _has(_errors(doc, C11, ctx), "E1-30R", "no está catalogada")


def test_variant_that_does_not_match_its_definition_fails(ctx):
    doc = _example(C11)
    doc["setup"]["signal"]["range_breakout"]["range_minutes"] = 5
    assert _has(_errors(doc, C11, ctx), "E1-15R", "range_minutes")


def test_filter_threshold_looser_than_config_fails(ctx):
    doc = _example(C11)
    doc["filters"][1]["check"]["spread_max"]["max_round_trip_bp"] = 3.0
    assert _has(_errors(doc, C11, ctx), "F2")


def test_f4_declared_as_a_filter_fails(ctx):
    doc = _example(C11)
    doc["filters"].append({"ref": "F4", "check": {"calendar_valid": {}}, "risk_covered": "Día de FOMC completo."})
    assert _has(_errors(doc, C11, ctx), "F4", "news_vetoes")


def test_retirement_floor_that_does_not_match_fails(ctx):
    doc = _example(C11)
    doc["retirement"]["block_floor_r"] = -0.5
    assert _has(_errors(doc, C11, ctx), "block_floor_r")


def test_preregistered_without_retirement_fails(ctx):
    doc = _example(C11)
    doc["status"] = "preregistered"
    del doc["retirement"]
    assert _has(_errors(doc, C11, ctx), "retirement")


def test_inflated_evidence_level_fails(ctx):
    doc = _example(C4B)
    doc["hypothesis"]["evidence"][0]["level"] = "candidate"   # E3 operable is weak
    assert _has(_errors(doc, C4B, ctx), "E3", "debil")


def test_context_from_another_market_fails(ctx):
    doc = _example(C13)
    doc["hypothesis"]["evidence"].append({"ref": "D2", "level": "candidate",
                                          "summary": "El gap de US100 funciona en acciones."})
    assert _has(_errors(doc, C13, ctx), "D2", "no es evidencia")


def test_spot_intraday_fails(ctx):
    doc = _example(C6)
    doc["horizon"] = "intraday"
    assert _has(_errors(doc, C6, ctx), "spot", "basura")


def test_id_must_match_file_name(ctx):
    assert _has(_errors(_example(C11), "otro_nombre", ctx), "no coincide")


# --------------------------------------------------------------------------- read from files, not constants
def test_d7_is_a_candidate_in_mt5_as_the_catalog_says(ctx):
    """H20: the old validator rejected D7 in MT5 ('no aplica'); §5.2 of the catalog says ✅."""
    level, _ = vc.level_for_use(ctx, "D7", "mt5", ["US100"])
    assert level == "candidato"
    doc = _example(C11)
    doc["hypothesis"]["evidence"].append({"ref": "D7", "level": "candidate",
                                          "summary": "La sesión de US100 empieza en la apertura de NYSE."})
    assert _errors(doc, C11, ctx) == []


def test_levels_come_from_niveles_yml(ctx):
    changed = copy.deepcopy(ctx)
    changed.levels["piezas"]["E1"]["mt5"] = "basura"
    assert _has(_errors(_example(C11), C11, changed), "E1", "basura")
    assert _errors(_example(C11), C11, ctx) == []


def test_risk_limits_come_from_daytrade_risk_yml(ctx):
    changed = copy.deepcopy(ctx)
    changed.dt["risk_per_trade_pct"]["binance_futures"]["intraday_max"] = 0.05
    assert _has(_errors(_example(C13), C13, changed), "config/daytrade_risk.yml")


def test_session_hours_come_from_daytrade_risk_yml(ctx):
    changed = copy.deepcopy(ctx)
    changed.dt["session_et"]["mt5"]["time_exit_latest"] = "15:50"
    assert _has(_errors(_example(C11), C11, changed), "time_exit", "15:50")


def test_kelly_policy_comes_from_daytrade_risk_yml(ctx):
    changed = copy.deepcopy(ctx)
    changed.dt["kelly_p4"]["apply_at"] = "ci95_low"
    assert _has(_errors(_example(C2), C2, changed), "techo P4")


def test_validator_has_no_copied_level_table():
    source = (CATALOGO_DIR / "validar_combinaciones.py").read_text(encoding="utf-8")
    assert "def _levels" not in source
    assert not re.search(r'["\'](?:U|B|D|E|F|S|P|N)\d{1,2}["\']\s*:\s*(?:C|W|G|U)\b', source)


def test_config_looser_than_risk_limits_is_rejected():
    dt = yaml.safe_load((REPO / "config" / "daytrade_risk.yml").read_text(encoding="utf-8"))
    limits = yaml.safe_load((REPO / "config" / "risk_limits.yml").read_text(encoding="utf-8"))
    assert vc.check_config(dt, limits) == []
    dt["leverage"]["binance_futures"]["max_effective_majors"] = 2.0
    dt["risk_per_trade_pct"]["mt5"]["max"] = 0.8
    errs = vc.check_config(dt, limits)
    assert any("max_effective_majors" in e for e in errs)
    assert any("risk_per_trade_pct.mt5.max" in e for e in errs)


def test_daytrade_config_is_not_user_confirmed_yet():
    dt = yaml.safe_load((REPO / "config" / "daytrade_risk.yml").read_text(encoding="utf-8"))
    assert dt["user_confirmed"] is False
    assert dt["kill_switch"]["flatten_closes_all_intraday"] is True


def test_kelly_and_retirement_arithmetic():
    assert vc.kelly_cap_pct(0.1358, 1.59, 0.25, 0.5) == pytest.approx(0.671, abs=0.001)
    assert vc.kelly_cap_pct(0.048, 1.59, 0.25, 0.5) == pytest.approx(0.237, abs=0.001)
    assert vc.retirement_floor(0.1358, 1.59, 50, 0.05) == pytest.approx(-0.234, abs=0.001)
    assert vc.retirement_floor(0.01796, 0.3713, 50, 0.05) == pytest.approx(-0.068, abs=0.001)


def test_trials_n_reads_the_hash_chained_logs():
    n, note = vc.current_trials_n()
    if n is None and "no hay log" in note:
        pytest.skip(note)
    assert isinstance(n, int) and n >= 231, note


# --------------------------------------------------------------------------- catalog tables == niveles.yml
LEVEL_EMOJI = {"✅": "candidato", "⚠": "debil", "🗑": "basura", "🔒": "no_comprobable"}
PIECE = r"[UBRDEFSPN]\d{1,2}"


def _tokens(cell: str) -> list[str]:
    text = cell.replace("️", "")
    found = [LEVEL_EMOJI[m.group()] for m in re.finditer("✅|⚠|🗑|🔒", text)]
    if found:
        return found
    text = text.strip()
    if text.startswith("·"):
        return ["no_aplica"]
    if "no probado" in text:
        return ["no_probado"]
    return []


def _cells(line: str) -> list[str]:
    return [c.strip() for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]


def _section(md: str, title_regex: str) -> list[str]:
    lines = md.splitlines()
    for i, line in enumerate(lines):
        if line.startswith("#") and re.search(title_regex, line):
            out = []
            for nxt in lines[i + 1:]:
                if nxt.startswith("#"):
                    break
                out.append(nxt)
            return out
    raise AssertionError(f"El catálogo no tiene una sección que case con {title_regex!r}: el test no puede "
                         "comprobar la sincronía con niveles.yml")


def _niveles_tokens(value) -> list[str]:
    if value is None:
        return ["no_aplica"]
    if isinstance(value, str):
        return [value]
    return [e["nivel"] for e in value]


def _piece_ids(cell: str) -> list[str]:
    ids = re.findall(rf"\b({PIECE})\b", cell)
    for a, n1, b, n2 in re.findall(r"\b([UBRDEFSPN])(\d{1,2})-([UBRDEFSPN]?)(\d{1,2})\b", cell):
        ids += [f"{a}{k}" for k in range(int(n1) + 1, int(n2) + 1)]
    seen: list[str] = []
    for x in ids:
        if x not in seen:
            seen.append(x)
    return seen


@pytest.fixture(scope="module")
def catalog_md() -> str:
    return CATALOG_MD.read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def niveles() -> dict:
    return yaml.safe_load((CATALOGO_DIR / "niveles.yml").read_text(encoding="utf-8"))["piezas"]


def test_platform_table_matches_niveles(catalog_md, niveles):
    """§5.2 'Pieza × plataforma' == niveles.yml (pieces with tabla_plataformas: true), level by level."""
    rows = [ln for ln in _section(catalog_md, r"Pieza × plataforma") if ln.startswith("|")]
    header = _cells(rows[0])
    platform_of = []
    for h in header[1:]:
        platform_of.append("mt5" if "MT5" in h else "binance_futures" if "futuros" in h else
                           "binance_spot" if "spot" in h else None)
    assert None not in platform_of, header
    problems, seen = [], set()
    for line in rows[2:]:
        cells = _cells(line)
        ids = _piece_ids(cells[0])
        assert ids, f"fila sin pieza en §5.2: {line}"
        for col, platform in enumerate(platform_of, start=1):
            parts = [p for p in re.split(r"\s+/\s+", cells[col])]
            per_piece = parts if len(parts) == len(ids) and len(ids) > 1 else [cells[col]] * len(ids)
            for ref, cell in zip(ids, per_piece):
                seen.add(ref)
                expected = _tokens(cell)
                if not expected:
                    problems.append(f"{ref} · {platform}: celda sin nivel reconocible: {cell!r}")
                    continue
                if ref not in niveles:
                    problems.append(f"{ref}: está en §5.2 del catálogo y no en niveles.yml")
                    continue
                got = _niveles_tokens(niveles[ref].get(platform))
                if got != expected:
                    problems.append(f"{ref} · {platform}: el catálogo (§5.2) dice {expected} y niveles.yml dice {got}")
    flagged = {k for k, v in niveles.items() if v.get("tabla_plataformas")}
    for ref in sorted(flagged - seen):
        problems.append(f"{ref}: niveles.yml dice tabla_plataformas: true pero no está en §5.2 del catálogo")
    for ref in sorted(seen - flagged):
        problems.append(f"{ref}: está en §5.2 del catálogo; marca tabla_plataformas: true en niveles.yml")
    assert not problems, "Catálogo y niveles.yml no coinciden (cambia los dos en el mismo commit):\n" + "\n".join(problems)


FAMILY_TABLES = {
    "U": r"Tipos de día en US100",
    "B": r"Tipos de día en Binance",
    "F": r"Filtros de NO entrar",
    "S": r"Salidas y gestión de pérdidas",
    "P": r"Tamaño de posición",
    "N": r"Noticias y sentimiento",
}


@pytest.mark.parametrize("family", sorted(FAMILY_TABLES))
def test_family_table_matches_niveles(catalog_md, niveles, family):
    """Column 'Nivel' of each family table == key 'ficha' of niveles.yml."""
    lines = _section(catalog_md, FAMILY_TABLES[family])
    problems, seen = [], set()
    for line in lines:
        m = re.match(rf"^\|\s*({family}\d{{1,2}})\s*\|", line)
        if not m:
            continue
        ref = m.group(1)
        seen.add(ref)
        expected = _tokens(_cells(line)[-1])
        got = (niveles.get(ref) or {}).get("ficha")
        if ref not in niveles:
            problems.append(f"{ref}: está en la tabla del catálogo y no en niveles.yml")
        elif got != expected:
            problems.append(f"{ref}: la tabla del catálogo dice {expected} y niveles.yml (ficha) dice {got}")
    in_yaml = {k for k, v in niveles.items() if k.startswith(family) and v.get("ficha") is not None}
    for ref in sorted(in_yaml - seen):
        problems.append(f"{ref}: tiene ficha en niveles.yml pero no fila en la tabla del catálogo")
    assert seen, f"no se encontró ninguna fila de la familia {family}"
    assert not problems, "Catálogo y niveles.yml no coinciden:\n" + "\n".join(problems)


@pytest.mark.parametrize("family", ["D", "E"])
def test_card_headers_match_niveles(catalog_md, niveles, family):
    """Level after the title of each card (**D1 · ...** · ✅) == key 'ficha' of niveles.yml."""
    problems, seen = [], set()
    for line in catalog_md.splitlines():
        m = re.match(rf"^\*\*({family}\d{{1,2}}) · .*?\*\* · (.*)$", line)
        if not m:
            continue
        ref, rest = m.group(1), m.group(2)
        seen.add(ref)
        expected = _tokens(rest)
        got = (niveles.get(ref) or {}).get("ficha")
        if got != expected:
            problems.append(f"{ref}: la ficha del catálogo dice {expected} y niveles.yml dice {got}")
    in_yaml = {k for k, v in niveles.items() if k.startswith(family) and v.get("ficha") is not None}
    for ref in sorted(in_yaml - seen):
        problems.append(f"{ref}: tiene ficha en niveles.yml pero no ficha en el catálogo")
    assert seen
    assert not problems, "Catálogo y niveles.yml no coinciden:\n" + "\n".join(problems)


def test_platform_levels_are_consistent_with_the_card(niveles):
    """Pieces outside §5.2: every platform level must appear in their card ('ficha')."""
    problems = []
    for ref, p in niveles.items():
        if p.get("tabla_plataformas") or p.get("ficha") is None:
            continue
        allowed = set(p["ficha"]) | {"no_aplica", "no_probado"}
        for platform in ("mt5", "binance_futures", "binance_spot"):
            for lv in _niveles_tokens(p.get(platform)):
                if lv not in allowed:
                    problems.append(f"{ref} · {platform}: {lv} no está en su ficha {p['ficha']}")
    assert not problems, "\n".join(problems)


def test_every_template_reference_exists_in_niveles(niveles):
    """The typed mappings the validator reads (detectors, checks, stop kinds) cover every piece used by the
    examples, and the schema enums cover every mapping in niveles.yml."""
    import json
    schema = json.loads((CATALOGO_DIR / "combination.schema.json").read_text(encoding="utf-8"))
    detectors = set(schema["$defs"]["detector"]["properties"])
    checks = set(schema["$defs"]["filter_check"]["properties"])
    stops = set(schema["$defs"]["stop_kind"]["properties"])
    trailings = set(schema["$defs"]["trailing_kind"]["properties"])
    for ref, p in niveles.items():
        assert set(p.get("detectores", [])) <= detectors, ref
        if p.get("chequeo"):
            assert p["chequeo"] in checks, ref
        assert set(p.get("tipos_stop", [])) <= stops, ref
        assert set(p.get("tipos_trailing", [])) <= trailings, ref
