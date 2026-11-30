# Catálogo de estrategias de day trading multiplataforma (BORRADOR)

**Versión 0.1, 2026-11-30.** Rama `feature/catalogo-estrategias`.

> **Estado: ninguna pieza ni combinación ha pasado el gate de la constitución. Todo está en nivel C
> (exploratorio).** Este catálogo no recomienda operar con dinero. Ordena lo que se sabe, separa lo que tiene
> evidencia de lo que no, y deja preparadas las piezas y combinaciones para que el usuario elija cuáles
> preregistrar. Después, el sistema las opera en automático con límites duros.

**Plataformas**
- **Binance**: plataforma principal. Spot y futuros USDT-M. Las pruebas se hacen en Binance Demo Trading.
- **MetaTrader 5** con el CFD del Nasdaq-100 (US100/NAS100/USTEC): **solo demo**. La demo es gratis; no hay
  broker fondeado.

**De dónde sale cada cifra** (todo está en el repo):

| Documento | Qué aporta |
|---|---|
| `docs/daytrade/RESUMEN_INVESTIGACION.md` | Acciones y US100: apertura, niveles, noticias, metodología y veredicto de 5 perspectivas |
| `docs/daytrade/research/09_cripto_intradia.md` y `09_cripto/` | Cripto intradía en Binance: 78 pruebas, scripts y resultados |
| `docs/research/results/FINAL_REPORT.md` | Cripto diario (TREND, BRK4H, CARRY), gate y votos del panel |
| `docs/research/01…07_*.md` | Literatura de cripto: tendencia, reversión, velas, futuros, sentimiento, régimen y riesgo, metodología |
| `docs/daytrade/research/03_metatrader5.md` | MT5: API, horarios, tamaño de posición, CFD |
| `docs/daytrade/catalogo/catalog_arithmetic.py` → `catalogo/results/catalog_arithmetic.md` | Aritmética nueva de este catálogo: coste en R, presupuesto anual, potencia de la demo, tamaños mínimos |

**Contenido**
0. Lo esencial
1. Cómo leer el catálogo
2. Movimientos de mercado y tipos de día ex ante
3. Datos disponibles por plataforma
4. Piezas para combinar
5. Matrices
6. Combinaciones y playbook "tipo de día → combinación"
7. Del papel a operar
8. Glosario
9. Pendientes de verificar

---

## 0. Lo esencial

1. **Hoy nada tiene un edge neto demostrado.** "Ninguna estrategia pasa" es un resultado válido, y el gate no se
   relaja a posteriori (constitución, principio I).
2. **Solo dos familias tienen evidencia bruta robusta:**
   - la **apertura de Nueva York**: el ORB-5 de US100 *con contexto*, y el ORB y el momentum de la primera hora en
     BTC y ETH;
   - la **tendencia diaria en cripto**: reduce el drawdown (16-19 % frente al 67 % de BTC), pero sin ventaja
     ajustada por riesgo.
3. **El coste decide la plataforma.** Ida y vuelta: US100 0.35-0.64 pb; futuros USDT-M de 4 pb (maker) a 14 pb
   (taker con slippage); spot de 19 a 24 pb (comisión, con o sin BNB, más slippage). El mismo setup de apertura
   cuesta 0.011-0.020 R en US100 y 0.30 R en BTC con órdenes taker.
4. **En cripto, con órdenes a mercado, el coste de un año supera al edge.** En el ORB-DIR de BTC el bruto suma
   ≈76 R al año y el coste taker ≈101 R [CÁLCULO]. Solo con entradas maker queda margen, y su tasa de llenado
   todavía no se ha medido.
5. **Los contextos no viajan entre mercados.** El filtro de gap es el mejor de US100 y en cripto funciona al revés.
6. **Noticias y sentimiento solo vetan o reducen. Nunca dan la señal.**
7. **La mayoría del saber popular es basura medida:** máximos y mínimos previos, pivotes, velas con nombre,
   "el gap (o el hueco del CME) siempre se rellena", ventanas de funding, estacionalidad por horas.
8. **Cortar pérdidas y dejar correr, en código:**
   - stop en el servidor desde la entrada y riesgo de 0.20-0.25 % por operación;
   - en intradía, sin objetivo fijo y con salida por tiempo; el trailing, solo en los motores de varios días;
   - kill-switch del −2 % y −5 % diario, y del 10 % y 20 % de drawdown.
9. **La demo no valida el edge: valida la ejecución.**
   - Con unas 20 operaciones al mes, tras 4 semanas t ≈ 0.2-0.5 incluso con el edge *bruto*.
   - Para llegar a t = 3 hacen falta unas 450-1 800 operaciones con el bruto, y muchas más con el neto [CÁLCULO].
   - El edge se valida con historia (walk-forward preregistrado).
10. **El playbook se decide antes, no después.** Cada día el sistema etiqueta la sesión con reglas objetivas y la
    etiqueta elige la combinación. Los vetos van primero.

---

## 1. Cómo leer el catálogo

### 1.1 Etiquetas de fuente

- **[EVIDENCIA]**: dato publicado con fuente (artículo, documentación oficial, regulador). Muchas fuentes se
  leyeron a través de resúmenes del buscador; los informes de origen lo indican.
- **[CÁLCULO]**: cálculo propio reproducible con un script del repo.
- **[CÁLCULO†]**: cálculo propio verificado en su momento cuyos scripts **se perdieron** al reciclarse el contenedor.
  Son las cifras de acciones y US100 de `RESUMEN_INVESTIGACION.md`. Antes de preregistrar algo que dependa de
  ellas, hay que regenerar el cálculo.
- **[OPINIÓN]**: juicio razonado; no es un dato.
- **[VERIFICAR]**: no se pudo confirmar. No se usa para decidir hasta confirmarlo.

### 1.2 Unidades

- **R**: múltiplo del riesgo inicial, es decir, de la distancia entre la entrada y el stop. Ganar +0.3 R de media
  significa ganar de media el 30 % de lo que se arriesga por operación.
- **pb** (punto básico): 0.01 % del nocional. 14 pb = 0.14 %.
- **ATR14**: rango verdadero medio de 14 días (Wilder). Sirve para medir cosas "en volatilidades".
- **IC95**: intervalo de confianza del 95 % (bootstrap). Si incluye el 0, el efecto no está demostrado.
- **t**: media dividida por su error estándar. t ≥ 3 es el listón para un efecto nuevo con muchas pruebas (Harvey,
  Liu y Zhu 2016) [EVIDENCIA].
- **p de Holm**: p corregido por el número de pruebas hechas. En cripto intradía se corrigió sobre 78 pruebas.

El glosario (§8) tiene el resto.

### 1.3 Los cuatro niveles de evidencia

| Nivel | Nombre | Criterio objetivo | Qué se puede hacer con la pieza |
|---|---|---|---|
| ✅ | **Candidato con evidencia** | Para una señal, todo a la vez: efecto bruto con IC95 que excluye el 0; sobrevive a la corrección por pruebas múltiples (Holm) o tiene t ≥ 3; mismo signo en los subperiodos; supera los placebos; y algún escenario de coste realista de la plataforma lo deja positivo. Para una pieza de riesgo u operativa: respaldo documental o mecánico claro. | Preregistrarla y llevarla al backtest walk-forward y a demo. **No** es permiso para operar dinero. |
| ⚠️ | **Débil o degradado** | Cumple solo una parte: n pequeño, no supera el placebo de filtro, se debilita en el subperiodo reciente, neto ≈ 0, solo hay evidencia de terceros sin réplica, o la literatura es plausible pero no hay prueba propia. | Solo como hipótesis preregistrada aparte, o como reductor de riesgo. |
| 🗑️ | **Basura o folklore** | Se probó y pierde, o no se distingue del azar ni del placebo. O es popular, no tiene ningún estudio, y la evidencia disponible la contradice. | No se usa. No se vuelve a probar sin una razón nueva, porque cada prueba consume presupuesto de ensayos. |
| 🔒 | **No comprobable hoy** | Faltan los datos (libro de órdenes, liquidaciones, OI largo, spread del broker, funding verificado) o la pieza solo existe en tiempo real. | Grabar los datos hacia delante y revisarla en 6-12 meses. No opera. |

**Relación con el gate de la constitución.** El gate tiene tres niveles: A (aceptada), B (candidata a paper) y C
(rechazada o exploratoria). Una pieza ✅ **no** está en A ni en B: solo merece ser preregistrada. Hoy todas las
combinaciones están en C.

### 1.4 Por qué la mayoría de las ideas populares caen en 🗑️

1. **La tasa base es perder** [EVIDENCIA]:

   | Mercado | Dato |
   |---|---|
   | Taiwán, 1992-2006 (Barber, Lee, Liu y Odean 2014) | Menos del 1 % gana de forma predecible tras costes |
   | Brasil, mini-índice (Chague et al.) | Pierde el 97 % de quienes persistieron más de 300 días |
   | India (SEBI) | Pierde el 71 % en intradía de contado (FY23) y el 93 % en F&O (FY22-24) |
   | CFD minorista en la UE (ESMA 2018) | Pierde entre el 74 % y el 89 % de las cuentas; avisos de 2026: ~71 % de media (51-82 %) |
   | CFD en Australia (ASIC, FY24) | Pierde el 68 % |

   Limitar el apalancamiento reduce las pérdidas: un 40 % menos en el forex minorista de EE. UU. (Heimer y Simsek
   2019).
2. **Con muchas pruebas, el azar fabrica ganadores.** Tras probar solo 7 configuraciones es esperable un backtest
   de 2 años con Sharpe > 1 aunque el Sharpe real sea 0 (Bailey, Borwein, López de Prado y Zhu 2014) [EVIDENCIA].
   Este proyecto lleva 78 pruebas en cripto intradía y 21 ensayos en cripto diario [CÁLCULO].
3. **El edge publicado es del tamaño del coste.** Las estrategias intradía publicadas con resultado positivo tienen
   un edge bruto de unos 2-3 pb por operación. El coste real va de 0.3-1 pb (CFD de índice) y 4-12 pb (CFD de
   acción) a 10-20 pb (Binance) [CÁLCULO†].
4. **Las réplicas independientes no reproducen el neto** [CÁLCULO† salvo donde se indica]:
   - el ORB de QQQ deja de ganar con ~2.2 centavos por acción de slippage;
   - en CFD de 5 índices (2015-2026) el neto es ≈ 0;
   - ORB-15 en NQ: −0.014 R neto;
   - noise area de SPY: Sharpe 0.39 fuera de muestra, y otra réplica lo da negativo en 2025-26;
   - el momentum de la última media hora (Gao et al.) no aparece en 2015-2026;
   - en BTC no hay predictibilidad fuera de muestra con unas 15 000 reglas técnicas (Hudson y Urquhart) [EVIDENCIA].
5. **Los placebos no distinguen los niveles "clásicos" de niveles al azar** (p de 0.10 a 0.84) [CÁLCULO†].
6. **Aritmética de paseo aleatorio.** Un hueco pequeño "se rellena" casi siempre porque el precio vuelve por azar.
   El hueco del CME del fin de semana se rellena igual que un hueco placebo de mitad de semana (94.9 % frente a
   94.9 % en huecos pequeños) [CÁLCULO].
7. **Sesgo de publicación y de supervivencia.** Los blogs y TradingView publican lo que salió bien. Los universos
   de "monedas que hoy existen" excluyen LUNA, FTT o SRM [EVIDENCIA y OPINIÓN].
8. **Un contexto no se transfiere a otro mercado sin probarlo.** El filtro de gap de acciones empeora el ORB en
   cripto (§4.1, D2) [CÁLCULO].

---

## 2. Movimientos de mercado y tipos de día ex ante

### 2.1 Reglas para definir un tipo de día

- Un tipo de día es una etiqueta calculada **solo con información conocida antes de la decisión**:
  - el cierre de D−1;
  - el calendario publicado;
  - la apertura del día, en el caso del gap;
  - o el cierre de la vela que define un patrón intradía, como el open drive a las 10:00.
- Se calcula con **el mismo código** en el backtest y en vivo, y pasa el test de causalidad de la constitución
  (principio II): truncar la serie en t no cambia el valor en t.
- Un día puede tener varias etiquetas. El playbook (§6.12) fija la prioridad, y los vetos van primero.
- **Nunca se reclasifica un día por su resultado.** Las etiquetas descubiertas después de mirar los resultados se
  marcan como *post hoc* y necesitan su propio preregistro con datos nuevos.

### 2.2 Los movimientos de mercado

[OPINIÓN, con las cifras de las fichas de §4]

| Movimiento | Qué se ve | ¿Se puede saber antes? | Lo aprovechan | Lo sufren |
|---|---|---|---|---|
| **Tendencia intradía** (open drive, día de tendencia) | El precio sale de la apertura en una dirección y no vuelve | En parte: el open drive se confirma a las 10:00; el contexto (gap, inside day) eleva la probabilidad | ORB, open drive, momentum de la primera hora (M1) | Fade de extremos, reversión a VWAP |
| **Rango o rotación** | Sube y baja dentro de un rango | No hay ningún detector ex ante con evidencia | — | ORB (falsas rupturas) |
| **Ruptura fallida** | Rompe el rango y vuelve | No | — | ORB: en BTC/ETH el 62-72 % de las operaciones sale por stop |
| **Shock o evento** | Vela de 3 a 7 veces el rango normal | Sí, si está programado (calendario). El 75 % de los mayores movimientos no lo está | Vetos de calendario y stop en el servidor | Todo lo que esté abierto sin stop en el servidor |
| **Tendencia de varios días** | Cierres por encima de máximos de n días | Sí, con el cierre de D−1 (Donchian, SMA) | Tendencia diaria (T3) | Reversión a la media |
| **Lateral de varios días** | Las rupturas fallan una tras otra | Solo a posteriori. Los proxies (ADX, Efficiency Ratio) son débiles | — | Tendencia diaria (decayó en 2024-26) |
| **Calma** (fin de semana, tercil bajo de volatilidad) | Rango pequeño | Sí: calendario y ATR de D−1 | El ORB de cripto rinde más en el tercil bajo | El coste pesa más en R cuando el rango es pequeño |

