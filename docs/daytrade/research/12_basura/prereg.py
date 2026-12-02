"""PREREGISTRATION of the retail technical-analysis tests (gaps H30 and H31; agent basura-minorista).

Written and pushed to git BEFORE any of these configurations was computed on market data. Each test script registers
its trials in data/trials/daytrade/ta_minorista.jsonl (format of apps/research/validation/trials_log.py) BEFORE loading
market data, then appends the metrics. Re-registering the same (family, params) returns the same id and spends no
quota, so reruns are idempotent. Robustness runs of the same configuration (costs x2, one bar of delay, subperiods,
the extended cross-sectional universe) are recorded as metrics of the same trial, never as new trials.

Parameters are the platform or textbook defaults named below; none was tuned on these data. Nothing here may be
changed after the first run: a different rule is a new trial and needs a quota extension recorded first (README of
data/trials/daytrade, §5).

Families and quotas of ta_minorista.jsonl (17 trials, no reserve):
  FIB 2 · FIGURAS 2 · VELAS 2 · CANALES 2 · BB_1H 2 · UN_MINUTO 2 · TRANSVERSAL 3 · BOTS 2
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
for _p in (REPO, HERE):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from apps.research.validation.trials_log import TrialsLog

AGENT = "basura-minorista"
TAG_PREREG = "preregistrado"
LOG_PATH = REPO / "data" / "trials" / "daytrade" / "ta_minorista.jsonl"
QUOTAS = {"FIB": 2, "FIGURAS": 2, "VELAS": 2, "CANALES": 2, "BB_1H": 2, "UN_MINUTO": 2, "TRANSVERSAL": 3, "BOTS": 2}
TOTAL = 17
SEED = 20261202
D_PERP = "github.com/kbsingh1399/Backtesting_Data@735eb87ffafb5c431162d7fec0d9bb3bf88d6d47 (normalizado por regenerate_data.py)"
D_VISION = "https://data.binance.vision, zips comprobados contra su .CHECKSUM (12_basura/results/fetch_sha256.txt)"
D_SPY = "github.com/prsdro/spy@36c18e584a32cd3b4f119a15ef786e3a023fdcb7 data/candles_1m.csv.gz"

COMUN = {
    "hueco": "H30" ,
    "origen": "12_basura (preregistrado)",
    "convenciones": ("velas cerradas; entrada en la apertura de la vela siguiente; velas que faltan se descartan, nunca "
                     "se rellenan; P&L aditivo en pb de nocional; funding pagado por la posición abierta justo antes "
                     "de cada liquidación"),
    "costes_futuros_ida_vuelta_pb": {"maker": 4.0, "mixto": 9.0, "taker": 14.0},
    "coste_realista": "taker 14 pb (el minorista entra a mercado); mixto 9 pb como escenario optimista",
    "robustez_no_es_ensayo_nuevo": ["costes x2", "una vela de retraso en entrada y salida", ("subperiodos 2020-21, "
                                    "2022-23 y 2024-26 (SPY: 2001-09, 2010-19, 2020-26)")],
    "estadistica": ("IC95 bootstrap percentil 2000 remuestreos (iid por operación, o por sesión cuando hay varias "
                    "operaciones por día); Wilson en proporciones; Holm sobre los 17 p primarios de esta área"),
    "criterios_nivel": {
        "basura_medida": ("🗑️ si el p del placebo de la métrica primaria es >= 0.05 (no se distingue del azar) o si "
                          "el neto al coste realista tiene un IC95 entero por debajo de 0 (pierde)"),
        "debil": ("⚠️ si supera al placebo (p < 0.05) pero falla otra condición del §1.3: Holm >= 0.05, neto con IC95 "
                  "que incluye 0, signo distinto en algún subperiodo o no mejora a un benchmark más simple"),
        "candidato": ("✅ imposible solo con esta prueba: el §1.3 exige además la réplica de un verificador "
                      "independiente; como mucho queda ⚠️ pendiente de réplica"),
    },
    "cuenta_como_ensayos": 1,
}

ZIGZAG = ("zigzag causal sobre velas de 1 h: ATR14 de Wilder; se sigue el extremo del tramo en curso y se confirma "
          "como pivote cuando el precio retrocede 2.0 x ATR14 (del bar del extremo) desde él; si la vela marca un "
          "nuevo extremo no se evalúa el giro en esa misma vela; el pivote se conoce al cierre de la vela que lo "
          "confirma (tau)")

TRIALS: list[tuple[str, dict]] = [
    ("FIB", {**COMUN, "prueba": "FIB-RET", "nombre": "Retrocesos de Fibonacci 38.2/50/61.8 % como zonas de reacción",
             "instrumento": "BTCUSDT perpetuo 1h", "script": "12_basura/t1_fibonacci.py",
             "datos": {"fuente": D_PERP, "archivo": "futures/BTCUSDT_1h.csv", "periodo": "2020-09-01 a 2026-09-09"},
             "reglas": [ZIGZAG,
                        ("tramo = dos pivotes consecutivos (mínimo->máximo o máximo->mínimo) con tamaño S >= 6 x ATR14 "
                        "del pivote final"),
                        "niveles: l = Pfinal -/+ f x S con f en {0.382, 0.5, 0.618}",
                        "nivel fresco: no tocado entre el pivote final y tau, ambos incluidos",
                        ("ventana: velas (tau, tau+240]; se anula si el precio supera el pivote final antes del "
                        "toque o en la misma vela del toque"),
                        ("evento: primera vela k que toca el nivel; reacción R_h = d x (cierre[k+h] - l) / ATR14[k], "
                        "d = +1 si el tramo era alcista (se espera rebote hacia arriba), -1 si era bajista")],
             "parametros": {"k_giro_atr": 2.0, "tramo_min_atr": 6.0, "fracciones": [0.382, 0.5, 0.618],
                            "ventana_velas": 240, "h_primaria": 6, "h_secundaria": 24},
             "metrica_primaria": "media de R_6 (en ATR) por evento; IC95 bootstrap por tramo (cluster)",
             "metrica_secundaria": ("aguante: el precio se aleja 1 ATR a favor del rebote antes de cruzar 1 ATR en "
                                    "contra en 48 velas (Wilson); R_24"),
             "placebo": ("300 conjuntos con fracciones cercanas no Fibonacci: f' = f + s x u, s = +/-1, u ~ U(0.04, "
                         "0.10), independientes por nivel y tramo, mismo procedimiento; p = P(media placebo >= real)")}),
    ("FIB", {**COMUN, "prueba": "FIB-EXT", "nombre": "Extensiones de Fibonacci 127.2/161.8 % como zonas de reacción",
             "instrumento": "BTCUSDT perpetuo 1h", "script": "12_basura/t1_fibonacci.py",
             "datos": {"fuente": D_PERP, "archivo": "futures/BTCUSDT_1h.csv", "periodo": "2020-09-01 a 2026-09-09"},
             "reglas": [ZIGZAG,
                        ("patrón A-B-C con tres pivotes consecutivos: alcista A mínimo, B máximo, C mínimo con C > A; "
                        "bajista al revés (C < A); S = |B - A| >= 6 x ATR14 de B; C confirmado en tau"),
                        "niveles: E = C +/- e x S con e en {1.272, 1.618}; fresco si no se tocó entre C y tau",
                        "ventana (tau, tau+240]; se anula si el precio rompe C antes del toque o en la misma vela",
                        ("evento: primera vela k que toca E; reacción (fade) R_h = d x (E - cierre[k+h]) / ATR14[k], "
                        "d = +1 en el patrón alcista (se espera giro a la baja en el objetivo)")],
             "parametros": {"k_giro_atr": 2.0, "tramo_min_atr": 6.0, "multiplos": [1.272, 1.618],
                            "ventana_velas": 240, "h_primaria": 6, "h_secundaria": 24},
             "metrica_primaria": "media de R_6 (en ATR) por evento; IC95 bootstrap por patrón (cluster)",
             "placebo": ("300 conjuntos con múltiplos cercanos: e' = e + s x u, u ~ U(0.05, 0.15); p = P(media placebo "
                         ">= real)")}),
    ("FIGURAS", {**COMUN, "prueba": "HCH", "nombre": "Hombro-cabeza-hombro y su inverso, operados en la ruptura",
                 "instrumento": "BTCUSDT perpetuo 1h", "script": "12_basura/t2_figuras.py",
                 "datos": {"fuente": D_PERP, "archivo": "futures/BTCUSDT_1h.csv", "periodo": "2020-09-01 a 2026-09-09"},
                 "reglas": [ZIGZAG,
                            ("definición estilo Lo, Mamaysky y Wang (2000) sobre 5 pivotes consecutivos E1..E5: techo "
                            "= E1 máx, E2 mín, E3 máx, E4 mín, E5 máx, con E3 > max(E1, E5); |E1 - E5| y |E2 - E4| <= "
                            "0.75 x ATR14 de E3; altura E3 - max(E2, E4) >= 3 x ATR14 de E3. Inverso: espejo"),
                            ("línea de cuello N = (E2 + E4) / 2; tras confirmar E5 (tau), entre (tau, tau+48] la "
                            "primera vela que CIERRA al otro lado de N da la señal; se anula si antes se supera E3"),
                            "entrada en la apertura siguiente; corto en el techo, largo en el inverso"],
                 "parametros": {"k_giro_atr": 2.0, "tolerancia_atr": 0.75, "altura_min_atr": 3.0,
                                "espera_ruptura_velas": 48, "horizonte_velas": 24},
                 "metrica_primaria": "retorno firmado de apertura a apertura en 24 velas (pb) por evento; IC95 por evento",
                 "metrica_secundaria": ("plan minorista en R: stop en E5, objetivo = N -/+ (E3 - N), salida por tiempo a "
                                        "las 240 velas; vela con stop y objetivo = stop (peor caso)"),
                 "placebo": ("300 conjuntos de entradas al azar (vela uniforme en toda la muestra) con la misma "
                             "dirección de cada evento; p = P(media placebo >= real)")}),
    ("FIGURAS", {**COMUN, "prueba": "DOBLE", "nombre": "Doble techo y doble suelo, operados en la ruptura",
                 "instrumento": "BTCUSDT perpetuo 1h", "script": "12_basura/t2_figuras.py",
                 "datos": {"fuente": D_PERP, "archivo": "futures/BTCUSDT_1h.csv", "periodo": "2020-09-01 a 2026-09-09"},
                 "reglas": [ZIGZAG,
                            ("doble techo con 3 pivotes E1 máx, E2 mín, E3 máx: |E1 - E3| <= 0.75 x ATR14 de E3; al "
                            "menos 12 velas entre E1 y E3; profundidad min(E1, E3) - E2 >= 3 x ATR14 de E3. Doble "
                            "suelo: espejo"),
                            ("tras confirmar E3 (tau), entre (tau, tau+48] la primera vela que cierra más allá de E2 da "
                            "la señal; se anula si antes se supera max(E1, E3) (techo) o min(E1, E3) (suelo)"),
                            "entrada en la apertura siguiente"],
                 "parametros": {"k_giro_atr": 2.0, "tolerancia_atr": 0.75, "profundidad_min_atr": 3.0,
                                "separacion_min_velas": 12, "espera_ruptura_velas": 48, "horizonte_velas": 24},
                 "metrica_primaria": "retorno firmado de apertura a apertura en 24 velas (pb) por evento; IC95 por evento",
                 "metrica_secundaria": ("plan minorista en R: stop en el extremo de la figura, objetivo = altura "
                                        "proyectada desde E2, salida por tiempo a las 240 velas"),
                 "placebo": "300 conjuntos de entradas al azar con la misma dirección; p = P(media placebo >= real)"}),
    ("VELAS", {**COMUN, "prueba": "HEIKIN-ASHI", "nombre": "Color de las velas Heikin-Ashi, siempre dentro",
               "instrumento": "BTCUSDT perpetuo 4h", "script": "12_basura/t3_velas_canales.py",
               "datos": {"fuente": D_PERP, "archivo": "futures/BTCUSDT_4h.csv + funding/BTCUSDT.csv",
                         "periodo": "2020-09-01 a 2026-09-09"},
               "reglas": [("HA_cierre = (O+H+L+C)/4; HA_apertura[0] = (O+C)/2 y luego (HA_apertura + HA_cierre) "
                          "previos / 2"),
                          ("señal al cierre: +1 si HA_cierre > HA_apertura (verde), -1 si es menor (roja), si son "
                          "iguales se mantiene; largo o corto siempre; ejecución a la apertura REAL siguiente"),
                          ("diagnóstico aparte (no es la regla): el mismo sistema llenado a precios Heikin-Ashi, como "
                          "un backtest ingenuo en un gráfico HA")],
               "parametros": {"timeframe": "4h"},
               "metrica_primaria": "Sharpe anualizado (raíz de 365) del P&L diario bruto; IC95 bootstrap por día",
               "placebo": ("300 permutaciones del orden de las operaciones (mismas duraciones y direcciones, "
                           "encadenadas sin huecos); p = P(Sharpe placebo >= real)"),
               "comparacion": "HA menos velas normales: diferencia diaria del P&L neto, bootstrap por día"}),
    ("VELAS", {**COMUN, "prueba": "VELAS-NORMALES", "nombre": "Color de las velas normales, siempre dentro (control)",
               "instrumento": "BTCUSDT perpetuo 4h", "script": "12_basura/t3_velas_canales.py",
               "datos": {"fuente": D_PERP, "archivo": "futures/BTCUSDT_4h.csv + funding/BTCUSDT.csv",
                         "periodo": "2020-09-01 a 2026-09-09"},
               "reglas": [("señal al cierre: +1 si C > O, -1 si C < O, si son iguales se mantiene; largo o corto siempre; "
                          "ejecución a la apertura siguiente")],
               "parametros": {"timeframe": "4h"},
               "metrica_primaria": "Sharpe anualizado del P&L diario bruto; IC95 bootstrap por día",
               "placebo": "300 permutaciones del orden de las operaciones; p = P(Sharpe placebo >= real)"}),
    ("CANALES", {**COMUN, "prueba": "ICHIMOKU", "nombre": "Ruptura de la nube de Ichimoku (9/26/52)",
                 "instrumento": "BTCUSDT perpetuo 1d", "script": "12_basura/t3_velas_canales.py",
                 "datos": {"fuente": D_PERP, "archivo": "futures/BTCUSDT_1d.csv + funding/BTCUSDT.csv",
                           "periodo": "2020-09-01 a 2026-09-08"},
                 "reglas": [("tenkan = (máx 9 + mín 9)/2; kijun = (máx 26 + mín 26)/2; senkou A = (tenkan + kijun)/2 y "
                            "senkou B = (máx 52 + mín 52)/2, desplazadas 26 velas hacia delante (la nube de hoy se "
                            "calculó hace 26 velas)"),
                            ("posición: +1 si el cierre está por encima de la nube, -1 si está por debajo, 0 dentro; "
                            "ejecución a la apertura siguiente")],
                 "parametros": {"tenkan": 9, "kijun": 26, "senkou_b": 52, "desplazamiento": 26},
                 "metrica_primaria": "Sharpe anualizado del P&L diario bruto; IC95 bootstrap por día",
                 "placebo": ("300 conjuntos con las mismas operaciones (duración y dirección) en sitios al azar sin "
                             "solaparse (PLAN §2.11); p = P(Sharpe placebo >= real)"),
                 "benchmark": "comprar y mantener BTC (Sharpe y drawdown), y la pata larga sola"}),
    ("CANALES", {**COMUN, "prueba": "KELTNER", "nombre": "Ruptura del canal de Keltner (EMA20 +/- 2 ATR10)",
                 "instrumento": "BTCUSDT perpetuo 1h", "script": "12_basura/t3_velas_canales.py",
                 "datos": {"fuente": D_PERP, "archivo": "futures/BTCUSDT_1h.csv + funding/BTCUSDT.csv",
                           "periodo": "2020-09-01 a 2026-09-09"},
                 "reglas": ["media = EMA20 del cierre; ATR10 de Wilder; bandas = media +/- 2 x ATR10",
                            "plano: cierre > banda superior -> largo; cierre < banda inferior -> corto",
                            ("largo: cierre < media -> plano (o corto si además cierra bajo la banda inferior); corto: "
                            "espejo; ejecución a la apertura siguiente")],
                 "parametros": {"ema": 20, "atr": 10, "k": 2.0},
                 "metrica_primaria": "Sharpe anualizado del P&L diario bruto; IC95 bootstrap por día",
                 "placebo": "300 conjuntos con las mismas operaciones en sitios al azar sin solaparse; p = P(placebo >= real)"}),
    ("BB_1H", {**COMUN, "prueba": "BB-SIMPLE-1H", "nombre": "Reversión con Bollinger (20, 2) en 1 h, versión de YouTube",
               "instrumento": "BTCUSDT perpetuo 1h", "script": "12_basura/t4_bollinger.py",
               "datos": {"fuente": D_PERP, "archivo": "futures/BTCUSDT_1h.csv + funding/BTCUSDT.csv",
                         "periodo": "2020-09-01 a 2026-09-09"},
               "reglas": ["bandas = SMA20 +/- 2 x desviación típica poblacional de 20 cierres",
                          ("plano y cierre < banda inferior -> largo; cierre > banda superior -> corto; entrada a la "
                          "apertura siguiente"),
                          ("salida: primer cierre al otro lado de la media (largo: cierre >= SMA20) -> sale en la apertura "
                          "siguiente; o por tiempo tras 24 velas; sin stop de precio; una posición a la vez")],
               "parametros": {"n": 20, "k": 2.0, "tiempo_max_velas": 24},
               "metrica_primaria": "bruto medio por operación (pb); IC95 bootstrap por operación",
               "placebo": "300 conjuntos con las mismas operaciones en sitios al azar sin solaparse; p = P(placebo >= real)"}),
    ("BB_1H", {**COMUN, "prueba": "MR-RANGE-1H", "nombre": "MR-Range C1 del informe 02 (Bollinger 1h con filtro de rango)",
               "instrumento": "BTCUSDT perpetuo 1h con régimen en 4h", "script": "12_basura/t4_bollinger.py",
               "datos": {"fuente": D_PERP, "archivo": "futures/BTCUSDT_1h.csv, BTCUSDT_4h.csv, funding/BTCUSDT.csv",
                         "periodo": "2020-09-01 a 2026-09-09"},
               "reglas": [("especificación C1 de docs/research/02_mean_reversion.md con sus valores por defecto; PLAN "
                          "§2.12 la descartó sin probarla (puntuación 1.9)"),
                          ("régimen (todo a la vez): ADX14(4h) < 22; ER20(1h) < 0.30; |EMA200(4h) / EMA200(4h) de 20 "
                          "velas antes - 1| < 2 %; percentil de BBW(1h) en las 180 velas previas entre 20 y 80; el 4h "
                          "usado es la última vela de 4h ya cerrada"),
                          ("largo: z20 <= -2 y RSI14 <= 30 y confirmación (vela de señal verde -> entra en la apertura "
                          "siguiente; si no, entra solo si el cierre siguiente supera al de la señal, en la apertura "
                          "posterior); corto: espejo (z >= 2, RSI >= 70) y funding vigente >= 0"),
                          ("salida: z cruza 0 (cierre) -> apertura siguiente; stop intrabarra a 2 x ATR14(1h) de la "
                          "entrada (llenado al stop o a la apertura si salta por hueco); cierre con z <= -3.5 (largo) o "
                          ">= 3.5 (corto) -> apertura siguiente; tiempo: 24 velas; ADX14(4h) > 30 -> apertura siguiente")],
               "parametros": {"n": 20, "z_in": 2.0, "rsi": 14, "rsi_largo": 30, "rsi_corto": 70, "adx_max": 22,
                              "er_max": 0.30, "pendiente_max": 0.02, "bbw_pct": [20, 80], "atr_stop": 2.0,
                              "z_stop": 3.5, "tiempo_max_velas": 24, "adx_invalidez": 30, "confirmacion": True,
                              "salida_parcial": False},
               "metrica_primaria": "bruto medio por operación (pb); IC95 bootstrap por operación",
               "placebo": ("300 conjuntos de entradas al azar con las mismas reglas de salida (PLAN §2.11 para "
                           "estrategias con stop): cada operación real se sustituye por una entrada en una vela al azar "
                           "de las que cumplen el filtro de régimen, con la misma dirección; p = P(media placebo >= "
                           "real)")}),
    ("UN_MINUTO", {**COMUN, "hueco": "H31", "prueba": "BBRSI-1M-SPY",
                   "nombre": "Bollinger (20, 2) + RSI14 en velas de 1 minuto, SPY en horario regular",
                   "instrumento": "SPY 1m (proxy de US100/QQQ intradía)", "script": "12_basura/t5_un_minuto.py",
                   "datos": {"fuente": D_SPY, "periodo": "2001-01-02 a 2026-04-09 (sesiones con >= 95 % de minutos y "
                             "con la vela de las 15:55)", "calendario": "exchange_calendars 4.11.1 XNYS"},
                   "reglas": [("indicadores calculados dentro de cada sesión (09:30-16:00 ET), sin arrastrar el día "
                              "anterior: SMA20, desviación poblacional de 20, RSI14 de Wilder"),
                              ("largo si cierre < banda inferior y RSI < 30; corto si cierre > banda superior y RSI > "
                              "70; entrada a la apertura siguiente; última señal válida la vela de las 15:44"),
                              ("salida: primer cierre al otro lado de la SMA20 -> apertura siguiente; o 30 velas; o la "
                              "apertura de las 15:55 (12:55 en medias jornadas); una posición a la vez")],
                   "parametros": {"n": 20, "k": 2.0, "rsi": 14, "rsi_largo": 30, "rsi_corto": 70, "tiempo_max_velas": 30},
                   "costes_spy_ida_vuelta_pb": {"cfd_optimista": 0.64, "etf_con_spread": 2.0},
                   "coste_realista": "2 pb (ETF con medio tick por lado); 0.64 pb es la cota optimista del CFD",
                   "metrica_primaria": "bruto medio por operación (pb); IC95 bootstrap por sesión (cluster)",
                   "placebo": ("300 conjuntos: cada operación se mueve a un minuto al azar de su misma sesión, con la "
                               "misma duración y dirección (como el placebo de verify_open_setups.py, pero de tiempo); "
                               "p = P(media placebo >= real)")}),
    ("UN_MINUTO", {**COMUN, "hueco": "H31", "prueba": "BBRSI-1M-BTC",
                   "nombre": "Bollinger (20, 2) + RSI14 en velas de 1 minuto, BTC perpetuo",
                   "instrumento": "BTCUSDT perpetuo 1m", "script": "12_basura/t5_un_minuto.py",
                   "datos": {"fuente": D_VISION, "archivos": "futures/um/monthly/klines/BTCUSDT/1m/, 2023-09 a 2026-08",
                             "funding": "funding/BTCUSDT.csv local (" + D_PERP + ")",
                             "periodo": "2023-09-01 a 2026-08-31 (antes del bloqueo de HOLDOUT_LOCK.md)"},
                   "reglas": ["mismos indicadores sobre la serie continua de 1 m (24/7)",
                              ("mismas entradas (cierre fuera de la banda y RSI < 30 o > 70) y salidas (cierre al otro "
                              "lado de la SMA20 o 30 velas); una posición a la vez")],
                   "parametros": {"n": 20, "k": 2.0, "rsi": 14, "rsi_largo": 30, "rsi_corto": 70, "tiempo_max_velas": 30},
                   "metrica_primaria": "bruto medio por operación (pb); IC95 bootstrap por día UTC (cluster)",
                   "placebo": ("300 conjuntos: cada operación se mueve a un minuto al azar de su mismo día UTC, con la "
                               "misma duración y dirección; p = P(media placebo >= real)")}),
    ("TRANSVERSAL", {**COMUN, "prueba": "XS-TOPK", "nombre": "Rotación top-k por momentum de 28 días, solo largos",
                     "instrumento": "perpetuos USDT-M, universo de 18 monedas", "script": "12_basura/t6_transversal.py",
                     "datos": {"fuente": D_VISION, "archivos": "klines 1d y fundingRate mensuales, 2020-01 a 2026-08",
                               "universo": ["BTCUSDT", "ETHUSDT", "BNBUSDT", "XRPUSDT", "DOGEUSDT", "ADAUSDT",
                                            "LINKUSDT", "DOTUSDT", "TRXUSDT", "LTCUSDT", "BCHUSDT", "SOLUSDT",
                                            "AVAXUSDT", "NEARUSDT", "OPUSDT", "APTUSDT", "ARBUSDT", "SUIUSDT"],
                               "universo_origen": "docs/research/DATA.md (fijado el 2026-10-15), con sesgo de supervivencia",
                               "robustez_universo": "el mismo universo más LUNAUSDT, FTTUSDT y SRMUSDT (no es ensayo nuevo)"},
                     "reglas": ["rebalanceo semanal a la apertura del lunes 00:00 UTC con cierres hasta el domingo",
                                "elegible: vela diaria el lunes y 29 cierres diarios seguidos sin hueco antes",
                                "señal: retorno de 28 días (cierre del domingo / cierre 28 días antes - 1)",
                                ("cartera: las 3 de mayor señal, peso igual, largo; se mantiene 7 días (apertura a "
                                "apertura); si hay menos de 7 elegibles no se opera esa semana")],
                     "parametros": {"lookback_dias": 28, "k": 3, "min_elegibles": 7, "rebalanceo": "semanal lunes"},
                     "costes": "rotación x 7 pb por lado (taker 5 + 2 de deslizamiento); funding oficial por moneda",
                     "metrica_primaria": "retorno semanal bruto medio (pb); IC95 bootstrap por semana",
                     "placebo": "500 conjuntos eligiendo 3 monedas elegibles al azar cada semana; p = P(placebo >= real)",
                     "benchmark": "cesta de todas las elegibles con peso igual"}),
    ("TRANSVERSAL", {**COMUN, "prueba": "XS-LS", "nombre": "Momentum transversal largo/corto (28 días, 3 contra 3)",
                     "instrumento": "perpetuos USDT-M, universo de 18 monedas", "script": "12_basura/t6_transversal.py",
                     "datos": {"fuente": D_VISION, "archivos": "klines 1d y fundingRate mensuales, 2020-01 a 2026-08",
                               "universo_origen": "docs/research/DATA.md, 18 monedas (sesgo de supervivencia)",
                               "robustez_universo": "más LUNAUSDT, FTTUSDT y SRMUSDT"},
                     "reglas": ["mismo calendario, elegibilidad y señal que XS-TOPK",
                                ("largo las 3 de mayor señal y corto las 3 de menor, peso igual (1/3 por pata y moneda), "
                                "neutral en dólares; 7 días; mínimo 7 elegibles")],
                     "parametros": {"lookback_dias": 28, "k": 3, "min_elegibles": 7},
                     "metrica_primaria": "retorno semanal bruto medio de largo menos corto (pb); IC95 por semana",
                     "placebo": "500 conjuntos con 3 largos y 3 cortos al azar entre las elegibles; p = P(placebo >= real)"}),
    ("TRANSVERSAL", {**COMUN, "prueba": "XS-REV", "nombre": "Reversión transversal semanal (7 días, 3 contra 3)",
                     "instrumento": "perpetuos USDT-M, universo de 18 monedas", "script": "12_basura/t6_transversal.py",
                     "datos": {"fuente": D_VISION, "archivos": "klines 1d y fundingRate mensuales, 2020-01 a 2026-08",
                               "universo_origen": "docs/research/DATA.md, 18 monedas (sesgo de supervivencia)",
                               "robustez_universo": "más LUNAUSDT, FTTUSDT y SRMUSDT"},
                     "reglas": ["mismo calendario y elegibilidad (8 cierres seguidos); señal: retorno de 7 días",
                                "largo las 3 de MENOR retorno y corto las 3 de MAYOR, peso igual, neutral; 7 días"],
                     "parametros": {"lookback_dias": 7, "k": 3, "min_elegibles": 7},
                     "metrica_primaria": "retorno semanal bruto medio de largo menos corto (pb); IC95 por semana",
                     "placebo": "500 conjuntos con 3 largos y 3 cortos al azar; p = P(placebo >= real)"}),
    ("BOTS", {**COMUN, "prueba": "GRID-SPOT", "nombre": "Bot de grid de spot (geométrico, +/-15 %, 50 rejillas)",
              "instrumento": "BTC; ruta de precios del perpetuo BTCUSDT 15m como proxy del spot",
              "script": "12_basura/t7_bots.py",
              "datos": {"fuente": D_PERP, "archivo": "futures/BTCUSDT_15m.csv",
                        "periodo": "ventanas de 30 días que empiezan el día 1 de cada mes, 2020-10 a 2026-08"},
              "reglas": [("al empezar: 51 niveles geométricos entre 0.85 y 1.15 x P0; inversión repartida por igual en "
                         "USDT entre las 50 rejillas; las rejillas por encima de P0 se compran a mercado al inicio "
                         "(venta pendiente un nivel arriba) y las de debajo esperan su compra"),
                         ("cada cruce de un nivel ejecuta la orden límite de ese nivel (compra al bajar, venta al subir) y "
                         "repone la orden contraria; fuera del rango no hay órdenes; sin stop ni trailing"),
                         "ruta dentro de la vela de 15 min: O->L->H->C si C >= O, si no O->H->L->C",
                         "comisión 0.10 % por lado en cada llenado (también en la compra inicial)"],
              "parametros": {"rango": [-0.15, 0.15], "rejillas": 50, "modo": "geométrico", "comision_lado": 0.001,
                             "ventana_dias": 30},
              "metrica_primaria": ("valor añadido por ventana = retorno del grid - retorno de mantener la misma "
                                   "asignación inicial sin tocarla (pb del capital); IC95 bootstrap por ventana; p "
                                   "bilateral"),
              "placebo": "benchmark pasivo con la misma asignación inicial (mismo riesgo de partida)",
              "secundarias": ["beneficio de grid realizado (lo que destaca la app) frente al resultado total",
                              "ventanas que acaban fuera del rango; relación con la tendencia de la ventana"]}),
    ("BOTS", {**COMUN, "prueba": "DCA-MARTINGALA", "nombre": "Bot DCA de promediado con multiplicador 2 (martingala)",
              "instrumento": "BTC; ruta de precios del perpetuo BTCUSDT 15m como proxy del spot",
              "script": "12_basura/t7_bots.py",
              "datos": {"fuente": D_PERP, "archivo": "futures/BTCUSDT_15m.csv", "periodo": "2020-09-01 a 2026-09-09"},
              "reglas": [("capital 32 unidades; orden base 1 a mercado; órdenes DCA límite a -2, -4, -6, -8 y -10 % del "
                         "precio de la orden base, de 1, 2, 4, 8 y 16 unidades (multiplicador 2 desde la segunda)"),
                         ("toma de beneficio: venta de todo a +1.5 % sobre el precio medio; nueva ronda a la apertura "
                         "siguiente; sin stop de pérdidas"),
                         ("ruta dentro de la vela de 15 min como en GRID-SPOT; llenados al precio límite o a la apertura "
                         "si la vela salta el nivel; comisión 0.10 % por lado")],
              "parametros": {"base": 1, "dca": 1, "multiplicador": 2.0, "desviacion": 0.02, "max_dca": 5,
                             "take_profit": 0.015, "comision_lado": 0.001, "stop": None},
              "metrica_primaria": ("Sharpe anualizado (raíz de 365) del capital diario del bot menos el de BTC con "
                                   "exposición constante igual a la media del bot (rebalanceo diario, sin costes); IC95 "
                                   "bootstrap por día emparejado; p bilateral"),
              "placebo": "benchmark pasivo: BTC con exposición constante igual a la exposición media del bot",
              "secundarias": ["% de rondas ganadoras (Wilson)", "drawdown máximo", ("días atascado con todas las DCA "
                              "llenas"), "peor pérdida latente"]}),
]


def open_log() -> TrialsLog:
    return TrialsLog(path=LOG_PATH, quotas=QUOTAS, total=TOTAL, seed_debate=False)


def trials_of(script: str) -> list[tuple[str, dict]]:
    return [(f, p) for f, p in TRIALS if p["script"] == f"12_basura/{script}"]


def register(script: str) -> dict:
    """Register the trials of one script BEFORE loading market data; returns {prueba: trial id}."""
    log = open_log()
    return {p["prueba"]: log.register(f, p, agent=AGENT, tag=TAG_PREREG) for f, p in trials_of(script)}


def record_once(trial_id: str, metrics: dict) -> bool:
    """Append metrics unless an identical payload is already recorded (keeps reruns idempotent)."""
    import json
    log = open_log()
    key = json.dumps(metrics, sort_keys=True, ensure_ascii=False, allow_nan=False)
    for old in log.metrics_records(trial_id):
        if json.dumps(old, sort_keys=True, ensure_ascii=False, allow_nan=False) == key:
            return False
    log.record_metrics(trial_id, metrics)
    return True


assert sum(QUOTAS.values()) == TOTAL == len(TRIALS)
for _fam, _q in QUOTAS.items():
    assert sum(1 for f, _ in TRIALS if f == _fam) == _q, _fam
