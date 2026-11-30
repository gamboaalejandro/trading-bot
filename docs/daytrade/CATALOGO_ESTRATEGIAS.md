# Catálogo de estrategias de day trading multiplataforma (verificado)

**Versión 0.2, 2026-11-30.** Rama `feature/catalogo-estrategias`. Sustituye al borrador 0.1.

> **Estado: ninguna pieza ni combinación ha pasado el gate de la constitución. Todas las combinaciones están en
> nivel C (exploratorio).** El catálogo no recomienda operar con dinero. Separa lo que tiene evidencia de lo que no,
> tira la basura y deja las piezas listas para que el usuario diseñe combinaciones, las preregistre y el sistema las
> opere en automático con límites duros.
>
> **Verificación (v0.2).** Tres verificadores independientes revisaron cada afirmación del borrador: A (acciones y
> US100), B (cripto) y C (riesgo, costes, salidas y noticias). Lo refutado se corrigió o se eliminó, y lo incierto
> quedó marcado. La tabla completa, con veredicto, nivel y razón, está en `catalogo/VERIFICACION.md`.

**Plataformas**
- **Binance**: plataforma principal. Spot y futuros USDT-M. Las pruebas se hacen en Binance Demo Trading.
- **MetaTrader 5** con el CFD del Nasdaq-100 (US100/NAS100/USTEC): **solo demo**. La demo es gratis; no hay
  broker fondeado.

**De dónde sale cada cifra** (todo está en el repo):

| Documento | Qué aporta |
|---|---|
| `docs/daytrade/RESUMEN_INVESTIGACION.md` | Acciones y US100: apertura, niveles, noticias, metodología y veredicto de 5 perspectivas |
| `docs/daytrade/research/09_cripto_intradia.md` y `09_cripto/` | Cripto intradía en Binance: 78 pruebas, scripts y resultados |
| `docs/research/results/FINAL_REPORT.md` y `docs/research/PLAN.md` | Cripto diario (TREND, BRK4H, CARRY), gate y votos del panel |
| `docs/research/01…07_*.md` | Literatura de cripto: tendencia, reversión, velas, futuros, sentimiento, régimen y riesgo, metodología |
| `docs/daytrade/research/03_metatrader5.md` | MT5: API, horarios, tamaño de posición, CFD |
| `docs/daytrade/catalogo/catalog_arithmetic.py` → `results/catalog_arithmetic.md` | Aritmética del borrador: coste en R, presupuesto anual, potencia de la demo, tamaños mínimos |
| `docs/daytrade/catalogo/VERIFICACION.md` y `catalogo/verificacion/{A,B,C}/` | Verificación de cada afirmación: veredicto, nivel, razón y scripts que la reproducen |
| `docs/daytrade/catalogo/arith_post_verificacion.py` → `results/arith_post_verificacion.json` | Coste de equilibrio, potencia y techo de Kelly de las versiones del ORB de US100 |
| `docs/daytrade/catalogo/combination.schema.json`, `ejemplos/`, `validar_combinaciones.py` y `COMO_DISENAR_COMBINACIONES.md` | Plantilla de combinación, ejemplos validados y guía para diseñar |

**Contenido**
- Mesa de trabajo (una página)
- Qué cambió con la verificación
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

## Mesa de trabajo (una página)

Todo está en nivel C del gate: es material para preregistrar, no permiso para operar. Las fichas de §4 tienen las
cifras; `catalogo/VERIFICACION.md`, el porqué de cada nivel.

### Piezas que se pueden usar

| Categoría | ✅ Candidato | ⚠️ Débil: solo como hipótesis aparte o como reductor de riesgo |
|---|---|---|
| **Tipo de día (D)** | D1 calendario con fallo seguro · D2 gap ≥ 0.25 ATR (solo US100) · D7 apertura de NY en BTC/ETH · B8 fin de semana (para no operar) | D3 inside day · D4 open drive · D5 tercil de volatilidad · D6 tendencia diaria · D8 funding · D9 shock ≥ 4σ |
| **Entrada (E)** | E1 ORB de US100 con gap (mejor réplica: ORB-15 de ruptura en el CFD) · E4 M1 de ETH (el bruto; la versión con stop está sin probar) | E2 open drive · E3 ORB de NY en cripto (solo dirección con límite maker al cierre del rango) · E5 T3 diario · E6 BRK4H · E8 rebote tras shock (SOL) · E9 pullback |
| **No entrar (F)** | F1 coste/R (US100) · F2 spread · F3 calendario · F4 FOMC día completo · F5 IPC en cripto (por riesgo) · F8 pausa por volatilidad · F10 US100 sin gap · F11 fin de semana · F14 datos · F15 mínimos · F16 kill-switch | F1 en cripto · F9 tercil alto · F12 funding · F13 shock |
| **Salidas (S)** | S1 stop en el servidor · S2 stop al otro lado del rango · S3 sin objetivo + salida por tiempo · S4 trailing en diario · S7-S8 kill-switch · S9 stop de catástrofe · S10 cierre forzado · S11 sin promediar | S4 trailing en intradía · S5 breakeven (desaconsejado: baja el bruto) |
| **Tamaño (P)** | P1 riesgo fijo, siempre con P3 · P2 volatilidad objetivo · P3 techos de apalancamiento · P4 Kelly como techo · P5 mínimos del exchange · P7 presupuesto conjunto de la apertura | P6 reducción por tercil |
| **Noticias (N)** | N1 calendario FOMC/IPC | N5 funding · N6 Fear & Greed > 80 · N8 noticia de evento |