### 2.3 Tipos de día en US100 (MT5)

Horas en Nueva York (ET). En el servidor MT5 habitual ("New York close", NY+7) las 09:30 ET son las 16:30 de
servidor todo el año [EVIDENCIA]. Si el broker aplica el cambio de hora de la UE, hay 34 sesiones con desfase en
2026-27, y hay que medirlo [CÁLCULO†].

| ID | Tipo de día | Regla objetiva | Se conoce | Frecuencia | Qué dice la evidencia | Nivel |
|---|---|---|---|---|---|---|
| U1 | **Con gap / sin gap** | gap = (apertura RTH de D − cierre RTH de D−1) / ATR14 diario de D−1. "Con gap" si \|gap\| ≥ 0.25 | 09:30 (primer precio) | ≈49 % de las sesiones de SPY [CÁLCULO] | ORB-5 en SPY: +0.172 R con gap frente a −0.071 R sin gap. US100 (ORB-15): +0.241 R frente a −0.001 R [CÁLCULO†] | ✅ |
| U2 | **Inside day** | Máximo de D−1 ≤ máximo de D−2 y mínimo de D−1 ≥ mínimo de D−2 (RTH) | Antes de la apertura | ≈10 % [CÁLCULO] | SPY +0.361 R (t 3.37) frente a +0.016 R; US100 +0.218 R (t 2.06) [CÁLCULO†] | ✅ |
| U3 | **Open drive** | De 09:30 a 10:00 no retrocede más de 0.05 ATR, y a las 10:00 está ≥ 0.20 ATR a favor | 10:00 | ≈16 % [CÁLCULO] | +0.206 R (t 4.47), pero solo +0.05 R (t 0.66) en 2020-26 [CÁLCULO†] | ⚠️ |
| U4 | **Día de FOMC** | Decisión de la Fed a las 14:00 ET (8 al año) | Calendario | 8 al año | Volatilidad ×4.40 de 14:00 a 14:05; ORB-5 −0.366 R frente a +0.067 R [CÁLCULO†] | ✅ veto |
| U5 | **Día de IPC o empleo** | Dato a las 08:30 ET, antes de la apertura | Calendario | IPC 12 al año | Volatilidad ×6.8 en el pre-market [CÁLCULO†]. Su efecto en el ORB del día no se midió [VERIFICAR] | ⚠️ |
| U6 | **Ventana de datos de las 10:00 o discurso de la Fed** | Dato programado a las 10:00 ET, o discurso del presidente de la Fed | Calendario | — | ×1.57 (se disipa en 5-7 min); discursos ×2 [CÁLCULO†] | ✅ veto de ventana |
| U7 | **Tercil de volatilidad** | ATR14/precio de D−1 frente a su distribución en las 252 sesiones previas (cortes 33 y 67 %) [OPINIÓN: ventana] | Antes de la apertura | 1/3 cada uno por construcción | No medido en US100 [VERIFICAR]. En cripto, el tercil alto reduce el edge | ⚠️ |
| U8 | **Tendencia diaria** | Cierre de D−1 por encima o por debajo de su SMA50 | Antes de la apertura | — | No medido en US100 [VERIFICAR] | ⚠️ |
| U9 | **Media jornada** | Cierre a las 13:00 ET según XNYS (2026-11-27, 2026-12-24, 2027-11-26) | Calendario | 2-3 al año | Regla operativa: cierre forzado 5 minutos antes [CÁLCULO†] | ✅ operativo |
| U10 | **Festivo o cierre extraordinario** | XNYS (por ejemplo, el 2025-01-09) | Calendario | — | No se opera | ✅ operativo |

### 2.4 Tipos de día en Binance (BTC y ETH, perpetuos USDT-M)

La "apertura" en cripto es una convención: el mercado no cierra. Se usa la apertura de NYSE porque concentra el flujo
de EE. UU. Frecuencias calculadas sobre 1 509 sesiones de NYSE de 2020-09 a 2026-09 [CÁLCULO].

| ID | Tipo de día | Regla objetiva | Frecuencia | Qué dice la evidencia [CÁLCULO salvo indicación] | Nivel |
|---|---|---|---|---|---|
| B1 | **Día hábil de NYSE** frente a fin de semana o festivo | Calendario XNYS. La apertura cae a las 13:30 UTC con horario de verano de EE. UU. y a las 14:30 UTC en horario estándar | — | La apertura de NY queda en el percentil 93-100 de las 96 franjas de inicio posibles; las 00:00 UTC, en el percentil 3-10 | ✅ |
| B2 | **FOMC** | Calendario (14:00 ET) | 3.2 % | ORB-BRK de ETH −0.145 R; M1 de BTC −36.0 pb; la vela del dato es ×3.73 en BTC | ✅ veto |
| B3 | **IPC** | Calendario (08:30 ET) | 4.7 % | M1 −23.2 pb (BTC) y −43.0 pb (ETH); vela ×2.89 | ✅ veto |
| B4 | **Tercil de volatilidad** | ATR14/precio de D−1 frente a los 365 días previos | Bajo 36-38 %, medio 27-28 %, alto 28-31 % | ORB-DIR de BTC +0.420 R (t 2.88) en el tercil bajo frente a +0.183 R (t 1.25) en el alto | ⚠️ reductor |
| B5 | **Tendencia diaria** | Cierre de D−1 frente a su SMA50 | Alcista 52-54 % | En el ORB no separa: la diferencia cambia de signo entre BTC y ETH. En M1, los días bajistas dan más (*post hoc*) | ⚠️ |
| B6 | **Inside day** | Vela diaria UTC de D−1 dentro de la de D−2 | 14.6-15.3 % | ORB-DIR +0.546 R (BTC) y +0.618 R (ETH), pero no se distingue de días al azar (p de filtro 0.11-0.13) | ⚠️ hipótesis |
| B7 | **Gap de NY** | Movimiento desde el último cierre de NYSE hasta la apertura, en ATR | \|gap\| ≥ 0.25: 59-60 % | Con gap, el ORB rinde **peor** que en días al azar (p de filtro 0.78-0.98). Sin gap, ORB-DIR de BTC +0.505 R (p de filtro 0.021, *post hoc*) | 🗑️ como filtro positivo; ⚠️ la versión inversa |
| B8 | **Fin de semana** | Sábado y domingo UTC | 2/7 | Volatilidad del 61-80 % de la de entre semana; sin efecto lunes | ✅ (para no operar) |
| B9 | **Funding extremo** | Funding de la liquidación anterior ≥ 0.03 %, o crowding: percentil de F̄_3d ≥ 95 o APR > 50 % | — | Descriptivo: con F ≥ 0.03 % la hora posterior sube +8.1 pb en BTC (t 1.81). Funding sin verificar | ⚠️ |
| B10 | **Tras un shock ≥ 4σ** | Retorno de 15 min ≥ 4σ (σ de 30 días) en las últimas 4-24 h | 1 233 shocks en BTC en 6 años | Tras una subida extrema hay continuación; tras una caída, rebote débil e inconsistente | ⚠️ filtro |
| B11 | **Ventana de liquidación de funding** | 00/08/16 UTC, o según `fundingIntervalHours` | 3 al día | No se distingue de otras horas: +0.14 pb frente a +0.39 pb (BTC) | 🗑️ como señal |

### 2.5 Régimen del motor diario de cripto

El motor diario (PLAN §3.2) usa 6 celdas ex ante, calculadas con la vela diaria cerrada:
- tendencia de BTC: arriba si su cierre está por encima de la SMA200;
- tercil del ATR% de BTC: percentil expanding con cortes en 33 y 67.

Ningún motor tuvo una puntuación de adaptabilidad A_k positiva salvo CARRY, que la obtuvo con solo 3 celdas y
PBO 1.000 [CÁLCULO]. Las celdas sirven para **reducir** exposición, no para elegir motores: el selector (E8 del
PLAN) quedó cerrado porque no había dos motores en A o B.

---

## 3. Datos disponibles por plataforma

| Dato | US100 (MT5) | Binance | Fiabilidad y límites | Uso permitido |
|---|---|---|---|---|
| **Velas intradía** | Investigación: SPY 1m 2000-01 → 2026-04 (falta agosto de 2016); QQQ 1m SIP 2024-08 → 2026-08 (501 sesiones, regenerado); CFD Dukascopy US100 15m 2013-09 → 2023-09. Operativa: exportar las velas del broker desde la demo | Perpetuos 15m de 2020-09-01 a 2026-09-09, sin velas de relleno; los 25 archivos derivados coinciden byte a byte (sha256) con los de la investigación de 2026-10 | Las barras de MT5 son de **Bid**: en los cortos hay que sumar el spread. El CFD no es el índice (base, horario). Cripto: universo superviviente | Señal y backtest, con los precios **del broker donde se opera** |
| **Volumen** | QQQ: volumen real. CFD: `tick_volume` cuenta cambios de precio, no volumen. Dukascopy: columna artefacto | Volumen en moneda base. El volumen comprador taker y el número de operaciones no están en los CSV locales | En el CFD no hay volumen real | Señales de volumen en US100: 🔒 |
| **Niveles** (máximo/mínimo previo, pre-market, VWAP) | Se calculan con M1 de RTH | Se calculan | El cálculo es fiable; la evidencia como señal es 🗑️ | Solo como referencia o diagnóstico |
| **Calendario de sesión** | XNYS con `exchange_calendars` 4.11.1 (`calendar_xnys.csv` en el repo) | El mismo, para la apertura de NY | Fiable, con fallo seguro si caduca | Obligatorio |
| **Calendario macro** | `events_us.csv`: 48 FOMC y 71 IPC | El mismo | 32 de 48 FOMC y 60 de 71 IPC salen de memoria [VERIFICAR]; el control con datos ve un pico de rango en el 83-87 % | Vetos |
| **Resultados empresariales** | Sin fuente en el repo [VERIFICAR] | — | — | Solo bloqueo en acciones |
| **Spread y bid/ask** | Sin histórico: se mide en los logs de la demo (spread por minuto del día) | Solo en vivo (`bookTicker`) | Sin histórico, la puerta de spread se calibra en demo | Puertas de coste |
| **Funding** | — | Muestreado a las 00/08/16 UTC; sin verificar contra `/fapi/v1/fundingRate`; el de BNB está excluido (el 50 % de sus valores es 0.0) | Infracuenta los intervalos de 4h y 1h | Coste en el backtest; filtro de crowding ⚠️ |
| **OI y long/short ratio** | — | La API solo da 30 días. Los archivos diarios `metrics` de data.binance.vision son la única vía para un histórico largo [EVIDENCIA] | No hay datos locales | 🔒: grabar en forward |
| **Liquidaciones** | — | Solo websocket `!forceOrder`, que envía la última por símbolo cada 1 000 ms, así que infracuenta las cascadas [EVIDENCIA] | Sin histórico | 🔒 |
| **Libro de órdenes** | — | No hay | La tasa de llenado maker y la selección adversa no se pueden modelar | 🔒: medir en demo |
| **Sentimiento (Fear & Greed)** | — | Diario y de todo el mercado. Cerca del 50 % sale del propio precio [EVIDENCIA] | Colineal con las señales técnicas | Diagnóstico o reductor ⚠️ |
| **Noticias y redes** | Calendario oficial | CryptoPanic, Santiment (gratis con 30 días de retraso), LunarCrush | Sin backtests auditables [EVIDENCIA] | Como mucho, kill-switch de eventos |

**Reglas de datos que no se negocian** (constitución, principio II; `03_metatrader5.md`, R7):
- solo velas cerradas, y entrada en la apertura de la vela siguiente;
- el tiempo interno se guarda en UTC; las sesiones de EE. UU. van en America/New_York y la hora del servidor de MT5
  se convierte de forma explícita;
- si falta alguna vela del rango de apertura, ese día no se opera ese setup;
- los datos de terceros (Yahoo, SIP) solo informan; los niveles del CFD salen del broker.

---

## 4. Piezas para combinar

### 4.0 Cómo leer una ficha

Cada pieza tiene una ficha con estos campos:
- **Lógica**: la idea en una frase.
- **Reglas**: lo que el código hace exactamente.
- **Datos y plataforma**.
- **Sirve en / falla en**: en qué movimiento de §2.2 funciona y en cuál no.
- **Evidencia**: cifra y fuente.
- **Costes**: cuánto le afecta el coste.
- **Automatizable**: si se puede programar sin juicio humano.

Las piezas se nombran por familia:
- **D**: detectores de régimen o tipo de día;
- **E**: setups de entrada;
- **F**: filtros de NO entrar;
- **S**: salidas y gestión de pérdidas;
- **P**: tamaño de posición;
- **N**: noticias y sentimiento.

### 4.1 Detectores de régimen y de tipo de día (D)

**D1 · Calendario de sesión y de eventos con fallo seguro** · ✅ (operativo)
- **Lógica:** el bot solo sabe qué día es si su calendario está al día. Si no lo está, no opera.
- **Reglas:**
  - sesiones, medias jornadas y cierres extraordinarios de XNYS con `exchange_calendars`, nunca con horas escritas
    a mano;
  - eventos FOMC (14:00 ET) e IPC (08:30 ET) desde `events_us.csv`;
  - si el calendario no cubre la fecha de hoy y los días siguientes, **no se opera**.
