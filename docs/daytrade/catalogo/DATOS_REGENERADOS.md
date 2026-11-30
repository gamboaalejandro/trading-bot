# Datos regenerados: perpetuos de Binance y QQQ 1m

Fecha: 2026-11-30. Los datos se volvieron a descargar porque el contenedor se recicló. Son datos reales de dos
repositorios públicos de GitHub, fijados por commit. **No hay datos sintéticos.** Nada se rellenó ni se interpoló.

- Datos: `/home/user/harness/data/` (fuera de git; nunca se suben al repo).
- Scripts (en el repo):
  - `docs/research/data_scripts/fetch_raw_sources.sh`: descarga solo los archivos necesarios (sparse checkout).
  - `docs/research/data_scripts/regenerate_data.py`: normaliza, agrega y hace el control de calidad.
- Procedencia y QC legibles por máquina:
  - `meta/regenerated_manifest.json`: sha256, filas y rango de cada salida.
  - `meta/qc_regenerated.json`: resultados del control de calidad.
  - `meta/sources/`: manifiestos originales de las fuentes y calendario de sesiones.
- Los clones crudos se borraron después de normalizar.

Etiquetas: [EVIDENCIA] = dato de la fuente o de un documento citado. [CÁLCULO] = sale de `regenerate_data.py`.
[OPINIÓN] = juicio propio. [VERIFICAR] = pendiente de confirmar.

## 1. Fuentes

| Dataset | Repo @ commit (fecha del commit) | Archivo crudo | sha256 del crudo | Licencia |
|---|---|---|---|---|
| Perpetuos USDT-M de Binance, 15m, con funding | github.com/kbsingh1399/Backtesting_Data @ `735eb87ffafb5c431162d7fec0d9bb3bf88d6d47` (2026-10-02) | `Binance_Data/{SYM}USDT_15m_master_2020_2026.parquet` | ver tabla de abajo | no declarada: solo investigación interna |
| QQQ 1 min, SIP de Alpaca, RAW, con pre y post-market | github.com/ramires666/rtharb @ `3c95880f5b9977f84e042a4076b96669f2f8f895` (2026-08-24) | `data_cache/QQQ_1m.parquet` | `65058e81354645b79c4990f004e1d19ad586a9f28634cbfdf983135d855f8a96` | no declarada: solo investigación interna |

| Crudo | Blob git | sha256 | Filas | ¿Coincide con el manifiesto de la fuente? |
|---|---|---|---|---|
| BTCUSDT | `be16cc0a64ab` | `be93df1c0ed2a12e5201f4ec9422b7a7fbbe1f27fb590d866fd2ddb266cc6b8d` | 211 189 | filas y rango sí; sha256 no (*) |
| ETHUSDT | `8fde6bb14c06` | `eeb379ad1341dc9ff4d327c22e5d30d7c9e9f7a2141935222e4ba3aaf2d16d2c` | 211 195 | filas y rango sí; sha256 no (*) |
| SOLUSDT | `0ae40c995d9b` | `efb8bb7861de6186ae93ba057633e5d60760a001bc755b37a97994c96cfd7bd7` | 209 927 | filas y rango sí; sha256 no (*) |
| BNBUSDT | `84723b1366b1` | `a02628507004006af44a88d3ce12c2a67a31401eb01e83a65f49b8581fd41409` | 211 206 | filas y rango sí; sha256 no (*) |
| XRPUSDT | `643e24a607b7` | `5690ebf715e32d1a3ef2bc807d0f7c57ed2479bd9da23e1b045c80738ad91a19` | 211 201 | filas y rango sí; sha256 no (*) |
| QQQ | `d5b0e2d70098` | `65058e81…f8a96` | 446 948 | **sí**: sha256 y filas idénticos a `mega_cap_sip_manifest.json` [EVIDENCIA] |

(*) [EVIDENCIA] El `master_sha256` y el `master_size_mb` del manifiesto de la fuente no coinciden con el parquet
publicado en ese commit. Por ejemplo, para BTC el manifiesto dice 86.22 MB y el archivo pesa 83.4 MB. Lo más
probable es que el manifiesto describa un export anterior del mismo dataset. Lo que fija la procedencia es el commit
y el blob de git. Además, lo que se deriva del crudo con la regla original es **idéntico byte a byte a lo que usó la
investigación de cripto de 2026-10** (ver §4.1).