### Basura (🗑️): no se usa ni se vuelve a probar sin una razón nueva

| Idea | Por qué |
|---|---|
| Máximo/mínimo del día previo y del pre-market | Re-probados: no se distinguen de niveles placebo (p 0.85-1.00 en SPY; 0.14-0.85 en QQQ) |
| Pivotes, Camarilla, fade de bandas de VWAP | Sin evidencia; la prueba original se perdió y no se repitió |
| First-candle rule como disparador | Acierta el 52.1 %, pero como operación da −0.047 R con 0.01 USD por acción y lado |
| "Los gaps siempre se llenan" | Con \|gap\| ≥ 1 ATR solo se llena el 14 % el mismo día (SPY) |
| Inside day sin gap (US100) | +0.069 R (t 0.47) en SPY y −0.03 R en el CFD: no añade nada |
| ORB-5 por acción megacap | Cartera neta −0.058 R al día (t −2.1); AAPL significativamente negativa |
| Filtro de gap en cripto | Peor que días al azar (p de filtro 0.78-0.98) |
| ORB de las 00:00 UTC en cripto | Neto taker de −0.43 a −0.94 R |
| ORB de ruptura en cripto con entrada maker (C4 original) | La orden límite se llena en el 27 % de las sesiones y esas pierden (ETH −0.100 R mixto) |
| Objetivo fijo de 1-5R en setups de apertura | Corta la cola que paga: BTC DIR +0.300 R sin objetivo, +0.085 R con 3R |
| Day trading en spot de Binance | 19-24 pb de ida y vuelta frente a stops de 47-81 pb, y sin cortos |
| Gao y Shen en cripto · ventanas de funding · estacionalidad horaria · efecto lunes | ±1 pb; ninguna hora sobrevive a Holm |
| Fade del hueco del CME y de subidas extremas | Pierde: −0.269 R (Holm 0.043) y −53 a −78 pb a 24 h |
| SOL en la apertura de NY (dirección) | Sin efecto (placebo p 0.65) |
| Velas con nombre, Supertrend/MACD/ADX "porque sí", HH/HL y SMC, OBV/VWAP como señal, números redondos, Bollinger/RSI en 1m, ranking por funding | Sin estudios con costes, o estudios que no encuentran nada |
| Selectores HMM/Hurst · dirección de la sorpresa macro · Fear & Greed < 20 como compra · sentimiento social | El HMM suavizado mira el futuro; los demás no tienen señal medible |
| Comprar y mantener BTC con todo el capital bajo el kill-switch | Rompe el −5 % diario unas 15 veces al año y el 20 % de drawdown en 2-3 meses |

**No comprobable hoy (🔒):** open interest, ratio long/short, liquidaciones y libro de órdenes; carry (funding sin
verificar); calendarios de datos de las 10:00, discursos de la Fed y resultados; altcoins distintas de SOL en la
apertura de NY. Se graban hacia delante y se revisan en 6-12 meses.

### Las 3 combinaciones para empezar, por plataforma

**MT5, US100 en demo.** Hay un único concepto con respaldo: el ORB solo en días con gap. Las tres son versiones de
ese concepto; se preregistra **una**.

| # | Combinación | Nivel | Argumento | Plantilla |
|---|---|---|---|---|
| 1 | **C11 · ORB-15 de ruptura solo con gap** (recomendada) | ✅ / C | Es la mejor réplica en el propio CFD: +0.153 R (t 3.37), neto +0.136 R (t 3.0) con 0.64 pb. Su stop es más ancho (mediana 44 pb) y tolera un coste de hasta ≈5.8 pb | `catalogo/ejemplos/mt5_us100_orb15_brk_gap.yaml` |
| 2 | **C2 · ORB-5 de ruptura solo con gap** | ✅ / C | Es la versión del veredicto, con la muestra más larga (SPY 2001-26, t 3.00), pero su coste de equilibrio es ≈2.1 pb. Úsala solo si la demo mide ≤ 0.64 pb de ida y vuelta a las 09:35 | `catalogo/ejemplos/mt5_us100_orb5_brk_gap.yaml` |
| 3 | **C12 · ORB-5 de dirección solo con gap** | ⚠️ / C | Es la versión más estable en SPY (t 3.47), pero débil en el CFD (t 2.04, y decae). Tiene la misma condición de coste que C2 | `catalogo/ejemplos/mt5_us100_orb5_dir_gap.yaml` |

**Binance.** Las dos primeras capturan el mismo fenómeno, el flujo de EE. UU. en la apertura de NY: se preregistra
una. La tercera no busca edge.

| # | Combinación | Nivel | Argumento | Plantilla |
|---|---|---|---|---|
| 1 | **C13 · M1 de ETH con stop de catástrofe** (futuros; recomendada) | ✅ bruto · ⚠️ operable / C | Es el hallazgo de cripto más robusto: +21.8 pb (Holm 0.013, placebo de hora en el percentil 100). Con 1 vela de retraso, neto mixto +11.2 pb [+0.5; +22.1]. La versión con stop exige su propia prueba | `catalogo/ejemplos/binance_futures_eth_m1_catstop.yaml` |
| 2 | **C4b · ORB de dirección de ETH con límite maker al cierre del rango** (futuros) | ⚠️ / C | Se llena el 98 % y deja +0.12 R mixto por sesión (t 1.3); en BTC da ≈0 | `catalogo/ejemplos/binance_futures_eth_orbdir_maker.yaml` |
| 3 | **C6 · Motor diario T3** (spot) | ⚠️ / C | No es un edge. Sirve para validar la ejecución en spot con un motor ya programado. Su referencia honesta es BTC con volatilidad objetivo (Sharpe 0.52 frente a 0.41) | `catalogo/ejemplos/binance_spot_t3_trend.yaml` |

