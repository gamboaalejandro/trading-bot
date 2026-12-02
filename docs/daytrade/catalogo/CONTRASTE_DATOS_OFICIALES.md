# Contraste de los perpetuos de terceros con los datos oficiales de Binance (H14)

Fecha: 2026-12-02. Agente: datos-oficiales. Cierra el hueco **H14** de `CRITICA_v02.md` y el punto 7 de §9 del
catálogo (parte de contraste).

Etiquetas: [EVIDENCIA] = dato de una fuente citada. [CÁLCULO] = sale de
`docs/research/data_scripts/contrast_official_binance.py`. [OPINIÓN] = juicio propio. [VERIFICAR] = sin confirmar.

Términos que se usan:
- **Perpetuo**: contrato de futuros sin vencimiento (USDT-M: liquidado en USDT).
- **Vela de 15 min** (kline): resumen de 15 minutos de operaciones. **OHLCV** = apertura (open), máximo (high),
  mínimo (low), cierre (close) y volumen.
- **Funding**: pago periódico entre largos y cortos del perpetuo (cada 8 h en general).
- **Vela de relleno**: vela que una fuente inventa durante una caída del exchange, con precio plano.
- **sha256 / CHECKSUM**: huella digital de un archivo. Si un solo byte cambia, la huella cambia.

## Resumen

1. **Los precios son idénticos.** En los 5 perpetuos (BTC, ETH, SOL, BNB y XRP), el 100 % de las velas de 15 min
   tienen el mismo OHLC en la fuente de terceros y en el archivo oficial: 1 054 663 velas comparadas, 0 diferencias
   [CÁLCULO].
2. **No falta ni sobra ninguna vela real.** Las únicas velas oficiales que no están en los datos locales son las de
   relleno que se quitaron a propósito (10 por símbolo, 15 en BTC). En el archivo oficial esas velas tienen
   **0 operaciones y volumen 0**: quitarlas era correcto [CÁLCULO].
3. **El volumen difiere un poco.** Cambia en el 4-18 % de las velas, casi siempre en milésimas. Unas 3 de cada 4
   diferencias son operaciones asignadas a la vela de al lado. Hay dos defectos de la fuente de terceros: 3 días con el
   volumen **duplicado** en ETH, SOL y XRP (2022-09-11 a 2022-09-13) y volumen ficticio en la vela posterior al relleno
   del 2024-10-28 [CÁLCULO].
4. **El funding es idéntico.** Coincide en el 100 % de los eventos, con diferencias de redondeo de 1e-16 como máximo.
   Faltan 6 eventos de SOL de noviembre de 2022 (intervalos de 2 h durante la quiebra de FTX). El 49.9 % de ceros del
   funding de BNB **también está en el dato oficial**: no es una anomalía [CÁLCULO].
5. **Ningún resultado de precios del catálogo cambia.** E4 (M1), D7, B1 y el resto de piezas de cripto intradía usan solo
   precios. La salvedad de H14 se puede quitar para estas 5 monedas entre 2020-09 y 2026-09. Lo que podría cambiar es
   menor: lo que usa volumen (BRK4H B5 en perpetuos) y el funding de SOL de noviembre de 2022. Y el veredicto sobre el
   funding de BNB (§5) [OPINIÓN].

## 1. Qué se comparó

| | Archivo oficial | Fuente de terceros (la que usa la investigación) |
|---|---|---|
| Origen | data.binance.vision, el archivo público de datos de Binance [EVIDENCIA] | github.com/kbsingh1399/Backtesting_Data @ `735eb87ffafb5c431162d7fec0d9bb3bf88d6d47`, normalizado con `regenerate_data.py` (`DATOS_REGENERADOS.md`) |
| Velas | `futures/um/monthly/klines/{SYM}/15m/`, 2020-09 a 2026-08; más los diarios `futures/um/daily/klines/{SYM}/15m/` del 2026-09-01 al último día local y de los días incompletos de un mes | `/home/user/harness/data/futures/{SYM}_15m.csv` |
| Funding | `futures/um/monthly/fundingRate/{SYM}/`, 2020-09 a 2026-08 (no hay archivo diario de funding) | `/home/user/harness/data/funding/{SYM}.csv` |
| Integridad | 779 zips; **todos** coinciden con su `.CHECKSUM` (sha256 publicado por Binance) | sha256 de cada CSV en el informe JSON (coinciden con el anexo de `DATOS_REGENERADOS.md`) |