- **Datos y plataforma:** `09_cripto/calendar_xnys.csv` y `events_us.csv`. Ambas plataformas.
- **Sirve en:** todos los días; es la base de todos los tipos de día. **Falla en:** los eventos no programados. El
  75 % de los 100 mayores movimientos de 5 minutos (SPY/QQQ) no estaba en el calendario [CÁLCULO†], y por eso además
  hace falta el stop en el servidor (S1).
- **Evidencia:** medias jornadas y cierres extraordinarios reales (2025-01-09) [CÁLCULO†]. Las fechas de eventos
  están sin verificar en parte (§3).
- **Costes:** ninguno. **Automatizable:** sí.

**D2 · Gap de apertura medido en ATR** · ✅ en US100 · 🗑️ en cripto
- **Lógica:** en acciones, un gap grande es información de la noche que la subasta incorpora de golpe, y la apertura
  de esos días sigue con inercia. En cripto no hay subasta: el "gap" es precio ya negociado durante 17 horas.
- **Reglas:** gap = (apertura RTH de D − cierre RTH de D−1) / ATR14 diario de D−1. "Con gap" si |gap| ≥ 0.25.
- **Datos:** velas RTH del CFD del broker, no de Yahoo.
- **Sirve en:** días de tendencia tras noticias nocturnas (US100). **Falla en:** días sin gap; en cualquier día en
  cripto.
- **Evidencia:**
  - SPY 2001-26, ORB-5 con gap: +0.172 R (t 3.92, n 3 064, +4.4 pb), con subperiodos +0.176, +0.178 y +0.157.
    Sin gap: −0.071 R [CÁLCULO†].
  - CFD US100 2013-23 (ORB-15): +0.241 R (t 3.89) con gap frente a −0.001 R sin gap [CÁLCULO†].
  - Cripto: el ORB-DIR de NY con gap rinde peor que en días al azar (p de filtro 0.975 en BTC y 0.779 en ETH)
    [CÁLCULO].
  - "El gap siempre se llena" es falso. Relleno en el mismo día en SPY según |gap|/ATR [CÁLCULO†]:

    | \|gap\|/ATR | < 0.1 | 0.1-0.25 | 0.25-0.5 | 0.5-0.75 | 0.75-1 | ≥ 1 |
    |---|---|---|---|---|---|---|
    | Se llena el mismo día | 92 % | 77 % | 53 % | 35 % | 20 % | 17 % |

- **Costes:** no añade coste y reduce las operaciones a ≈49 % de las sesiones [CÁLCULO]. **Automatizable:** sí.

**D3 · Inside day (Crabel 1990)** · ✅ en US100 · ⚠️ en cripto
- **Lógica:** un día contenido dentro del anterior es una compresión. La ruptura del día siguiente tiende a seguir.
- **Reglas:** máximo de D−1 ≤ máximo de D−2 y mínimo de D−1 ≥ mínimo de D−2 (RTH en US100; vela diaria UTC en
  cripto).
- **Sirve en:** rupturas tras compresión. **Falla en:** muestras pequeñas: aparece en ≈10 % de las sesiones de SPY
  y en ≈15 % de las de BTC/ETH [CÁLCULO].
- **Evidencia:**
  - SPY: +0.361 R (t 3.37, n 631) frente a +0.016 R el resto de días; subperiodos +0.47, +0.28 y +0.34; neto con
    2 pb, +0.22 R [CÁLCULO†].
  - CFD: US100 +0.218 R (t 2.06); US500 +0.283 R (t 2.38) [CÁLCULO†].
  - Cripto: ORB-DIR de NY +0.546 R en BTC (n 221) y +0.618 R en ETH (n 231), pero no se distingue de un subconjunto
    al azar del mismo tamaño (p de filtro 0.126 y 0.106) [CÁLCULO].
- **Costes:** no añade. **Automatizable:** sí.

**D4 · Detector de open drive (US100)** · ⚠️ se está debilitando
- **Lógica:** si la primera media hora va en una dirección sin retroceder, es un día de tendencia.
- **Reglas:** de 09:30 a 10:00 no retrocede más de 0.05 ATR, y a las 10:00 está ≥ 0.20 ATR a favor.
- **Evidencia:** +0.206 R (t 4.47, n 998), pero con subperiodos +0.35, +0.20 y +0.05 (t 0.66 en 2020-26)
  [CÁLCULO†]. Se da en ≈16 % de las sesiones [CÁLCULO].
- **Automatizable:** sí.

**D5 · Tercil de volatilidad** · ⚠️ como reductor
- **Lógica:** cuando todo se mueve mucho, la apertura informa menos. Va contra la intuición de "más volatilidad,
  más oportunidad".
- **Reglas:** x = ATR14/precio de D−1; tercil según los cortes 33 y 67 de x en los 365 días previos.
- **Evidencia (cripto, descriptiva)** [CÁLCULO]:
  - ORB-DIR de NY en BTC: +0.420 R (t 2.88) en el tercil bajo frente a +0.183 R (t 1.25) en el alto;
  - ORB-BRK en ETH: +0.418 R frente a +0.092 R;
  - M1 en BTC: +15.2 pb frente a +5.2 pb.
  En US100 no se midió [VERIFICAR].
- **Uso:** mitad de riesgo o no operar en el tercil alto. **Automatizable:** sí.

**D6 · Tendencia diaria (SMA, Donchian, TSMOM)** · ⚠️
- **Lógica:** en cripto, a horizonte diario y semanal, lo que sube tiende a seguir subiendo.
- **Reglas:**
  - etiqueta simple: alcista si el cierre de D−1 está por encima de su SMA50;
  - motor diario: canales Donchian sobre cierres (n de 5 a 360 días) y TSMOM (cierre por encima de SMA_n, n de 10 a
    200).
- **Evidencia:**
  - Es la familia con mejor literatura en cripto: Liu y Tsyvinski (RFS 2021), Detzel et al. (2021), y Zarattini,
    Pagani y Barbon (2025), con Sharpe > 1.5 neto y alfa de 10.8 % anual frente a BTC [EVIDENCIA]. Una réplica
    independiente baja el CAGR al 16.9 % con 10 pb de coste [EVIDENCIA secundaria].
  - En contra: sin reglas técnicas rentables en BTC/ETH 2022-23 tras el ajuste por data snooping (Li et al. 2023)
    [EVIDENCIA].
  - Backtest propio: §4.2, E5.
  - Intradía cripto: en el ORB no separa días; en M1 los días bajistas dan más: BTC +19.2 frente a +6.1 pb, ETH
    +36.9 frente a +8.9 pb (*post hoc*) [CÁLCULO]. En US100 no se midió [VERIFICAR].
- **Automatizable:** sí.

**D7 · Sesión de cripto: apertura de NY frente a 00:00 UTC** · ✅
- **Lógica:** el flujo de EE. UU. (ETF, CME, mesas) llega con la apertura de NYSE. La medianoche UTC es solo el
  corte de la vela diaria de Binance.
- **Reglas:** la sesión empieza en la apertura de NYSE según XNYS, y solo en días hábiles.
- **Evidencia:**
  - Placebo de hora: la apertura de NY queda en el percentil 93-100 de las 96 franjas de inicio posibles; las
    00:00 UTC, en el percentil 3-10 [CÁLCULO].
  - La hora de las 14 UTC tiene ×1.23-1.38 la volatilidad media [CÁLCULO].
  - Tras los ETF al contado, la volatilidad se concentra en la apertura de EE. UU. (Kaiko 2024; Eross et al. 2019)
    [EVIDENCIA].
- **Automatizable:** sí.

**D8 · Funding y crowding** · ⚠️ (con el dato sin verificar, 🔒)
- **Lógica:** cuando muchos están largos con apalancamiento, el funding sube y aumenta el riesgo de caída brusca.
- **Reglas:** crowding si el percentil de F̄_3d en 365 días es ≥ 95, o si su APR es > 50 %. El intervalo se lee
  por símbolo (`fundingIntervalHours`); nunca se asumen 3 pagos al día.
- **Evidencia:**
  - El funding se queda en el 0.01 % por 8 h la mayor parte del tiempo (~78 % de un trimestre, según una fuente
    secundaria): solo las desviaciones informan [EVIDENCIA].
  - Una carry alta predice caídas (BIS WP 1087) [EVIDENCIA].
  - BitMEX no encuentra poder predictivo a 8 h [EVIDENCIA].
  - El overlay FVETO no se llegó a probar: el panel lo cerró (1/5) hasta verificar el funding [CÁLCULO].
- **Uso:** veto de largos nuevos o reducción, nunca señal. **Automatizable:** sí.

**D9 · Shock de 15 minutos ≥ 4σ** · ⚠️ como filtro
- **Reglas:** retorno de 15 min de al menos 4σ (σ de los 30 días previos), separado al menos 4 h del anterior del
  mismo signo.
- **Evidencia** [CÁLCULO]:
  - tras una subida extrema hay **continuación**: hacerle fade pierde −53.3 pb a 24 h en BTC y −73.8 pb en ETH
    (Holm 0.039);
  - tras una caída extrema, rebote débil e inconsistente: a 4 h, BTC +19.1 pb, ETH +5.1 pb y SOL +86.1 pb, este
    último con sesgo de supervivencia.
- **Uso:** no abrir cortos tras una caída extrema y no hacer fade a una subida extrema. **Automatizable:** sí.

**D10 · Selectores sofisticados (HMM, Hurst, ADX con umbral fijo)** · 🗑️ como selector; ⚠️ el ADX como confirmación
- **Evidencia:**
  - No hay ningún estudio de cripto fuera de muestra y con costes que muestre que conmutar entre tendencia y
    reversión supera a la tendencia sola [EVIDENCIA de ausencia].
  - Un HMM con probabilidades suavizadas usa el futuro: en SPY da Sharpe 1.74, frente a 0.78 con probabilidades
    filtradas, que son las causales [EVIDENCIA, código reproducible].
  - En BRK4H, quitar el filtro ADX dio mejor resultado [CÁLCULO].
- **Automatizable:** sí, pero no se usa.

### 4.2 Setups de entrada (E)

**E1 · ORB-5 de US100 con contexto** · ✅ (el mejor candidato del catálogo)
- **Lógica:** los primeros 5 minutos concentran la reacción a la información de la noche. En días con contexto (gap
  grande o compresión previa), la ruptura de ese rango tiende a continuar el resto del día.
- **Reglas** (veredicto de 5 perspectivas):
  - rango = vela de 5 minutos de las 09:30 ET (16:30 de servidor);
  - solo si |gap| ≥ 0.25 ATR (D2) o si D−1 fue inside day (D3);
  - orden stop de compra en el máximo y de venta en el mínimo; cuando una se ejecuta, se cancela la otra (MT5 no
    tiene OCO nativo);
  - stop en el extremo opuesto del rango; sin objetivo; cierre a las 15:55 ET; 1 posición de índice al día.
  - [VERIFICAR] La síntesis no conserva si las cifras de SPY son de la versión *de dirección* (color de la primera
    vela, como Zarattini y Aziz) o de la *de ruptura*. Hay que preregistrar una sola.
- **Datos:** velas M1 del CFD del broker; el rango solo se calcula si están todas sus velas.
- **Sirve en:** tendencia intradía tras noticias o tras compresión. **Falla en:** días sin contexto (−0.071 R),
  días de FOMC (−0.366 R) y rupturas falsas en rango.
- **Evidencia:** D2 y D3. Puntuación de decisión: **80.5 %** en días con gap, 2024-26, con coste medio, "en el
  límite" [CÁLCULO†].
- **Costes:** 0.011-0.020 R por operación (0.35-0.64 pb sobre un stop implícito de ≈32 pb). En un año, el bruto
  (proxy SPY) suma ≈21 R frente a 1.4-2.5 R de coste [CÁLCULO]. Es la única pieza de apertura en la que el coste
  no se come el edge.
- **Automatizable:** sí (`03_metatrader5.md`, R4).

**E2 · Open drive a las 10:00 (US100)** · ⚠️
- **Reglas:** si a las 10:00 se cumple D4 y ese día no hubo ORB, se entra a las 10:00 a favor del movimiento, con
  stop en el extremo de los primeros 30 minutos, sin objetivo y con cierre a las 15:55.
- **Evidencia:** D4: se está debilitando.
- **Costes:** del orden de los de E1. El stop es más ancho, así que el coste en R es menor [OPINIÓN].
- **Automatizable:** sí.

**E3 · ORB de la apertura de NY en BTC y ETH (velas de 15 min)** · ⚠️ bruto robusto, neto frágil
- **Lógica:** la misma idea que E1, aplicada a la llegada del flujo de EE. UU. a cripto.
- **Reglas:**
  - **ORB-DIR**: dirección = color de la vela de 09:30-09:45 ET; entrada en la apertura de la siguiente; stop en el
    extremo opuesto.
  - **ORB-BRK**: stop de compra en el máximo y de venta en el mínimo; solo el primer disparo; stop en el otro lado.
  - En los dos: sin objetivo y cierre al cierre de NYSE (en vivo, 1 vela antes).
- **Evidencia** [CÁLCULO, 09 §4.2]:

  | Setup | Bruto R [IC95] | p de Holm | Neto mixto (9 pb) | Neto taker (14 pb) [IC95] |
  |---|---|---|---|---|
  | ORB-DIR BTC | +0.300 [+0.146; +0.461] | 0.018 | +0.043 | −0.101 [−0.252; +0.063] |
  | ORB-DIR ETH | +0.357 [+0.172; +0.534] | 0.006 | +0.141 | +0.021 [−0.161; +0.194] |
  | ORB-BRK BTC | +0.231 [+0.117; +0.357] | 0.011 | +0.073 | −0.015 [−0.130; +0.108] |
  | ORB-BRK ETH | +0.248 [+0.137; +0.367] | 0.004 | **+0.117 [+0.008; +0.235]** | +0.044 [−0.065; +0.162] |

  - Mismo signo en 2020-21, 2022-23 y 2024-26. Placebo de dirección (versión DIR): p 0.006 en BTC y 0.002 en ETH.
  - Se debilita: en 2024-26 el ORB-DIR de BTC baja a +0.197 R (t 1.8) y a −0.139 R neto taker.
  - SOL (control) no tiene efecto direccional: placebo de dirección p 0.65.