**Regla de oro.** Cada versión o moneda extra es un ensayo más en el log, y el Deflated Sharpe lo cobra. Para
diseñar o modificar una combinación: `catalogo/COMO_DISENAR_COMBINACIONES.md` y
`python docs/daytrade/catalogo/validar_combinaciones.py`.

---

## Qué cambió con la verificación (v0.1 → v0.2)

1. **El filtro de gap de US100 se confirma, con cifras menores.** No se reproducen t 3.92 (SPY) ni +0.241 R (CFD).
   Las cifras reproducibles son: SPY ruptura +0.127 R (t 3.00), SPY dirección +0.191 R (t 3.47) y CFD ORB-15 ruptura
   +0.153 R (t 3.37). La versión de ruptura de 15 minutos es la que mejor aguanta el coste.
2. **El inside day y el open drive bajan a ⚠️.** El inside day solo funcionaba cuando coincidía con un gap. El open
   drive en días sin contexto da t 1.53 y ≈0 desde 2020. C1 queda sustituida por las versiones "solo gap".
3. **FOMC pasa a veto de día completo.** Incluso plano a las 13:55, el ORB de los días de FOMC pierde (−0.53 R).
4. **El ORB de ruptura en cripto con entrada maker (C4) es basura.** La orden se llena en el 27 % de las sesiones y
   esas pierden. Se sustituye por C4b (dirección, límite al cierre del rango).
5. **"No hace falta apalancamiento" era falso.** Con riesgo fijo, el nocional llega a 8-10x en cripto y supera 1x en
   el 18-55 % de los días de US100. P1 va siempre con P3 y P4.
6. **La tendencia diaria no demuestra ventaja por su drawdown.** La mayor parte de la reducción del drawdown (unos 43
   de 49 puntos) se debe a la menor exposición.
7. **Comprar y mantener BTC con todo el capital no cabe en el kill-switch.** Solo cabe con ≤ 26 % del capital en BTC
   o ≤ 18 % en ETH.
8. **Objetivo fijo y breakeven, medidos:** los dos bajan el bruto. El objetivo fijo pasa a 🗑️.
9. **Etiquetas corregidas.** El blog de los 5 índices es [EVIDENCIA secundaria]. Otras cuatro réplicas pasan a
   [VERIFICAR]. Los "avisos de 2026" de ESMA no tienen fuente. El porcentaje de decisión (80.5 %) no es comprobable y
   ya no se usa.
10. **Ahora hay cifras medidas** para la correlación entre aperturas (P7), la tasa de llenado maker (simulada con
    velas de 15 min), el techo de Kelly (P4) y el coste de equilibrio de cada versión del ORB de US100.

---

## 0. Lo esencial

1. **Hoy nada tiene un edge neto demostrado.** "Ninguna estrategia pasa" es un resultado válido, y el gate no se
   relaja a posteriori (constitución, principio I).
2. **Sobrevive un solo fenómeno, en dos mercados: la apertura de Nueva York.**
   - **US100:** el ORB solo en días con gap ≥ 0.25 ATR. En el propio CFD (ORB-15 de ruptura, 2013-23) da +0.153 R
     (t 3.37) y +0.136 R neto (t 3.0) con 0.64 pb; en SPY 2001-26 (ORB-5), +0.127 R (ruptura, t 3.00) y +0.191 R
     (dirección, t 3.47). Sin gap, pierde [CÁLCULO, verif. A].
   - **Cripto:** M1 en ETH (+21.8 pb, Holm 0.013) y el ORB bruto de BTC/ETH (Holm 0.004-0.018). En neto, todo es
     débil [CÁLCULO, 09 y verif. B].
3. **La tendencia diaria (T3) no tiene ventaja demostrada.** Su drawdown del 18 % frente al 67 % de BTC se debe sobre
   todo a estar menos expuesta: BTC largo con volatilidad objetivo del 15 % da un drawdown máximo del 23.5 % y Sharpe
   0.52, más que T3 (0.41) [CÁLCULO, verif. B].
4. **El coste decide la versión y la plataforma.** Ida y vuelta: US100 0.35-0.64 pb, que es una **cota optimista**
   porque no incluye slippage y el spread se ensancha en la apertura; futuros USDT-M de 9 pb (entrada maker, salida
   taker) a 14 pb (taker); spot de 19 a 24 pb. El ORB-15 de ruptura de US100 aguanta hasta ≈5.8 pb de coste, y el
   ORB-5 solo ≈2 pb [CÁLCULO, `arith_post_verificacion.py`].
5. **En cripto, el "maker" no salva el ORB.** Con una orden límite real, la versión de ruptura se llena en el 27 % de
   las sesiones y esas pierden. La de dirección se llena el 98 % y deja +0.12 R por sesión en ETH (t 1.3) y ≈0 en
   BTC. Las salidas siempre son taker [CÁLCULO, verif. B].
6. **Los contextos no viajan entre mercados.** El filtro de gap es el mejor de US100 y en cripto funciona al revés.
7. **Las noticias solo vetan. Nunca dan la señal.** El FOMC veta el día entero: el ORB pierde antes del dato
   [CÁLCULO, verif. C].