## 2. Formato y reglas

**Perpetuos** (`futures/{SYM}USDT_{15m,1h,4h,1d}.csv`)
- Columnas: `timestamp,open,high,low,close,volume`.
  - `timestamp` = apertura de la vela en ms UTC. Se comprobó que `close_time = open + 15m − 1 ms` en el 100 % de las filas.
  - `volume` = volumen en moneda base.
- **Velas de relleno eliminadas** (`volume == 0` **o** `trade_count == 0`). Son velas que la fuente rellenó durante
  caídas: tienen OHLC plano. El filtro `trade_count == 0` amplía el pedido original (`volume == 0`); la razón está en §4.1.
- Agregados a 1h, 4h y 1d desde las velas de 15m ya filtradas. Una vela agregada solo se emite si **todas** sus
  sub-velas de 15m son reales. Es la misma regla de completitud que `normalize_data.py`.
  - Se pidió 1h. Los de 4h y 1d se generaron también porque `normalize_data.py` los genera.
  - Hay horas y días que faltan (ver §3). El loader del harness (`apps/research/data/loader.py`) los reindexa como filas
    NaN y nunca los rellena. **Cualquier indicador sobre 1d debe tolerar NaN** (por ejemplo, con `min_periods`). [OPINIÓN]

**Funding** (`funding/{SYM}USDT.csv`)
- Columnas: `timestamp,funding_rate`. `funding_rate` es una fracción: 0.0001 = 0.01 %.
- La fuente trae el último funding propagado a cada vela de 15m. Se toma:
  - en cada frontera 00/08/16 UTC;
  - en cualquier vela donde el valor cambie.
- Es la misma derivación que `normalize_data.py`. Ninguna vela de relleno cae en una frontera ni cambia el funding,
  así que el filtro no lo afecta.

**QQQ** (`intraday/QQQ_{1m,5m}.csv`)
- Columnas: `timestamp,open,high,low,close,volume,trade_count,vwap`.
  - Las dos últimas son extra respecto al formato estándar; el loader selecciona columnas por nombre.
  - `volume` y `trade_count` son enteros (acciones y número de operaciones).
- `timestamp` = apertura del minuto en ms UTC, convertida de forma exacta desde el índice con zona `America/New_York`
  (horario de verano incluido).
- Precios **RAW**: sin ajustar por splits ni dividendos. En el periodo no hay saltos compatibles con un split (§4.2).
  Los ex-dividendo trimestrales dejan pequeños huecos de precio que importan en tenencias de varios días, no intradía. [OPINIÓN]
- La vela de 5m agrega los minutos presentes en su intervalo de 5 minutos:
  - En RTH las velas de 5m están completas, porque el 100 % de los minutos RTH existe.
  - En pre y post-market un minuto sin operaciones no tiene vela en la fuente. Eso no es un hueco y no se rellena.
  - `vwap` de 5m = Σ(vwap·volumen) / Σ volumen de los minutos.

## 3. Cobertura [CÁLCULO]

| Símbolo | 15m: filas (desde → hasta, UTC) | 1h | 4h | 1d (hasta) | Funding: filas (hasta) | Velas de relleno quitadas |
|---|---|---|---|---|---|---|
| BTCUSDT | 211 174 (2020-09-01 00:00 → 2026-09-09 21:00) | 52 790 | 13 193 | 2 194 (2026-09-08) | 6 600 (2026-09-09 16:00) | 15 (6 con vol 0 + 9 con 0 operaciones) |
| ETHUSDT | 211 185 (2020-09-01 00:00 → 2026-09-09 22:30) | 52 793 | 13 195 | 2 195 (2026-09-08) | 6 600 (2026-09-09 16:00) | 10 (6 + 4) |
| SOLUSDT | 209 917 (2020-09-14 07:00 → 2026-09-10 00:30) | 52 476 | 13 116 | 2 182 (2026-09-09) | 6 630 (2026-09-10 00:00) | 10 (6 + 4) |
| BNBUSDT | 211 196 (2020-09-01 00:00 → 2026-09-10 01:15) | 52 796 | 13 196 | 2 196 (2026-09-09) | 6 601 (2026-09-10 00:00) | 10 (6 + 4) |
| XRPUSDT | 211 191 (2020-09-01 00:00 → 2026-09-10 00:00) | 52 795 | 13 196 | 2 196 (2026-09-09) | 6 601 (2026-09-10 00:00) | 10 (6 + 4) |