- Los datos oficiales están en `/home/user/harness/data/official/`, fuera de git. Repiten la estructura de rutas del
  archivo de Binance. `MANIFEST.json` lista la URL, el sha256 y el estado de cada zip.
- **Dos huecos del archivo mensual oficial** [CÁLCULO]: los meses de SOLUSDT y XRPUSDT no traen los días 2022-02-26 a
  2022-02-28 ni 2022-04-01 a 2022-04-02 (480 velas cada uno). El archivo diario oficial sí los tiene, así que el script
  completa con los diarios solo los días con menos de 96 velas. Donde los dos coinciden (68 velas de SOL), no hay
  ningún conflicto.
- Cómo se compara: unión por la hora de apertura de la vela (ms UTC) e igualdad exacta de los números. El funding se
  une al minuto más cercano, porque la hora oficial lleva milisegundos de desfase (`calc_time` termina en 003, 016...).
- **No es una muestra: se compara todo.** Aun así, cada proporción lleva su IC95 de Wilson, como pide la constitución.
- No se tocó la muestra intacta: los diarios de BTC y ETH llegan solo hasta el último día local (2026-09-09).

## 2. Velas: OHLC [CÁLCULO]

| Símbolo | Ventana local (UTC) | Velas locales | Velas unidas | OHLC idéntico | IC95 Wilson | Faltan en local | De ellas, con operaciones | Sobran en local |
|---|---|---|---|---|---|---|---|---|
| BTCUSDT | 2020-09-01 00:00 → 2026-09-09 21:00 | 211 174 | 211 174 | 100 % | [99.998; 100] | 15 | 0 | 0 |
| ETHUSDT | 2020-09-01 00:00 → 2026-09-09 22:30 | 211 185 | 211 185 | 100 % | [99.998; 100] | 10 | 0 | 0 |
| SOLUSDT | 2020-09-14 07:00 → 2026-09-10 00:30 | 209 917 | 209 917 | 100 % | [99.998; 100] | 10 | 0 | 0 |
| BNBUSDT | 2020-09-01 00:00 → 2026-09-10 01:15 | 211 196 | 211 196 | 100 % | [99.998; 100] | 10 | 0 | 0 |
| XRPUSDT | 2020-09-01 00:00 → 2026-09-10 00:00 | 211 191 | 211 191 | 100 % | [99.998; 100] | 10 | 0 | 0 |

- Las velas que faltan en local son exactamente las de relleno de `DATOS_REGENERADOS.md` §3: 2021-03-02 01:15-01:45,
  2022-05-01 22:30, 2022-05-28 16:45-17:00 y 2024-10-28 20:00-20:45 UTC, más 2023-11-10 15:15-16:15 en BTC. En el
  archivo oficial las 55 tienen 0 operaciones y volumen 0. Solo 5 caen dentro de una sesión de NYSE (BTC, 2023-11-10,
  de 10:15 a 11:15 ET).
- El archivo oficial no tiene duplicados, ni horas desalineadas, ni huecos en la rejilla de 15 min dentro de la
  ventana. `close_time = open_time + 15 min − 1 ms` en el 100 % de las velas.

## 3. Velas: volumen [CÁLCULO]

| Símbolo | Velas con volumen distinto | % (IC95 Wilson del OHLCV idéntico) | De ellas, en pares contiguos de signo opuesto | Días con la suma diaria distinta en > 1 % | Diferencia del volumen total |
|---|---|---|---|---|---|
| BTCUSDT | 38 941 | 18.4 % (OHLCV idéntico 81.56 % [81.39; 81.72]) | 29 369 (75 %) | 4 de 2 200 | −0.004 % |
| ETHUSDT | 32 565 | 15.4 % (84.58 % [84.43; 84.73]) | 25 285 (78 %) | 4 de 2 200 | +0.233 % |
| SOLUSDT | 13 961 | 6.7 % (93.35 % [93.24; 93.46]) | 10 103 (72 %) | 5 de 2 188 | +0.215 % |
| BNBUSDT | 8 569 | 4.1 % (95.94 % [95.86; 96.03]) | 6 319 (74 %) | 2 de 2 201 | −0.006 % |
| XRPUSDT | 16 277 | 7.7 % (92.29 % [92.18; 92.41]) | 11 373 (70 %) | 5 de 2 201 | +0.078 % |

- **Patrón principal.** Una vela tiene unas unidades de más y la siguiente las mismas de menos (por ejemplo, BTC
  2020-09-02 07:15 y 07:30 UTC: +4.906 y −4.906 BTC). La suma se conserva: es la frontera entre velas. La mediana de la
  diferencia relativa es de 1.5·10⁻⁵ en BTC y 1.4·10⁻⁵ en ETH [CÁLCULO].