8. **Cortar pérdidas y dejar correr, medido:**
   - stop en el servidor desde la entrada;
   - sin objetivo: un objetivo de 3R baja el bruto del ORB-DIR de BTC de +0.300 R a +0.085 R;
   - sin breakeven: lo baja a +0.257 R y añade 10-12 puntos de salidas por stop;
   - salida por tiempo al cierre: salir antes también baja el bruto [CÁLCULO, verif. C].
9. **El tamaño se acota en código.** Con riesgo fijo, el nocional cambia cada día: sin techo llega a 8-10x en cripto.
   Por eso P1 va siempre con el tope de apalancamiento (P3) y con Kelly como techo (P4). En cripto, P4 limita el riesgo
   por operación a 0.05-0.26 % [CÁLCULO, verif. C].
10. **La demo valida la ejecución, no el edge.** Tras 4 semanas, t ≈ 0.2-0.5. Incluso con historia, el ORB-15 de US100
    necesita unas 980 operaciones (≈8 años) para llegar a t = 3 en bruto [CÁLCULO].
11. **El playbook se decide antes, no después.** Cada día el sistema etiqueta la sesión con reglas objetivas y la
    etiqueta elige la combinación. Los vetos van primero.

---

## 1. Cómo leer el catálogo

### 1.1 Etiquetas de fuente

- **[EVIDENCIA]**: dato publicado con fuente (artículo, documentación oficial, regulador). Muchas fuentes se leyeron a
  través de resúmenes del buscador; los informes de origen lo indican.
- **[EVIDENCIA secundaria]**: una sola fuente no revisada (blog, issue de GitHub, fragmento del buscador). Sirve de
  contexto; no decide.
- **[CÁLCULO]**: cálculo propio reproducible con un script del repo. Incluye las réplicas de los verificadores
  (`catalogo/verificacion/A`, `B` y `C`).
- **[CÁLCULO†]**: cálculo de la investigación de acciones cuyo script **se perdió** al reciclarse el contenedor y que
  los verificadores no pudieron repetir. No se usa para decidir.
- **[OPINIÓN]**: juicio razonado; no es un dato.
- **[VERIFICAR]**: no se pudo confirmar. No se usa para decidir hasta confirmarlo.

### 1.2 Unidades

- **R**: múltiplo del riesgo inicial, es decir, de la distancia entre la entrada y el stop. Ganar +0.3 R de media
  significa ganar de media el 30 % de lo que se arriesga por operación.
- **pb** (punto básico): 0.01 % del nocional. 14 pb = 0.14 %.
- **ATR14**: rango verdadero medio de 14 días (Wilder). Sirve para medir cosas "en volatilidades".
- **IC95**: intervalo de confianza del 95 % (bootstrap). Si incluye el 0, el efecto no está demostrado.
- **t**: media dividida por su error estándar. t ≥ 3 es el listón para un efecto nuevo con muchas pruebas (Harvey,
  Liu y Zhu 2016) [EVIDENCIA]. Para una prueba preregistrada basta t ≈ 2.
- **p de Holm**: p corregido por el número de pruebas. En cripto intradía se corrigió sobre 78 pruebas, pero los
  informes publican 2 781 estadísticos t: los cortes por tipo de día (terciles, SMA50, inside day, gap) quedaron
  **fuera** de la corrección y no tienen p corregido [CÁLCULO, verif. B].
- **Coste de equilibrio**: coste de ida y vuelta (pb) con el que el neto medio se queda en 0.

El glosario (§8) tiene el resto.

### 1.3 Los cuatro niveles de evidencia

| Nivel | Nombre | Criterio objetivo | Qué se puede hacer con la pieza |
|---|---|---|---|
| ✅ | **Candidato con evidencia** | Para una señal, todo a la vez: efecto bruto con IC95 que excluye el 0; sobrevive a la corrección por pruebas múltiples (Holm) o tiene t ≥ 3; mismo signo en los subperiodos; supera los placebos; algún escenario de coste realista de la plataforma lo deja positivo; y un verificador independiente lo reprodujo. Para una pieza de riesgo u operativa: respaldo documental o mecánico claro. | Preregistrarla y llevarla al backtest walk-forward y a demo. **No** es permiso para operar dinero. |
| ⚠️ | **Débil o degradado** | Cumple solo una parte: n pequeño, no supera el placebo de filtro, se debilita en el subperiodo reciente, neto ≈ 0, solo hay evidencia de terceros sin réplica, o la literatura es plausible pero no hay prueba propia. | Solo como hipótesis preregistrada aparte, o como reductor de riesgo. |
| 🗑️ | **Basura o folklore** | Se probó y pierde, o no se distingue del azar ni del placebo. O es popular, no tiene ningún estudio, y la evidencia disponible la contradice. | No se usa. No se vuelve a probar sin una razón nueva, porque cada prueba consume presupuesto de ensayos. |
| 🔒 | **No comprobable hoy** | Faltan los datos (libro de órdenes, liquidaciones, OI largo, spread del broker, funding verificado, calendarios) o la pieza solo existe en tiempo real. | Grabar los datos hacia delante y revisarla en 6-12 meses. No opera. |

**Relación con el gate de la constitución.** El gate tiene tres niveles: A (aceptada), B (candidata a paper) y C
(rechazada o exploratoria). Una pieza ✅ **no** está en A ni en B: solo merece ser preregistrada. Hoy todas las
combinaciones están en C.

### 1.4 Por qué la mayoría de las ideas populares caen en 🗑️