- **Costes:**
  - stop mediano de 47-81 pb, así que el coste es de 0.049-0.085 R con maker y de 0.17-0.30 R con taker [CÁLCULO];
  - en un año, el ORB-DIR de BTC suma 75.5 R de bruto frente a 101.0 R de coste taker, 64.8 R mixto y 28.5 R maker
    [CÁLCULO];
  - con la puerta coste/R ≤ 0.10 y taker solo pasa el 6-19 % de las sesiones, y en ellas el bruto es ≤ 0 [CÁLCULO].
- **Ojo con el "maker"** [OPINIÓN, apoyada en evidencia]:
  - Una entrada límite solo se llena si el precio vuelve a ella. En una ruptura que sale disparada (las mejores
    operaciones) no se llena; en una ruptura que falla, sí.
  - En el BTCUSDT de Binance está documentado que la probabilidad de llenado maker tiene correlación negativa con el
    retorno posterior (Albers et al., arXiv 2502.18625) [EVIDENCIA].
  - Por eso los netos maker y mixto son **cotas optimistas** hasta medir la tasa de llenado en demo.
- **Automatizable:** sí: límite post-only (GTX) con caducidad de 1 vela y `STOP_MARKET` con `reduceOnly`.

**E4 · M1: momentum de la primera hora de EE. UU. (cripto)** · ⚠️
- **Reglas:** el signo del retorno de la primera hora de la sesión de NY fija la posición hasta el cierre de NYSE.
- **Evidencia** [CÁLCULO]:
  - ETH: +21.8 pb [+10.6; +33.0], Holm 0.013, permutación p 0.000, placebo de hora en el percentil 100;
  - BTC: +12.0 pb (Holm 0.726);
  - neto mixto en ETH: +12.8 pb [+1.6; +24.0]; neto taker: +7.8 pb [−3.4; +19.0];
  - es el mismo fenómeno que E3, visto sin stop. Coincide con Shen, Urquhart y Wang (2022) [EVIDENCIA].
- **Advertencia:** se probó **sin stop**. La constitución exige un stop protector en el exchange desde la entrada,
  así que la versión operable (con stop de catástrofe) es otra estrategia y necesita su propia prueba [OPINIÓN].
- **Automatizable:** sí.

**E5 · Tendencia diaria T3 (ensemble Donchian + TSMOM con volatilidad objetivo)** · ⚠️ nivel C; base de Binance solo para validar la ejecución
- **Lógica:** muchas ventanas de tendencia votan y el tamaño se ajusta para que la cartera tenga una volatilidad
  fija.
- **Reglas** (PLAN §2.0 y §2.2):
  - E = 0.5·E_DON + 0.5·E_TSM, discretizada en cuartos;
  - peso ∝ E/σ_90, escalado a una volatilidad objetivo del 15 % con covarianza de estrés (correlación mínima 0.75);
  - topes por moneda y banda de no-trade de 0.20;
  - stop de catástrofe en el exchange: cierre − 3·ATR14, movido solo a favor;
  - rebalanceo a las 00:05 UTC.
- **Evidencia** [CÁLCULO, FINAL_REPORT]:
  - Sharpe OOS de T3 en spot: 0.411 [−0.876; 1.673]; MaxDD 18.22 %, frente a 66.93 % del B&H de BTC (Sharpe
    0.440); DSR 0.372.
  - Decae: Sharpe 0.981 en los folds 0-7 (2022-23) y −0.054 en los folds 8-16 (2024-2026Q1).
  - Familia TREND por año (spot): 2022 −8.03 %, 2023 +26.85 %, 2024 +12.51 %, 2025 −8.69 %, 2026 (hasta el 03-09)
    −3.03 %.
- **Sirve en:** tendencias de semanas. **Falla en:** mercados laterales (2025-26).
- **Costes:** bajos por ser diario. Con costes ×2, el Sharpe de la familia en spot queda en 0.329 [CÁLCULO].
- **Automatizable:** sí (ya existe `apps/live/portfolio_executor.py --engine T3`).

**E6 · Ruptura de 4 horas con régimen diario (BRK4H)** · ⚠️ no aguanta costes ×2
- **Reglas:**
  - largo si el cierre de 4 h supera el máximo de las n barras previas, con el cierre diario por encima de la SMA100
    y ADX ≥ 20;
  - stop de 2.5·ATR14 de 4 h y trailing chandelier de 3·ATR14;
  - riesgo del 0.5 % por operación en BTC/ETH.
- **Evidencia** [CÁLCULO]:
  - spot: Sharpe 0.368 [−0.600; 1.169], que con costes ×2 pasa a −0.061;
  - perp: Sharpe 0.206, que con costes ×2 pasa a −0.129;
  - DSR por debajo de T3 en los dos mercados;
  - con el stop al peor precio de la barra, salta el kill-switch en 2 de 5 configuraciones en spot y en 5 de 5 en
    perp.
- **Automatizable:** sí. No se usa salvo en un ciclo nuevo.

**E7 · Carry delta-neutral condicional** · 🔒 hasta verificar el funding (no es day trading)
- **Reglas:** comprar spot y vender el perpetuo por el mismo nocional cuando la APR de F̄_3d supera un umbral;
  salir si baja de otro umbral o si el basis cae por debajo de −0.2 %.
- **Evidencia:**
  - Familia K1-K3: Sharpe 0.145, PBO 1.000; con el funding ×0.5 el Sharpe pasa a −0.274 [CÁLCULO].
  - Según un survey, el Sharpe del carry fue negativo en 2025 (fragmento del buscador) [EVIDENCIA secundaria].
  - Ida y vuelta de 0.30 % con taker en las cuatro patas (0.24 % con maker): con el funding base (0.03 % al día)
    hacen falta 10 días solo para cubrir el coste taker [CÁLCULO,
    `04_futuros.md`].
- **Automatizable:** sí. Hoy no está implementado en el executor.

**E8 · Rebote tras un shock bajista** · ⚠️ inconsistente; no operable
- **Evidencia:** la de D9. Solo es claro en SOL, concentrado en 2020-21 y con sesgo de supervivencia. En SOL 2022-23
  el rebote a 4 h fue +18 pb (t 0.42) y el de 24 h, −116 pb [CÁLCULO].

**E9 · Pullback de 1 hora a favor de la tendencia diaria** · ⚠️ sin probar
- **Reglas** (PLAN §2.8): cuando la señal diaria sube, se espera hasta 24 h a que RSI2 de 1 h baje de 10 o a que el
  precio caiga 0.5·ATR14 diario; si no ocurre, se entra a mercado.
- **Evidencia:** combina dos efectos documentados, momentum diario y reversión de 1-4 h (De Nicola 2021)
  [EVIDENCIA]. La combinación no se ha probado y el panel la cerró (0/5) [CÁLCULO].

**E10 · ORB-5 en CFD de acciones megacap** · 🗑️ para operar; solo en modo sombra
- **Evidencia:**
  - En 2024-26, ninguna de las 9 acciones es significativa en neto; la cartera equiponderada da −0.009 R al día
    (t −0.32) [CÁLCULO†].
  - Puntuación de decisión: 37-41 % [CÁLCULO†].
  - Coste del CFD de acción: 4-12 pb [CÁLCULO†].
- **Uso:** registrar señales (NVDA, AAPL, MSFT, GOOGL, AMZN, AVGO, TSLA, META, AMD) sin enviar órdenes.

### 4.3 Filtros de NO entrar (F)

Cada filtro tapa un riesgo concreto. Son reglas deterministas en código, no avisos.

| ID | No entrar si… | Riesgo que cubre | Evidencia | Plataforma | Nivel |
|---|---|---|---|---|---|
| F1 | **coste estimado / R > 0.10** | Operar donde el coste se come el edge | US100: 0.011-0.020 R, casi siempre pasa. Cripto con taker: pasa el 6-19 % de las sesiones y su bruto es ≤ 0; con maker pasa el 58-90 % [CÁLCULO]. Stop mínimo para pasar: 40 pb maker, 90 mixto, 140 taker, 240 spot [CÁLCULO] | Ambas | ✅ US100 · ⚠️ cripto |
| F2 | **spread > 2 × la mediana de ese minuto**, o ida y vuelta de US100 > 1.5 pb | Spread de apertura o de noticias | Puertas del veredicto [CÁLCULO†]; el umbral se calibra con los logs de la demo [OPINIÓN] | MT5 | ✅ operativo |
| F3 | **calendario caducado** | Operar a ciegas en un festivo o en un evento | D1 | Ambas | ✅ |
| F4 | **FOMC: desde las 13:30 ET**; plano a las 13:55 | Vela del dato | SPY ×4.40 de 14:00 a 14:05; ORB −0.366 R frente a +0.067 R (IC95 de la diferencia [−0.81; −0.03]) [CÁLCULO†]. BTC ×3.73 [CÁLCULO] | Ambas | ✅ |
| F5 | **IPC: no operar la apertura** (cripto) | Dirección aleatoria del dato | M1 −23.2 y −43.0 pb; vela ×2.89 (n 71) [CÁLCULO] | Binance | ✅ |
| F6 | **ventana del dato de las 10:00 o de un discurso de la Fed** | Pico de volatilidad corto | ×1.57 durante 5-7 minutos; discursos ×2 [CÁLCULO†]. Duración exacta de la ventana [VERIFICAR] | MT5 | ✅ |
| F7 | **día de resultados de la acción** | Gap de resultados | Bloqueo por resultados del veredicto [CÁLCULO†]; la ventana exacta es [OPINIÓN] | MT5 (acciones) | ✅ operativo |
| F8 | **volatilidad no programada, halt o spread anómalo** | Colas que el calendario no ve | El 75 % de los mayores movimientos de 5 min no estaba programado [CÁLCULO†] | Ambas | ✅ operativo |
| F9 | **tercil alto de volatilidad** (cripto): mitad de riesgo o no operar | Edge menor y colas mayores | D5 | Binance | ⚠️ |
| F10 | **US100 sin contexto**: ni gap ni inside day → no hay ORB (sí open drive) | Día sin edge | −0.071 R sin gap [CÁLCULO†] | MT5 | ✅ |
| F11 | **fin de semana o festivo de NYSE** (cripto): no hacer day trading | No hay apertura de NY | Volatilidad del 61-80 %; el ORB de las 00:00 UTC pierde [CÁLCULO] | Binance | ✅ |
| F12 | **funding extremo en contra justo antes de una liquidación** | Coste conocido de antemano | [OPINIÓN] | Perpetuos | ⚠️ |
| F13 | **en contra de la recuperación tras un shock ≥ 4σ**, o fade a una subida extrema | Continuación tras subidas extremas | D9 | Binance | ⚠️ |
| F14 | **datos incompletos o viejos**: rango con velas que faltan, tick de más de 5 s, reconciliación pendiente | Señal falsa u orden duplicada | `03_metatrader5.md` R2 y R7 | Ambas | ✅ operativo |
| F15 | **tamaño por debajo del mínimo** (`volume_min`, `MIN_NOTIONAL`): nunca se redondea hacia arriba | Riesgo mayor del previsto | `03_metatrader5.md` R6 | Ambas | ✅ |
| F16 | **kill-switch activo**: −2 % en el día, drawdown ≥ 20 %, ya hay posición o se llegó al máximo de operaciones | Racha de pérdidas, bug | Decisión del usuario | Ambas | ✅ |

**Automatizables:** todos. Son reglas deterministas que se evalúan antes de enviar la orden y quedan en el journal
con su motivo. **Costes:** no añaden coste; solo reducen el número de operaciones.

### 4.4 Salidas y gestión de pérdidas (S)

**Cómo se reparte el trabajo.** "Cortar pérdidas" lo hace el stop en el servidor (S1-S2). "Dejar correr" lo hace no
poner techo a las ganancias: sin objetivo fijo, con salida por tiempo en intradía (S3) y con trailing en los motores
de varios días (S4). La evidencia de por qué:
- Bajo un paseo aleatorio, un stop **siempre reduce** el retorno esperado; solo añade valor si hay momentum, es decir,
  autocorrelación positiva (Kaminski y Lo 2014) [EVIDENCIA]. Por eso los stops encajan con la tendencia y no con la
  reversión.
- En el ORB, el edge vive en unas pocas operaciones grandes. Desviación por operación de 1.5-3.5 R con medias de
  0.17-0.36 R, y en BTC/ETH el 62-72 % de las operaciones sale por stop [CÁLCULO]. Poner un techo corta justo la
  cola que paga [OPINIÓN].