- Velas de relleno quitadas, en UTC, iguales en los 5 símbolos:
  - 2021-03-02 01:15-01:45;
  - 2022-05-01 22:30;
  - 2022-05-28 16:45 y 17:00;
  - 2024-10-28 20:00-20:45;
  - solo en BTC, también 2023-11-10 15:15-16:15.
- Lo que falta por esas velas:
  - **1h**: 7 horas en BTC y 5 en los demás.
  - **4h**: 6 velas en BTC y 4 en los demás.
  - **1d**: faltan los días 2021-03-02, 2022-05-01, 2022-05-28 y 2024-10-28, más 2023-11-10 en BTC.
- El último día incompleto de cada serie no se emite en 1d.

| QQQ | Filas | Desde → hasta (UTC) | Detalle |
|---|---|---|---|
| 1m | 446 948 | 2024-08-22 08:00 → 2026-08-21 23:59 (04:00 → 19:59 ET) | 501 sesiones: 496 completas y 5 medias jornadas (2024-11-29, 2024-12-24, 2025-07-03, 2025-11-28 y 2025-12-24) |
| 5m | 95 669 | 2024-08-22 08:00 → 2026-08-21 23:55 | 39 073 velas entre 09:30 y 16:00 ET |

Filas de 1m por hora de Nueva York:
- 151 551 antes de las 09:30;
- 195 147 entre las 09:30 y las 16:00. Son los 194 490 minutos RTH esperados más 657 minutos de post-market de las
  medias jornadas;
- 100 250 desde las 16:00.

## 4. Control de calidad

### 4.1 Perpetuos [CÁLCULO salvo que se indique]

- **Integridad.** En todos los archivos de salida (15m, 1h, 4h y 1d) hay 0 en cada una de estas comprobaciones:
  - duplicados;
  - timestamps desalineados o desordenados;
  - velas OHLC inválidas (high < max(o,c), low > min(o,c) o precio ≤ 0);
  - celdas NaN;
  - velas con volumen 0.

  Los únicos huecos son las velas de relleno quitadas. El mayor dura 1.5 h en 15m.
- **Reproducibilidad.** Se aplicó la regla original de `normalize_data.py` (sin filtrar) a los crudos nuevos. Los
  **25 de 25** archivos resultantes (15m, 1h, 4h, 1d y funding × 5 símbolos) tienen **el mismo sha256** que los que usó
  la investigación de 2026-10, registrados en `docs/research/results/E0/data_audit.md`. Los datos de partida son, por
  tanto, exactamente los mismos. Los archivos de funding de ahora son esos mismos archivos.
- **Por qué se filtra también `trade_count == 0`.** Además de las 6 velas con volumen 0 ya conocidas, hay 4 velas por
  símbolo (9 en BTC) que la regla `volume == 0` no detecta. Las cuatro cosas siguientes salen de la fuente [EVIDENCIA]:
  - tienen OHLC plano;
  - tienen `trade_count = 0` y `volume_quote = 0`;
  - aun así tienen `volume_base > 0`, por ejemplo 11 704.9 BTC en la vela de 2023-11-10 16:00 UTC;
  - mientras tanto, el `spot_close` de la misma fuente se mueve: en BTC hay 15 valores distintos en sus 15 velas de
    relleno, y en los demás entre 8 y 10 de 10.

  Son relleno con volumen ficticio. Antes no se enmascaraban: el loader solo enmascara `volume == 0`.
