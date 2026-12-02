"""H29 and H31 (equity indices, intraday): preregistered trials of the most cited index strategies and of the
"classic" levels, with costs, placebos and Holm over each family.

Commands (run from the repo root):
  python3 -I docs/daytrade/research/13_indices/h29_h31_ensayos.py prereg     # prints the PREREG block and its sha256
  python3 -I docs/daytrade/research/13_indices/h29_h31_ensayos.py register   # registers the 11 trials (once)
  python3 -I docs/daytrade/research/13_indices/h29_h31_ensayos.py run        # computes, writes results, records metrics

Order of work (constitution I and II; data/trials/daytrade/README.md §3):
  1. this file, with the PREREG block below, is committed and pushed BEFORE any of these strategies is computed;
  2. ``register`` refuses to run unless this file is committed and clean, and writes the 11 trial records;
  3. ``run`` refuses to run unless the 11 trials are in the log with the same PREREG sha256.

Rules confirmed in the sources (details in PREREG["fuentes"]; anything not confirmed is marked [VERIFICAR]).
Market data are never committed; their provenance and sha256 are in common13.DATASETS.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common13 as cm  # noqa: E402

SCRIPT = Path(__file__).resolve()

# =====================================================================================================================
# PREREGISTRO (fijado antes de calcular nada de estas estrategias sobre los datos; no se edita después de registrar)
# =====================================================================================================================
PREREG = {
    "version": 1,
    "fecha": "2026-12-02",
    "agente": "indices-intradia",
    "huecos": ["H29", "H31"],
    "fuentes": {
        "GAO_MIM": ("Gao, Han, Li y Zhou (2018), 'Market intraday momentum', JFE 129(2):394-414 [EVIDENCIA, resumen vía "
                    "buscador]: el retorno de la primera media hora, medido desde el cierre del día anterior, predice el "
                    "de la última media hora (SPY 1993-2013, R2 1.6 %); la estrategia de timing con el signo de ese "
                    "retorno da 6.67 % anual con desviación 6.19 %. Que el timing sea largo/corto simétrico (eta = +1 "
                    "si r1 > 0, -1 si r1 < 0) y que use el precio de las 15:30 y el cierre: [VERIFICAR, texto no leído]"),
        "NOISE_AREA": ("Zarattini, Aziz y Barbon (2024-2025), 'Beat the Market', SSRN 4824172 / SFI RP 24-97 [EVIDENCIA "
                       "del resumen: SPY 1 min de 2007-05 a 2024-04, 19.6 % anual neto, Sharpe 1.33]. Reglas tomadas de "
                       "la réplica independiente de Paz Serpa (2026), github.com/PazSheimy/spy-intraday-momentum-oos@"
                       "32fd5a31e793fefae4deae0fb65fc2e4585a7b01, paper/*.tex sha256 6e7e1a778c536cd83e7c7bbe10eb78495612c1c5"
                       "7ea3de9288c1ba0d2e973f82 [EVIDENCIA secundaria]: banda = media de 14 días de |cierre(HH:MM)/apertura"
                       " - 1|; UB = max(apertura, cierre previo)*(1+sigma), LB = min(...)*(1-sigma); decisión cada 30 min "
                       "desde las 10:00; largo si cierre > UB y > VWAP, corto si < LB y < VWAP, si no, plano; cierre al "
                       "final del día; volatilidad objetivo del 2 % diario con tope 4x; 0.0035 USD/acción de comisión y "
                       "0.001 de deslizamiento. La misma réplica da Sharpe 1.34 en 2015-2024 y 0.39 en 2024-05 a 2026-03 "
                       "(media diaria t 0.54). El original ajusta el cierre previo por dividendos; aquí no [OPINIÓN: "
                       "efecto pequeño, ~4 días al año]"),
        "VWAP_TREND": ("Zarattini y Aziz (2023), 'Volume Weighted Average Price (VWAP) The Holy Grail for Day Trading "
                       "Systems', SSRN 4631351 [EVIDENCIA, resumen vía buscador]: QQQ, velas de 1 min, 2018-01-02 a "
                       "2023-09-28; largo mientras la vela cierra por encima del VWAP, corto mientras cierra por debajo, "
                       "todo cerrado al final del día; 671 % neto de comisiones. Sharpe 2.1 y drawdown 9.4 %: [VERIFICAR, "
                       "fuente secundaria]. Esperar 1 minuto tras la apertura y quedar plano 1 minuto antes del cierre: "
                       "[EVIDENCIA secundaria, foro de QuantConnect]. Comisión exacta del paper: [VERIFICAR]"),
        "NIVELES_H31": ("Fórmulas estándar [EVIDENCIA de uso común, sin estudio que las respalde]: pivote clásico "
                        "P=(H+L+C)/3, R1=2P-L, S1=2P-H, R2=P+(H-L), S2=P-(H-L); Camarilla H3=C+1.1*(H-L)/4, "
                        "L3=C-1.1*(H-L)/4; bandas de VWAP = VWAP +- 2 desviaciones típicas ponderadas por volumen. "
                        "Placebo: el de verify_open_setups.py (niveles desplazados U(0.1, 0.5) ATR con signo al azar)"),
    },
    "datos": {k: {"fuente": v["source"], "sha256": v["sha256"]} for k, v in cm.DATASETS.items()},
    "comun": {
        "sesiones": ("XNYS (exchange_calendars 4.11.1), solo sesiones completas 09:30-16:00 ET (las medias jornadas "
                     "quedan fuera, como en el playbook U9); la sesión anterior debe ser la sesión XNYS previa"),
        "muestras": {"SPY": "sesiones de 2001-01-02 a 2026-04-09 (la historia de 2000 solo alimenta la banda)",
                     "QQQ": "2024-08-22 a 2026-08-21", "US100": "CFD Dukascopy 15 min, 2013-09 a 2023-09"},
        "unidad": "retorno por sesión en pb del nocional con posición +-1 (sin apalancamiento); 0 los días sin posición",
        "ejecucion": "señal con velas cerradas; entrada y salida en la apertura de la vela siguiente; cierre al final",
        "costes": ("ida y vuelta en pb del nocional, cobrados por lado (|cambio de posición| x coste/2): CFD US100 "
                   "0.35, 0.64 y 1.6 pb (catálogo); ETF 2 pb y 0.01 USD por acción y lado (verificador A). Escenario "
                   "de decisión: 0.64 pb (CFD, cota optimista del catálogo) y, de contraste, 1.6 pb"),
        "estadistica": ("media por sesión, t, p bilateral normal, IC95 por bootstrap de sesiones (10 000 remuestras, "
                        "semilla 20261202), Wilson para proporciones, Holm sobre la familia"),
        "placebo": ("permutación de días (2 000): la trayectoria de posiciones de una sesión al azar se aplica a los "
                    "retornos de cada sesión; p = (1 + #placebo >= real) / 2 001"),
        "subperiodos": {"SPY": ["2001-2009", "2010-2019", "2020-2026"], "QQQ": ["2024", "2025", "2026"],
                        "US100": ["2013-2016", "2017-2019", "2020-2023"]},
        "corte_paper": {"GAO_MIM": "SPY: 2001-2013 (dentro de la muestra del paper) frente a 2014-2026 (después)",
                        "NOISE_AREA": "SPY: antes de 2007-05, 2007-05 a 2024-04 (muestra del paper), después de 2024-04",
                        "VWAP_TREND": "SPY: antes de 2018, 2018-01 a 2023-09 (muestra del paper en QQQ), después; "
                                      "QQQ 2024-08 a 2026-08 es entera posterior al paper"},
        "robustez_sin_ensayo": ["costes x2 (1.28 pb CFD; 4 pb ETF)", "una vela de retraso en todas las ejecuciones",
                                "NOISE_AREA con la volatilidad objetivo del paper (2 % diario, tope 4x)"],
    },
    "ensayos": {
        "GAO_SPY": {"familia": "GAO_MIM", "instrumento": "SPY", "barras": "1m",
                    "regla": ("r1 = cierre de la vela de 09:59 / cierre de la sesión previa - 1; posición = signo(r1) "
                              "desde la apertura de la vela de 15:30 hasta el cierre de la vela de 15:59")},
        "GAO_QQQ": {"familia": "GAO_MIM", "instrumento": "QQQ", "barras": "1m", "regla": "igual que GAO_SPY"},
        "GAO_US100": {"familia": "GAO_MIM", "instrumento": "US100", "barras": "15m",
                      "regla": ("r1 = cierre de la vela de 09:45 (= 10:00) / cierre de la vela de 15:45 de la sesión "
                                "previa - 1; posición = signo(r1) desde la apertura de la vela de 15:30 hasta el cierre "
                                "de la de 15:45")},
        "NOISE_SPY": {"familia": "NOISE_AREA", "instrumento": "SPY", "barras": "1m",
                      "regla": ("decisiones a las 10:00, 10:30, ..., 15:30 con el cierre de la vela anterior (09:59, "
                                "10:29, ...); sigma(HH:MM) = media de |cierre(HH:MM)/apertura - 1| de las 14 sesiones "
                                "completas previas; UB/LB como en la fuente; VWAP acumulado desde las 09:30 con precio "
                                "típico (H+L+C)/3 y volumen; posición fija durante cada media hora; plano al cierre")},
        "NOISE_QQQ": {"familia": "NOISE_AREA", "instrumento": "QQQ", "barras": "1m", "regla": "igual que NOISE_SPY"},
        "NOISE_US100": {"familia": "NOISE_AREA", "instrumento": "US100", "barras": "15m",
                        "regla": ("igual, con velas de 15 min (decisión con el cierre de las velas de 09:45, 10:15, "
                                  "..., 15:15) y el VWAP sustituido por el TWAP del precio típico, porque el CFD no "
                                  "tiene volumen (adaptación, no réplica exacta)")},
        "VWAP_QQQ": {"familia": "VWAP_TREND", "instrumento": "QQQ", "barras": "1m",
                     "regla": ("VWAP acumulado desde las 09:30 con precio típico y volumen; tras cerrar cada vela "
                               "desde la de 09:30: +1 si cierre > VWAP, -1 si cierre < VWAP, igual que antes si "
                               "empata; la posición se toma en la apertura de la vela siguiente (primera, 09:31); "
                               "plano en la apertura de la vela de 15:59")},
        "VWAP_SPY": {"familia": "VWAP_TREND", "instrumento": "SPY", "barras": "1m", "regla": "igual que VWAP_QQQ"},
        "PIVOTES_SPY": {"familia": "NIVELES_H31", "instrumento": "SPY", "barras": "1m",
                        "regla": ("niveles con H, L y C de la sesión RTH previa; resistencia = el más cercano por "
                                  "encima de la apertura entre P, R1 y R2; soporte = el más cercano por debajo entre "
                                  "P, S1 y S2; fade del primer toque desde las 09:35; resultado a 30 min en ATR; "
                                  "función level_test de verify_open_setups.py (300 placebos)")},
        "CAMARILLA_SPY": {"familia": "NIVELES_H31", "instrumento": "SPY", "barras": "1m",
                          "regla": "igual con H3 (resistencia) y L3 (soporte) de Camarilla"},
        "BANDAS_VWAP_SPY": {"familia": "NIVELES_H31", "instrumento": "SPY", "barras": "1m",
                            "regla": ("banda = VWAP +- 2 sigma (sigma ponderada por volumen) calculada hasta la vela "
                                      "anterior; primer toque desde las 10:00 viniendo de dentro de la banda (cierre "
                                      "previo dentro); fade a 30 min en ATR; placebo: la banda desplazada U(0.1, 0.5) "
                                      "ATR con signo al azar, 300 veces")},
    },
    "metrica_primaria": {
        "H29": "media por sesión del retorno BRUTO en pb (posición +-1); p bilateral de t; Holm sobre los 8 ensayos",
        "H31": "media del fade a 30 min en ATR; p del placebo de niveles; Holm sobre los 3 ensayos",
    },
    "criterios": {
        "H29_senal": ("señal = media bruta > 0 con IC95 > 0, p de Holm (8) < 0.05, p del placebo < 0.05 y mismo signo "
                      "en los 3 subperiodos"),
        "H29_neto": "neto con 0.64 pb con IC95 > 0 (y se informa con 1.6 pb)",
        "H29_nivel": ("✅ solo si cumple señal y neto en el instrumento principal y se replica en al menos un "
                      "instrumento más, y aun así queda pendiente de un verificador independiente; ⚠️ si cumple solo "
                      "una parte; 🗑️ si la media bruta no es positiva o no se distingue del placebo en el principal "
                      "ni en las réplicas"),
        "H31": ("se distingue del placebo si p de Holm (3) < 0.05 y el IC95 del fade (bootstrap por sesión) es > 0; "
                "si no, 🗑️ medido (ya no 'sin evidencia propia')"),
    },
    "no_se_prueba": ("VWAP_TREND en el CFD US100: el CFD no tiene volumen y la vela mínima es de 15 min; con un TWAP "
                     "sería otra estrategia. No se calcula ni se registra"),
}


def prereg_sha256() -> str:
    return hashlib.sha256(json.dumps(PREREG, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


# =====================================================================================================================
# Strategy code (vectorised over sessions). Grids come from common13.build_1m / build_15m (verifier A build()).
# =====================================================================================================================
def _ffill_rows(a: np.ndarray) -> np.ndarray:
    """Forward-fill NaN along axis 1 (within each session); leading NaN stay NaN."""
    mask = np.isnan(a)
    idx = np.where(~mask, np.arange(a.shape[1])[None, :], 0)
    np.maximum.accumulate(idx, axis=1, out=idx)
    out = a[np.arange(a.shape[0])[:, None], idx]
    out[np.isnan(a[:, :1]).repeat(a.shape[1], axis=1) & (idx == 0)] = np.nan
    return out


def _cum_vwap(g: dict) -> np.ndarray:
    tp = (g["h"] + g["l"] + g["c"]) / 3.0
    v = g["v"]
    pv = np.where(np.isfinite(tp) & np.isfinite(v), tp * v, 0.0)
    vv = np.where(np.isfinite(tp) & np.isfinite(v), v, 0.0)
    cpv, cv = np.cumsum(pv, axis=1), np.cumsum(vv, axis=1)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(cv > 0, cpv / cv, np.nan)


def _cum_twap(g15: dict) -> np.ndarray:
    tp = (g15["h"] + g15["l"] + g15["c"]) / 3.0
    ok = np.isfinite(tp)
    s, n = np.cumsum(np.where(ok, tp, 0.0), axis=1), np.cumsum(ok, axis=1)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(n > 0, s / n, np.nan)


def gao(b: dict, kind: str, delay: int = 0) -> dict:
    if kind == "1m":
        c, o = b["g"]["c"], b["g"]["o"]
        p10, pe, px = c[:, 29], o[:, 360 + delay], c[:, 389]
        prev = cm.prev_session_close(b, c, b["cidx"] - 1)
    else:
        c, o = b["g15"]["c"], b["g15"]["o"]
        p10, pe, px = c[:, 1], o[:, 24 + delay], c[:, 25]
        prev = cm.prev_session_close(b, c, b["nbars"] - 1)
    r1 = p10 / prev - 1.0
    sig = np.sign(r1)
    rlast = px / pe - 1.0
    ok = b["full_day"] & np.isfinite(r1) & np.isfinite(rlast) & (sig != 0)
    return {"ok": ok, "P": sig[:, None], "R": (rlast * 1e4)[:, None], "gross": sig * rlast * 1e4,
            "turnover": np.full(b["nd"], 2.0), "price": pe, "r1": r1, "rlast": rlast}


def noise_area(b: dict, kind: str, delay: int = 0) -> dict:
    j = np.arange(12)
    if kind == "1m":
        g = b["g"]
        o, c = g["o"], g["c"]
        dec, fill, last = 29 + 30 * j, 30 + 30 * j + delay, 389
        avg = _cum_vwap(g)
    else:
        g = b["g15"]
        o, c = g["o"], g["c"]
        dec, fill, last = 1 + 2 * j, 2 + 2 * j + delay, 25
        avg = _cum_twap(g)
    nd = b["nd"]
    O = o[:, 0]
    Cd = c[:, dec]
    move = np.abs(Cd / O[:, None] - 1.0)
    base = b["full_day"] & np.isfinite(move).all(axis=1)
    sigma = np.full((nd, 12), np.nan)
    mv = pd.DataFrame(move[base])
    sigma[base] = mv.shift(1).rolling(14, min_periods=14).mean().to_numpy()
    last_col = b["cidx"] - 1 if kind == "1m" else b["nbars"] - 1
    prevc = cm.prev_session_close(b, c, last_col)
    ub = np.fmax(O, prevc)[:, None] * (1.0 + sigma)
    lb = np.fmin(O, prevc)[:, None] * (1.0 - sigma)
    ub[~np.isfinite(prevc)] = np.nan
    lb[~np.isfinite(prevc)] = np.nan
    A = avg[:, dec]
    sig = np.where((Cd > ub) & (Cd > A), 1.0, np.where((Cd < lb) & (Cd < A), -1.0, 0.0))
    F = o[:, fill]
    marks = np.column_stack([F[:, 1:], c[:, last]])
    seg = marks / F - 1.0
    ok = (base & np.isfinite(prevc) & np.isfinite(sigma).all(axis=1) & np.isfinite(A).all(axis=1)
          & np.isfinite(seg).all(axis=1))
    gross = (sig * seg).sum(axis=1) * 1e4
    turnover = np.abs(sig[:, 0]) + np.abs(np.diff(sig, axis=1)).sum(axis=1) + np.abs(sig[:, -1])
    # paper sizing: 2 % daily volatility target with the 14-day sd of close-to-close returns (known at the open)
    cl = c[np.arange(nd), np.clip(last_col, 0, c.shape[1] - 1)]
    dret = cl / prevc - 1.0
    sd14 = pd.Series(dret).shift(1).rolling(14, min_periods=14).std().to_numpy()
    with np.errstate(divide="ignore", invalid="ignore"):
        lev = np.where(sd14 > 0, np.minimum(0.02 / sd14, 4.0), np.nan)
    return {"ok": ok, "P": sig, "R": seg * 1e4, "gross": gross, "turnover": turnover, "price": O, "lev": lev,
            "active": (sig != 0).any(axis=1)}


def vwap_trend(b: dict, delay: int = 0) -> dict:
    g = b["g"]
    o, c = g["o"], g["c"]
    nd = b["nd"]
    vw = _cum_vwap(g)
    raw = np.sign(c - vw)
    raw[raw == 0] = np.nan
    s = np.nan_to_num(_ffill_rows(raw), nan=0.0)          # carry the last signal; 0 before the first one
    pos = np.zeros((nd, 390))
    pos[:, 1 + delay:389] = s[:, 0:388 - delay]           # first position at 09:31 (+delay); flat at 15:59
    of = _ffill_rows(o)
    bar_ret = of[:, 2:390] / of[:, 1:389] - 1.0           # bar k = 1..388: open(k) -> open(k+1)
    P = pos[:, 1:389]
    gross = np.nansum(P * bar_ret, axis=1) * 1e4
    turnover = np.abs(P[:, 0]) + np.abs(np.diff(P, axis=1)).sum(axis=1) + np.abs(P[:, -1])
    ok = (b["full_day"] & (b["coverage"] >= 0.95) & np.isfinite(o[:, 0]) & np.isfinite(o[:, 389])
          & np.isfinite(c[:, 0]) & np.isfinite(bar_ret).all(axis=1))
    flips = ((P[:, 1:] * P[:, :-1]) < 0).sum(axis=1).astype(float)   # reversals +1 <-> -1
    return {"ok": ok, "P": P, "R": bar_ret * 1e4, "gross": gross, "turnover": turnover, "price": o[:, 0],
            "flips": flips}


# ---------------------------------------------------------------------------------------------------- H31 levels
def level_fade_idx(b: dict, level: np.ndarray, side: int, horizon: int = 30):
    """verify_open_setups.level_fade, also returning the session index of every event (for the cluster bootstrap)."""
    g, nd, E = b["g"], b["nd"], b["E"]
    rows = np.arange(nd)
    o0, a = b["o0"], b["atr_prev"]
    if side > 0:
        approach = o0 < level
        k = cm.vos.first_true(np.nan_to_num(g["h"], nan=-np.inf) >= level[:, None], 5, E - horizon)
    else:
        approach = o0 > level
        k = cm.vos.first_true(np.nan_to_num(g["l"], nan=np.inf) <= level[:, None], 5, E - horizon)
    ok = approach & (k < E - horizon) & np.isfinite(a) & np.isfinite(level)
    kk = np.minimum(k + horizon, 389)
    later = g["c"][rows, kk]
    fade = np.where(side > 0, level - later, later - level) / a
    sel = ok & np.isfinite(later)
    return fade[sel], rows[sel]


def pivot_levels(b: dict):
    H, L, C = b["h1"], b["l1"], b["prev_cl"]
    P = (H + L + C) / 3.0
    R1, S1, R2, S2 = 2 * P - L, 2 * P - H, P + (H - L), P - (H - L)
    o0 = b["o0"]
    up = np.column_stack([P, R1, R2])
    dn = np.column_stack([P, S1, S2])
    up_ok = np.where(up > o0[:, None], up, np.inf)
    dn_ok = np.where(dn < o0[:, None], dn, -np.inf)
    res, sup = up_ok.min(axis=1), dn_ok.max(axis=1)
    res[~np.isfinite(res)] = np.nan
    sup[~np.isfinite(sup)] = np.nan
    return res, sup


def camarilla_levels(b: dict):
    H, L, C = b["h1"], b["l1"], b["prev_cl"]
    return C + 1.1 * (H - L) / 4.0, C - 1.1 * (H - L) / 4.0


def vwap_band_events(b: dict, d_hi: np.ndarray | None = None, d_lo: np.ndarray | None = None,
                     k_sigma: float = 2.0, start: int = 30, horizon: int = 30):
    """First touch of VWAP +- k sigma (computed through the previous minute) from inside the band, from 10:00.
    d_hi / d_lo: per-session placebo shifts in ATR units (None = real band). Returns (fade_atr, session_idx)."""
    g, nd, E = b["g"], b["nd"], b["E"]
    a = b["atr_prev"]
    key = ("_vwap_band_cache", k_sigma)
    if key not in b:                                        # bands do not depend on the placebo shift: compute once
        tp = (g["h"] + g["l"] + g["c"]) / 3.0
        v = g["v"]
        ok = np.isfinite(tp) & np.isfinite(v)
        cv = np.cumsum(np.where(ok, v, 0.0), axis=1)
        cpv = np.cumsum(np.where(ok, tp * v, 0.0), axis=1)
        cp2v = np.cumsum(np.where(ok, tp * tp * v, 0.0), axis=1)
        with np.errstate(invalid="ignore", divide="ignore"):
            vw = np.where(cv > 0, cpv / cv, np.nan)
            sd = np.sqrt(np.clip(np.where(cv > 0, cp2v / cv, np.nan) - vw * vw, 0.0, None))
        U0 = np.full((nd, 390), np.nan)
        L0 = np.full((nd, 390), np.nan)
        U0[:, 1:] = (vw + k_sigma * sd)[:, :-1]             # band known at the close of the previous minute
        L0[:, 1:] = (vw - k_sigma * sd)[:, :-1]
        cprev = np.full((nd, 390), np.nan)
        cprev[:, 1:] = g["c"][:, :-1]
        b[key] = (U0, L0, cprev, np.nan_to_num(g["h"], nan=-np.inf), np.nan_to_num(g["l"], nan=np.inf))
    U0, L0, cprev, hcol, lcol = b[key]
    if d_hi is not None:
        U = U0 + (d_hi * a)[:, None]
        L = L0 + (d_lo * a)[:, None]
    else:
        U, L = U0, L0
    rows = np.arange(nd)
    out_v, out_i = [], []
    for side in (+1, -1):
        if side > 0:
            touch = (hcol >= U) & (cprev < U)
        else:
            touch = (lcol <= L) & (cprev > L)
        k = cm.vos.first_true(touch, start, E - horizon)
        hit = (k < E - horizon) & np.isfinite(a)
        kk = np.minimum(k + horizon, 389)
        k0 = np.minimum(k, 389)
        later = g["c"][rows, kk]
        lvl = np.where(side > 0, U[rows, k0], L[rows, k0])
        fade = np.where(side > 0, lvl - later, later - lvl) / a
        sel = hit & np.isfinite(later) & np.isfinite(lvl)
        out_v.append(fade[sel])
        out_i.append(rows[sel])
    return np.concatenate(out_v), np.concatenate(out_i)


# =====================================================================================================================
# Evaluation
# =====================================================================================================================
def sub_masks(dates: pd.DatetimeIndex, inst: str) -> dict[str, np.ndarray]:
    y = dates.year
    if inst == "SPY":
        spans = {"2001-2009": (2001, 2009), "2010-2019": (2010, 2019), "2020-2026": (2020, 2026)}
    elif inst == "US100":
        spans = {"2013-2016": (2013, 2016), "2017-2019": (2017, 2019), "2020-2023": (2020, 2023)}
    else:
        spans = {"2024": (2024, 2024), "2025": (2025, 2025), "2026": (2026, 2026)}
    return {k: (y >= a) & (y <= z) for k, (a, z) in spans.items()}


def paper_masks(dates: pd.DatetimeIndex, family: str, inst: str) -> dict[str, np.ndarray]:
    if inst != "SPY":
        return {}
    d = dates
    if family == "GAO_MIM":
        return {"2001-2013 (muestra del paper)": d.year <= 2013, "2014-2026 (después)": d.year >= 2014}
    if family == "NOISE_AREA":
        a, z = pd.Timestamp("2007-05-01"), pd.Timestamp("2024-04-30")
        return {"antes de 2007-05": d < a, "2007-05 a 2024-04 (muestra del paper)": (d >= a) & (d <= z),
                "después de 2024-04": d > z}
    if family == "VWAP_TREND":
        a, z = pd.Timestamp("2018-01-01"), pd.Timestamp("2023-09-28")
        return {"antes de 2018": d < a, "2018-01 a 2023-09 (muestra del paper, en QQQ)": (d >= a) & (d <= z),
                "después de 2023-09": d > z}
    return {}


def boot_sharpe_ann(x: np.ndarray, seed: int = cm.SEED, n_boot: int = cm.N_BOOT) -> dict:
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    rng = np.random.default_rng(seed)
    n = len(x)
    vals = np.empty(n_boot)
    for s in range(0, n_boot, 500):
        k = min(500, n_boot - s)
        xs = x[rng.integers(0, n, size=(k, n))]
        vals[s:s + k] = xs.mean(axis=1) / xs.std(axis=1, ddof=1) * math.sqrt(252)
    lo, hi = np.percentile(vals, [2.5, 97.5])
    return {"n": int(n), "sharpe_anual": round(float(x.mean() / x.std(ddof=1) * math.sqrt(252)), 3),
            "lo": round(float(lo), 3), "hi": round(float(hi), 3)}


def evaluate(name: str, spec: dict, b: dict, res: dict, res_delay: dict, keep: np.ndarray, etf: bool) -> dict:
    ok = res["ok"] & keep
    dates = b["dates"][ok]
    gross = res["gross"][ok]
    nets = cm.net_block(gross, res["turnover"][ok], res["price"][ok], etf)
    out = {"ensayo": name, "familia": spec["familia"], "instrumento": spec["instrumento"],
           "sesiones": int(ok.sum()), "desde": str(dates[0].date()), "hasta": str(dates[-1].date())}
    out["bruto_pb"] = cm.summ(gross)
    out["netos_pb"] = {k: cm.summ(v) for k, v in nets.items() if k != "bruto"}
    out["anual_bruto_pct"] = round(float(np.mean(gross)) * 252 / 100, 2)
    out["placebo_permutacion_dias"] = cm.perm_placebo(res["P"][ok], res["R"][ok])
    out["subperiodos_bruto_pb"] = {k: cm.summ(gross[m[ok]]) for k, m in sub_masks(b["dates"], spec["instrumento"]).items()}
    out["corte_paper_bruto_pb"] = {k: cm.summ(gross[m[ok]])
                                   for k, m in paper_masks(b["dates"], spec["familia"], spec["instrumento"]).items()}
    out["por_anio_bruto_pb"] = {str(y): cm.summ(gross[dates.year == y], n_boot=2000) for y in sorted(set(dates.year))}
    out["rotacion_media_lados"] = round(float(res["turnover"][ok].mean()), 3)
    pos_days = res.get("active", np.ones_like(ok))[ok]
    out["sesiones_con_posicion"] = cm.wilson(int(pos_days.sum()), int(len(pos_days)))
    out["acierto_sesiones_con_posicion"] = cm.wilson(int((gross[pos_days] > 0).sum()), int(pos_days.sum()))
    okd = res_delay["ok"] & keep
    gd = res_delay["gross"][okd]
    out["robustez_retraso_1_vela"] = {
        "bruto_pb": cm.summ(gd), "neto_0.64pb": cm.summ(gd - res_delay["turnover"][okd] * 0.64 / 2.0)}
    if "lev" in res:
        lev = res["lev"][ok]
        vt = gross * lev
        vt_net = (gross - res["turnover"][ok] * 0.64 / 2.0) * lev
        good = np.isfinite(vt)
        out["volatilidad_objetivo_paper"] = {
            "apalancamiento_medio": round(float(np.nanmean(lev)), 3),
            "bruto_pb": cm.summ(vt[good]), "neto_0.64pb_pb": cm.summ(vt_net[good]),
            "sharpe_anual_bruto": boot_sharpe_ann(vt[good]), "sharpe_anual_neto_0.64pb": boot_sharpe_ann(vt_net[good])}
    if "flips" in res:
        out["cruces_por_sesion"] = cm.summ(res["flips"][ok], n_boot=2000)
    if "r1" in res:
        r1, rl = res["r1"][ok], res["rlast"][ok]
        slope = float(np.polyfit(r1, rl, 1)[0])
        r2 = float(np.corrcoef(r1, rl)[0, 1] ** 2)
        rng = np.random.default_rng(cm.SEED)
        bs = []
        for _ in range(2000):
            i = rng.integers(0, len(r1), len(r1))
            bs.append(np.polyfit(r1[i], rl[i], 1)[0])
        out["regresion_ultima_media_hora"] = {"pendiente": round(slope, 4), "r2_pct": round(100 * r2, 3),
                                              "pendiente_ic95": [round(float(np.percentile(bs, 2.5)), 4),
                                                                 round(float(np.percentile(bs, 97.5)), 4)]}
    out["sharpe_anual_bruto_1x"] = boot_sharpe_ann(gross)
    return out


def level_eval(name: str, b: dict, sub: dict, kind: str, seed_off: int) -> dict:
    n_iter = 300
    if kind in ("PIV", "CAM"):
        hi, lo = pivot_levels(sub) if kind == "PIV" else camarilla_levels(sub)
        cm.vos.RNG = np.random.default_rng(cm.SEED + seed_off)     # deterministic placebo of verify_open_setups
        lt = cm.vos.level_test(sub, hi, lo, n_iter=n_iter)
        f1, i1 = level_fade_idx(sub, hi, +1)
        f2, i2 = level_fade_idx(sub, lo, -1)
        vals, idx = np.r_[f1, f2], np.r_[i1, i2]
        assert abs(vals.mean() - lt["fade_mean_atr"]) < 1e-3, "level_fade_idx must reproduce vos.level_fade"
        lados = {"resistencia": cm.cluster_summ(f1, i1), "soporte": cm.cluster_summ(f2, i2)}
        placebo = {"p": lt["p_placebo_ge_actual"], "media_placebo": lt["placebo_mean_of_means"], "n_iter": n_iter}
    else:
        vals, idx = vwap_band_events(sub)
        rng = np.random.default_rng(cm.SEED + seed_off)
        plac = []
        for _ in range(n_iter):
            d1 = rng.uniform(0.1, 0.5, sub["nd"]) * rng.choice([-1, 1], sub["nd"])
            d2 = rng.uniform(0.1, 0.5, sub["nd"]) * rng.choice([-1, 1], sub["nd"])
            pv, _ = vwap_band_events(sub, d1, d2)
            plac.append(pv.mean())
        plac = np.array(plac)
        placebo = {"p": round(float((plac >= vals.mean()).mean()), 3), "media_placebo": round(float(plac.mean()), 4),
                   "n_iter": n_iter}
        lados = None
    atr_pb = float(np.nanmedian(sub["atr_prev"] / sub["o0"] * 1e4))
    s = cm.cluster_summ(vals, idx)
    return {"ensayo": name, "eventos": int(len(vals)), "fade_atr": s,
            "reversion": cm.wilson(int((vals > 0).sum()), int(len(vals))),
            "placebo_niveles": placebo, "lados": lados, "atr_mediano_pb": round(atr_pb, 1),
            "fade_medio_pb_aprox": round(float(s["mean"]) * atr_pb, 2) if s.get("mean") is not None else None}


# =====================================================================================================================
# Commands
# =====================================================================================================================
def trial_params(key: str, spec: dict) -> dict:
    hueco = "H31" if spec["familia"] == "NIVELES_H31" else "H29"
    data_key = {"SPY": "spy_1m", "QQQ": "qqq_1m", "US100": "us100_15m"}[spec["instrumento"]]
    return {"hueco": hueco, "prueba": key, "instrumento": spec["instrumento"], "barras": spec["barras"],
            "regla": spec["regla"], "muestra": PREREG["comun"]["muestras"][spec["instrumento"]],
            "datos": f"{cm.DATASETS[data_key]['source']}, sha256 {cm.DATASETS[data_key]['sha256']}",
            "fuente_regla": PREREG["fuentes"][spec["familia"]][:300],
            "metrica_primaria": PREREG["metrica_primaria"][hueco],
            "criterio": PREREG["criterios"]["H31" if hueco == "H31" else "H29_senal"],
            "preregistro": "docs/daytrade/research/13_indices/h29_h31_ensayos.py (bloque PREREG)",
            "prereg_sha256": prereg_sha256(), "unidad": "ATR a 30 min" if hueco == "H31" else "pb por sesión"}


def cmd_prereg(_: argparse.Namespace) -> None:
    print(json.dumps(PREREG, indent=1, ensure_ascii=False))
    print("prereg_sha256:", prereg_sha256())


def cmd_register(_: argparse.Namespace) -> None:
    if not cm.file_is_committed(SCRIPT) or not cm.file_is_committed(HERE / "common13.py"):
        raise SystemExit("The preregistration must be committed (and unchanged) before registering trials.")
    log = cm.open_log()
    existing = [r for r in log.trials() if r["params"].get("prereg_sha256") == prereg_sha256()]
    if existing:
        print("already registered:", [r["id"] for r in existing])
        return
    ids = {}
    for key, spec in PREREG["ensayos"].items():
        params = trial_params(key, spec)
        params["commit_preregistro"] = cm.git_head()
        ids[key] = log.register(spec["familia"], params, agent=cm.AGENT, tag=cm.TAG_PREREG)
    log.verify()
    print(json.dumps(ids, indent=1))


def registered_ids() -> dict[str, str]:
    log = cm.open_log()
    out = {r["params"]["prueba"]: r["id"] for r in log.trials() if r["params"].get("prereg_sha256") == prereg_sha256()}
    missing = set(PREREG["ensayos"]) - set(out)
    if missing:
        raise SystemExit(f"Trials not registered with this PREREG ({prereg_sha256()[:12]}): {sorted(missing)}")
    return out


def cmd_run(_: argparse.Namespace) -> None:
    ids = registered_ids()
    cal = cm.xnys()
    prov = cm.provenance(["spy_1m", "qqq_1m", "us100_15m"])
    grids = {"SPY": cm.build_1m(cm.load_spy(), cal), "QQQ": cm.build_1m(cm.load_qqq(), cal),
             "US100": cm.build_15m(cm.load_us100(), cal)}
    keep = {"SPY": grids["SPY"]["dates"].year >= 2001,
            "QQQ": np.ones(grids["QQQ"]["nd"], bool), "US100": np.ones(grids["US100"]["nd"], bool)}
    results, pvals = {}, {}
    for key, spec in PREREG["ensayos"].items():
        if spec["familia"] == "NIVELES_H31":
            continue
        inst = spec["instrumento"]
        b = grids[inst]
        kind = "15m" if inst == "US100" else "1m"
        if spec["familia"] == "GAO_MIM":
            r, rd = gao(b, kind), gao(b, kind, delay=1)
        elif spec["familia"] == "NOISE_AREA":
            r, rd = noise_area(b, kind), noise_area(b, kind, delay=1)
        else:
            r, rd = vwap_trend(b), vwap_trend(b, delay=1)
        res = evaluate(key, spec, b, r, rd, keep[inst], etf=(inst != "US100"))
        res["id"] = ids[key]
        results[key] = res
        pvals[key] = res["bruto_pb"]["p"]
        print(key, ids[key], res["bruto_pb"], res["placebo_permutacion_dias"]["p"], flush=True)
    holm29 = cm.holm(pvals)
    for k in results:
        results[k]["p_holm_familia_H29"] = holm29.get(k)
    # H31 on SPY 2001-2026 (same masking as verify_open_setups.analyse)
    b = grids["SPY"]
    sub = dict(b)
    for k in ("o0", "atr_prev"):
        sub[k] = np.where(keep["SPY"], b[k], np.nan)
    lv, p31 = {}, {}
    for off, (key, kind) in enumerate((("PIVOTES_SPY", "PIV"), ("CAMARILLA_SPY", "CAM"), ("BANDAS_VWAP_SPY", "VWB"))):
        lv[key] = level_eval(key, b, sub, kind, seed_off=100 + off)
        lv[key]["id"] = ids[key]
        p31[key] = lv[key]["placebo_niveles"]["p"]
        print(key, ids[key], lv[key]["fade_atr"], lv[key]["placebo_niveles"], flush=True)
    holm31 = cm.holm(p31)
    for k in lv:
        lv[k]["p_holm_familia_H31"] = holm31.get(k)
    out = {"prereg_sha256": prereg_sha256(), "commit_codigo": cm.git_head(), "procedencia": prov,
           "H29": results, "H31": lv}
    cm.save_json(out, "h29_h31_resultados.json")
    # metrics records (one per trial; robustness variants travel inside the same record)
    log = cm.open_log()
    for key, res in results.items():
        m = {"metrica_primaria": "bruto_pb", "unidad": "pb por sesión", "n": res["bruto_pb"]["n"],
             "bruto": res["bruto_pb"], "p": res["bruto_pb"]["p"], "sharpe": res["bruto_pb"]["sharpe"],
             "sharpe_unidad": "por_sesion", "p_holm_familia_H29": res["p_holm_familia_H29"],
             "neto_0.64pb": res["netos_pb"]["neto_0.64pb"], "neto_1.6pb": res["netos_pb"]["neto_1.6pb"],
             "placebo_p": res["placebo_permutacion_dias"]["p"],
             "robustez_retraso_1_vela": res["robustez_retraso_1_vela"],
             "subperiodos": res["subperiodos_bruto_pb"], "resultados": "docs/daytrade/research/13_indices/results/"
                                                                        "h29_h31_resultados.json"}
        cm.record_once(log, res["id"], cm.clean_json(m))
    for key, res in lv.items():
        m = {"metrica_primaria": "fade_atr_30min", "unidad": "ATR", "n": res["eventos"], "fade": res["fade_atr"],
             "p": res["placebo_niveles"]["p"], "p_holm_familia_H31": res["p_holm_familia_H31"],
             "sharpe": None, "reversion": res["reversion"],
             "resultados": "docs/daytrade/research/13_indices/results/h29_h31_resultados.json"}
        cm.record_once(log, res["id"], cm.clean_json(m))
    log.verify()
    write_markdown(out)


def write_markdown(out: dict) -> None:
    L = ["# H29 y H31: resultados (generado por h29_h31_ensayos.py)", "",
         f"PREREG sha256 `{out['prereg_sha256']}` · código `{out['commit_codigo'][:12]}`", "",
         "## H29 (pb por sesión, posición ±1; IC95 bootstrap por sesión)", "",
         "| Ensayo | id | n | Bruto | p Holm (8) | Placebo p | Neto 0.64 pb | Neto 1.6 pb | Neto 2 pb (ETF) | "
         "Retraso 1 vela (bruto) | Subperiodos (bruto) |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for k, r in out["H29"].items():
        n2 = r["netos_pb"].get("neto_2.0pb")
        subs = " / ".join(f"{v.get('mean', 0):+.2f}" for v in r["subperiodos_bruto_pb"].values())
        L.append(f"| {k} | {r['id']} | {r['bruto_pb']['n']} | {cm.fmt(r['bruto_pb'])} | {r['p_holm_familia_H29']} | "
                 f"{r['placebo_permutacion_dias']['p']} | {cm.fmt(r['netos_pb']['neto_0.64pb'])} | "
                 f"{cm.fmt(r['netos_pb']['neto_1.6pb'])} | {cm.fmt(n2) if n2 else '—'} | "
                 f"{cm.fmt(r['robustez_retraso_1_vela']['bruto_pb'])} | {subs} |")
    L += ["", "## H31 (fade a 30 min en ATR; IC95 bootstrap por sesión)", "",
          "| Ensayo | id | Eventos | Fade medio (ATR) | Reversión | Placebo p | p Holm (3) | ATR mediano (pb) |",
          "|---|---|---|---|---|---|---|---|"]
    for k, r in out["H31"].items():
        f = r["fade_atr"]
        L.append(f"| {k} | {r['id']} | {r['eventos']} | {f['mean']:+.4f} [{f['lo']:+.4f}; {f['hi']:+.4f}] | "
                 f"{r['reversion']['p']:.3f} [{r['reversion']['lo']:.3f}; {r['reversion']['hi']:.3f}] | "
                 f"{r['placebo_niveles']['p']} | {r['p_holm_familia_H31']} | {r['atr_mediano_pb']} |")
    (cm.RESULTS / "h29_h31_resultados.md").write_text("\n".join(L) + "\n", encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    sp.add_parser("prereg").set_defaults(fn=cmd_prereg)
    sp.add_parser("register").set_defaults(fn=cmd_register)
    sp.add_parser("run").set_defaults(fn=cmd_run)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