| ID | Pieza | Regla | Evidencia | Nivel |
|---|---|---|---|---|
| S1 | **Stop en el servidor o exchange desde la entrada** | MT5: `sl` en la propia orden. Binance futuros: `STOP_MARKET` con `reduceOnly` (y `workingType=MARK_PRICE` en los motores diarios). Spot: `STOP_LOSS`. Si no se puede colocar, se cierra la posición | Constitución, principio III | ✅ obligatorio |
| S2 | **Stop en el extremo opuesto del rango** | Define R en los ORB | Stop mediano: BTC 47 pb (DIR) y 65 pb (BRK); ETH 56 y 81 pb; US100 ≈32 pb implícito [CÁLCULO] | ✅ parte del setup |
| S3 | **Sin objetivo + salida por tiempo** | US100: plano a las 15:55 ET; cripto: 1 vela antes del cierre de NYSE | Zarattini y Aziz: objetivo de 10R o cierre [EVIDENCIA]; veredicto de 5 perspectivas [CÁLCULO†] | ✅ |
| S4 | **Trailing** | Diario: Donchian, con el stop en el punto medio del canal. 4 h: chandelier de 3·ATR | Núcleo de Zarattini et al. 2025 [EVIDENCIA]; en intradía no se ha probado | ✅ en diario · ⚠️ en intradía |
| S5 | **Breakeven** (subir el stop a la entrada) | — | Sin evidencia. Aumenta las salidas por ruido, y con velas de 5 min el 5-9 % de las operaciones ya es ambiguo intrabarra (puede cambiar el signo: MSFT −0.035 frente a +0.111 R) [CÁLCULO†] | ⚠️ solo como variante preregistrada |
| S6 | **Objetivo fijo** (por ejemplo, 3R) | — | Sin prueba propia; corta la cola derecha que paga el edge [OPINIÓN]. En reversión a la media, un objetivo de 3R contradice la lógica de la estrategia [OPINIÓN, `02_mean_reversion.md`] | ⚠️ desaconsejado |
| S7 | **Kill-switch diario** | −2 %: no más entradas; −5 %: cerrar todo y bloquear el día | Decisión del usuario (2026-10-15) | ✅ |
| S8 | **Kill-switch por drawdown** | 10 %: mitad de riesgo; 20 %: parada y revisión humana | Decisión del usuario | ✅ |
| S9 | **Stop de catástrofe diario** | Largos: max(stop previo, cierre − 3·ATR14), una vez al día tras el cierre | PLAN §2.0 | ✅ |
| S10 | **Cierre forzado** | Medias jornadas: cierre − 5 min. Antes de swaps y del gap nocturno | `03_metatrader5.md` §10 | ✅ |
| S11 | **Nunca promediar a la baja ni piramidar** | Una posición por instrumento | PLAN §7 | ✅ |

**Coste de las salidas.** Toda salida por stop o por tiempo es una orden a mercado (taker). Por eso una entrada maker
en cripto solo ahorra una parte del coste: 9 pb de ida y vuelta (mixto) frente a 4 pb (maker puro) y 14 pb (taker)
[CÁLCULO]. En US100 el coste es el spread, que se paga igual al entrar y al salir. **Automatizables:** todas; el
stop va en la propia orden o se coloca justo después del fill.

### 4.5 Tamaño de posición (P)

| ID | Pieza | Regla | Ejemplo o evidencia | Nivel |
|---|---|---|---|---|
| P1 | **Riesgo fijo por operación** | cantidad = riesgo × capital / pérdida por unidad al precio del stop. US100: 0.20 % (tope 0.25 %, techo en código 0.5 %). MT5: contrastar con `order_calc_profit` | BTC, stop de 47 pb: nocional 0.43× el capital con 0.20 % de riesgo y 0.53× con 0.25 %; no hace falta apalancamiento. US100, stop de ≈32 pb: 0.63× [CÁLCULO] | ✅ |
| P2 | **Volatilidad objetivo** | Motores diarios: volatilidad de cartera del 15 % con σ de 90 días | Reduce las colas en todas las clases de activo; mejora el Sharpe solo en activos de riesgo (Harvey et al. 2018); críticas fuera de muestra (Cederburg et al.) [EVIDENCIA]. Es control de riesgo, no alfa | ✅ |
| P3 | **Techos** | Apalancamiento efectivo (nocional / capital) ≤ 3x en margen aislado. Por moneda: 35 % en BTC/ETH y 20 % en altcoins; altcoins ≤ 60 % en total. Techo absoluto de lotes y de nocional | Decisión del usuario; PLAN §7. El margen del broker no frena: 1:20 permite 20x | ✅ |
| P4 | **Kelly solo como techo** | Fracción ≤ 0.25 sobre un edge recortado a la mitad | Con el edge actual, Kelly ≤ 0 en el límite inferior del IC: la fracción defendible es 0 (perspectiva matemática del panel) [CÁLCULO] | ✅ como techo |
| P5 | **Mínimos del exchange o broker** | Si la cantidad es menor que el mínimo, no se opera | BTC perpetuo: `MIN_NOTIONAL` ~100 USDT [VERIFICAR] → hace falta un capital ≥ 188-326 USDT para respetar un riesgo de 0.20-0.25 % [CÁLCULO] | ✅ |
| P6 | **Reducción por régimen o drawdown** | Mitad de riesgo con drawdown ≥ 10 % y en el tercil alto de volatilidad (cripto) | S8 y D5 | ✅ / ⚠️ |
| P7 | **Presupuesto de riesgo conjunto multiplataforma** | Las aperturas de US100 y de BTC/ETH se tratan como una sola apuesta. Riesgo total en la apertura ≤ 0.5 % del capital consolidado [OPINIÓN] | La correlación entre las dos aperturas no se ha medido [VERIFICAR] | ⚠️ propuesta |

**Automatizables:** todas, y **solo** en código: ningún agente calcula el tamaño (constitución, principio III).
**Costes:** con riesgo fijo, un stop más estrecho da más nocional y más coste en R; por eso P1 va siempre con la
puerta F1.

### 4.6 Noticias y sentimiento (N): solo veto o reductor

| ID | Pieza | Uso | Evidencia | Nivel |
|---|---|---|---|---|
| N1 | **Calendario macro** (FOMC, IPC, empleo, datos de las 10:00) | Veto o ventana | F4-F6 | ✅ |
| N2 | **Discursos de la Fed** | Ventana sin entradas | ×2 de volatilidad [CÁLCULO†]; falta una fuente de calendario automatizable [VERIFICAR] | ✅ |
| N3 | **Resultados empresariales** | Bloqueo en acciones | F7 | ✅ |
| N4 | **Dirección de la sorpresa macro** | No se usa | La correlación entre la sorpresa de empleo y el gap fue +0.51 en 2015-19 y −0.37 en 2022-23; con el movimiento de apertura a cierre, ≈ 0 [CÁLCULO†]. En BTC, solo el IPC mueve el precio (NY Fed SR 1052) [EVIDENCIA] | 🗑️ como señal |
| N5 | **Funding o basis extremo** | Veto o reducción de largos nuevos | D8 | ⚠️ |
| N6 | **Fear & Greed > 80** | Multiplicador de 0.5 a 0.75 en largos nuevos | Débil: el índice resume volatilidad y momentum de BTC [EVIDENCIA] | ⚠️ |
| N7 | **Fear & Greed < 20 como compra** | No se usa | Un análisis de julio de 2026 dice que "comprar el miedo" rinde peor que una compra al azar (fuente vista solo en el buscador) [EVIDENCIA secundaria] | 🗑️ |
| N8 | **Noticia de evento** (hack, delisting, regulador) | Kill-switch de evento | Sin backtest auditable [OPINIÓN] | ⚠️ / 🔒 |
| N9 | **Sentimiento social como señal** | No se usa | Literatura contradictoria; parte de la causalidad va del precio al sentimiento; Santiment gratis tiene 30 días de retraso [EVIDENCIA] | 🗑️ |
| N10 | **Long/short ratio** | Solo grabar | No hay ningún estudio independiente y la API solo da 30 días [EVIDENCIA] | 🔒 |
| N11 | **Open interest** | Contexto; grabar | En 7 cascadas de BTCUSDT ninguna métrica (OI, L/S, flujo taker) avisó en todas (arXiv 2607.27070) [EVIDENCIA] | 🔒 |

**Automatizables:** N1-N3 sí, con un calendario fiable y fallo seguro; N5 y N6 sí; N8 necesita una API de noticias
sin backtest auditable [VERIFICAR]; N4, N7 y N9-N11 no se usan para operar.

### 4.7 Lo que no se usa: basura (🗑️) y no comprobable (🔒)

Cada línea tiene una cifra o una ausencia de evidencia documentada detrás. No se vuelve a probar sin una razón nueva.

| Idea popular | Qué pasó al medirla | Fuente | Nivel |
|---|---|---|---|
| Máximo/mínimo del día previo, del pre-market, pivotes clásicos y Camarilla, fade de bandas de VWAP | No se distinguen de niveles al azar (p de placebo 0.10-0.84) | RESUMEN §2 [CÁLCULO†] | 🗑️ |
| "First-candle rule" (el color de la primera vela marca el día) | Acierta el signo del resto del día un 52.1 %; +0.084 R bruto y −0.029 R con 0.01 USD por acción | RESUMEN §2 [CÁLCULO†] | 🗑️ |
| "Los gaps siempre se llenan" | Con \|gap\| ≥ 1 ATR solo se llena el 17 % en el mismo día | D2 [CÁLCULO†] | 🗑️ |
| ORB-5 por acción individual | Ninguna de 9 significativa; cartera −0.009 R al día | E10 [CÁLCULO†] | 🗑️ |
| ORB de las 00:00 UTC en cripto | Percentil 3-10 entre horas; neto taker de −0.43 a −0.94 R en BTC/ETH | 09 §4.2 [CÁLCULO] | 🗑️ |
| Filtro "gap ≥ 0.25 ATR" en cripto | Peor que días al azar (p de filtro 0.78-0.98) | 09 §4.3 [CÁLCULO] | 🗑️ |
| Momentum de la última media hora (Gao) y de la primera media hora UTC (Shen) en cripto | ±1 pb bruto | 09 §4.4 [CÁLCULO] | 🗑️ |
| Operar las ventanas de liquidación del funding | Bruto de −0.4 a +6.9 pb; neto taker de −7 a −14 pb | 09 §4.5 [CÁLCULO] | 🗑️ |
| "El hueco del CME se rellena" | Se rellena igual que un hueco placebo; hacerle fade pierde −0.269 R en BTC (Holm 0.043) | 09 §4.6 [CÁLCULO] | 🗑️ |
| Estacionalidad por horas o sesiones, "dump de las 10:00", efecto lunes | Ninguna hora sobrevive a Holm (p mínimo 0.33 en BTC); los signos cambian entre subperiodos | 09 §4.1 [CÁLCULO] | 🗑️ |
| Fade de subidas extremas | Continuación de −53 a −78 pb a 24 h | D9 [CÁLCULO] | 🗑️ |
| Cualquier day trading en spot de Binance | 15-20 pb de comisión de ida y vuelta: todo queda negativo | 09 §5 [CÁLCULO] | 🗑️ |
| SOL y altcoins en la apertura de NY | Sin efecto direccional (placebo p 0.65) | 09 §4.2 [CÁLCULO] | 🗑️ |
| Patrones de velas con nombre como disparador | 68 patrones en 23 criptos: "de poca utilidad" (IEEE BigData 2021) | `03_velas_chart.md` [EVIDENCIA] | 🗑️ |
| Supertrend, MACD y ADX "porque sí" | Sin estudios con costes; el único preprint (MACD+ADX) no usa costes ni stops | `01_trend_momentum.md` [EVIDENCIA] | 🗑️ |
| Estructura HH/HL, "smart money concepts", order blocks | Ningún estudio; redundante con Donchian y con riesgo de mirar el futuro | `03_velas_chart.md` [EVIDENCIA de ausencia] | 🗑️ |
| OBV, VWAP y volume profile como señal | Ningún estudio con test estadístico en cripto | `03_velas_chart.md` [EVIDENCIA de ausencia] | 🗑️ |
| Números redondos como señal | Hay clustering (más del 10 % de los precios de BTC acaban en .00) pero no hay retornos anómalos después (Urquhart 2017) | `03_velas_chart.md` [EVIDENCIA] | 🗑️ (sí sirven para no poner el stop en ellos) |
| Bollinger/RSI en velas de 1 minuto | El coste de ida y vuelta es del orden del movimiento esperado | `02_mean_reversion.md` [OPINIÓN fundada] | 🗑️ |
| Ranking de monedas por funding a 8 h | IC ≈ 0 y Sharpe neto negativo (SSRN 6701738) | `04_futuros.md` [EVIDENCIA] | 🗑️ |
| Pairs trading cointegrado | Retorno neto negativo tras costes (Pindza y Mba 2026); muy sensible a costes (Fil y Kristoufek 2020) | `02_mean_reversion.md` [EVIDENCIA] | ⚠️ (fuera del alcance de este bot) |
| Rebote tras una cascada de liquidaciones | Sin datos de liquidaciones y sin estudio revisado por pares del retorno posterior | `04_futuros.md` | 🔒 |
| Tasa de llenado maker y selección adversa | Sin libro de órdenes | 09 §8 | 🔒 (medir en demo) |

---

## 5. Matrices

### 5.1 Pieza × movimiento de mercado

Leyenda: ✔✔ es donde gana; ✔ ayuda; ≈ neutral; ✖ falla o pierde; · no aplica. [OPINIÓN sobre la mecánica, con las
cifras de las fichas.]