1. **La tasa base es perder** [EVIDENCIA]. Son tasas de minoristas en general: dan contexto, no prueban nada contra
   una pieza concreta.

   | Mercado | Dato |
   |---|---|
   | Taiwán, 1992-2006 (Barber, Lee, Liu y Odean 2014) | Menos del 1 % gana de forma predecible tras costes |
   | Brasil, mini-Ibovespa 2013-15 (Chague, De-Losso y Giovannetti) | Pierde el 97 % de quienes persistieron más de 300 días |
   | India (SEBI) | Pierde el 71 % en intradía de contado (FY23) y el 93 % en F&O (FY22-24) |
   | CFD minorista en la UE (ESMA 2018) | Pierde entre el 74 % y el 89 % de las cuentas. "Avisos de 2026: ~71 % (51-82 %)": sin fuente [VERIFICAR] |
   | CFD en Australia (ASIC, REP 828, FY24) | Pierde el 68 % |

   Limitar el apalancamiento reduce las pérdidas: el tope de 2010 redujo cerca de un 40 % las pérdidas de los
   operadores de forex de EE. UU. con alto apalancamiento (Heimer y Simsek 2019) [EVIDENCIA].
2. **Con muchas pruebas, el azar fabrica ganadores.** Con 7 configuraciones sin edge, el máximo esperado es un Sharpe
   anual de 0.96 en un backtest de 2 años (Bailey, Borwein, López de Prado y Zhu 2014) [EVIDENCIA; CÁLCULO, verif. C].
   Este proyecto lleva 78 pruebas en cripto intradía y 21 ensayos en cripto diario, y la multiplicidad real es mayor
   (§1.2) [CÁLCULO].
3. **El edge publicado es del tamaño del coste.** Las estrategias intradía publicadas con resultado positivo, y las
   réplicas propias, dan de 0.3 a 4 pb brutos por operación [EVIDENCIA y CÁLCULO, verif. A]. El coste de ida y vuelta
   va de 0.35-0.64 pb (CFD de índice, cota optimista) a 9-14 pb (futuros de Binance) y 19-24 pb (spot de Binance)
   [CÁLCULO, `catalog_arithmetic.py`].
4. **Las réplicas independientes debilitan el neto:**
   - CFD de 5 índices (NQ, SPX, Dow, DAX, FTSE; 2015-2026): bruto de +0.04 a +0.15 R; neto de NQ +0.002 R y negativo
     en los otros cuatro [EVIDENCIA secundaria: blog de un solo autor en mql5.com];
   - el ORB de QQQ deja de ganar con ~2.2 centavos de slippage; ORB-15 en NQ −0.014 R neto; noise area de SPY con
     Sharpe 0.39 fuera de muestra; momentum de la última media hora (Gao) ausente en 2015-26 [VERIFICAR: ninguna
     búsqueda encontró la fuente; un estudio de 1974-2020 dice que el efecto de Gao es robusto];
   - en BTC no hay predictibilidad fuera de muestra con 14 919 reglas técnicas; otras criptos sí la conservan (Hudson
     y Urquhart 2021) [EVIDENCIA].
5. **Los niveles "clásicos" no se distinguen de niveles placebo.** Máximo y mínimo del día previo, SPY 2001-26
   (n 3 608): fade −0.0067 ATR a 30 min, 49.1 % de reversiones, p(placebo ≥ real) = 1.00. Pre-market: p 0.99 (SPY) y
   0.85 (QQQ) [CÁLCULO, verif. A]. Pivotes, Camarilla y bandas de VWAP no se re-probaron [CÁLCULO†].
6. **El azar explica los rellenos pequeños, no todos.** Un hueco pequeño "se rellena" casi siempre porque el precio
   vuelve por azar: en cripto, el hueco del fin de semana < 0.25 ATR se rellena igual que un hueco placebo de mitad de
   semana (94.9 % frente a 94.9 %). Los huecos ≥ 0.25 ATR del fin de semana se rellenan **más** que el placebo (BTC 77
   frente a 67 % y 58 frente a 39 %, según el tramo), pero después de extenderse: un stop simétrico salta antes en el
   59-66 % de los casos. Hacerles fade pierde igual (−0.269 R en BTC, Holm 0.043) [CÁLCULO, verif. B].
7. **Sesgo de publicación y de supervivencia.** Los blogs y TradingView publican lo que salió bien. Los universos
   de "monedas que hoy existen" excluyen LUNA, FTT o SRM [OPINIÓN fundada].
8. **Un contexto no se transfiere a otro mercado sin probarlo.** El filtro de gap de acciones empeora el ORB en
   cripto (D2) [CÁLCULO].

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
| **Tendencia intradía** (open drive, día de tendencia) | El precio sale de la apertura en una dirección y no vuelve | En parte: en US100, el gap eleva la probabilidad; el open drive se confirma a las 10:00 | ORB con gap, M1 | Fade de extremos, reversión a VWAP |
| **Rango o rotación** | Sube y baja dentro de un rango | No hay ningún detector ex ante con evidencia | — | ORB (falsas rupturas) |
| **Ruptura fallida** | Rompe el rango y vuelve | No | — | ORB: en BTC/ETH el 62-72 % de las operaciones sale por stop; la operación mediana pierde −1 R |
| **Shock o evento** | Vela de 1.5 a 7 veces la normal: FOMC ×4.3-4.7 en SPY y ×3.7 en BTC; IPC ×2.9; datos de las 10:00 ×1.6 | Sí, si está programado (calendario). Del 75 al 80 % de los mayores movimientos de 5 min no lo está | Vetos de calendario y stop en el servidor | Todo lo que esté abierto sin stop en el servidor |
| **Tendencia de varios días** | Cierres por encima de máximos de n días | Sí, con el cierre de D−1 (Donchian, SMA) | Tendencia diaria (T3) | Reversión a la media |
| **Lateral de varios días** | Las rupturas fallan una tras otra | Solo a posteriori. Los proxies (ADX, Efficiency Ratio) son débiles | — | Tendencia diaria (decayó en 2024-26) |
| **Calma** (fin de semana, tercil bajo de volatilidad) | Rango pequeño | Sí: calendario y ATR de D−1 | — (el ORB de cripto no difiere de forma significativa entre terciles) | El coste pesa más en R cuando el rango es pequeño |

