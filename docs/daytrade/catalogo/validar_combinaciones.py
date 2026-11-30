"""Validate combination files against the catalog template and the risk limits in code.

Usage:
    python docs/daytrade/catalogo/validar_combinaciones.py             # every ejemplos/*.yaml
    python docs/daytrade/catalogo/validar_combinaciones.py a.yaml b.yaml

Two layers:
1. JSON Schema (combination.schema.json, Draft 2020-12) with the `jsonschema` package. If it is
   not installed, a manual validator checks the subset that matters most (types, required keys,
   enums, consts, bounds, patterns, additionalProperties); the semantic layer repeats the key
   conditional rules, so nothing important depends on if/then support.
2. Semantic checks a schema cannot express: the catalog level of every piece on the chosen
   platform (garbage and untestable pieces are rejected, weak ones warned), context taken from
   another market, ceilings read from config/risk_limits.yml, mandatory vetoes, session times
   and cost-scenario coherence.

Messages are in Spanish (user-facing). Exit code 1 if any file has errors; warnings never fail.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
SCHEMA_PATH = HERE / "combination.schema.json"
RISK_LIMITS_PATH = REPO / "config" / "risk_limits.yml"

C, W, G, U = "candidate", "weak", "garbage", "untestable"
RANK = {C: 0, W: 1, G: 2, U: 2}
MT5, FUT, SPOT = "mt5", "binance_futures", "binance_spot"
ALL = (MT5, FUT, SPOT)
BIN = (FUT, SPOT)


def _levels() -> dict[str, dict[str, str]]:
    """Piece levels per platform, from CATALOGO_ESTRATEGIAS.md v0.2 (work table, sections 2 and 4).

    Constitution V: change this table and the catalog in the same commit. A platform that is
    missing for a piece means the piece does not apply there (for example, a US100 day type on
    Binance): using it is an error, because context does not travel between markets.
    """
    t: dict[str, dict[str, str]] = {}

    def put(ref: str, level: str, platforms: tuple[str, ...]) -> None:
        t.setdefault(ref, {}).update({p: level for p in platforms})

    for ref, lv in {"U1": C, "U2": W, "U3": W, "U4": C, "U5": W, "U6": U, "U7": W, "U8": W,
                    "U9": C, "U10": C}.items():
        put(ref, lv, (MT5,))
    for ref, lv in {"B1": C, "B2": C, "B3": C, "B4": W, "B5": W, "B6": W, "B7": G, "B8": C,
                    "B9": W, "B10": W, "B11": G}.items():
        put(ref, lv, (FUT,))
    put("R0", C, BIN)
    put("R1", W, BIN)
    # Detectors.
    put("D1", C, ALL)
    put("D2", C, (MT5,)); put("D2", G, BIN)
    put("D3", W, (MT5, FUT))
    put("D4", W, (MT5,))
    for ref in ("D5", "D6"):
        put(ref, W, ALL)
    put("D7", C, (FUT,))
    for ref in ("D8", "D9"):
        put(ref, W, BIN)
    put("D10", G, ALL)
    # Entry setups.
    put("E1", C, (MT5,)); put("E2", W, (MT5,)); put("E10", G, (MT5,))
    put("E3", W, (FUT,)); put("E3", G, (SPOT,))
    put("E4", C, (FUT,)); put("E4", G, (SPOT,))
    for ref in ("E5", "E6", "E9"):
        put(ref, W, BIN)
    put("E7", U, BIN)
    put("E8", W, (FUT,))
    # Do-not-enter filters.
    put("F1", C, (MT5,)); put("F1", W, (FUT,)); put("F1", G, (SPOT,))
    put("F2", C, (MT5,))
    for ref in ("F3", "F4", "F8", "F14", "F15", "F16"):
        put(ref, C, ALL)
    put("F5", C, BIN)
    put("F6", U, (MT5,)); put("F7", U, (MT5,))
    put("F9", W, BIN)
    put("F10", C, (MT5,))
    put("F11", C, (FUT,))
    put("F12", W, (FUT,))
    put("F13", W, BIN)
    # Exits.
    for ref in ("S1", "S2", "S4", "S7", "S8", "S9", "S10", "S11"):
        put(ref, C, ALL)
    put("S3", C, (MT5, FUT))
    put("S5", W, ALL)
    put("S6", G, ALL)
    # Sizing.
    for ref in ("P1", "P2", "P3", "P4", "P5"):
        put(ref, C, ALL)
    put("P6", W, ALL)
    put("P7", C, (MT5, FUT))
    # News and sentiment.
    put("N1", C, ALL)
    put("N2", U, (MT5,)); put("N3", U, (MT5,))
    for ref in ("N4", "N7", "N9"):
        put(ref, G, ALL)
    for ref in ("N5", "N6", "N8"):
        put(ref, W, BIN)
    for ref in ("N10", "N11"):
        put(ref, U, BIN)
    return t


LEVELS = _levels()
LABEL = {C: "✅", W: "⚠️", G: "🗑️", U: "🔒"}


# --------------------------------------------------------------------------- schema layer
def schema_errors(doc: object, schema: dict) -> list[str]:
    try:
        from jsonschema import Draft202012Validator, FormatChecker
    except ImportError:  # manual fallback
        return [f"{p or '(raíz)'}: {m}" for p, m in _manual(schema, doc, "", schema)]
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    out = []
    for e in sorted(validator.iter_errors(doc), key=lambda e: [str(x) for x in e.absolute_path]):
        path = "/".join(str(x) for x in e.absolute_path) or "(raíz)"
        out.append(f"{path}: {e.message}")
    return out


_TYPES = {"object": dict, "array": list, "string": str, "boolean": bool}


def _is_type(value: object, name: str) -> bool:
    if name == "null":
        return value is None
    if name == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if name == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    return isinstance(value, _TYPES[name])


def _manual(s: dict, v: object, path: str, root: dict) -> list[tuple[str, str]]:
    """Subset of JSON Schema used when `jsonschema` is not installed (no if/then/contains/format)."""
    if "$ref" in s:
        node = root
        for part in s["$ref"].lstrip("#/").split("/"):
            node = node[part]
        return _manual(node, v, path, root)
    errs: list[tuple[str, str]] = []
    if "oneOf" in s:
        ok = sum(1 for sub in s["oneOf"] if not _manual(sub, v, path, root))
        if ok != 1:
            errs.append((path, "no cumple exactamente una de las alternativas (oneOf)"))
        return errs
    if "type" in s:
        names = s["type"] if isinstance(s["type"], list) else [s["type"]]
        if not any(_is_type(v, n) for n in names):
            return [(path, f"tipo {type(v).__name__}, se esperaba {names}")]
    if "const" in s and v != s["const"]:
        errs.append((path, f"debe ser {s['const']!r}"))
    if "enum" in s and v not in s["enum"]:
        errs.append((path, f"{v!r} no está en {s['enum']}"))
    if isinstance(v, str):
        if len(v) < s.get("minLength", 0):
            errs.append((path, f"texto demasiado corto (mínimo {s['minLength']})"))
        if "maxLength" in s and len(v) > s["maxLength"]:
            errs.append((path, f"texto demasiado largo (máximo {s['maxLength']})"))
        if "pattern" in s and not re.search(s["pattern"], v):
            errs.append((path, f"{v!r} no cumple el patrón {s['pattern']}"))
    if _is_type(v, "number"):
        if "minimum" in s and v < s["minimum"]:
            errs.append((path, f"{v} < mínimo {s['minimum']}"))
        if "maximum" in s and v > s["maximum"]:
            errs.append((path, f"{v} > máximo {s['maximum']}"))
        if "exclusiveMinimum" in s and v <= s["exclusiveMinimum"]:
            errs.append((path, f"{v} debe ser > {s['exclusiveMinimum']}"))
    if isinstance(v, dict):
        for key in s.get("required", []):
            if key not in v:
                errs.append((path, f"falta el campo obligatorio '{key}'"))
        props = s.get("properties", {})
        for key, val in v.items():
            sub = f"{path}/{key}" if path else key
            if key in props:
                errs += _manual(props[key], val, sub, root)
            elif s.get("additionalProperties") is False:
                errs.append((sub, "campo no permitido por la plantilla"))
    if isinstance(v, list):
        if len(v) < s.get("minItems", 0):
            errs.append((path, f"necesita al menos {s['minItems']} elementos"))
        if "maxItems" in s and len(v) > s["maxItems"]:
            errs.append((path, f"admite como mucho {s['maxItems']} elementos"))
        if s.get("uniqueItems") and len({json.dumps(x, sort_keys=True) for x in v}) != len(v):
            errs.append((path, "hay elementos repetidos"))
        if "items" in s:
            for i, item in enumerate(v):
                errs += _manual(s["items"], item, f"{path}/{i}", root)
    return errs


# --------------------------------------------------------------------------- semantic layer
def load_limits() -> dict:
    return yaml.safe_load(RISK_LIMITS_PATH.read_text())


def _check_piece(ref: str, platform: str, where: str, shadow: bool,
                 errors: list[str], warnings: list[str], override: str | None = None) -> str | None:
    if ref.startswith("NEW_"):
        warnings.append(f"{where}: tipo de día nuevo {ref}: cuenta como ensayo y necesita su propio preregistro")
        return None
    entry = LEVELS.get(ref)
    if entry is None:
        errors.append(f"{where}: {ref} no existe en el catálogo")
        return None
    level = override or entry.get(platform)
    if level is None:
        errors.append(f"{where}: {ref} no aplica en {platform}; un contexto de otro mercado no vale sin probarlo")
        return None
    if level == G:
        (warnings if shadow else errors).append(
            f"{where}: {ref} es basura {LABEL[G]} en {platform}" + (" (permitido solo en modo sombra)" if shadow else ""))
    elif level == U:
        errors.append(f"{where}: {ref} no es comprobable hoy {LABEL[U]} (faltan datos o calendario): no puede operar")
    elif level == W:
        warnings.append(f"{where}: {ref} es débil {LABEL[W]}: solo como hipótesis preregistrada aparte o reductor")
    return level


def semantic(doc: dict, path: Path, limits: dict) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    platform = doc.get("platform")
    if platform not in ALL:
        return errors, warnings  # the schema layer already reported it
    shadow = bool(doc.get("shadow"))
    horizon = doc.get("horizon")
    setup = doc.get("setup") or {}
    exits = doc.get("exits") or {}
    risk = doc.get("risk") or {}
    costs = doc.get("costs") or {}
    instruments = doc.get("instruments") or []

    if doc.get("id") != path.stem:
        errors.append(f"id '{doc.get('id')}' no coincide con el nombre del archivo '{path.stem}'")

    # Catalog levels of every referenced piece.
    for i, dt in enumerate(doc.get("day_types") or []):
        ref = dt.get("ref", "")
        override = W if ref == "B7" and dt.get("action") == "skip" else None
        _check_piece(ref, platform, f"day_types/{i}", shadow, errors, warnings, override)
        if dt.get("post_hoc"):
            warnings.append(f"day_types/{i}: {ref} es post hoc: exige datos nuevos y su propio preregistro")
    piece = setup.get("piece", "")
    override = None
    variant = f"{setup.get('variant', '')} {setup.get('signal', '')}".lower()
    if piece == "E3" and setup.get("entry_order") == "limit_post_only" and (
            "brk" in variant or "ruptura" in variant):
        override = G  # H2: the maker limit on the broken level fills mostly on failed breakouts
    _check_piece(piece, platform, "setup", shadow, errors, warnings, override)
    refs = [f.get("ref", "") for f in doc.get("filters") or []]
    for i, ref in enumerate(refs):
        _check_piece(ref, platform, f"filters/{i}", shadow, errors, warnings)
    if len(set(refs)) != len(refs):
        warnings.append("filters: hay filtros repetidos; dos piezas que tapan el mismo riesgo solo añaden grados de libertad")
    stop = exits.get("stop") or {}
    _check_piece(stop.get("ref", ""), platform, "exits/stop", shadow, errors, warnings)
    trailing = exits.get("trailing")
    if isinstance(trailing, dict):
        override = W if horizon == "intraday" else None
        _check_piece(trailing.get("ref", ""), platform, "exits/trailing", shadow, errors, warnings, override)
    for i, ev in enumerate((doc.get("hypothesis") or {}).get("evidence") or []):
        ref, claimed = ev.get("ref", ""), ev.get("level")
        real = _check_piece(ref, platform, f"hypothesis/evidence/{i}", shadow, errors, [])
        if real in (C, W) and claimed in RANK and RANK[claimed] < RANK[real]:
            errors.append(f"hypothesis/evidence/{i}: {ref} se declara '{claimed}' pero el catálogo lo tiene como '{real}'")

    # Ceilings read from config/risk_limits.yml (single source of truth).
    exposure, lev = limits["exposure"], limits["leverage"]
    max_lev = risk.get("max_effective_leverage")
    per_trade = risk.get("per_trade_pct")
    if isinstance(max_lev, (int, float)) and max_lev > lev["account_max_leverage"]:
        errors.append(f"risk: apalancamiento {max_lev}x por encima del techo de la cuenta ({lev['account_max_leverage']}x)")
    if platform in BIN:
        all_majors = bool(instruments) and all(s in lev["majors"] for s in instruments)
        cap = lev["max_leverage_major"] if all_majors else lev["max_leverage_alt"]
        if platform == SPOT:
            cap = min(cap, 1.0)
        if isinstance(max_lev, (int, float)) and max_lev > cap:
            errors.append(f"risk: apalancamiento {max_lev}x por encima del techo del código para estos símbolos ({cap}x)")
        if isinstance(per_trade, (int, float)):
            tactical = horizon == "intraday" or not all_majors
            key = "max_risk_per_trade_alt" if tactical else "max_risk_per_trade_major"
            ceiling = 100 * exposure[key]
            if per_trade > ceiling:
                errors.append(f"risk: {per_trade} % por operación supera el techo del código ({ceiling:.2f} %, {key})")
            if horizon == "intraday" and per_trade > 0.10:
                warnings.append("risk: en cripto intradía, Kelly como techo (P4) limita el riesgo a 0.05-0.26 % según el setup; "
                                "por encima de 0.10 % hay que justificarlo con el P4 del propio setup")
    if isinstance(per_trade, (int, float)) and per_trade > 0.25:
        errors.append(f"risk: {per_trade} % supera el tope de 0.25 % de los motores tácticos")

    # Mandatory vetoes and session rules.
    vetoes = doc.get("news_vetoes") or []
    if horizon == "intraday" and not any(v.get("event") == "FOMC" and v.get("scope") == "full_day" for v in vetoes):
        errors.append("news_vetoes: en intradía el veto de FOMC de día completo es obligatorio (F4)")
    if platform == FUT and horizon == "intraday" and not any(
            d.get("ref") == "B8" and d.get("action") == "skip" for d in doc.get("day_types") or []):
        errors.append("day_types: falta el veto de fin de semana (B8 → skip): sin apertura de NY no hay setup")
    if platform == SPOT and horizon == "intraday":
        errors.append("horizon: el day trading en spot de Binance es basura (19-24 pb de ida y vuelta y sin cortos)")
    time_exit = exits.get("time_exit")
    window = setup.get("entry_window") or {}
    if horizon == "intraday" and isinstance(time_exit, dict) and time_exit.get("tz") == "America/New_York":
        latest = "15:55" if platform == MT5 else "15:45"
        if time_exit.get("at", "99:99") > latest:
            errors.append(f"exits/time_exit: {time_exit.get('at')} ET es tarde; como muy tarde {latest} ET")
    if platform == MT5 and horizon == "intraday" and window.get("tz") == "America/New_York":
        if window.get("start", "00:00") < "09:31":
            errors.append("setup/entry_window: sin entradas en el primer minuto (antes de las 09:31 ET, 16:31 de servidor)")
        if window.get("end", "00:00") > "15:30":
            errors.append("setup/entry_window: la última entrada en US100 es a las 15:30 ET")

    # Costs and exits.
    if costs.get("decision_scenario") == "mixed_with_fill_model" and setup.get("entry_order") != "limit_post_only":
        errors.append("costs: el escenario mixto exige una entrada limit_post_only con modelo de llenado")
    if platform == FUT and piece == "E3" and "F1" in refs:
        warnings.append("filters: en el ORB de cripto, F1 deja solo las sesiones de stop ancho, que no tienen edge")
    if (exits.get("breakeven") or {}).get("enabled"):
        warnings.append("exits/breakeven: S5 bajó el bruto en los 4 ORB de cripto; solo como variante preregistrada aparte")
    target = exits.get("take_profit_r")
    if isinstance(target, (int, float)) and target < 10:
        errors.append(f"exits/take_profit_r: un objetivo fijo de {target}R es basura {LABEL[G]} (S6): corta la cola que paga")
    elif target is not None:
        warnings.append("exits/take_profit_r: un objetivo de 10R o más casi no cambia nada; el recomendado es ninguno")
    if len(instruments) > 1 and horizon == "intraday":
        warnings.append(f"instruments: {len(instruments)} instrumentos = {len(instruments)} ensayos en el log")
    if shadow:
        warnings.append("shadow: true: solo registra señales, nunca envía órdenes")
    return errors, warnings


# --------------------------------------------------------------------------- CLI
def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Valida combinaciones contra la plantilla y los límites de riesgo.")
    parser.add_argument("files", nargs="*", type=Path, help="archivos YAML (por defecto, ejemplos/*.yaml)")
    args = parser.parse_args(argv)
    files = args.files or sorted((HERE / "ejemplos").glob("*.yaml"))
    if not files:
        print("No hay archivos que validar.")
        return 1
    schema = json.loads(SCHEMA_PATH.read_text())
    limits = load_limits()
    try:
        import jsonschema  # noqa: F401
        engine = "jsonschema (Draft 2020-12)"
    except ImportError:
        engine = "validación manual (jsonschema no está instalado)"
    print(f"Plantilla: {SCHEMA_PATH.name} · motor: {engine} · techos: {RISK_LIMITS_PATH.relative_to(REPO)}\n")
    failed = 0
    for path in files:
        try:
            doc = yaml.safe_load(path.read_text())
        except yaml.YAMLError as exc:
            print(f"ERROR {path.name}: YAML inválido: {exc}")
            failed += 1
            continue
        errors = schema_errors(doc, schema)
        sem_errors, warnings = semantic(doc, path, limits) if isinstance(doc, dict) else ([], [])
        errors += sem_errors
        status = "ERROR" if errors else "OK"
        print(f"{status:5} {path.name}  ({doc.get('catalog_ref', '?')} · {doc.get('platform', '?')})"
              if isinstance(doc, dict) else f"ERROR {path.name}: no es un objeto")
        for msg in errors:
            print(f"      ✖ {msg}")
        for msg in warnings:
            print(f"      ⚠ {msg}")
        failed += bool(errors)
    print(f"\n{len(files) - failed}/{len(files)} combinaciones válidas.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