| Pieza | Tendencia intradía | Rango o rotación | Ruptura fallida | Shock o evento | Tendencia de varios días | Lateral de varios días | Calma |
|---|---|---|---|---|---|---|---|
| E1 ORB-5 US100 con contexto | ✔✔ | ✖ | ✖ (sale por stop) | ✖ (veto F4) | ✔ (el gap suele venir de ahí) | ≈ | · (sin contexto no opera) |
| E2 Open drive | ✔✔ | · (no se activa) | ✖ | ✖ | ✔ | ≈ | · |
| E3 ORB NY cripto | ✔✔ | ✖ | ✖ | ✖ (vetos F4-F5) | ≈ | ≈ | ✔ (rinde más en el tercil bajo) |
| E4 M1 cripto | ✔✔ | ✖ | ✖ | ✖ | ≈ | ≈ | ✔ |
| E5 T3 diario | · | · | · | ✖ (hueco hasta el stop) | ✔✔ | ✖ | ≈ |
| E6 BRK4H | ✔ | ✖ | ✖✖ | ✖ | ✔ | ✖ | ✖ |
| E8 Rebote tras shock | · | ≈ | · | ✔ solo tras caídas, inconsistente | · | ≈ | · |
| D2/D3 contexto (US100) | ✔ (selecciona estos días) | ✔ (los evita) | ≈ | · | ✔ | · | · |
| F4/F5 vetos de calendario | · | · | · | ✔✔ (los evita) | · | · | · |
| D5/F9 tercil alto | ≈ | · | ✔ (reduce) | ✔ (reduce) | · | · | · |
| S3 salida por tiempo | ✔ (deja correr) | ≈ | ≈ | ✔ (limita la exposición) | ✖ (corta la tendencia de varios días) | ≈ | ≈ |
| S4 trailing | ≈ (no probado) | ✖ (whipsaw) | ✔ | ✔ | ✔✔ | ✖ | ≈ |
| P2 volatilidad objetivo | · | · | · | ✔ (reduce colas) | ✔ | ≈ | ✖ (sube el tamaño en la calma) |

### 5.2 Pieza × plataforma

| Pieza | US100 (MT5 demo) | Binance futuros USDT-M | Binance spot |
|---|---|---|---|
| D1 Calendario con fallo seguro | ✅ | ✅ | ✅ |
| D2 Gap ≥ 0.25 ATR | ✅ (+0.241 R con gap) | 🗑️ (al revés) | · |
| D3 Inside day | ✅ (t 2.06; SPY t 3.37) | ⚠️ (p de filtro 0.11-0.13) | · |
| D4 Open drive | ⚠️ (decae) | no probado | · |
| D5 Tercil de volatilidad | ⚠️ [VERIFICAR] | ⚠️ (reductor) | ⚠️ (REGIME R3 sin probar) |
| D6 Tendencia diaria | ⚠️ [VERIFICAR] | ⚠️ | ⚠️ (T3, nivel C) |
| D7 Apertura de NY | ✅ | ✅ BTC/ETH · 🗑️ SOL | · |
| D8 Funding y crowding | · | ⚠️ / 🔒 | ⚠️ (dato del perpetuo) |
| D9 Shock ≥ 4σ | no probado | ⚠️ filtro | ⚠️ filtro |
| E1 ORB-5 con contexto | ✅ (puntuación 80.5 %) | · | · |
| E2 Open drive 10:00 | ⚠️ | · | · |
| E3 ORB NY de 15 min | · | ⚠️ (solo con maker o mixto) | 🗑️ (coste) |
| E4 M1 primera hora | no probado (la variante de Gao no aparece en 2015-26) | ⚠️ ETH | 🗑️ (coste) |
| E5 T3 tendencia diaria | · (swaps y gap del CFD) | ⚠️ (paga funding) | ⚠️ nivel C, base de ejecución |
| E6 BRK4H | · | ⚠️ (costes ×2: −0.129) | ⚠️ (costes ×2: −0.061) |
| E7 Carry | · | 🔒 (pata corta) | 🔒 (pata larga) |
| E10 ORB-5 por acción | 🗑️ (puntuación 37-41 %; solo sombra) | · | · |
| F1 Puerta de coste | ✅ pasa casi siempre | ⚠️ con taker deja solo las sesiones malas | 🗑️ (stop mínimo de 240 pb) |
| S1 Stop en el servidor | ✅ (`sl` en la orden) | ✅ (`STOP_MARKET` reduceOnly) | ✅ (`STOP_LOSS`) |
| S3 Salida por tiempo | ✅ 15:55 ET | ✅ 1 vela antes del cierre | · |
| S4 Trailing | ⚠️ no probado | ⚠️ no probado en intradía | ✅ en T3 |
| P1 Riesgo fijo | ✅ (`order_calc_profit`) | ✅ (`exchangeInfo`) | ✅ |
| P2 Volatilidad objetivo | · | ✅ en motores diarios | ✅ en T3 |
| N1-N3 Calendario y resultados | ✅ | ✅ | ✅ |

---

## 6. Combinaciones y playbook "tipo de día → combinación"

### 6.0 Receta para armar una combinación

Una combinación es una frase con cinco huecos:

> "En los días **[tipo de día]**, entro con **[setup]**, salvo que **[filtros]**. Arriesgo **[tamaño]** y salgo con
> **[salidas]**."

Cuatro reglas para que tenga un argumento sólido [OPINIÓN, apoyada en §1.4]:
1. **Cada pieza tapa un riesgo distinto.** Dos filtros que tapan el mismo riesgo solo añaden grados de libertad.
2. **El setup debe tener evidencia propia en esa plataforma.** El contexto de otro mercado no vale (D2 en cripto).
3. **Menos piezas es mejor.** Cada umbral nuevo es un ensayo más en el log, y el DSR lo penaliza.
4. **El coste se mira antes que la señal.** Si el coste en R se come el bruto, la combinación no existe.

En cada combinación se indica su nivel: hoy todas están en C.

### C0 · No operar (efectivo), o DCA de BTC acotado · la combinación por defecto

- **Plataformas:** las dos.
- **Cuándo:** siempre que ninguna combinación esté en el nivel A o B, en los días con veto y con el kill-switch
  activo.
- **Por qué:** es el benchmark nulo. Cuando nada pasa el gate, el plan recomienda efectivo, o B&H/DCA de BTC con
  tamaño acotado; la elección es del usuario (FINAL_REPORT §0).
- **Debilidades:** el B&H de BTC tuvo un MaxDD del 66.93 % con Sharpe 0.440 [CÁLCULO]. El DCA no es day trading.
- **Costes:** mínimos.

### C1 · Núcleo US100 "apertura con contexto" · veredicto unánime de 5 perspectivas

- **Plataforma:** MT5 demo, CFD US100.
- **Piezas:** D1 + D2/D3 → E1; si no hubo ORB y a las 10:00 se cumple D4 → E2. Filtros F1-F4, F6, F8 y F14-F16.
  Salidas S1-S3, S7, S8 y S10. Tamaño P1 (0.20 %), P3 y P5.
- **Por qué encajan:**
  - E1 es la única pieza de apertura en la que el coste (0.011-0.020 R) no se come el edge;
  - los contextos D2/D3 quitan los días en los que el ORB es ≈ 0 o negativo;
  - E2 cubre los días sin contexto pero con un movimiento limpio;
  - sin objetivo y con cierre a las 15:55 se deja correr dentro del día sin quedarse de noche.
- **Riesgo que cubre cada filtro:**

  | Filtro | Riesgo |
  |---|---|
  | F1/F2 coste y spread | Aperturas con spread ancho, rangos minúsculos |
  | F3 calendario | Festivos, medias jornadas, cierres extraordinarios |
  | F4 FOMC | La vela de las 14:00 (×4.40) |
  | F6 datos de las 10:00 / Fed | Picos cortos de volatilidad |
  | F8 pausa | Eventos no programados (el 75 % de las colas) |
  | F14-F16 | Datos rotos, tamaño menor que el mínimo, kill-switch |

- **Debilidades:**
  - las cifras de SPY y US100 vienen de scripts perdidos (†);
  - los datos del CFD de US100 terminan en 2023-09;
  - el open drive se está debilitando;
  - los filtros se eligieron mirando SPY (dentro de muestra);
  - falta decidir entre la versión de dirección y la de ruptura;
  - el CFD no es el índice;
  - la demo no garantiza la ejecución real;
  - no hay broker real.
- **Costes:** 0.35-0.64 pb (1.6 pb en días de FOMC); unos 1.4-2.5 R al año frente a ≈21 R de bruto [CÁLCULO].
- **Porcentaje de decisión:** 80.5 % para el subconjunto con gap (2024-26), "en el límite". No hay puntuación para
  el inside day ni para el open drive.
- **Tipo de día:** día hábil de NYSE con gap o inside day (ORB); si no, open drive.
- **Nivel:** C. Hay que preregistrarla.

### C2 · US100 "solo gap" · versión mínima

- **Plataforma:** MT5 demo.
- **Piezas:** D1 + D2 → E1, con los mismos filtros, salidas y tamaño que C1. Sin inside day ni open drive.
- **Por qué:**
  - es la variante con menos grados de libertad (menos ensayos);
  - es la única con puntuación de decisión (80.5 %);
  - opera ≈49 % de las sesiones, unas 124 operaciones al año [CÁLCULO].
- **Debilidades:**
  - renuncia a los inside days (≈10 % de las sesiones), donde SPY daba el mayor efecto;
  - con su edge bruto, llegar a t = 3 exigiría ≈1 800 operaciones, unos 14.5 años [CÁLCULO]: solo se puede juzgar
    con historia, nunca en demo.
- **Riesgo que cubre cada filtro:** el mismo que en C1.
- **Cuándo elegirla en lugar de C1:** si se prefiere simplicidad y un presupuesto de ensayos menor.
- **Nivel:** C.

### C3 · Acciones megacap en modo sombra

- **Plataforma:** MT5 demo, CFD de acciones. **No envía órdenes.**
- **Piezas:** E10 con D2 y F7 (resultados).
- **Por qué:** permite seguir midiendo sin arriesgar. La puntuación es del 37-41 % y ninguna acción es significativa
  [CÁLCULO†].
- **Costes:** 4-12 pb, y el apalancamiento minorista en la UE está limitado a 1:5 [EVIDENCIA].
- **Nivel:** 🗑️ para operar; solo registro de señales.

### C4 · Satélite cripto "apertura de NY" · ORB-BRK en ETH (y BTC) con entrada maker

- **Plataforma:** Binance futuros USDT-M, en Binance Demo Trading.
- **Piezas:**
  - D1 + D7 → E3 (versión BRK; ETH principal, BTC secundaria), con D5 y D9 como filtros;
  - filtros F3-F5, F9, F11, F13 y F14-F16;
  - salidas S1-S3, S7 y S8;
  - tamaño P1 (0.20-0.25 %) y P5.
  - Ejecución: margen aislado, modo one-way, apalancamiento efectivo ≤ 1x (nocional de 0.25-0.53× el capital
    [CÁLCULO]).
- **Por qué encajan:**
  - es la única familia de cripto con bruto robusto (Holm, placebos y tres subperiodos);
  - la entrada maker baja el coste de entrada;
  - los vetos quitan los días en los que el efecto se diluye o se invierte (FOMC, IPC) y el tercil alto.
- **Riesgo que cubre cada filtro:**

  | Filtro | Riesgo |
  |---|---|
  | F4/F5 FOMC e IPC | Velas ×2.9-3.7 y efecto invertido |
  | F9 tercil alto | Edge menor y colas |
  | F11 fin de semana | No hay apertura de NY |
  | F13 shocks | Abrir contra una continuación extrema |
  | F15 mínimos | `MIN_NOTIONAL` del perpetuo |

- **Debilidades:**
  - solo es positiva con maker o mixto, y el "maker" en una ruptura se llena sobre todo cuando la ruptura falla
    (§4.2, E3);
  - el 62-72 % de las salidas son stops, y los stops son taker;
  - se debilita en 2024-26;
  - ya hay 78 pruebas hechas: riesgo de pruebas múltiples;
  - el universo de top 10 que prefiere el usuario está permitido, pero SOL falló, y cada moneda extra cuenta como
    un ensayo.
- **Costes:** ETH ORB-BRK, por año: 62.4 R de bruto frente a 14.7 R maker, 33.0 R mixto y 51.3 R taker [CÁLCULO].
- **Porcentaje de decisión:** no existe todavía.
- **Tipo de día:** día hábil de NYSE sin FOMC ni IPC; riesgo completo en los terciles bajo y medio, mitad en el alto.
- **Nivel:** C. El 09 §7 la propone como especificación única para preregistrar.

### C5 · Variante cripto: M1 en días bajistas · hipótesis *post hoc*

- **Plataforma:** Binance futuros, en demo.
- **Piezas:** D6 (cierre de D−1 por debajo de la SMA50) → E4 con stop de catástrofe; F4/F5; entrada maker al final
  de la primera hora.
- **Por qué:**
  - M1 en días bajistas: BTC +19.2 pb (t 2.45) frente a +6.1 pb en días alcistas; ETH +36.9 pb (t 3.97) frente a
    +8.9 pb [CÁLCULO];
  - Shen et al. encuentran las ganancias sobre todo en caídas [EVIDENCIA].
- **Debilidades:**
  - se descubrió mirando los resultados: necesita su propio preregistro y fuera de muestra nuevo (datos posteriores
    a 2026-09);
  - M1 se probó sin stop.
- **Riesgo que cubre cada pieza:** F4/F5, los días de evento en los que M1 se invierte (BTC −36.0 pb en FOMC; BTC
  −23.2 y ETH −43.0 pb en IPC); el stop de catástrofe, la cola de una sesión sin stop.
- **Costes:** los de E4: ETH +12.8 pb neto mixto frente a +21.8 pb bruto [CÁLCULO].
- **Porcentaje de decisión:** no existe.
- **Nivel:** C, como hipótesis.

### C6 · Motor diario de tendencia T3 · validación de la ejecución en Binance

- **Plataforma:** Binance spot (el perpetuo solo como comparación).
- **Piezas:** D6 → E5; salidas S4 (trailing Donchian) y S9 (stop de catástrofe); tamaño P2 (15 %) y P3;
  kill-switch S7/S8.
- **Por qué:** es la familia con mejor literatura y con menos drawdown que el B&H (18.22 % frente a 66.93 %). Hoy
  su papel es probar la infraestructura.
- **Debilidades:**
  - no tiene ventaja ajustada por riesgo: Sharpe 0.411 frente a 0.440 del B&H, con un IC que incluye el 0 y DSR
    0.372;
  - decae en 2024-26 y hay sesgo de supervivencia;
  - con 10 monedas necesita un capital de ≥ ~200 USD para que un paso de 0.25 supere el mínimo de 5 USD, y de
    ~500-1 000 USD en la práctica [VERIFICAR].