### 2.3 Tipos de día en US100 (MT5)

Horas en Nueva York (ET). En el servidor MT5 habitual ("New York close", NY+7), las 09:30 ET son las 16:30 de
servidor todo el año [EVIDENCIA secundaria: documentación de Pepperstone; hay que medirlo en la demo]. Si el broker
aplica el cambio de hora de la UE, hay 34 sesiones con desfase en 2026-27: 20 en 2026 (del 9 al 27 de marzo y del 26
al 30 de octubre) y 14 en 2027. Quedan 14 después de hoy [CÁLCULO, verif. A, `verify_calendar_mt5.py`].

| ID | Tipo de día | Regla objetiva | Se conoce | Frecuencia | Qué dice la evidencia | Nivel |
|---|---|---|---|---|---|---|
| U1 | **Con gap / sin gap** | gap = (apertura RTH de D − cierre RTH de D−1) / ATR14 diario de D−1. "Con gap" si \|gap\| ≥ 0.25 | 09:30 (primer precio) | 48.7 % de las sesiones de SPY (2001-26); 52.9 % en QQQ (2024-26); 49.8 % en el CFD (2013-23) | Con gap: SPY ORB-5 de ruptura +0.127 R (t 3.00, n 3 045) y de dirección +0.191 R (t 3.47); CFD ORB-15 de ruptura +0.153 R (t 3.37, n 1 234). Sin gap: −0.103 R, −0.055 R y −0.024 R. Placebo de filtro p < 0.001 (SPY) y 0.0025 (CFD). En QQQ 2024-26 (257 días con gap) t ≈ 1 y el filtro no se distingue del azar [CÁLCULO, verif. A] | ✅ |
| U2 | **Inside day** | Máximo de D−1 ≤ máximo de D−2 y mínimo de D−1 ≥ mínimo de D−2 (RTH) | Antes de la apertura | 10.7 % en SPY (≈25 al año); 10.3 % en el CFD | SPY, ruptura: +0.252 R (t 2.58, n 669). Pero el inside day **sin gap** da +0.069 R (t 0.47) en SPY y −0.03 R en el CFD: el efecto es el del gap [CÁLCULO, verif. A] | ⚠️ (sin gap: 🗑️) |
| U3 | **Open drive** | De 09:30 a 10:00 no retrocede más de 0.05 ATR, y a las 10:00 está ≥ 0.20 ATR a favor | 10:00 | 16.1 % en SPY; 25.5 % en QQQ | SPY: +0.178 R (t 4.07), con subperiodos +0.271, +0.191 y +0.046 (t 0.60 en 2020-26). En días sin gap, que es su único uso: +0.104 R (t 1.53) y ≈0 desde 2020 [CÁLCULO, verif. A] | ⚠️ |
| U4 | **Día de FOMC** | Decisión de la Fed a las 14:00 ET | Calendario | 8 al año | SPY 2020-26 (45 FOMC): rango ×4.34 [3.49; 5.31] de 14:00 a 14:05. ORB-5 de dirección −0.61 R frente a +0.105 R. Plano a las 13:55, todavía −0.53 R [−0.84; −0.11] en dirección y −0.34 R [−0.63; −0.01] en ruptura [CÁLCULO, verif. C] | ✅ veto de día completo |
| U5 | **Día de IPC o empleo** | Dato a las 08:30 ET, antes de la apertura | Calendario | IPC ~12 al año (en 2025 se canceló el de octubre) | Volatilidad ×6.8 en el pre-market [CÁLCULO†]. Su efecto en el ORB no se midió [VERIFICAR] | ⚠️ |
| U6 | **Datos de las 10:00 o discurso de la Fed** | Dato programado a las 10:00 ET, o discurso del presidente de la Fed | Calendario | — | ×1.57 durante 5-7 min; discursos ×2 [CÁLCULO†]. No hay un calendario automatizable en el repo | 🔒 |
| U7 | **Tercil de volatilidad** | ATR14/precio de D−1 frente a las 252 sesiones previas (cortes 33 y 67 %) [OPINIÓN: ventana] | Antes de la apertura | 1/3 cada uno | No medido en US100 [VERIFICAR]. Medirlo cuesta un ensayo | ⚠️ |
| U8 | **Tendencia diaria** | Cierre de D−1 por encima o por debajo de su SMA50 | Antes de la apertura | — | No medido en US100 [VERIFICAR] | ⚠️ |
| U9 | **Media jornada** | Cierre a las 13:00 ET según XNYS | Calendario | 1-3 al año; próximas: 2026-12-24 y 2027-11-26 | Regla operativa [CÁLCULO, verif. A, `exchange_calendars` 4.11.1] | ✅ operativo (no operar) |
| U10 | **Festivo o cierre extraordinario** | XNYS (por ejemplo, el 2025-01-09) | Calendario | — | No se opera [CÁLCULO, verif. A] | ✅ operativo |