- **Defecto 1: volumen duplicado.** En ETH, SOL y XRP, las 288 velas del 2022-09-11 00:00 al 2022-09-13 23:45 UTC
  tienen en local el doble del volumen oficial (cociente entre 1.95 y 2.05). Por eso la diferencia total de ETH y SOL es
  del 0.2 %. BTC y BNB no tienen este defecto.
- **Defecto 2: volumen ficticio tras el relleno.** La vela local del 2024-10-28 21:00 UTC tiene entre 12.7 (XRP) y 61.5
  (ETH) veces el volumen oficial en los 5 símbolos. Es la vela que sigue al relleno de 20:00-20:45.
- **Otros casos aislados**, sin patrón claro: SOL 2025-07-16 17:00 (×47), BTC 2021-05-19 13:15 (local un 97 % menor,
  día del desplome de mayo de 2021) y BTC/ETH/BNB 2025-01-29 01:15 (×2-×2.8).

## 4. Funding [CÁLCULO]

Ventana: 2020-09-01 a 2026-08-31 (SOL desde su alta, el 2020-09-14). Las 27-28 filas locales de 2026-09-01 a
2026-09-10 no se contrastan: el archivo mensual de septiembre incluye la ventana intacta de H16 y no se descargó.

| Símbolo | Eventos oficiales | Eventos unidos | Iguales (±1e-12) | IC95 Wilson | Diferencia máxima | Faltan en local | Sobran en local | Ceros exactos (oficial) | Exactamente 0.01 % (oficial) |
|---|---|---|---|---|---|---|---|---|---|
| BTCUSDT | 6 573 | 6 573 | 100 % | [99.94; 100] | 1.0e-16 | 0 | 0 | 0 % | 32.5 % |
| ETHUSDT | 6 573 | 6 573 | 100 % | [99.94; 100] | 1.0e-16 | 0 | 0 | 0 % | 31.3 % |
| SOLUSDT | 6 608 | 6 602 | 100 % | [99.94; 100] | 1.0e-16 | 6 | 0 | 0.02 % | 34.7 % |
| BNBUSDT | 6 573 | 6 573 | 100 % | [99.94; 100] | 1.0e-16 | 0 | 0 | **49.9 %** | 0 % |
| XRPUSDT | 6 573 | 6 573 | 100 % | [99.94; 100] | 1.0e-16 | 0 | 0 | 0.02 % | 38.0 % |

- Las diferencias son solo de representación decimal (por ejemplo, 0.0020058999999999 frente a 0.0020059): el dato
  local sale de dividir un porcentaje entre 100.
- **SOL, noviembre de 2022.** El archivo oficial tiene 101 eventos fuera del ciclo de 8 h entre el 2022-11-09 20:00 y el
  2022-11-18 08:00 UTC: 99 con intervalo de 2 h y 2 de 4 h (la nota de `DATOS_REGENERADOS.md` hablaba de 4 h). Faltan en
  local 6 de ellos (2022-11-10 04:00, 06:00, 10:00 y 12:00; 2022-11-15 02:00 y 10:00). Son eventos con el mismo valor que
  el anterior, que la serie propagada no podía ver. Confirma el aviso de "liquidaciones perdidas" de ese documento.
- **BNB.** El dato oficial tiene el mismo 49.9 % de ceros exactos que el local, y ningún valor de 0.01 %. Es coherente
  con un tipo de interés del 0 % en la fórmula de BNBUSDT [EVIDENCIA secundaria: resumen del buscador del anuncio de
  Binance citado en `DATOS_REGENERADOS.md`]. **El funding de BNB no es una anomalía de la fuente.**
- **BTC.** El 32.5 % de los eventos vale exactamente 0.0100 %: es la cifra que el catálogo daba en D8 con el dato sin
  verificar. Queda verificada.

## 5. Qué resultados del catálogo podrían cambiar