- **Riesgo que cubre cada pieza:** S9, el hueco o el crash entre dos cierres diarios; P2, las colas (escala por
  volatilidad); P3, la concentración en altcoins, que en estrés se mueven como una sola apuesta; S7/S8, las rachas y
  los bugs.
- **Votos del panel:** 0/5 como finalista. Recomendado en testnet solo para validar la ejecución.
- **Porcentaje de decisión:** no existe; su DSR (0.372) está lejos del 0.95 del nivel A.
- **Nivel:** C.

### C7 · T3 + capa de riesgo · overlays por probar

- **Plataforma:** Binance.
- **Piezas:** C6 más multiplicadores ≤ 1:
  - REGIME: exposición ×0.5 si BTC cierra por debajo de su SMA200;
  - FVETO: sin largos nuevos con crowding de funding;
  - N6: reductor con Fear & Greed > 80.
- **Por qué:** atacan las debilidades de T3 (caídas y crowding) sin aumentar nunca la exposición.
- **Riesgo que cubre cada overlay:** REGIME, el mercado bajista de varios meses; FVETO, el exceso de largos
  apalancados antes de una caída; N6, la euforia.
- **Evidencia:**
  - REGIME y FVETO quedaron cerrados por el panel (2/5 y 1/5) con su cuota de ensayos conservada [CÁLCULO];
  - en BRK4H, el filtro de funding dio p 0.030, que tras Holm queda en 0.091 [CÁLCULO];
  - el BIS documenta que una carry alta predice caídas [EVIDENCIA].
- **Debilidades:** sin probar; el funding no está verificado. Un overlay solo se acepta si reduce el CVaR95 o el
  MaxDD con p < 0.05.
- **Nivel:** ⚠️, hipótesis para un ciclo nuevo.

### C8 · Carry delta-neutral · solo paper

- **Plataforma:** Binance spot + perpetuo.
- **Piezas:** E7, P3 (≤ 20 % del capital por símbolo y ≤ 70 % en total) y S1.
- **Requisito previo:** descargar `/fapi/v1/fundingRate` y `/fapi/v1/fundingInfo` desde la máquina del usuario.
- **Por qué:** es la única estrategia de futuros con respaldo académico serio (BIS; He, Manela, Ross y von Wachter)
  [EVIDENCIA].
- **Riesgo que cubre cada pieza:** la salida con basis < −0.2 %, el desacople entre las dos patas; los topes de P3 y
  un margen que aguante una subida del +100 % sin liquidar la pata corta (PLAN §2.7), la liquidación.
- **Debilidades:** PBO 1.000, alfa que decae y salidas forzadas frecuentes [EVIDENCIA y CÁLCULO].
- **Nivel:** C, solo paper.

### C9 · Módulo multiplataforma "apertura de NY" · US100 + BTC/ETH

- **Plataformas:** MT5 demo + Binance Demo Trading.
- **Piezas:**
  - un solo motor de sesión con XNYS y adaptadores por instrumento: US100 con C1 o C2, y BTC/ETH con C4;
  - vetos de calendario compartidos;
  - contexto distinto por instrumento: gap/inside en US100 y sin filtro de gap en cripto;
  - P7: presupuesto de riesgo conjunto y kill-switch sobre el capital consolidado, porque los límites del usuario
    (20 % de drawdown total, 5 % diario) son de la cuenta total [OPINIÓN].
- **Por qué:** es un solo concepto con dos estructuras de coste. US100 es el instrumento natural, porque su coste en
  R es de 4 a 27 veces menor que el de BTC [CÁLCULO, 09], y cripto queda como satélite. Un solo código es menos
  código que auditar.
- **Debilidades:**
  - la correlación entre las dos aperturas es desconocida [VERIFICAR], así que se tratan como una sola apuesta;
  - MT5 solo corre en el PC Windows del usuario;
  - hay dos relojes (servidor NY+7 y UTC).
- **Nivel:** propuesta de arquitectura [OPINIÓN].

### C10 · Validación de la ejecución con 100 USD reales · excepción de la constitución

- **Plataforma:** Binance.
- **Condiciones:** después de 4 semanas de demo sin incidencias; como mucho 100 USD por mercado; **sin
  apalancamiento**; es coste de ingeniería y **nunca cuenta como evidencia**.
- **Opciones** (del FINAL_REPORT, ambas de nivel C; elige el usuario):
  1. DCA/B&H de BTC acotado, a través del propio bot (spot);
  2. T3 restringida a BTC/ETH (spot).
- **Por qué no el ORB de cripto ni US100:** ver la aritmética de §7.7.
- **Límites:** −5 % diario ≈ 5 USD y drawdown del 20 % ≈ 20 USD, con parada y revisión humana.
- **Nivel:** no es una estrategia; es validación de la ejecución.

### 6.12 Playbook "tipo de día → combinación"

Las reglas se evalúan en orden y **la primera que se cumple decide**. Todas usan solo información anterior a la
decisión (§2.1).

**US100 (MT5).** Se evalúa a las 09:00 ET con los datos de D−1, y el gap se confirma a las 09:30.

| Orden | Si se cumple… | Entonces | Motivo |
|---|---|---|---|
| 1 | Calendario caducado, datos incompletos, kill-switch activo, festivo o cierre extraordinario | C0: no operar | Fallo seguro |
| 2 | Día de FOMC | C1 permitido solo hasta las 13:30 ET; plano a las 13:55 | ORB −0.366 R; vela ×4.40 |
| 3 | Media jornada | C1 con cierre forzado 5 minutos antes del cierre, o no operar: se decide en el preregistro [OPINIÓN] | No medido |
| 4 | \|gap\| ≥ 0.25 ATR | C1 o C2: ORB-5 | +0.172 R (SPY); +0.241 R (US100) |
| 5 | Inside day sin gap | C1: ORB-5 | +0.361 R (SPY); +0.218 R (US100) |
| 6 | Sin contexto | Esperar a las 10:00: si hay open drive, E2; si no, C0 | Sin contexto, −0.071 R |
| 7 | Siempre | Ventanas de datos de las 10:00 y de discursos: sin entradas dentro de la ventana; C3 registra señales | ×1.57, ×2 |

**Binance (BTC/ETH).** Se evalúa antes de la apertura de NY con los datos de D−1. El motor diario C6 va aparte, a las
00:05 UTC.

| Orden | Si se cumple… | Entonces | Motivo |
|---|---|---|---|
| 1 | Calendario caducado, kill-switch activo, fin de semana o festivo de NYSE | Sin intradía (C0) | Fallo seguro; no hay apertura de NY |
| 2 | Día de FOMC | Sin entradas desde las 13:30 ET; plano a las 13:55 ET | ORB y M1 se diluyen o se invierten; vela ×2.9-3.7 |
| 3 | Día de IPC | No operar la apertura | M1 −23/−43 pb; vela ×2.9 |
| 4 | Shock ≥ 4σ en las últimas 24 h | No abrir contra la recuperación ni hacer fade a una subida | D9 |
| 5 | Tercil alto de volatilidad | C4 con mitad de riesgo, o no operar (se fija en el preregistro) | Edge menor |
| 6 | Tendencia bajista (cierre de D−1 por debajo de la SMA50) | C5 como variante, **solo si se preregistró** | Hipótesis *post hoc* |
| 7 | Resto: día hábil de NYSE, sin eventos, volatilidad baja o media | C4: 1 operación al día, entrada maker | Edge bruto concentrado en estos días |
| 8 | Cualquier día a las 00:00 UTC | Nunca un ORB UTC | Percentil 3-10; neto taker negativo |

**Horario de un día con las dos plataformas**

| Hora ET | UTC (verano / invierno de EE. UU.) | Servidor MT5 (NY+7) | Qué pasa |
|---|---|---|---|
| 08:30 | 12:30 / 13:30 | 15:30 | IPC o empleo (pre-market): fija la etiqueta del día |
| 09:30 | 13:30 / 14:30 | 16:30 | Apertura de NYSE: empiezan el rango de US100 (5 min) y el de cripto (15 min) |
| 09:35 | 13:35 / 14:35 | 16:35 | US100: órdenes stop en el rango si hay contexto (nunca antes de las 16:31 de servidor) |
| 09:45 | 13:45 / 14:45 | 16:45 | Cripto: entrada con límite post-only, con caducidad de 1 vela |
| 10:00 | 14:00 / 15:00 | 17:00 | US100: comprobación de open drive; ventana del dato de las 10:00 |
| 13:30 | 17:30 / 18:30 | 20:30 | Días de FOMC: no más entradas |
| 13:55 | 17:55 / 18:55 | 20:55 | Días de FOMC: todo plano |
| 15:30 | 19:30 / 20:30 | 22:30 | US100: última entrada posible |
| 15:45 | 19:45 / 20:45 | 22:45 | Cripto: salida por tiempo (1 vela antes del cierre) |
| 15:55 | 19:55 / 20:55 | 22:55 | US100: cierre forzado |
| 16:00 | 20:00 / 21:00 | 23:00 | Cierre de NYSE |
| — | 00:05 | — | Motor diario T3 (rebalanceo) |

Cuando el broker cambia de hora en otra fecha que EE. UU., el desfase del servidor varía: el bot lo mide y lo compara
con su modelo (`03_metatrader5.md`, R1).

---

## 7. Del papel a operar

### 7.1 El camino completo

1. **Ficha** de este catálogo.
2. **Preregistro** de una sola especificación (§7.2).
3. **Backtest walk-forward con costes** ×1 y ×2 (§7.3).
4. **Porcentaje de decisión** (§7.4).
5. **Gate de la constitución** (§7.5).
6. **Demo automática** de al menos 4 semanas con límites duros (§7.6).
7. Opcional: **100 USD reales** solo para validar la ejecución (§7.7).
8. **Dinero real escalado:** solo con nivel A tras la demo, o con nivel B más ≥ 3 meses de paper con un tracking
   error dentro de 2σ.

"Ninguna pasa" es un final válido en cualquier paso.

### 7.2 Preregistro

Antes de mirar ningún resultado fuera de muestra se fija y se commitea:
- la hipótesis y su mecanismo (por qué debería funcionar);
- el universo e instrumento. Cada moneda o símbolo extra es un ensayo;
- las reglas exactas: tipo de día, entrada, stop, salida y tamaño, con todos los parámetros;
- los costes por escenario: maker, mixto y taker; spread del broker;
- la métrica principal y la regla de decisión;
- los datos: fuente, commit, hash y tramos (desarrollo, walk-forward y holdout);
- el número acumulado de ensayos, según el log append-only (`data/trials/trials.jsonl` en cripto diario; 78 pruebas
  en cripto intradía);
- qué resultado la refutaría.

Propuesta de ubicación: `docs/daytrade/preregistro/` [OPINIÓN].

### 7.3 Backtest walk-forward con costes

**Reglas de simulación** [CÁLCULO† y CÁLCULO; constitución II]:
- velas cerradas, y entrada en la apertura siguiente;
- stops con gap llenados al peor precio;
- si en una misma vela caen el stop y el objetivo, cuenta el stop;
- si una vela toca los dos lados del rango antes de saber en cuál se entró, cuenta −1R (pasa en el 5-12 % de los
  ORB-BRK de cripto);
- las barras de MT5 son de Bid, así que en los cortos se suma el spread. El probador de MT5 en modo OHLC llena SL y TP
  exactos, lo que es optimista;
- el funding se cobra en cada liquidación que se atraviesa.

**Robustez** (no cuenta como ensayo nuevo):
- costes ×2;
- retraso de 1 vela;
- stop al peor precio de la vela;
- funding ×0.5 y ×2.

**Estadística:**
- IC95 bootstrap;
- corrección por el número total de pruebas (Holm o DSR con el N del log);
- placebos de hora, dirección y filtro;
- signo por subperiodo;
- benchmarks nulos: entradas aleatorias y B&H.

**Fuera de muestra genuino:**
- cripto: datos posteriores a 2026-09-09;
- US100: velas del CFD del broker exportadas desde la demo. Los datos de Dukascopy terminan en 2023-09.

### 7.4 Porcentaje de decisión

- **Qué es:** P(EV neto > 0) con encogimiento empírico-bayesiano (beta-binomial, normal-normal con
  DerSimonian-Laird y logística L2 calibrada fuera de muestra, con Brier, BSS y pendiente). La regla de decisión
  (D1-D9) se basa en la **esperanza neta**, no solo en la probabilidad [CÁLCULO†]. El texto completo de D1-D9 no se
  conservó [VERIFICAR].
- **Cómo se presenta:** por la constitución (principio VIII), solo como probabilidad si está calibrado fuera de
  muestra (Brier y diagrama de fiabilidad). Si no, como **puntuación**. La calibración de las cifras actuales no
  consta [VERIFICAR], así que aquí se presentan como puntuaciones.
- **Puntuaciones que existen:**
  - ORB-5 de índice en días con gap: 80.5 % (2024-26, coste medio; "en el límite");
  - acciones: 37-41 %;
  - cripto: ninguna todavía.

### 7.5 Gate de la constitución

