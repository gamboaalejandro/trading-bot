"""Validate combination files (schema v2) against the catalog levels and the risk configuration.

Usage:
    python docs/daytrade/catalogo/validar_combinaciones.py             # every ejemplos/*.yaml
    python docs/daytrade/catalogo/validar_combinaciones.py a.yaml b.yaml

Two layers:
1. JSON Schema (combination.schema.json, Draft 2020-12) with the ``jsonschema`` package. If it is not installed,
   a manual validator checks the subset that matters most (types, required keys, enums, consts, bounds, patterns,
   additionalProperties, min/maxProperties, oneOf, contains, $ref); the semantic layer repeats the key conditional
   rules, so nothing important depends on if/then support.
2. Semantic checks a schema cannot express. Every level and every limit is READ, never copied (constitution V):
   - docs/daytrade/catalogo/niveles.yml: level of each piece per platform, detectors of each day type, check
     kind of each filter, stop kinds, catalogued setup variants and their typed definition;
   - config/daytrade_risk.yml: risk per trade, Kelly P4 policy, joint budget P7, session hours, vetoes, filter
     thresholds, cost floors and the retirement rule;
   - config/risk_limits.yml: account ceilings (the day-trading file may only be stricter);
   - data/trials/daytrade/*.jsonl: the current N of the day-trading trials log (hash chain verified).

Messages are in Spanish (user-facing). Exit code 1 if any file has errors; warnings never fail.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from statistics import NormalDist
from typing import Any

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
SCHEMA_PATH = HERE / "combination.schema.json"
LEVELS_PATH = HERE / "niveles.yml"
DAYTRADE_RISK_PATH = REPO / "config" / "daytrade_risk.yml"
RISK_LIMITS_PATH = REPO / "config" / "risk_limits.yml"
TRIALS_DIR = REPO / "data" / "trials" / "daytrade"
EXAMPLES_DIR = HERE / "ejemplos"

MT5, FUT, SPOT = "mt5", "binance_futures", "binance_spot"
PLATFORMS = (MT5, FUT, SPOT)
CANDIDATE, WEAK, GARBAGE, UNTESTABLE, NOT_APPLICABLE, NOT_TESTED = (
    "candidato", "debil", "basura", "no_comprobable", "no_aplica", "no_probado")
RANK = {CANDIDATE: 0, WEAK: 1, GARBAGE: 2, UNTESTABLE: 2, NOT_TESTED: 3, NOT_APPLICABLE: 3}
CLAIM = {"candidate": CANDIDATE, "weak": WEAK}
LATER_STATUSES = ("preregistered", "backtest", "gate_a", "gate_b", "gate_c", "demo", "retired")
TOL = 0.005


class ConfigError(Exception):
    """A configuration file is missing, inconsistent or looser than config/risk_limits.yml."""


# --------------------------------------------------------------------------- context
@dataclass
class Context:
    schema: dict
    levels: dict
    dt: dict             # config/daytrade_risk.yml
    limits: dict         # config/risk_limits.yml
    trials_n: int | None = None
    trials_note: str = ""
    known_ids: set[str] = field(default_factory=set)

    @property
    def label(self) -> dict[str, str]:
        return self.levels.get("leyenda", {})


def _yaml(path: Path) -> Any:
    if not path.is_file():
        raise ConfigError(f"no existe {path}")
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def check_config(dt: dict, limits: dict) -> list[str]:
    """Day-trading limits must be at least as strict as the account limits. Returns error messages."""
    errs: list[str] = []
    try:
        lev, exp = limits["leverage"], limits["exposure"]
        dlev, risk = dt["leverage"], dt["risk_per_trade_pct"]
        if dt.get("version") != 1:
            errs.append(f"daytrade_risk.yml: versión {dt.get('version')!r} no soportada")
        if not isinstance(dt.get("user_confirmed"), bool):
            errs.append("daytrade_risk.yml: user_confirmed debe ser true o false")
        pairs = [
            (dlev[MT5]["max_effective"], lev["account_max_leverage"], "leverage.mt5.max_effective",
             "leverage.account_max_leverage"),
            (dlev[FUT]["max_effective_majors"], lev["max_leverage_major"], "leverage.binance_futures.max_effective_majors",
             "leverage.max_leverage_major"),
            (dlev[FUT]["max_effective_alts"], lev["max_leverage_alt"], "leverage.binance_futures.max_effective_alts",
             "leverage.max_leverage_alt"),
            (dlev[SPOT]["max_effective"], 1.0, "leverage.binance_spot.max_effective", "spot sin apalancamiento (1x)"),
            (risk[MT5]["max"], 100 * exp["max_risk_per_trade_major"], "risk_per_trade_pct.mt5.max",
             "exposure.max_risk_per_trade_major"),
            (risk[FUT]["intraday_max"], 100 * exp["max_risk_per_trade_alt"],
             "risk_per_trade_pct.binance_futures.intraday_max", "exposure.max_risk_per_trade_alt (motores tácticos)"),
        ]
        for mine, account, k1, k2 in pairs:
            if not isinstance(mine, (int, float)) or mine <= 0 or mine > account + 1e-12:
                errs.append(f"daytrade_risk.yml: {k1} = {mine} es más laxo que risk_limits.yml ({k2} = {account})")
        if risk[MT5]["default"] > risk[MT5]["max"]:
            errs.append("daytrade_risk.yml: risk_per_trade_pct.mt5.default supera su max")
        for key in ("joint_budget", "kelly_p4", "session_et", "vetoes", "filters", "costs", "retirement", "calendars"):
            if key not in dt:
                errs.append(f"daytrade_risk.yml: falta la sección '{key}'")
    except (KeyError, TypeError) as exc:
        errs.append(f"daytrade_risk.yml o risk_limits.yml incompleto: falta {exc}")
    return errs


def current_trials_n() -> tuple[int | None, str]:
    """N of the day-trading log (README §6): one per trial, perdido-aprox weighs params.n_equivalente."""
    if str(REPO) not in sys.path:
        sys.path.insert(0, str(REPO))
    try:
        from apps.research.validation.trials_log import TrialsLog
    except Exception as exc:  # pragma: no cover - only without the repo package
        return None, f"no se pudo leer el log de ensayos ({exc})"
    files = sorted(TRIALS_DIR.glob("*.jsonl"))
    if not files:
        return None, "no hay log de ensayos de day trading"
    n = 0.0
    for f in files:
        try:
            recs = TrialsLog(path=f, quotas={}, total=0, seed_debate=False).records()
        except Exception as exc:
            return None, f"{f.name}: la cadena de hash no verifica ({exc}); sin N"
        for r in recs:
            if r.get("kind") == "trial":
                params = r.get("params") or {}
                n += float(params.get("n_equivalente", 1)) if r.get("tag") == "perdido-aprox" else 1.0
    return int(round(n)), f"{len(files)} archivos verificados"


def load_context(levels_path: Path = LEVELS_PATH, daytrade_risk_path: Path = DAYTRADE_RISK_PATH,
                 risk_limits_path: Path = RISK_LIMITS_PATH, read_trials: bool = True) -> Context:
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    levels = _yaml(levels_path)
    dt = _yaml(daytrade_risk_path)
    limits = _yaml(risk_limits_path)
    errs = check_config(dt, limits)
    if errs:
        raise ConfigError("; ".join(errs))
    n, note = current_trials_n() if read_trials else (None, "sin leer")
    ids = {p.stem for p in EXAMPLES_DIR.glob("*.yaml")}
    return Context(schema=schema, levels=levels, dt=dt, limits=limits, trials_n=n, trials_note=note, known_ids=ids)


# --------------------------------------------------------------------------- schema layer
def schema_errors(doc: object, schema: dict, force_manual: bool = False) -> list[str]:
    if not force_manual:
        try:
            from jsonschema import Draft202012Validator, FormatChecker
        except ImportError:
            force_manual = True
    if force_manual:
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
    """Subset of JSON Schema used when ``jsonschema`` is not installed (no if/then, no format)."""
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
    for sub in s.get("allOf", []):
        if "if" not in sub:
            errs += _manual(sub, v, path, root)
    if "type" in s:
        names = s["type"] if isinstance(s["type"], list) else [s["type"]]
        if not any(_is_type(v, n) for n in names):
            return errs + [(path, f"tipo {type(v).__name__}, se esperaba {names}")]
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
        if "exclusiveMaximum" in s and v >= s["exclusiveMaximum"]:
            errs.append((path, f"{v} debe ser < {s['exclusiveMaximum']}"))
    if isinstance(v, dict):
        for key in s.get("required", []):
            if key not in v:
                errs.append((path, f"falta el campo obligatorio '{key}'"))
        if len(v) < s.get("minProperties", 0):
            errs.append((path, f"necesita al menos {s['minProperties']} campo(s)"))
        if "maxProperties" in s and len(v) > s["maxProperties"]:
            errs.append((path, f"admite como mucho {s['maxProperties']} campo(s)"))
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
        if "contains" in s and not any(not _manual(s["contains"], item, path, root) for item in v):
            errs.append((path, "ningún elemento cumple la condición obligatoria (contains)"))
    return errs


# --------------------------------------------------------------------------- levels
def piece(ctx: Context, ref: str) -> dict | None:
    return (ctx.levels.get("piezas") or {}).get(ref)


def _entries(ctx: Context, ref: str, platform: str) -> list[dict] | None:
    p = piece(ctx, ref)
    if p is None:
        return None
    val = p.get(platform)
    if val is None:
        return [{"nivel": NOT_APPLICABLE}]
    if isinstance(val, str):
        return [{"nivel": val}]
    return [dict(e) for e in val]


def _matches(entry: dict, instruments: list[str], variant: str | None, action: str | None) -> bool:
    if "instrumentos" in entry and not set(instruments) <= set(entry["instrumentos"]):
        return False
    if "variantes" in entry and variant not in entry["variantes"]:
        return False
    if "accion" in entry and action not in entry["accion"]:
        return False
    return True


def level_for_use(ctx: Context, ref: str, platform: str, instruments: list[str], variant: str | None = None,
                  action: str | None = None) -> tuple[str | None, str]:
    """Operative level: first operable entry whose selectors match. (None, why) if there is none."""
    entries = _entries(ctx, ref, platform)
    if entries is None:
        return None, f"{ref} no existe en niveles.yml"
    for e in entries:
        if e.get("operativo") is False or e.get("solo_evidencia"):
            continue
        if _matches(e, instruments, variant, action):
            return e["nivel"], e.get("texto", "")
    return None, (f"{ref} no tiene nivel en {platform} para {', '.join(instruments)}"
                  + (f" con la variante {variant}" if variant else ""))


def level_for_evidence(ctx: Context, ref: str, platform: str, instruments: list[str]) -> str | None:
    """Best level among the entries that apply to these instruments, evidence-only entries included."""
    entries = _entries(ctx, ref, platform)
    if not entries:
        return None
    found = [e["nivel"] for e in entries if e.get("operativo") is not False
             and ("instrumentos" not in e or set(instruments) <= set(e["instrumentos"]))]
    return min(found, key=lambda lv: RANK[lv]) if found else None


def _use(ctx: Context, ref: str, where: str, doc: dict, errors: list[str], warnings: list[str],
         variant: str | None = None, action: str | None = None, quiet_weak: bool = False) -> str | None:
    platform, shadow = doc.get("platform"), bool(doc.get("shadow"))
    instruments = doc.get("instruments") or []
    if ref.startswith("NEW_"):
        warnings.append(f"{where}: tipo de día nuevo {ref}: cuenta como ensayo y necesita su propio preregistro")
        return None
    level, why = level_for_use(ctx, ref, platform, instruments, variant, action)
    lab = ctx.label
    if level is None:
        errors.append(f"{where}: {why}")
    elif level == GARBAGE:
        (warnings if shadow else errors).append(
            f"{where}: {ref} es basura {lab.get(GARBAGE, '')} en {platform}"
            + (f" ({why})" if why else "") + (" (permitido solo en modo sombra)" if shadow else ""))
    elif level == UNTESTABLE:
        errors.append(f"{where}: {ref} no es comprobable hoy {lab.get(UNTESTABLE, '')} ({why or 'faltan datos'}): "
                      "no puede operar")
    elif level == NOT_APPLICABLE:
        errors.append(f"{where}: {ref} no aplica en {platform}; un contexto de otro mercado no vale sin probarlo")
    elif level == NOT_TESTED:
        msg = f"{where}: {ref} no está probado en {platform}: es un diseño nuevo y cuenta como ensayo"
        (warnings if doc.get("catalog_ref") == "NEW" else errors).append(
            msg + ("" if doc.get("catalog_ref") == "NEW" else " (usa catalog_ref NEW)"))
    elif level == WEAK and not quiet_weak:
        warnings.append(f"{where}: {ref} es débil {lab.get(WEAK, '')}" + (f" ({why})" if why else "")
                        + ": solo como hipótesis preregistrada aparte o reductor")
    return level


def _get(doc: Any, dotted: str) -> Any:
    node = doc
    for part in dotted.split("."):
        if not isinstance(node, dict) or part not in node:
            return None
        node = node[part]
    return node


def _one_key(obj: Any) -> tuple[str | None, dict]:
    if isinstance(obj, dict) and len(obj) == 1:
        k = next(iter(obj))
        return k, obj[k] if isinstance(obj[k], dict) else {}
    return None, {}


# --------------------------------------------------------------------------- semantic layer
def semantic(doc: dict, stem: str, ctx: Context) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    platform = doc.get("platform")
    if platform not in PLATFORMS:
        return errors, warnings  # the schema layer already reported it
    dt, limits = ctx.dt, ctx.limits
    horizon = doc.get("horizon")
    intraday = horizon == "intraday"
    instruments = doc.get("instruments") or []
    setup = doc.get("setup") or {}
    exits = doc.get("exits") or {}
    sizing = doc.get("sizing") or {}
    costs = doc.get("costs") or {}
    purpose = doc.get("purpose")
    status = doc.get("status")
    shadow = bool(doc.get("shadow"))

    if doc.get("id") != stem:
        errors.append(f"id '{doc.get('id')}' no coincide con el nombre del archivo '{stem}'")
    if platform == SPOT and intraday and not dt["risk_per_trade_pct"][SPOT].get("intraday_allowed", False):
        errors.append("horizon: el day trading en spot de Binance es basura (19-24 pb de ida y vuelta y sin cortos)")
    if intraday and (doc.get("executable_by") or {}).get("status") != "not_built":
        warnings.append("executable_by: el motor de sesión de la spec 006 aún no existe; la plantilla es un preregistro")

    _check_day_types(doc, ctx, errors, warnings)
    _check_setup(doc, ctx, errors, warnings)
    _check_filters(doc, ctx, errors, warnings)
    _check_exits(doc, ctx, errors, warnings)
    _check_sizing(doc, ctx, errors, warnings)
    _check_vetoes(doc, ctx, errors, warnings)
    _check_costs(doc, ctx, errors, warnings)
    _check_execution_condition(doc, ctx, errors, warnings)
    _check_retirement(doc, ctx, errors, warnings)
    _check_preregistration(doc, ctx, errors, warnings)

    # Evidence: the declared level may not be better than the real one.
    for i, ev in enumerate((doc.get("hypothesis") or {}).get("evidence") or []):
        ref, claimed = ev.get("ref", ""), CLAIM.get(ev.get("level"))
        if piece(ctx, ref) is None:
            errors.append(f"hypothesis/evidence/{i}: {ref} no existe en niveles.yml")
            continue
        real = level_for_evidence(ctx, ref, platform, instruments)
        if real is None or real in (GARBAGE, UNTESTABLE, NOT_APPLICABLE, NOT_TESTED):
            errors.append(f"hypothesis/evidence/{i}: {ref} es '{real or 'sin nivel'}' en {platform}: no es evidencia")
        elif claimed is not None and RANK[claimed] < RANK[real]:
            errors.append(f"hypothesis/evidence/{i}: {ref} se declara '{ev.get('level')}' pero niveles.yml lo tiene "
                          f"como '{real}'")

    max_trades = doc.get("max_trades_per_day")
    if intraday and isinstance(max_trades, int) and max_trades > dt["max_trades_per_day"]["intraday"]:
        errors.append(f"max_trades_per_day: {max_trades} supera el máximo intradía de config/daytrade_risk.yml "
                      f"({dt['max_trades_per_day']['intraday']})")
    if len(instruments) > 1 and intraday:
        warnings.append(f"instruments: {len(instruments)} instrumentos = {len(instruments)} ensayos en el log")
    if shadow:
        warnings.append("shadow: true: solo registra señales, nunca envía órdenes")
    if purpose == "execution_validation" and intraday:
        warnings.append("purpose execution_validation en intradía: no busca edge y no cuenta como evidencia")
    if status in LATER_STATUSES and not doc.get("retirement"):
        errors.append("retirement: obligatoria desde status preregistered (H21)")
    return errors, warnings


def _check_day_types(doc: dict, ctx: Context, errors: list[str], warnings: list[str]) -> None:
    platform = doc.get("platform")
    available = set(ctx.dt["calendars"]["events_available"])
    rules = doc.get("day_types") or []
    catch_all = None
    for i, dt_rule in enumerate(rules):
        where = f"day_types/{i}"
        ref, action = dt_rule.get("ref", ""), dt_rule.get("action")
        detector, params = _one_key(dt_rule.get("when"))
        if catch_all is not None:
            errors.append(f"{where}: regla inalcanzable: la regla {catch_all} ya cubre todos los días y decide antes")
        if detector in ("xnys_session", "daily_bar_close") and action == "trade":
            catch_all = i
        if dt_rule.get("post_hoc"):
            warnings.append(f"{where}: {ref} es post hoc: exige datos nuevos y su propio preregistro")
        if detector == "event_day" and params.get("event") not in available:
            errors.append(f"{where}: el evento {params.get('event')} no tiene calendario en "
                          f"{ctx.dt['calendars']['events']} {ctx.label.get(UNTESTABLE, '')}")
        if ref.startswith("NEW_"):
            _use(ctx, ref, where, doc, errors, warnings)
            continue
        p = piece(ctx, ref)
        if p is None:
            errors.append(f"{where}: {ref} no existe en niveles.yml")
            continue
        if detector not in (p.get("detectores") or []):
            errors.append(f"{where}: {ref} no se calcula con el detector '{detector}' (niveles.yml: "
                          f"{p.get('detectores')})")
        if detector == "event_day" and p.get("eventos") and params.get("event") not in p["eventos"]:
            errors.append(f"{where}: {ref} cubre {p['eventos']}, no {params.get('event')}")
        _use(ctx, ref, where, doc, errors, warnings, action=action)
        for path, tested in (p.get("probado") or {}).items():
            value = _get(dt_rule, path)
            if value is not None and value != tested:
                warnings.append(f"{where}: {path} = {value!r} y se probó con {tested!r}: es una variante nueva y "
                                "cuenta como ensayo")
        if detector == "gap_atr":
            cfd = all(str(params.get(k, "")).startswith("cfd_") for k in ("open_price", "prev_close"))
            if platform == MT5 and (params.get("atr") != "atr14_rth_wilder" or not cfd):
                errors.append(f"{where}: en US100 el gap se mide con atr14_rth_wilder y los precios regulares del CFD "
                              "(cfd_rth_open_m1, cfd_rth_prev_close_m1), no con velas D1 de 24 h (H15)")
            if platform != MT5 and (cfd or params.get("atr") == "atr14_rth_wilder"):
                errors.append(f"{where}: en Binance el gap no usa precios ni ATR del CFD")
    if platform == FUT and doc.get("horizon") == "intraday" and not any(
            r.get("ref") == "B8" and r.get("action") == "skip" for r in rules):
        errors.append("day_types: falta el veto de fin de semana (B8 → skip): sin apertura de NY no hay setup")


def _check_setup(doc: dict, ctx: Context, errors: list[str], warnings: list[str]) -> None:
    setup = doc.get("setup") or {}
    ref, variant = setup.get("piece", ""), setup.get("variant")
    p = piece(ctx, ref)
    if p is None:
        errors.append(f"setup: {ref} no existe en niveles.yml")
        return
    catalogued = p.get("variantes_setup") or {}
    if catalogued and variant not in catalogued:
        msg = (f"setup/variant: {variant} no está catalogada para {ref} ({', '.join(catalogued)}): una variante nueva "
               "cuenta como ensayo y necesita su ficha y su nivel en niveles.yml")
        (warnings if doc.get("catalog_ref") == "NEW" else errors).append(msg)
    elif variant in catalogued:
        for path, expected in (catalogued[variant].get("definicion") or {}).items():
            value = _get(doc, path)
            if value != expected:
                errors.append(f"setup: la variante {variant} exige {path} = {expected!r} (la plantilla dice {value!r})")
    _use(ctx, ref, "setup", doc, errors, warnings, variant=variant)
    entry = setup.get("entry") or {}
    if entry.get("order") == "limit_post_only" and "bars" not in (entry.get("valid") or {}):
        errors.append("setup/entry: una entrada limit_post_only caduca en un número de velas (valid.bars)")
    window = setup.get("entry_window") or {}
    if doc.get("platform") == MT5 and doc.get("horizon") == "intraday" and window.get("tz") == "America/New_York":
        hours = ctx.dt["session_et"][MT5]
        if window.get("start", "99:99") < hours["no_entries_before"]:
            errors.append(f"setup/entry_window: sin entradas antes de las {hours['no_entries_before']} ET "
                          "(config/daytrade_risk.yml)")
        if window.get("end", "00:00") > hours["last_entry"]:
            errors.append(f"setup/entry_window: la última entrada en US100 es a las {hours['last_entry']} ET")
        until = (entry.get("valid") or {}).get("until_et")
        if until and until > hours["last_entry"]:
            errors.append(f"setup/entry/valid: las órdenes de entrada caducan como tarde a las {hours['last_entry']} ET")


def _check_filters(doc: dict, ctx: Context, errors: list[str], warnings: list[str]) -> None:
    platform, intraday = doc.get("platform"), doc.get("horizon") == "intraday"
    cfg = ctx.dt["filters"]
    filters = doc.get("filters") or []
    refs = [f.get("ref", "") for f in filters]
    for need in ("F3", "F14", "F15", "F16"):
        if need not in refs:
            errors.append(f"filters: falta {need} (obligatorio)")
    if len(set(refs)) != len(refs):
        warnings.append("filters: hay filtros repetidos; dos piezas que tapan el mismo riesgo solo añaden grados de "
                        "libertad")
    for i, f in enumerate(filters):
        where, ref = f"filters/{i}", f.get("ref", "")
        p = piece(ctx, ref)
        if p is None:
            errors.append(f"{where}: {ref} no existe en niveles.yml")
            continue
        if p.get("via_veto"):
            errors.append(f"{where}: {ref} se declara en news_vetoes (evento {p['via_veto']}), no en filters")
            continue
        kind, params = _one_key(f.get("check"))
        if kind != p.get("chequeo"):
            errors.append(f"{where}: {ref} se implementa con el chequeo '{p.get('chequeo')}', no con '{kind}'")
        _use(ctx, ref, where, doc, errors, warnings)
        if not intraday:
            continue
        if kind == "cost_to_r_max" and params.get("max_cost_r", 0) > cfg["F1"]["max_cost_to_r"]:
            errors.append(f"{where}: max_cost_r {params.get('max_cost_r')} es más laxo que F1 "
                          f"({cfg['F1']['max_cost_to_r']})")
        if kind == "spread_max":
            if params.get("max_multiple_of_minute_median", 0) > cfg["F2"]["max_spread_multiple_of_minute_median"]:
                errors.append(f"{where}: el múltiplo de la mediana es más laxo que F2 "
                              f"({cfg['F2']['max_spread_multiple_of_minute_median']})")
            if platform == MT5 and params.get("max_round_trip_bp", 0) > cfg["F2"]["max_round_trip_bp_us100"]:
                errors.append(f"{where}: ida y vuelta máxima {params.get('max_round_trip_bp')} pb es más laxa que F2 "
                              f"({cfg['F2']['max_round_trip_bp_us100']} pb)")
        if kind == "anomaly_pause" and params.get("max_spread_multiple_of_median", 0) > cfg["F8"][
                "max_spread_multiple_of_median"]:
            errors.append(f"{where}: el múltiplo de spread anómalo es más laxo que F8 "
                          f"({cfg['F8']['max_spread_multiple_of_median']})")
        if kind == "data_complete" and params.get("max_tick_age_s", 0) > cfg["F14"]["max_tick_age_s"]:
            errors.append(f"{where}: un dato de {params.get('max_tick_age_s')} s es más viejo de lo que admite F14 "
                          f"({cfg['F14']['max_tick_age_s']} s)")
        if kind == "kill_switch" and params.get("max_trades_per_day") != doc.get("max_trades_per_day"):
            errors.append(f"{where}: F16 dice {params.get('max_trades_per_day')} operaciones al día y max_trades_per_day "
                          f"{doc.get('max_trades_per_day')}")
    if platform == FUT and (doc.get("setup") or {}).get("piece") == "E3" and "F1" in refs:
        warnings.append("filters: en el ORB de cripto, F1 deja solo las sesiones de stop ancho, que no tienen edge")


def _check_exits(doc: dict, ctx: Context, errors: list[str], warnings: list[str]) -> None:
    platform, intraday = doc.get("platform"), doc.get("horizon") == "intraday"
    exits = doc.get("exits") or {}
    stop = exits.get("stop") or {}
    ref = stop.get("ref", "")
    p = piece(ctx, ref)
    if p is None:
        errors.append(f"exits/stop: {ref} no existe en niveles.yml")
    else:
        kind, params = _one_key(stop.get("kind"))
        if kind not in (p.get("tipos_stop") or []):
            errors.append(f"exits/stop: {ref} se implementa con {p.get('tipos_stop')}, no con '{kind}'")
        _use(ctx, ref, "exits/stop", doc, errors, warnings)
        if kind in ("atr_multiple", "daily_catastrophe_atr") and platform != MT5 and \
                params.get("atr") != "atr14_utc_daily_wilder":
            errors.append("exits/stop: en Binance el ATR del stop es atr14_utc_daily_wilder")
    order_type = {MT5: "mt5_sl", FUT: "stop_market_reduce_only", SPOT: "stop_loss_spot"}[platform]
    if stop.get("order_type") != order_type:
        errors.append(f"exits/stop: en {platform} el stop es {order_type}")
    if platform == FUT and "working_type" not in stop:
        errors.append("exits/stop: en futuros hay que fijar working_type (mark_price o contract_price)")
    if platform == MT5 and stop.get("max_unprotected_s", 0) != 0:
        errors.append("exits/stop: en MT5 el stop va en la propia orden (sl): max_unprotected_s = 0")
    time_exit = exits.get("time_exit")
    if intraday:
        if not isinstance(time_exit, dict):
            errors.append("exits/time_exit: una combinación intradía sale por tiempo el mismo día")
        else:
            latest = ctx.dt["session_et"].get(platform, {}).get("time_exit_latest")
            if time_exit.get("tz") != "America/New_York":
                errors.append("exits/time_exit: la salida intradía se fija en hora de Nueva York")
            elif latest and time_exit.get("at", "99:99") > latest:
                errors.append(f"exits/time_exit: {time_exit.get('at')} ET es tarde; como muy tarde {latest} ET "
                              "(config/daytrade_risk.yml)")
    trailing = exits.get("trailing")
    if doc.get("horizon") == "multi_day" and not isinstance(trailing, dict):
        errors.append("exits/trailing: un motor de varios días sale con trailing (S4)")
    if isinstance(trailing, dict):
        tp = piece(ctx, trailing.get("ref", "")) or {}
        tkind, _ = _one_key(trailing.get("kind"))
        if tkind not in (tp.get("tipos_trailing") or []):
            errors.append(f"exits/trailing: tipo de trailing '{tkind}' no catalogado ({tp.get('tipos_trailing')})")
        _use(ctx, trailing.get("ref", ""), "exits/trailing", doc, errors, warnings)
    if (exits.get("breakeven") or {}).get("enabled"):
        warnings.append("exits/breakeven: S5 bajó el bruto en los 4 ORB de cripto; solo como variante preregistrada "
                        "aparte")
    target = exits.get("take_profit_r")
    if isinstance(target, (int, float)) and target < 10:
        errors.append(f"exits/take_profit_r: un objetivo fijo de {target}R es basura (S6): corta la cola que paga")
    elif target is not None:
        warnings.append("exits/take_profit_r: un objetivo de 10R o más casi no cambia nada; lo recomendado es ninguno")


def kelly_cap_pct(mean: float, sd: float, kelly_fraction: float, haircut: float) -> float:
    """P4 ceiling in % of capital: kelly_fraction × haircut × mean / sd² (mean and sd in R per trade)."""
    return 100.0 * kelly_fraction * haircut * mean / (sd * sd)


def _check_sizing(doc: dict, ctx: Context, errors: list[str], warnings: list[str]) -> None:
    platform, intraday = doc.get("platform"), doc.get("horizon") == "intraday"
    dt, limits = ctx.dt, ctx.limits
    sizing = doc.get("sizing") or {}
    instruments = doc.get("instruments") or []
    risk = sizing.get("per_trade_risk_pct")
    if sizing.get("method") == "fixed_fractional" and not isinstance(risk, (int, float)):
        errors.append("sizing: riesgo fijo (P1) sin per_trade_risk_pct")
    if isinstance(risk, (int, float)):
        code_cap = 100 * limits["exposure"]["max_risk_per_trade_major"]
        if risk > code_cap:
            errors.append(f"sizing: {risk} % supera el techo en código ({code_cap:.2f} %, config/risk_limits.yml)")
        if platform == MT5:
            cfg = dt["risk_per_trade_pct"][MT5]
            if risk > cfg["max"]:
                errors.append(f"sizing: {risk} % por operación supera el máximo de US100 de config/daytrade_risk.yml "
                              f"({cfg['max']} %)")
            elif risk > cfg["default"]:
                warnings.append(f"sizing: {risk} % está por encima del riesgo por defecto de US100 ({cfg['default']} %)")
        elif platform == FUT and intraday and risk > dt["risk_per_trade_pct"][FUT]["intraday_max"]:
            errors.append(f"sizing: {risk} % por operación supera el máximo de cripto intradía de "
                          f"config/daytrade_risk.yml ({dt['risk_per_trade_pct'][FUT]['intraday_max']} %)")
        elif platform in (FUT, SPOT) and not intraday:
            majors = set(limits["leverage"]["majors"])
            key = "max_risk_per_trade_major" if set(instruments) <= majors else "max_risk_per_trade_alt"
            if risk > 100 * limits["exposure"][key]:
                errors.append(f"sizing: {risk} % supera {key} de config/risk_limits.yml")
    lev = (sizing.get("leverage_cap") or {}).get("max_effective")
    if isinstance(lev, (int, float)):
        if platform == MT5:
            cap, src = dt["leverage"][MT5]["max_effective"], "leverage.mt5"
        elif platform == SPOT:
            cap, src = dt["leverage"][SPOT]["max_effective"], "leverage.binance_spot"
        elif set(instruments) <= set(limits["leverage"]["majors"]):
            cap, src = dt["leverage"][FUT]["max_effective_majors"], "leverage.binance_futures.max_effective_majors"
        else:
            cap, src = dt["leverage"][FUT]["max_effective_alts"], "leverage.binance_futures.max_effective_alts"
        cap = min(cap, limits["leverage"]["account_max_leverage"])
        if lev > cap + 1e-12:
            errors.append(f"sizing/leverage_cap: {lev}x supera el techo de config/daytrade_risk.yml ({src} = {cap}x)")

    kp, kcfg = sizing.get("kelly_p4"), dt["kelly_p4"]
    if kp is None:
        if doc.get("purpose") != "execution_validation":
            errors.append("sizing/kelly_p4: P4 es obligatorio salvo con purpose execution_validation (H23)")
    elif isinstance(kp, dict):
        mean, sd = kp.get("edge_net_mean"), kp.get("edge_net_sd")
        lo, hi = kp.get("edge_net_ci95_low"), kp.get("edge_net_ci95_high")
        if all(isinstance(x, (int, float)) for x in (mean, sd, lo, hi)) and sd > 0:
            if not lo <= mean <= hi:
                errors.append("sizing/kelly_p4: el edge medio no está dentro de su IC95")
            cap_mean = kelly_cap_pct(mean, sd, kcfg["kelly_fraction"], kcfg["edge_haircut"])
            cap_low = kelly_cap_pct(lo, sd, kcfg["kelly_fraction"], kcfg["edge_haircut"])
            tol = kcfg["tolerance_pct"]
            for name, declared, real in (("cap_at_mean_pct", kp.get("cap_at_mean_pct"), cap_mean),
                                         ("cap_at_ci95_low_pct", kp.get("cap_at_ci95_low_pct"), cap_low)):
                if not isinstance(declared, (int, float)) or abs(declared - real) > tol:
                    errors.append(f"sizing/kelly_p4: {name} = {declared} no coincide con el recalculado ({real:.3f} %); "
                                  "fórmula y fracciones en config/daytrade_risk.yml (kelly_p4)")
            caps = {"mean": cap_mean, "ci95_low": cap_low}
            binding = caps[kcfg["apply_at"]]
            if isinstance(risk, (int, float)):
                if binding <= 0:
                    errors.append(f"sizing/kelly_p4: con el edge en '{kcfg['apply_at']}' el techo P4 es "
                                  f"{binding:.3f} %: P4 no deja operar")
                elif risk > binding + tol:
                    errors.append(f"sizing/kelly_p4: el riesgo de {risk} % supera el techo P4 ({binding:.3f} % con el "
                                  f"edge en '{kcfg['apply_at']}'); declara el riesgo que el motor aplicará")
                warn_cap = caps[kcfg["warn_at"]]
                if risk > warn_cap + tol:
                    warnings.append(f"sizing/kelly_p4: con el edge en el límite inferior del IC95 el techo P4 es "
                                    f"{warn_cap:.3f} %, por debajo del riesgo de {risk} %")
        for token in re.findall(r"[\w./-]+\.(?:json|md|csv|py|yml)", str(kp.get("source", ""))):
            if not (REPO / token).exists():
                warnings.append(f"sizing/kelly_p4: la fuente {token} no existe en el repo")
    jb = sizing.get("joint_budget")
    anchor = (doc.get("setup") or {}).get("session_anchor")
    if isinstance(jb, dict):
        group = jb.get("group")
        gcfg = dt["joint_budget"].get(group)
        if gcfg is None:
            errors.append(f"sizing/joint_budget: el grupo '{group}' no existe en config/daytrade_risk.yml")
        else:
            if doc.get("id") not in gcfg.get("priority", []):
                warnings.append(f"sizing/joint_budget: '{doc.get('id')}' no está en la lista de prioridad de {group}: "
                                "el motor no le reservará riesgo (H33)")
            if isinstance(risk, (int, float)) and risk > gcfg["max_total_risk_pct"]:
                errors.append(f"sizing: {risk} % supera por sí solo el presupuesto conjunto de {group}")
    elif doc.get("horizon") == "intraday" and anchor == "nyse_open":
        errors.append("sizing/joint_budget: todo lo que opera la apertura de NY comparte el presupuesto P7 (ny_open)")


def _check_vetoes(doc: dict, ctx: Context, errors: list[str], warnings: list[str]) -> None:
    platform, intraday = doc.get("platform"), doc.get("horizon") == "intraday"
    available = set(ctx.dt["calendars"]["events_available"]) | {"EXCHANGE_INCIDENT"}
    vetoes = doc.get("news_vetoes") or []
    for i, v in enumerate(vetoes):
        if v.get("event") not in available:
            errors.append(f"news_vetoes/{i}: {v.get('event')} no tiene calendario automatizable {ctx.label.get(UNTESTABLE, '')}")
        if v.get("scope") == "window" and not {"window_minutes_before", "window_minutes_after"} <= set(v):
            errors.append(f"news_vetoes/{i}: un veto de ventana necesita los minutos antes y después")
    for i, ev in enumerate(doc.get("news_watch") or []):
        if ev not in available:
            errors.append(f"news_watch/{i}: {ev} no tiene calendario automatizable")
    if not intraday:
        return
    order = {"opening_setup": 0, "full_day": 1}
    for event, rule in ctx.dt["vetoes"].items():
        if not isinstance(rule, dict) or platform not in rule.get("platforms", []):
            continue
        found = [v for v in vetoes if v.get("event") == event]
        need = rule["required_scope"]
        if not found:
            errors.append(f"news_vetoes: en {platform} intradía el veto de {event} ({rule.get('piece')}, "
                          f"{need}) es obligatorio")
            continue
        scope = found[0].get("scope")
        if order.get(scope, -1) < order.get(need, 0):
            errors.append(f"news_vetoes: el veto de {event} debe cubrir al menos '{need}' ({rule.get('piece')})")
        elif scope != need:
            warnings.append(f"news_vetoes: el veto de {event} es '{scope}', más estricto que {rule.get('piece')} "
                            f"('{need}'). Con un solo setup al día es lo mismo; divergencia de texto señalada al "
                            "editor del catálogo (H20)")


def _check_costs(doc: dict, ctx: Context, errors: list[str], warnings: list[str]) -> None:
    platform = doc.get("platform")
    costs = doc.get("costs") or {}
    cfg = ctx.dt["costs"]
    entry_order = ((doc.get("setup") or {}).get("entry") or {}).get("order")
    ein, eout = costs.get("entry") or {}, costs.get("exit") or {}
    parts = [ein.get(k) for k in ("commission_bp", "spread_bp", "slippage_bp")] + \
            [eout.get(k) for k in ("commission_bp", "spread_bp", "slippage_bp")]
    rt = costs.get("round_trip_bp")
    if all(isinstance(x, (int, float)) for x in parts) and isinstance(rt, (int, float)):
        total = sum(parts)
        if abs(total - rt) > 0.01:
            errors.append(f"costs: round_trip_bp = {rt} pero la suma de comisión, spread y slippage de los dos lados "
                          f"es {total:.2f} (H25: ni contar dos veces ni omitir)")
    scenario = costs.get("decision_scenario")
    if scenario == "mixed_with_fill_model" and entry_order != "limit_post_only":
        errors.append("costs: el escenario mixto exige una entrada limit_post_only con modelo de llenado")
    if scenario == "taker" and entry_order == "limit_post_only":
        errors.append("costs: una entrada limit_post_only no se decide con el escenario taker")
    if scenario == "measured_spread" and platform != MT5:
        errors.append("costs: measured_spread solo existe en MT5")
    if platform == FUT:
        f = cfg[FUT]
        maker_in = entry_order == "limit_post_only"
        floor_in = f["maker_fee_bp"] if maker_in else f["taker_fee_bp"]
        if ein.get("commission_bp", 0) < floor_in:
            errors.append(f"costs/entry: comisión {ein.get('commission_bp')} pb por debajo de la de la plataforma "
                          f"({floor_in} pb, config/daytrade_risk.yml)")
        if not maker_in and ein.get("slippage_bp", 0) + ein.get("spread_bp", 0) < f["taker_slippage_bp_min"]:
            errors.append(f"costs/entry: una entrada taker paga al menos {f['taker_slippage_bp_min']} pb de slippage")
        if eout.get("commission_bp", 0) < f["taker_fee_bp"]:
            errors.append(f"costs/exit: las salidas (stop o tiempo) son taker: comisión >= {f['taker_fee_bp']} pb")
        if eout.get("slippage_bp", 0) + eout.get("spread_bp", 0) < f["taker_slippage_bp_min"]:
            errors.append(f"costs/exit: una salida taker paga al menos {f['taker_slippage_bp_min']} pb de slippage")
        if costs.get("funding") != "per_settlement_crossed":
            errors.append("costs/funding: en perpetuos el funding se cobra en cada liquidación cruzada")
    elif platform == SPOT:
        f = cfg[SPOT]
        floor = min(f["taker_fee_bp"], f["taker_fee_bnb_bp"])
        for side, c in (("entry", ein), ("exit", eout)):
            if c.get("commission_bp", 0) < floor:
                errors.append(f"costs/{side}: comisión por debajo de la de spot ({floor} pb con BNB)")
            elif c.get("commission_bp", 0) < f["taker_fee_bp"]:
                warnings.append(f"costs/{side}: la comisión supone el descuento de BNB; confírmalo en la cuenta")
            if c.get("slippage_bp", 0) + c.get("spread_bp", 0) < f["taker_slippage_bp_min"]:
                errors.append(f"costs/{side}: un lado taker paga al menos {f['taker_slippage_bp_min']} pb de slippage")
        if costs.get("funding") != "not_applicable":
            errors.append("costs/funding: spot no paga funding")
    elif platform == MT5:
        f = cfg["mt5_us100"]
        if isinstance(rt, (int, float)):
            if rt < f["round_trip_bp_optimistic"] - 1e-9:
                errors.append(f"costs: {rt} pb es más optimista que la cota del catálogo ({f['round_trip_bp_optimistic']} "
                              "pb); usa el coste medido en la demo")
            if rt > f["max_round_trip_bp"]:
                errors.append(f"costs: con {rt} pb de ida y vuelta F2 no dejaría operar ({f['max_round_trip_bp']} pb)")
        if ein.get("slippage_bp", 0) == 0 and eout.get("slippage_bp", 0) == 0:
            warnings.append("costs: sin slippage: es una cota optimista; manda la condición medida (measured_condition)")
        if costs.get("funding") != "not_applicable":
            errors.append("costs/funding: el CFD intradía no paga swap si cierra antes del cierre")
        mc = costs.get("measured_condition")
        if not isinstance(mc, dict):
            errors.append("costs/measured_condition: en MT5 el coste se decide con el coste medido en la demo (H24)")
        else:
            if mc.get("statistic") != f["measured_statistic"]:
                errors.append(f"costs/measured_condition: el estadístico es {f['measured_statistic']} "
                              "(config/daytrade_risk.yml)")
            if mc.get("min_sessions", 0) < f["measured_min_sessions"]:
                errors.append(f"costs/measured_condition: hacen falta al menos {f['measured_min_sessions']} sesiones")
            if entry_order == "stop_at_level" and mc.get("min_stop_fills", 0) < f["measured_min_sessions"]:
                errors.append(f"costs/measured_condition: una entrada con órdenes stop necesita al menos "
                              f"{f['measured_min_sessions']} fills para medir su slippage")
            limit = f["max_round_trip_bp"]
            be_ci = costs.get("breakeven_ci95_bp")
            if isinstance(be_ci, list) and len(be_ci) == 2:
                limit = min(limit, be_ci[0])
            if mc.get("max_round_trip_bp", 0) > limit + 1e-9:
                errors.append(f"costs/measured_condition: admite {mc.get('max_round_trip_bp')} pb, por encima de "
                              f"{limit} pb (F2 o el límite inferior del IC95 del coste de equilibrio)")
            fb = mc.get("fallback_id")
            if fb == doc.get("id"):
                errors.append("costs/measured_condition: fallback_id no puede ser la propia combinación")
            elif fb and ctx.known_ids and fb not in ctx.known_ids:
                warnings.append(f"costs/measured_condition: fallback_id {fb} no está en ejemplos/")
    be, be_ci = costs.get("breakeven_round_trip_bp"), costs.get("breakeven_ci95_bp")
    if isinstance(be, (int, float)) and isinstance(rt, (int, float)) and rt >= be:
        errors.append(f"costs: el coste declarado ({rt} pb) ya iguala o supera el de equilibrio ({be} pb)")
    if isinstance(be, (int, float)) and isinstance(be_ci, list) and len(be_ci) == 2 and not be_ci[0] <= be <= be_ci[1]:
        errors.append("costs: el coste de equilibrio no está dentro de su IC95")
    if "costs_x2" not in (costs.get("robustness") or []):
        errors.append("costs/robustness: costes x2 es obligatorio (constitución I)")


def _check_execution_condition(doc: dict, ctx: Context, errors: list[str], warnings: list[str]) -> None:
    ec = doc.get("execution_condition")
    entry_order = ((doc.get("setup") or {}).get("entry") or {}).get("order")
    if doc.get("platform") == FUT and entry_order == "limit_post_only" and not isinstance(ec, dict):
        warnings.append("execution_condition: sin condición de ejecución medida, la elección de versión no queda "
                        "fijada antes (H24)")
    if isinstance(ec, dict):
        if ec.get("min_sessions", 0) < ctx.dt["costs"]["mt5_us100"]["measured_min_sessions"]:
            errors.append("execution_condition: menos sesiones de medida que el mínimo de config/daytrade_risk.yml")
        fb = ec.get("fallback_id")
        if fb == doc.get("id"):
            errors.append("execution_condition: fallback_id no puede ser la propia combinación")
        elif fb and ctx.known_ids and fb not in ctx.known_ids:
            warnings.append(f"execution_condition: fallback_id {fb} no está en ejemplos/")


def retirement_floor(mean: float, sd: float, block_trades: int, quantile: float) -> float:
    """Normal approximation of the `quantile` percentile of the mean of `block_trades` trades."""
    return mean - NormalDist().inv_cdf(1.0 - quantile) * sd / math.sqrt(block_trades)


def _check_retirement(doc: dict, ctx: Context, errors: list[str], warnings: list[str]) -> None:
    ret = doc.get("retirement")
    if not isinstance(ret, dict):
        return
    cfg = ctx.dt["retirement"]
    if ret.get("block_trades") != cfg["block_trades"]:
        errors.append(f"retirement: block_trades = {ret.get('block_trades')}; config/daytrade_risk.yml fija "
                      f"{cfg['block_trades']}")
    if ret.get("max_drawdown_capital_pct", 0) > cfg["max_drawdown_capital_pct"]:
        errors.append(f"retirement: la pérdida máxima de la combinación supera la de config "
                      f"({cfg['max_drawdown_capital_pct']} % del capital)")
    method = ret.get("floor_method")
    kp = (doc.get("sizing") or {}).get("kelly_p4")
    if method == "not_applicable":
        if doc.get("purpose") != "execution_validation" or ret.get("block_floor_r") is not None:
            errors.append("retirement: floor_method not_applicable solo con purpose execution_validation y suelo null")
    elif method == "normal_approx_p05":
        if not isinstance(kp, dict):
            errors.append("retirement: el suelo se calcula con los insumos de sizing.kelly_p4, que faltan")
        elif isinstance(ret.get("block_trades"), int):
            floor = retirement_floor(kp["edge_net_mean"], kp["edge_net_sd"], ret["block_trades"],
                                     cfg["block_floor_quantile"])
            declared = ret.get("block_floor_r")
            if not isinstance(declared, (int, float)) or abs(declared - floor) > TOL:
                errors.append(f"retirement: block_floor_r = {declared} no coincide con el recalculado ({floor:.3f} R)")


def _check_preregistration(doc: dict, ctx: Context, errors: list[str], warnings: list[str]) -> None:
    pre = doc.get("preregistration")
    if not isinstance(pre, dict):
        if doc.get("status") in LATER_STATUSES:
            errors.append("preregistration: obligatorio desde status preregistered")
        return
    intraday = doc.get("horizon") == "intraday"
    if intraday and pre.get("trials_log") != "data/trials/daytrade":
        errors.append("preregistration/trials_log: el N de una combinación intradía es el del log de day trading")
    if intraday and pre.get("gate") != "docs/daytrade/catalogo/GATE_INTRADIA.md":
        errors.append("preregistration/gate: una combinación intradía se juzga con GATE_INTRADIA.md")
    if doc.get("catalog_ref") == "NEW" and pre.get("counts_as_trials", 0) < 1:
        errors.append("preregistration: un diseño nuevo cuenta al menos un ensayo")
    metric = pre.get("primary_metric") or {}
    if metric.get("cost_scenario") != (doc.get("costs") or {}).get("decision_scenario"):
        errors.append("preregistration/primary_metric: el escenario de coste no es el de decisión de costs")
    expected = {MT5: "mt5_broker_m1", FUT: "binance_futures_15m", SPOT: "binance_spot_1d"}[doc["platform"]]
    if (pre.get("out_of_sample") or {}).get("forward_source") != expected:
        errors.append(f"preregistration/out_of_sample: en {doc['platform']} la muestra hacia delante es {expected}")
    if (intraday and pre.get("trials_log") == "data/trials/daytrade" and doc.get("status") == "draft"
            and ctx.trials_n is not None and pre.get("trials_n") != ctx.trials_n):
        warnings.append(f"preregistration/trials_n: el log de day trading tiene hoy N = {ctx.trials_n}; "
                        "al preregistrar se usa el N de ese momento")


# --------------------------------------------------------------------------- API and CLI
@dataclass
class Result:
    errors: list[str]
    warnings: list[str]


def validate_document(doc: Any, stem: str, ctx: Context, force_manual: bool = False) -> Result:
    if not isinstance(doc, dict):
        return Result(["el archivo no contiene un objeto"], [])
    errors = schema_errors(doc, ctx.schema, force_manual=force_manual)
    sem_errors, warnings = semantic(doc, stem, ctx)
    return Result(errors + sem_errors, warnings)


def validate_file(path: Path, ctx: Context) -> Result:
    try:
        doc = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        return Result([f"YAML inválido: {exc}"], [])
    return validate_document(doc, Path(path).stem, ctx)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Valida combinaciones contra la plantilla, los niveles y los límites.")
    parser.add_argument("files", nargs="*", type=Path, help="archivos YAML (por defecto, ejemplos/*.yaml)")
    args = parser.parse_args(argv)
    files = args.files or sorted(EXAMPLES_DIR.glob("*.yaml"))
    if not files:
        print("No hay archivos que validar.")
        return 1
    try:
        ctx = load_context()
    except ConfigError as exc:
        print(f"ERROR de configuración: {exc}")
        return 1
    try:
        import jsonschema  # noqa: F401
        engine = "jsonschema (Draft 2020-12)"
    except ImportError:
        engine = "validación manual (jsonschema no está instalado)"
    rel = lambda p: p.relative_to(REPO)  # noqa: E731
    print(f"Plantilla: {SCHEMA_PATH.name} · motor: {engine}")
    print(f"Niveles: {rel(LEVELS_PATH)} · límites: {rel(DAYTRADE_RISK_PATH)} y {rel(RISK_LIMITS_PATH)}")
    if not ctx.dt.get("user_confirmed"):
        print("Aviso: config/daytrade_risk.yml no está confirmado por el usuario (user_confirmed: false).")
    print(f"N del log de day trading: {ctx.trials_n if ctx.trials_n is not None else 'sin dato'} ({ctx.trials_note})\n")
    failed = 0
    for path in files:
        res = validate_file(path, ctx)
        try:
            doc = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
        except yaml.YAMLError:
            doc = {}
        tag = f"({doc.get('catalog_ref', '?')} · {doc.get('platform', '?')})" if isinstance(doc, dict) else ""
        print(f"{'ERROR' if res.errors else 'OK':5} {Path(path).name}  {tag}")
        for msg in res.errors:
            print(f"      ✖ {msg}")
        for msg in res.warnings:
            print(f"      ⚠ {msg}")
        failed += bool(res.errors)
    print(f"\n{len(files) - failed}/{len(files)} combinaciones válidas.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