### 2.4 Tipos de día en Binance (BTC y ETH, perpetuos USDT-M)

La "apertura" en cripto es una convención: el mercado no cierra. Se usa la apertura de NYSE porque concentra el flujo
de EE. UU. Frecuencias sobre 1 509 sesiones de NYSE de 2020-09 a 2026-09 [CÁLCULO, 09; reproducido por el verif. B].

| ID | Tipo de día | Regla objetiva | Frecuencia | Qué dice la evidencia [CÁLCULO salvo indicación] | Nivel |
|---|---|---|---|---|---|
| B1 | **Día hábil de NYSE** frente a fin de semana o festivo | Calendario XNYS. La apertura cae a las 13:30 UTC con horario de verano de EE. UU. y a las 14:30 UTC en horario estándar | — | Placebo de hora: la apertura de NY queda en el percentil 93-100 de 96 franjas posibles; las 00:00 UTC, en el 3-10. Para el ORB solo equivale a p ≈ 0.03-0.07 por setup (en el ORB-DIR de BTC, 5 franjas arbitrarias la superan); el apoyo fuerte es M1 de ETH (percentil 100) y el placebo de dirección | ✅ |
| B2 | **FOMC** | Calendario (14:00 ET) | 3.2 % | La vela del dato es ×3.73 [2.96; 4.68] en BTC. Con n = 48, ningún efecto en los setups es significativo: ETH BRK −0.145 R (t −0.41), pero BTC DIR +0.331 R | ✅ veto de día completo, por riesgo |
| B3 | **IPC** | Calendario (08:30 ET) | 4.7 % | Vela ×2.89 [2.32; 3.49] (n 70). M1 −23.2 pb (BTC, t −0.91) y −43.0 pb (ETH, t −1.43). El ORB no empeora (BTC DIR +0.366 R) | ✅ veto por riesgo, no por edge |
| B4 | **Tercil de volatilidad** | ATR14/precio de D−1 frente a los 365 días previos | Bajo 36-38 %, medio 27-28 %, alto 28-31 % | Los ejemplos citados eran selectivos: ninguna diferencia entre terciles es significativa, todas quedan fuera de Holm, y en M1 de ETH el tercil alto supera al bajo (19.1 frente a 16.6 pb) | ⚠️ reductor |
| B5 | **Tendencia diaria** | Cierre de D−1 frente a su SMA50 | Alcista 52-54 % | En el ORB no separa: la diferencia cambia de signo entre BTC y ETH. En M1, los días bajistas dan más (ETH +36.9 pb, t 3.97), pero es uno de ~2 800 t publicados sin corrección | ⚠️ *post hoc* |
| B6 | **Inside day** | Vela diaria UTC de D−1 dentro de la de D−2 | 14.6-15.3 % | ORB-DIR +0.546 R (BTC) y +0.618 R (ETH), pero no se distingue de días al azar (p de filtro 0.126 y 0.106) | ⚠️ |
| B7 | **Gap de NY** | Movimiento desde el último cierre de NYSE hasta la apertura, en ATR | \|gap\| ≥ 0.25: 59-60 % | Con gap, el ORB rinde **peor** que en días al azar (p de filtro 0.78-0.98). Sin gap, ORB-DIR de BTC +0.505 R (p de filtro 0.021); también BTC BRK (0.019) y SOL BRK (0.025), todo sin corrección | 🗑️ como filtro positivo; ⚠️ *post hoc* la versión inversa |
| B8 | **Fin de semana** | Sábado y domingo UTC | 2/7 | Volatilidad del 70 % (BTC; 61-84 % según subperiodo), 76 % (ETH) y 80 % (SOL) de la de entre semana; sin efecto lunes; el ORB UTC del fin de semana pierde con fuerza (t de −3.0 a −5.1) | ✅ (para no operar) |
| B9 | **Funding extremo** | Funding de la liquidación anterior ≥ 0.03 %, o percentil de F̄_3d ≥ 95, o APR > 50 % | — | Tras F ≥ 0.03 % la hora siguiente **sube**: BTC +8.1 pb (t 1.81), ETH +13.9 (t 2.49), SOL +22.7 (t 2.82). Es lo contrario de "crowding → caída" a 1 h. Descriptivo, fuera de Holm y con el funding sin verificar | ⚠️ / 🔒 |
| B10 | **Tras un shock ≥ 4σ** | Retorno de 15 min ≥ 4σ (σ de 30 días desplazada) en las últimas 4-24 h | 1 233 shocks en BTC en 6 años (629 al alza, 604 a la baja) | Tras una subida extrema, continuación a 24 h (hacerle fade: BTC −53.3 pb, Holm 0.068; ETH −73.8 pb, Holm 0.039), concentrada en 2020-21. Tras una caída, rebote a 4 h solo en SOL (+86.1 pb, Holm 0.023; +51 pb en 2024-26, t 2.2), con sesgo de supervivencia | ⚠️ |
| B11 | **Ventana de liquidación de funding** | 00/08/16 UTC, o según `fundingIntervalHours` | 3 al día | No se distingue de otras horas: +0.14 pb frente a +0.39 pb (BTC) | 🗑️ como señal |

### 2.5 Régimen del motor diario de cripto

El motor diario (PLAN §3.2) usa 6 celdas ex ante, calculadas con la vela diaria cerrada:
- tendencia de BTC: arriba si su cierre está por encima de la SMA200;
- tercil del ATR% de BTC: percentil expanding con cortes en 33 y 67.