| Nivel | Qué exige (PLAN §5.6) | Qué permite |
|---|---|---|
| **A, aceptada** | Todo a la vez: DSR ≥ 0.95 con el N del log; PBO ≤ 0.30; Sharpe por encima del percentil 95 de las entradas aleatorias; batir al B&H con volatilidad igualada (p < 0.05); sin catástrofe en ningún subperiodo; costes ×2 con Sharpe > 0 y ≥ 50 % del base; spot 2017-2020 congelado sin catástrofe; MaxDD ≤ 25 % en spot y ≤ 20 % en futuros; holdout dentro de lo esperado; t ≥ 3, o n suficiente en estrategias de operaciones discretas | Dinero real tras ≥ 4 semanas de demo sin incidencias |
| **B, candidata a paper** | PSR(0) ≥ 0.90; por encima del percentil 95 aleatorio; PBO ≤ 0.30; A_k > 0; costes ×2 con Sharpe > 0; spot 2017-2020 sin catástrofe | Paper ≥ 3 meses con tracking error dentro de 2σ, y después dinero real |
| **C** | Lo demás | Nada con dinero. Si nada llega a A o B: efectivo o B&H/DCA acotado |

Situación de hoy [CÁLCULO]:
- el mejor DSR de cripto diario es 0.372, frente al 0.95 que exige el nivel A;
- todos los IC95 del Sharpe incluyen el 0;
- en cripto intradía, ningún neto taker excluye el 0.

El gate **no se relaja** a posteriori.

### 7.6 Demo automática con límites duros

**Entornos**
- **Binance Demo Trading** (precios reales, fondos virtuales):
  - spot en `demo-api.binance.com`, que es el valor por defecto del código;
  - futuros USDT-M en `demo-fapi.binance.com`, según la documentación oficial de Binance [EVIDENCIA]. El código usa
    por defecto `testnet.binancefuture.com`, así que hay que confirmar cuál sigue vigente [VERIFICAR];
  - solo está disponible en algunos países y regiones, y no replica todas las funciones (TWAP, grid, exportaciones)
    [EVIDENCIA].
- **MT5 demo**, en el PC Windows del usuario:
  - paquete oficial `MetaTrader5` ≥ 5.0.4682, necesario con numpy 2 (la última versión es la 5.0.6231) [EVIDENCIA];
  - el gate de entorno comprueba `trade_mode == DEMO`;
  - el botón **Algo Trading** del terminal es el kill-switch humano;
  - el usuario inicia sesión a mano y el bot se adjunta sin contraseña.

**Límites en código**
- `config/risk_limits.yml`: riesgo por operación, −2 %/−5 % diario, 10 %/20 % de drawdown, 3x en margen aislado.
- Modos: `dry_run` por defecto → demo → real.
- El modo real exige una confirmación explícita por variable de entorno (`LIVE_TRADING_CONFIRM` en Binance,
  `MT5_ALLOW_REAL` en MT5) y verificar el tipo de cuenta.

**Qué se mide** (journal JSONL):
- fills frente al precio del modelo: slippage real en pb;
- comisiones reales (`/fapi/v1/commissionRate`);
- **tasa de llenado maker** y **selección adversa**: retorno a 15 y 60 minutos de las entradas llenadas frente a
  las perdidas;
- stop presente en el exchange o servidor tras cada fill. Una posición sin stop es una incidencia grave;
- reconciliación al arrancar y cada 5 minutos;
- kill-switch forzado una vez en demo;
- spread por minuto del día (MT5), para calibrar F2;
- número de vetos.

**Criterio de éxito:** 4 semanas sin incidencias de ejecución y fills dentro de 2σ del modelo. **El P&L de la demo no
es criterio**, por pura aritmética [CÁLCULO]:

Cuatro semanas son unas 20 sesiones; en los setups de US100 solo opera la fracción de días con contexto. La
desviación por operación sale de la media, su t y su n publicados.

| Setup | Edge por operación | t esperado tras 4 semanas | Operaciones para t = 3 | Años a su frecuencia |
|---|---|---|---|---|
| ORB-DIR BTC, bruto | +0.300 R (desviación 3.17 R) | 0.42 | 1 007 | 4.0 |
| ORB-DIR BTC, neto mixto | +0.043 R | 0.06 | 49 749 | 197 |
| ORB-BRK ETH, bruto | +0.248 R (desviación 2.37 R) | 0.47 | 825 | 3.3 |
| ORB-BRK ETH, neto mixto | +0.117 R | 0.22 | 3 708 | 14.7 |
| SPY ORB-5 con gap, bruto | +0.172 R (desviación 2.43 R) | 0.22 | 1 795 | 14.5 |
| SPY inside day, bruto | +0.361 R (desviación 2.69 R) | 0.19 | 500 | 19.7 |
| SPY open drive, bruto | +0.206 R (desviación 1.46 R) | 0.25 | 450 | 11.2 |

### 7.7 Excepción de 100 USD

**Qué permite la constitución** (principio I, versión 1.1.0):
- tras 4 semanas de demo, hasta 100 USD reales por mercado y sin apalancamiento;
- solo para validar fills, slippage, stops en el broker, kill-switch y reconciliación;
- se audita como cualquier operación;
- nunca cuenta como evidencia ni justifica ampliar el capital.

**Aritmética de los mínimos** [CÁLCULO]:

| Caso | Resultado | ¿Cabe? |
|---|---|---|
| Perpetuo BTC con un mínimo de ~100 USDT [VERIFICAR] y riesgo de 0.20-0.25 % | Capital necesario: 188-235 USDT (DIR) o 261-326 USDT (BRK) | No con 100 USD |
| Perpetuo BTC con 100 USD al nocional mínimo | Riesgo = distancia al stop: 0.47 % (DIR) o 0.65 % (BRK, por encima del techo de 0.5 % del código) | Rompe el tope de 0.25 % |
| Perpetuo ETH con 100 USD y riesgo de 0.25 % | Nocional necesario: 44 USDT (DIR) o 31 USDT (BRK) | Solo si el mínimo de ETH es menor [VERIFICAR] |
| US100 con 0.01 lotes (≈282 USD de nocional) y 100 USD | Apalancamiento efectivo de 2.82x | **No**: la excepción exige sin apalancamiento. Tampoco hay broker |
| Spot BTC/ETH (mínimo de ~5 USD [VERIFICAR]) | Cabe | Sí, pero el day trading en spot es 🗑️ por coste: se usa C10 (DCA o T3) |

### 7.8 Lo que nunca se hace

- Cambiar parámetros por el P&L del mes. Una variante nueva es una familia preregistrada nueva.
- Relajar el gate o abrir el holdout más de una vez.
- Dejar que un agente o LLM calcule el tamaño, o que reintente una orden bloqueada con otros parámetros
  (constitución, principio III).
- Usar puertas de riesgo "consultivas". La auditoría de `day-trader-skill` encontró que el PASS de riesgo no estaba
  en el camino de la orden y que el tamaño lo decidían argumentos escritos por el LLM [CÁLCULO†].
- Operar sin stop en el servidor, o tomar los niveles del CFD de una fuente que no es el broker (Yahoo).
- Usar el apalancamiento del broker como freno: con margen 1:20 se pueden abrir 20x [CÁLCULO].
- Promediar a la baja.

---

## 8. Glosario

- **ADX**: índice de fuerza de tendencia de Wilder. Sus umbrales (20/25) son convención, no evidencia.
- **Apalancamiento efectivo**: nocional abierto / capital. Es distinto del margen que muestra el broker.
- **ATR14**: media de Wilder de 14 periodos del rango verdadero, max(H−L, |H−C₋₁|, |L−C₋₁|).
- **B&H**: *buy and hold*, comprar y mantener.
- **Basis**: diferencia relativa entre el precio del futuro y el del contado.
- **Bootstrap**: remuestreo de los datos para estimar un IC sin suponer normalidad.
- **Brier score**: error cuadrático medio de una probabilidad. Sirve para comprobar si está calibrada.
- **Carry**: rendimiento por mantener una posición (aquí, cobrar el funding con spot largo y perpetuo corto).
- **CVaR95**: pérdida media del 5 % de los peores días.
- **Data snooping**: encontrar patrones por haber probado muchas cosas sobre los mismos datos.
- **DCA**: comprar una cantidad fija a intervalos regulares.
- **Donchian**: canal formado por el máximo y el mínimo de n periodos (aquí, de cierres).
- **Drawdown (DD), MaxDD**: caída desde el máximo previo del capital; MaxDD es la mayor.
- **DSR (Deflated Sharpe Ratio)**: probabilidad de que el Sharpe sea real tras descontar el número de pruebas y la
  no normalidad.
- **Ensayo**: cada configuración distinta que llega a calcular métricas. Consume presupuesto (N ≤ 40 en cripto
  diario).
- **Fade**: operar en contra de un movimiento.
- **FOMC / IPC / NFP**: decisión de tipos de la Fed / índice de precios al consumo / informe de empleo de EE. UU.
- **Funding**: pago periódico entre largos y cortos de un perpetuo. Si es positivo, pagan los largos.
- **Gap**: diferencia entre la apertura y el cierre anterior, medida aquí en ATR.
- **Holdout**: tramo final de datos que se abre una sola vez, al final.
- **Holm**: corrección de p por pruebas múltiples, menos conservadora que la de Bonferroni.
- **IC95**: intervalo de confianza del 95 %.
- **Inside day**: día cuyo rango cabe dentro del día anterior.
- **Kelly**: fracción de apuesta que maximiza el crecimiento. Con un edge incierto sobredimensiona, así que solo se
  usa como techo.
- **Kill-switch**: corte automático de la operativa al llegar a un límite de pérdida.
- **Maker / taker**: orden que añade liquidez al libro (comisión baja) / orden que la consume (comisión alta).
- **Margen aislado**: el margen de una posición no se comparte con el resto de la cuenta.
- **M1**: momentum de la primera hora de la sesión de EE. UU. hacia el resto de la sesión.
- **MIN_NOTIONAL / volume_min**: tamaño mínimo de orden del exchange o broker.
- **Nivel A/B/C**: niveles del gate (§7.5).
- **Open drive**: apertura que avanza en una dirección sin retroceder.
- **OI (open interest)**: número de contratos abiertos.
- **ORB**: *opening range breakout*, ruptura del rango de apertura. **ORB-5**: rango de 5 minutos. **ORB-DIR**:
  entra en la dirección de la primera vela. **ORB-BRK**: entra cuando el precio rompe el máximo o el mínimo del rango.
- **Paper / demo**: operar con dinero ficticio y precios reales.
- **pb**: punto básico, 0.01 %.
- **PBO**: probabilidad de que la configuración elegida dentro de muestra quede por debajo de la mediana fuera de
  muestra (método CSCV).
- **Placebo**: la misma prueba en condiciones donde no debería haber efecto (otra hora, dirección o subconjunto al
  azar). Si el placebo da lo mismo, el efecto no es real.
- **Post hoc**: descubierto después de mirar los resultados. Necesita una prueba nueva.
- **Post-only (GTX)**: orden límite que se cancela si fuera a ejecutarse como taker.
- **Preregistro**: dejar escritas y commiteadas las reglas antes de ver el resultado fuera de muestra.
- **PSR**: probabilidad de que el Sharpe real sea mayor que un umbral.
- **R**: unidad de riesgo inicial de una operación.
- **reduceOnly**: orden que solo puede reducir una posición, nunca abrir otra.
- **RTH**: horario regular de la bolsa de EE. UU. (09:30-16:00 ET).
- **Selección adversa**: las órdenes límite se llenan sobre todo cuando el precio va en tu contra.
- **Sesgo de supervivencia**: estudiar solo los activos que siguen existiendo.
- **Sharpe**: retorno medio / volatilidad, anualizado.
- **Slippage**: diferencia entre el precio esperado y el de ejecución.
- **Spread**: diferencia entre el precio de compra y el de venta.
- **Tercil de volatilidad**: en cuál de los tres tercios de su historia está la volatilidad de hoy.
- **Trailing stop**: stop que se mueve a favor y nunca en contra.
- **TSMOM**: momentum de serie temporal; comprar lo que ha subido en los últimos n días.
- **Vela cerrada**: vela cuyo periodo ya terminó. Las señales solo usan velas cerradas.
- **Volatilidad objetivo**: tamaño ajustado para que la volatilidad de la posición o cartera sea constante.
- **Walk-forward**: optimizar con el pasado, probar en el tramo siguiente y avanzar.
- **XNYS**: código del calendario de la Bolsa de Nueva York en `exchange_calendars`.

---

## 9. Pendientes de verificar

1. **Regenerar los cálculos de acciones y US100 (†)** con los datos regenerados (QQQ 1m) y exportar velas del CFD de
   US100 desde la demo de MT5. Los datos de Dukascopy terminan en 2023-09.
2. **Versión del ORB-5 de US100** (dirección o ruptura) a la que corresponden las cifras de SPY.
3. **Efecto en US100** del tercil de volatilidad, de la tendencia diaria y de los días de IPC. Se preregistra antes de
   mirarlo.
4. **Calendario macro:** 32 de 48 fechas de FOMC y 60 de 71 de IPC están por confirmar. Hace falta permitir
   www.bls.gov y federalreserve.gov en la red de la sesión. Falta además una fuente para discursos de la Fed y
   resultados.
5. **Binance:** comisiones reales (`/fapi/v1/commissionRate`), descuento de BNB en futuros (≈10 %), `MIN_NOTIONAL` de
   los perpetuos de BTC (~100 USDT) y ETH, mínimo de spot (~5 USD), funding (`/fapi/v1/fundingRate`,
   `/fapi/v1/fundingInfo`) y la URL vigente de la demo de futuros.
6. **MT5:** especificación del contrato US100 del broker (USD por punto, lote mínimo), spread por minuto y desfase del
   servidor.
7. **Tasa de llenado maker y selección adversa** en la demo de Binance. Hasta entonces, los netos maker y mixto son
   cotas optimistas.
8. **Calibración del porcentaje de decisión** y texto completo de la regla D1-D9.
9. **Correlación** entre la apertura de US100 y la de BTC/ETH, para el presupuesto de riesgo conjunto (P7, C9).
10. **Recuento de ensayos** de la investigación de acciones, que se perdió con el contenedor.