- **Plausibilidad.** Cierres diarios mínimo y máximo de BTC por año, coherentes con `docs/research/DATA.md`:

  | Año | Mínimo | Máximo |
  |---|---|---|
  | 2021 | 29 337 | 67 607 |
  | 2022 | 15 773 | 47 704 |
  | 2023 | 16 610 | 44 210 |
  | 2024 | 39 567 | 106 075 |
  | 2025 | 76 298 | 124 628 |
  | 2026 (hasta 09-08) | 58 605 | 96 908 |

  Base futuros/spot frente al `spot_close` de la misma fuente (no es una fuente independiente):

  | Símbolo | Mediana | p99 de \|base\| |
  |---|---|---|
  | BTC | −3.9 pb | 16.8 pb |
  | ETH | −3.9 pb | 21.1 pb |
  | SOL | −4.1 pb | 38.1 pb |
  | BNB | 0.0 pb | 30.6 pb |
  | XRP | −4.0 pb | 28.4 pb |

  En BNB el futuro no copia al spot: los cierres son iguales solo en el 0.1-1.7 % de las velas según el año.
- **Funding:**
  - Rangos:

    | Símbolo | Mínimo | Máximo |
    |---|---|---|
    | BTC | −0.119 % | +0.249 % |
    | ETH | −0.356 % | +0.375 % |
    | SOL | −2.0 % (2022-11-09 20:00 UTC, FTX) | +0.332 % |
    | XRP | −0.5025 % | +0.323 % |

  - Solo SOL tiene cambios fuera de la rejilla de 8h: 69 velas, todas entre 2022-11-09 20:00 y 2022-11-18 06:00 UTC
    (FTX), con intervalos de 4h.
  - **Liquidaciones perdidas** [VERIFICAR]. Una liquidación cada 4h (o 1h) con el mismo valor que la anterior no deja
    rastro en la serie propagada. Por eso esos periodos quedan infracontados. Binance cambia la frecuencia de
    liquidación de algunos contratos: ver el anuncio [Funding Rate Settlement Frequency (2025-05-02)](https://www.binance.com/en/support/announcement/3243c81a35bd4f0c86a37315c3dc96cc).
  - **Hallazgo sobre BNB** [CÁLCULO + EVIDENCIA, VERIFICAR]:
    - El patrón que llevó a excluir su funding se repite **todos los años** de 2020 a 2026: entre el 36 % y el 65 % de
      los valores son 0 exacto y ninguno vale 0.01 %.
    - Ese patrón es justo lo que produce la fórmula de Binance si el componente de interés es 0 %. Con
      F = P + clamp(I − P, ±0.05 %) e I = 0, cuando la prima es pequeña F vale exactamente 0.
    - Según el resumen del buscador, el anuncio de Binance [Funding Rate Formula and Mark Price (2025-09-18)](https://www.binance.com/en-AE/support/announcement/detail/c00588a7e8504b3eb28d02a2da00530b)
      dice que el interés es 0 % para **BNBUSDT** y ETHBTC. La página no se abrió desde el contenedor.
    - El funding de BNB podría ser **correcto** y no una anomalía.
    - Sigue sin verificarse contra `/fapi/v1/fundingRate`. `load_funding('BNBUSDT')` sigue excluyéndolo; no se cambió código.
  - En BTC, ETH, SOL y XRP la fracción de valores exactamente iguales a 0.01 % cae en 2025-2026. En BTC pasa de
    31-57 % en 2020-2024 a 17 % en 2025 y 7 % en 2026; en ETH, a 19 % y 5 %. Podría ser el régimen de mercado o el
    cambio de fórmula de 2025-09. [VERIFICAR]

### 4.2 QQQ [CÁLCULO salvo que se indique]

- **Archivo crudo.** El sha256 y las filas (446 948) del crudo son idénticos a su manifiesto [EVIDENCIA]. Es el mismo archivo que se
  auditó el 2026-11-13 (`docs/daytrade/DATA_SOURCES.md`). En esa auditoría el máximo y mínimo RTH frente al diario
  oficial dieron una mediana de 0-0.5 pb [EVIDENCIA previa, no repetida].
- **Integridad.** En 1m y en 5m hay 0 duplicados, 0 desalineados, 0 velas OHLC inválidas, 0 velas con volumen 0 y 0 NaN.
  El `vwap` de cada minuto está dentro de [low, high] en el 100 % de las velas.
- **Sesiones.** Las 501 sesiones del calendario de la fuente (`meta/sources/market_calendar.csv`) tienen el 100 % de sus
  minutos RTH: 390, o 210 en media jornada. No hay días con datos fuera del calendario ni días del calendario sin datos.
  Todas las barras caen entre 04:00 y 19:59 ET.
- **Hora UTC.** La primera vela RTH de cada sesión cae a las 13:30 UTC en horario de verano (EDT) y a las 14:30 UTC en
  horario estándar (EST), con 0 errores. Se comprobó con la regla de horario de verano de EE. UU. programada aparte
  (2.º domingo de marzo a 1.er domingo de noviembre), sin depender de la base tz.
- **Precios.** Rango del cierre RTH:
  - 2024 (desde el 22-ago): 448.87-538.20;
  - 2025: 416.24-635.87;
  - 2026 (hasta el 21-ago): 558.29-746.10.

  La mediana del rango diario RTH es 1.25 %. El mayor movimiento en 1 minuto dentro del día es de 3.98 %, así que no hay
  saltos compatibles con un split.
- **Atípico conocido, que no se tocó.** El 2025-05-12 a las 08:04 ET (pre-market) la vela tiene low y close en 487.605,
  entre minutos que cotizan en torno a 507. Su vwap es 505.48. Es un print aislado de SIP; de ahí salen los dos mayores
  "movimientos" de 1 minuto (−3.85 % y +3.98 %). **Las señales de pre-market deben usar vwap o filtros robustos.** [OPINIÓN]
- **Movimientos grandes con volumen alto, probablemente reales:**
  - 2025-04-09 13:19 ET, +2.75 %. Coincide con la pausa arancelaria [VERIFICAR la atribución].
  - 2026-03-23 07:05 ET, +1.78 %, con 160 623 acciones en ese minuto frente a 4 657 y 6 903 en los dos anteriores.

## 5. Qué cambia respecto a los datos de la investigación de 2026-10

- **15m:** faltan las velas de relleno de §3 (15 en BTC y 10 en los demás).
  - Las de volumen 0 ya se enmascaraban en el loader, así que en eso el efecto es nulo.
  - Las de 0 operaciones sí entraban antes, con volumen ficticio y precio plano.
- **1h, 4h y 1d:** hay entre 4 y 7 velas menos por símbolo: las horas y días que contenían relleno. Antes se emitían
  mezclando velas reales y de relleno.
- **Funding:** idéntico.
- [OPINIÓN] El impacto en los resultados anteriores es despreciable: unas 10-15 velas en unas 211 000.

## 6. Límites y lo que falta

- Los perpetuos terminan el 2026-09-09/10: falta todo lo posterior. QQQ termina el 2026-08-21.
- El funding se derivó de una columna propagada. **No está verificado** contra la API oficial, que está bloqueada desde
  este contenedor. Es el bloqueo pendiente para CARRY.
- Las licencias no están declaradas en ninguna de las dos fuentes. Solo sirven para investigación interna; no se redistribuyen.
- No se regeneraron:
  - el spot de cripto;
  - los otros 13 perpetuos;
  - las 9 megacaps de rtharb;
  - SPY 1m ni el CFD US100.

  No se pidieron. Todo eso está en `docs/research/DATA.md` y `docs/daytrade/DATA_SOURCES.md`.
- Los datos de QQQ son de un ETF del mercado de contado, no del CFD del broker. El CFD US100 de MT5 se exporta
  aparte desde la demo.

## 7. Cómo regenerar

```bash
bash docs/research/data_scripts/fetch_raw_sources.sh /home/user/harness/data/raw   # unos 700 MB, ~20 s
python3 -I docs/research/data_scripts/regenerate_data.py                           # ~20 s; requiere pandas 3.0.5 y pyarrow 26.0.0
rm -rf /home/user/harness/data/raw
```

En el clon parcial **no hay que** ejecutar `git ls-tree --long`: descarga los blobs uno a uno y llega a unos 2 GB.

[CÁLCULO] Se hicieron dos ejecuciones completas (descarga y normalización) y las dos dieron los mismos 27 sha256 del
anexo. El loader del harness (`load_ohlcv` y `load_funding`) lee todos los archivos sin error. Las velas quitadas
aparecen como filas NaN; en BTC son 15 en 15m, 7 en 1h, 6 en 4h y 5 en 1d.

## Anexo: sha256 de las salidas (2026-11-30, pandas 3.0.5)

| Archivo | sha256 |
|---|---|
| `funding/BNBUSDT.csv` | `3688e7af69dfe174358a5ea2c34c750e5d5f477583cd3bca227e2f530d32a6d0` |
| `funding/BTCUSDT.csv` | `bed68ff8e480c6dc987dff31080cff2c612fa292bb33faa27db15b8146fd8b4a` |
| `funding/ETHUSDT.csv` | `16542a31bca233c366d64dd054b5c9fe313362943db77d230aeacb4e0d2138fd` |
| `funding/SOLUSDT.csv` | `bbc5852b0f57c0804ee51d1508f22f0fcd49356a77bc27ffddd858596ec7d830` |
| `funding/XRPUSDT.csv` | `05071ac0c27a260619896a1497cfd691aa5ef2cd856dbb84c837e229fd8341cc` |
| `futures/BNBUSDT_15m.csv` | `b893162fca380c5fef63a8c548959b78d77654d300722dfd684c6786262dff74` |
| `futures/BNBUSDT_1h.csv` | `209ac3bb7bce1025b75904f4036d24662febd60f5abf9f8b143282082deaf81e` |
| `futures/BNBUSDT_4h.csv` | `047dbb6c782e51db7628bb9ac12da53b667957d827d2106e3b7773b423a28e1f` |
| `futures/BNBUSDT_1d.csv` | `54cf3758e06ddb456bf977c822ec63e2fa62852afabe24581b770e7260e1c27e` |
| `futures/BTCUSDT_15m.csv` | `578793aeaffd8b0bac9623339a527b763a8ea5fa7be030dffeca95b656eed968` |
| `futures/BTCUSDT_1h.csv` | `8410af3185579520ddf9fea9b31b50185fae4e6eb5c2553a83602c67e97bb36d` |
| `futures/BTCUSDT_4h.csv` | `c0443ed70140b5862f75b1e4e2ec2d03f6d9b5b40cce1b66a7145afa295633df` |
| `futures/BTCUSDT_1d.csv` | `c268e7bca56fd228b669f64b414a193e252d306c07dd285d558f15b0274e2283` |
| `futures/ETHUSDT_15m.csv` | `bf94f1ac1ac4a2826037d647581ae09e4ee0c335968fa189ef4dfaa203dbea70` |
| `futures/ETHUSDT_1h.csv` | `04fd42cbc9b3d5a548aa3a1e49cdf3b6d443be12ab0c44dd004976f89fca7530` |
| `futures/ETHUSDT_4h.csv` | `49c1b71b5c33607813f26aadc83cf1326bba25b81b17b86e0d4f30fe95b5e65a` |
| `futures/ETHUSDT_1d.csv` | `d763bd0e3936c36ce0eed0e94101e3be42ca4d6096848771488f03502c571ba8` |
| `futures/SOLUSDT_15m.csv` | `6d8cc208cb36a5c437a85373cb0fb886f64e0f4243ac2d368c3a5e1253012812` |
| `futures/SOLUSDT_1h.csv` | `22128721001c3375c3e8e0a4012808a371fc5cf4eb099b671502a98b617e3232` |
| `futures/SOLUSDT_4h.csv` | `de21661d5994cd51826c7dc050d2206d37f1c5f179ffd3b2379c247f8b582bf2` |
| `futures/SOLUSDT_1d.csv` | `4fe5822dd0542f80ea79f5e219748ed2b5440dbb017a00ea593d313d4484253a` |
| `futures/XRPUSDT_15m.csv` | `e5c5ed2200811496335d29ad4f298504624338359370e3c55003a6b37f4d27f7` |
| `futures/XRPUSDT_1h.csv` | `0a9e3613a4ecbdad4d4dabf34928da698c6b7b256f147604445dabb02898f4e5` |
| `futures/XRPUSDT_4h.csv` | `b3f56c165fa9e7a5170d33431ad20e578f702623b1f79505f9a30131e5b8595e` |
| `futures/XRPUSDT_1d.csv` | `ae225536282e4bbdba63c8a71cb4279c101397d94a25ca52d33f0ed4387acd46` |
| `intraday/QQQ_1m.csv` | `4a2931526ea75c6f44eb3bc7939ed0d6106f0bf7dda0075390c0c3439d0422e0` |
| `intraday/QQQ_5m.csv` | `f8eaed06cb960711210513370e933ab90f0468bf12739551ba6985c175168cb0` |