| Pieza o resultado | Qué datos usa | ¿Cambia? |
|---|---|---|
| E4 · M1 (ETH y BTC), C13 | OHLC de 15 min en la sesión de NY; funding en el neto | **No.** Precios idénticos; funding idéntico en BTC y ETH [CÁLCULO] |
| D7 · apertura de NY, B1 · placebo de hora | OHLC de 15 min | **No** [CÁLCULO] |
| E3 · ORB de NY, C4b (modelo de llenado maker) | máximo y mínimo de 15 min | **No** [CÁLCULO] |
| B2-B8, B10, D9 (FOMC, IPC, terciles, SMA50, inside day, gap, fin de semana, shocks) | OHLC | **No** [CÁLCULO] |
| B9 · funding extremo, D8 · crowding, B11 · ventana de liquidación | funding | **No** en BTC, ETH y XRP. En SOL faltan 6 eventos de 2022-11, que no cambian un percentil de 365 días ni un umbral de 0.03 % [OPINIÓN] |
| Agregados de 1 h, 4 h y 1 día | se derivan de las velas de 15 min | OHLC **no**; el volumen sí, como el de 15 min [CÁLCULO] |
| E6 · BRK4H, variante B5 (filtro de volumen relativo en 4 h, en perpetuos) | volumen | **Podría**, en pocos casos: el volumen duplicado de 2022-09-11/13 puede activar el filtro rvol ≥ 1.5 en ETH, SOL y XRP. BRK4H ya está en nivel C y su presupuesto está agotado, así que no cambia ninguna decisión [OPINIÓN] |
| Exclusión del funding de BNB (`config/research.yml`, `funding_excluded`) | funding | **El motivo ya no se sostiene:** el dato es real. Reincluirlo es decisión de quien mantiene esa configuración y de la investigación diaria; no se cambia aquí [OPINIÓN] |
| Carry (🔒 por "funding sin verificar") | funding | Para estos 5 símbolos, el bloqueo de datos desaparece. Los otros 13 perpetuos del universo diario siguen sin contrastar. Probar el carry sigue costando un ensayo [OPINIÓN] |
| T3 y todo lo de spot | velas spot de otra fuente (finom/static-klines) | Fuera de este contraste: sigue sin verificar [VERIFICAR] |

**Conclusión sobre H14** [OPINIÓN]. E4, D7 y B1 pueden seguir como candidatos ✅ sin la salvedad de los datos: el
contraste con el archivo oficial no encuentra ninguna diferencia de precio. La reproducción "byte a byte" del
verificador B repetía el cálculo; ahora además los datos están verificados contra la fuente oficial. Esto no mejora la
evidencia del efecto: solo quita una duda sobre los datos. El catálogo lo actualiza quien lo mantiene; este agente no lo
edita.

**De paso** [CÁLCULO]. El archivo oficial trae columnas que los CSV locales no tienen: número de operaciones y volumen
comprador taker (`taker_buy_volume`). Para estos 5 símbolos, la frase de §3 del catálogo "el volumen comprador taker y el
número de operaciones no están en los CSV locales" ya tiene solución: están en `/home/user/harness/data/official/`.

## 6. Límites

- Solo 5 perpetuos y solo velas de 15 min y funding. No se contrastaron los otros 13 perpetuos, ni el spot, ni las velas
  de 1 h, 4 h y 1 día (salen de las de 15 min).
- Se compara con el CSV normalizado, no con el parquet crudo de la fuente, que se borró tras normalizar. Los sha256 de los
  CSV coinciden con los del anexo de `DATOS_REGENERADOS.md`.
- La comparación del archivo oficial con la API en vivo (`/fapi/v1/klines`, `/fapi/v1/fundingRate`) no se hizo: la API
  está bloqueada desde el contenedor [VERIFICAR, poco riesgo: el archivo lo publica Binance].
- Ninguna de estas comprobaciones es un ensayo: no se calculó ninguna estrategia.

## 7. Cómo reproducirlo

```bash
python3 -I docs/research/data_scripts/contrast_official_binance.py fetch     # ~780 zips, ~55 MB, verifica cada CHECKSUM
python3 -I docs/research/data_scripts/contrast_official_binance.py compare   # ~7 s; escribe official/contrast_report.json
```

| Archivo (fuera de git) | sha256 en esta ejecución |
|---|---|
| `/home/user/harness/data/official/MANIFEST.json` (lleva la hora de descarga; cambia en cada `fetch`) | `09e560363c0bd2fe7f9a768a7e26556b86eb8ae0973db777df014f39bc3bf33a` |
| `/home/user/harness/data/official/contrast_report.json` (determinista, salvo el sha256 del manifiesto) | `392b3999301253034e454d0c93320a9b9541c11bf972c097056de8b5b65e7f2c` |

Los sha256 de cada zip oficial están en `MANIFEST.json` y en los `.CHECKSUM` que publica Binance. Requiere pandas 3.0.5
y numpy; no necesita la API de Binance.