Ningún motor tuvo una puntuación de adaptabilidad A_k positiva salvo CARRY, que la obtuvo con solo 3 celdas y
PBO 1.000 [CÁLCULO]. Las celdas sirven para **reducir** exposición, no para elegir motores. El selector (E8 del PLAN)
quedó cerrado porque no había dos motores en A o B, y los selectores de régimen (HMM, Hurst) son 🗑️ (D10).

---

## 3. Datos disponibles por plataforma

| Dato | US100 (MT5) | Binance | Fiabilidad y límites | Uso permitido |
|---|---|---|---|---|
| **Velas intradía** | Investigación: SPY 1m de 2000-01-03 a 2026-04-09 (falta agosto de 2016; se quitan 15 318 duplicados exactos); QQQ 1m SIP de 2024-08-22 a 2026-08-21 (501 sesiones, 100 % de los minutos RTH); CFD Dukascopy US100 15m de 2013-09 a 2023-09 (2 514 sesiones RTH; el archivo tiene exactamente 200 000 filas, quizá un tope de exportación). Operativa: exportar las velas del broker desde la demo | Perpetuos 15m de 2020-09-01 a 2026-09-09, sin velas de relleno ni duplicados. La fuente es un repositorio de terceros cuyo parquet no coincide con el sha256 de su propio manifiesto, y nunca se ha contrastado con data.binance.vision [VERIFICAR] | Las barras de MT5 son de **Bid**: en los cortos hay que sumar el spread [EVIDENCIA, sin probar en un terminal]. El CFD no es el índice (base, horario). Cripto: universo superviviente | Señal y backtest, con los precios **del broker donde se opera** |
| **Volumen** | QQQ: volumen real. CFD: `tick_volume` cuenta cambios de precio, no volumen. Dukascopy: columna sin auditar | Volumen en moneda base. El volumen comprador taker y el número de operaciones no están en los CSV locales | En el CFD no hay volumen real | Señales de volumen en US100: 🔒 |
| **Niveles** (máximo/mínimo previo, pre-market, VWAP) | Se calculan con M1 de RTH | Se calculan | El cálculo es fiable; como señal son 🗑️ | Solo como referencia o diagnóstico |
| **Calendario de sesión** | XNYS con `exchange_calendars` 4.11.1 (`calendar_xnys.csv` en el repo) | El mismo, para la apertura de NY | Fiable, con fallo seguro si caduca | Obligatorio |
| **Calendario macro** | `events_us.csv`: 48 FOMC y 71 IPC (2020-26) | El mismo | 32 de 48 FOMC y 60 de 71 IPC salen de memoria. Contraste con datos: las 45 fechas de FOMC con SPY muestran todas el pico de las 14:00 (≥ 1.5× la mediana; ≥ 2× en el 93 %). Las fechas de 2026 están sin comprobar [VERIFICAR] | Vetos |
| **Datos de las 10:00, discursos de la Fed, resultados** | Sin fuente en el repo | — | — | 🔒 hasta tener un calendario automatizable |
| **Spread y bid/ask** | Sin histórico: se mide en los logs de la demo. El spread del NAS100 se ensancha en la apertura, de 0.7 a 4.2 puntos (≈1.5-1.7 pb) [EVIDENCIA secundaria] | Solo en vivo (`bookTicker`) | Sin histórico, la puerta de spread y la versión del ORB se calibran en la demo | Puertas de coste |
| **Funding** | — | Muestreado a las 00/08/16 UTC (100 % en BTC/ETH; 98.96 % en SOL, así que se pierden los intervalos de 4 h y 1 h); sin verificar contra `/fapi/v1/fundingRate`; el de BNB está excluido (49.8 % de ceros) | Sin verificar | Coste en el backtest; filtro de crowding ⚠️ |
| **OI y long/short ratio** | — | La API solo da los últimos 30 días [EVIDENCIA]. Los archivos diarios `metrics` de data.binance.vision son la única vía para un histórico largo | No hay datos locales | 🔒: grabar hacia delante |
| **Liquidaciones** | — | Solo el websocket `!forceOrder`, que envía la última por símbolo cada 1 000 ms, así que infracuenta las cascadas [EVIDENCIA, no re-verificado] | Sin histórico | 🔒 |
| **Libro de órdenes** | — | No hay | La tasa de llenado maker se simuló con velas de 15 min (§4.2, E3); la selección adversa real se mide en la demo | 🔒 |
| **Sentimiento (Fear & Greed)** | — | Diario y de todo el mercado. Entre el 50 y el 60 % de sus pesos sale del propio precio (volatilidad, momentum y dominancia) [EVIDENCIA] | Colineal con las señales técnicas | Diagnóstico o reductor ⚠️ |
| **Noticias y redes** | Calendario oficial | CryptoPanic, Santiment (el plan gratis excluye los últimos 30 días y da ~1 año de historia), LunarCrush | Sin backtests auditables [EVIDENCIA] | Como mucho, kill-switch de eventos |

**Reglas de datos que no se negocian** (constitución, principio II; `03_metatrader5.md`, R7):
- solo velas cerradas, y entrada en la apertura de la vela siguiente;
- el tiempo interno se guarda en UTC; las sesiones de EE. UU. van en America/New_York y la hora del servidor de MT5
  se convierte de forma explícita;
- si falta alguna vela del rango de apertura, ese día no se opera ese setup;
- los datos de terceros (Yahoo, SIP) solo informan; los niveles del CFD salen del broker.
