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
| Máximo/mínimo del día previo y del pre-market | Re-probados: no se distinguen de niveles placebo (p 0.99-1.00 en SPY; 0.14-0.85 en QQQ) |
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
PBO 1.000 [CÁLCULO]. Las celdas sirven para **reducir** exposición, no para elegir motores.

En la plantilla de combinación, los motores diarios usan dos tipos de día propios: **R0**, todos los días a las
00:05 UTC con la vela diaria cerrada (✅ operativo), y **R1**, BTC por debajo de su SMA200 (REGIME, ⚠️: cerrado
por el panel con 2/5).

Además, el selector (E8 del PLAN) quedó cerrado porque no había dos motores en A o B, y los selectores de régimen
(HMM, Hurst) son 🗑️ (D10).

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

Las piezas se nombran por familia: **D**, detectores de régimen o tipo de día; **E**, setups de entrada; **F**,
filtros de NO entrar; **S**, salidas y gestión de pérdidas; **P**, tamaño de posición; **N**, noticias y sentimiento.

### 4.1 Detectores de régimen y de tipo de día (D)

**D1 · Calendario de sesión y de eventos con fallo seguro** · ✅ (operativo)
- **Lógica:** el bot solo sabe qué día es si su calendario está al día. Si no lo está, no opera.
- **Reglas:**
  - sesiones, medias jornadas y cierres extraordinarios de XNYS con `exchange_calendars`, nunca con horas escritas
    a mano;
  - eventos FOMC (14:00 ET) e IPC (08:30 ET) desde `events_us.csv`;
  - si el calendario no cubre la fecha de hoy y los días siguientes, **no se opera**.
- **Datos y plataforma:** `09_cripto/calendar_xnys.csv` y `events_us.csv`. Ambas plataformas.
- **Sirve en:** todos los días; es la base de todos los tipos de día. **Falla en:** los eventos no programados. En
  SPY 2020-26, el 80 % de los 100 mayores movimientos de 5 minutos cae fuera de las ventanas de FOMC e IPC (85 de los
  100 son de 2022 y de 2025), coherente con el 75 % que daba la investigación original [CÁLCULO, verif. C;
  CÁLCULO†]. Por eso además hace falta el stop en el servidor (S1).
- **Evidencia:** las medias jornadas (1-3 al año) y el cierre extraordinario del 2025-01-09 están confirmados
  [CÁLCULO, verif. A]. Las fechas de FOMC de 2020-26 cuadran con el pico de las 14:00 en SPY; las de 2026 están sin
  comprobar (§3).
- **Costes:** ninguno. **Automatizable:** sí.

**D2 · Gap de apertura medido en ATR** · ✅ en US100 · 🗑️ en cripto
- **Lógica:** en acciones, un gap grande es información de la noche que la subasta incorpora de golpe, y la apertura
  de esos días sigue con inercia. En cripto no hay subasta: el "gap" es precio ya negociado durante 17 horas.
- **Reglas:** gap = (apertura RTH de D − cierre RTH de D−1) / ATR14 diario de D−1. "Con gap" si |gap| ≥ 0.25.
- **Datos:** velas RTH del CFD del broker, no de Yahoo.
- **Sirve en:** días de tendencia tras noticias nocturnas (US100). **Falla en:** días sin gap; en cualquier día en
  cripto.
- **Evidencia en US100** [CÁLCULO, verif. A, `verify_open_setups.py` y `verify_cfd_megacaps.py`]:

  | Serie | Versión del ORB | Con gap | Sin gap | Placebo de filtro | Subperiodos con gap |
  |---|---|---|---|---|---|
  | SPY 2001-26, rango de 5 min | Ruptura | +0.127 R (t 3.00, n 3 045, +3.6 pb) | −0.103 R (t −2.6) | p < 0.001 | +0.107 / +0.092 / +0.202 (t 1.3 / 1.5 / 2.5) |
  | SPY 2001-26, rango de 5 min | Dirección | +0.191 R (t 3.47, n 2 987, +4.1 pb) | −0.055 R | p < 0.001 | +0.204 / +0.193 / +0.175 |
  | CFD US100 2013-23, rango de 15 min | Ruptura | +0.153 R (t 3.37, n 1 234) | −0.024 R (t −0.6) | p 0.0025 | +0.166 / +0.174 / +0.125 (t 2.0 / 2.1 / 1.8) |
  | CFD US100 2013-23, rango de 15 min | Dirección | +0.115 R (t 2.04) | −0.026 R | p 0.042 | +0.212 / +0.082 / +0.069 |
  | QQQ 2024-26, rango de 5 min | Ruptura / dirección | +0.114 / +0.143 R (t ≈ 1, n 257) | +0.039 / +0.314 R | p 0.31 / 0.72 | — |

  - Las cifras del borrador (+0.172 R con t 3.92 en SPY y +0.241 R con t 3.89 en el CFD) no se reproducen y se
    sustituyen por estas. El patrón sí se reproduce.
  - En el CFD, el 5.3 % de los días es ambiguo dentro de la vela de 15 min y se contó con el peor caso.
- **Evidencia en cripto:** el ORB-DIR de NY con gap rinde peor que en días al azar (p de filtro 0.975 en BTC y 0.779 en
  ETH) [CÁLCULO, 09; verif. B].
- **"El gap siempre se llena" es falso.** Relleno en el mismo día según |gap|/ATR [CÁLCULO, verif. A]:

  | \|gap\|/ATR | < 0.1 | 0.1-0.25 | 0.25-0.5 | 0.5-0.75 | 0.75-1 | ≥ 1 |
  |---|---|---|---|---|---|---|
  | SPY 2001-26 | 93 % | 77 % | 52 % | 35 % | 21 % | 14 % |
  | QQQ 2024-26 | 92 % | 72 % | 45 % | 33 % | 24 % | 14 % |

  Que los huecos pequeños se rellenen es lo esperable en un paseo aleatorio: la tabla es descriptiva, no una señal.
- **Costes:** no añade coste y deja ≈49 % de las sesiones, unas 123 operaciones al año [CÁLCULO]. **Automatizable:**
  sí.

**D3 · Inside day (Crabel 1990)** · ⚠️ en US100 y en cripto
- **Lógica:** un día contenido dentro del anterior es una compresión. La ruptura del día siguiente tendería a seguir.
- **Reglas:** máximo de D−1 ≤ máximo de D−2 y mínimo de D−1 ≥ mínimo de D−2 (RTH en US100; vela diaria UTC en
  cripto).
- **Evidencia en US100** [CÁLCULO, verif. A]:
  - SPY: ruptura +0.252 R (t 2.58, n 669) y dirección +0.327 R (t 2.61), frente a −0.02 R y +0.03 R el resto de días;
    subperiodos +0.19 / +0.27 / +0.33 (t 1.1-1.9); neto con 2 pb +0.115 R (t ≤ 1.2); placebo de filtro p 0.004-0.01.
  - CFD US100 (rango de 15 min): +0.160 R (t 1.65) y +0.133 R (t 1.06), con p de filtro 0.13 y 0.22.
  - **Clave:** el inside day **sin gap** da +0.069 R (t 0.47, n 290) en SPY y −0.03 R (n 120) en el CFD. Lo que
    funciona son los inside days que además tienen gap; por sí solo no añade nada.
  - El +0.361 R (t 3.37) del borrador no se reproduce. US500 no se comprobó.
- **Evidencia en cripto:** ORB-DIR de NY +0.546 R en BTC (n 221) y +0.618 R en ETH (n 231), pero no se distingue de un
  subconjunto al azar del mismo tamaño (p de filtro 0.126 y 0.106) [CÁLCULO].
- **Uso:** ninguno en las combinaciones recomendadas. Como sub-filtro del gap sería un ensayo nuevo con ≈25 días al
  año. **Automatizable:** sí.

**D4 · Detector de open drive (US100)** · ⚠️
- **Lógica:** si la primera media hora va en una dirección sin retroceder, es un día de tendencia.
- **Reglas:** de 09:30 a 10:00 no retrocede más de 0.05 ATR, y a las 10:00 está ≥ 0.20 ATR a favor.
- **Evidencia** [CÁLCULO, verif. A]: SPY 2001-26 +0.178 R (t 4.07, n 1 018), con subperiodos +0.271 (t 3.05),
  +0.191 (t 3.02) y +0.046 (t 0.60). Neto con 2 pb, +0.123 R (t 2.8). En días sin gap, que es donde se usaría, +0.104 R
  (t 1.53, n 417) y ≈0 desde 2020. QQQ 2024-26: +0.147 R (t 1.23, n 124), con una frecuencia del 25.5 % y no del 16 %.
- **Automatizable:** sí, pero la entrada de las 10:00 coincide con los datos de las 10:00 (U6, 🔒).

**D5 · Tercil de volatilidad** · ⚠️ como reductor
- **Lógica:** cuando todo se mueve mucho, la apertura informaría menos.
- **Reglas:** x = ATR14/precio de D−1; tercil según los cortes 33 y 67 de x en los 365 días previos.
- **Evidencia (cripto, descriptiva)** [CÁLCULO, 09; verif. B]: ORB-DIR de BTC +0.420 R (t 2.88) en el tercil bajo
  frente a +0.183 R en el alto. Pero los ejemplos se eligieron: en M1 de ETH el tercil alto supera al bajo (19.1 frente
  a 16.6 pb), en ETH DIR y BTC BRK el mejor tercil es el medio, ninguna diferencia es significativa y todo queda fuera
  de Holm. En neto, el tercil alto penaliza menos porque su stop es más ancho. En US100 no se midió [VERIFICAR].
- **Uso:** como mucho, mitad de riesgo en el tercil alto, preregistrado como reductor. **Automatizable:** sí.

**D6 · Tendencia diaria (SMA, Donchian, TSMOM)** · ⚠️
- **Lógica:** en cripto, a horizonte diario y semanal, lo que sube tiende a seguir subiendo.
- **Reglas:**
  - etiqueta simple: alcista si el cierre de D−1 está por encima de su SMA50;
  - motor diario: canales Donchian sobre cierres (n de 5 a 360 días) y TSMOM (cierre por encima de SMA_n, n de 10 a
    200).
- **Evidencia:**
  - A favor [EVIDENCIA]: Liu y Tsyvinski (RFS 2021); Detzel et al. (2021); Zarattini, Pagani y Barbon (SFI RP 25-80,
    2025): cartera rotacional del top 20, Sharpe > 1.5 neto y alfa del 10.8 % anual (publicado por una casa que vende
    research). La "réplica independiente" con CAGR del 16.9 % es una issue de GitHub inaccesible [EVIDENCIA
    secundaria, no comprobable].
  - En contra [EVIDENCIA]: sin reglas técnicas rentables en BTC/ETH 2022-23 tras ajustar por data snooping (Li et al.,
    JAF 2023); sin predictibilidad fuera de muestra en BTC con 14 919 reglas (Hudson y Urquhart 2021).
  - Backtest propio (E5): sin ventaja frente a BTC con volatilidad objetivo.
  - Intradía en cripto: en el ORB no separa días; en M1 los días bajistas dan más, *post hoc* (B5). En US100 no se
    midió [VERIFICAR].
- **Automatizable:** sí.

**D7 · Sesión de cripto: apertura de NY frente a 00:00 UTC** · ✅ (BTC y ETH; SOL 🗑️)
- **Lógica:** el flujo de EE. UU. (ETF, CME, mesas) llega con la apertura de NYSE. La medianoche UTC es solo el
  corte de la vela diaria de Binance.
- **Reglas:** la sesión empieza en la apertura de NYSE según XNYS, y solo en días hábiles.
- **Evidencia:**
  - placebo de hora (B1) [CÁLCULO, reproducido byte a byte por el verif. B];
  - la hora de las 14 UTC tiene ×1.38 (BTC), ×1.30 (ETH) y ×1.23 (SOL) la volatilidad media [CÁLCULO];
  - Kaiko (2024) documenta que el **volumen** y la liquidez se concentran en la apertura y el cierre de EE. UU. tras los
    ETF; Eross, McGroarty, Urquhart y Wolfe (RIBAF 2019) sitúan picos de volatilidad en las aperturas de las bolsas
    [EVIDENCIA].
- **Automatizable:** sí.

**D8 · Funding y crowding** · ⚠️ (con el dato sin verificar, 🔒)
- **Lógica:** cuando muchos están largos con apalancamiento, el funding sube y aumentaría el riesgo de caída brusca.
- **Reglas:** crowding si el percentil de F̄_3d en 365 días es ≥ 95, o si su APR es > 50 %. El intervalo se lee
  por símbolo (`fundingIntervalHours`); nunca se asumen 3 pagos al día.
- **Evidencia:**
  - una carry alta predice caídas (BIS WP 1087) [EVIDENCIA];
  - BitMEX no encuentra poder predictivo sobre las 8 h siguientes [EVIDENCIA];
  - "el funding se queda en el 0.01 % el ~78 % del tiempo" (fuente secundaria) lo contradicen los datos locales, aunque
    estén sin verificar: el de BTC está exactamente en 0.0100 % en el 32.5 % de las liquidaciones, ningún trimestre
    llega al 70 % y el 54 % está por debajo [CÁLCULO, verif. B];
  - tras un funding alto, la hora siguiente **sube** (B9);
  - el overlay FVETO no se llegó a probar: el panel lo cerró (1/5). En BRK4H, el filtro de funding dio p 0.030, que tras
    Holm queda en 0.091 [CÁLCULO].
- **Uso:** veto de largos nuevos o reducción, nunca señal, y solo con el funding verificado. **Automatizable:** sí.

**D9 · Shock de 15 minutos ≥ 4σ** · ⚠️ como filtro
- **Reglas:** retorno de 15 min de al menos 4σ (σ de los 30 días previos, desplazada), separado al menos 4 h del
  anterior del mismo signo. Entrada en la apertura de la vela siguiente.
- **Evidencia** [CÁLCULO, 09; verif. B]: ver B10. Tras una subida extrema hay continuación (hacerle fade pierde), pero
  solo ETH pasa Holm (0.039; BTC 0.068), y se concentra en 2020-21 (BTC −127 y ETH −243 pb, frente a −21 y −22 pb en
  2022-23) e incluye la deriva (+8.6 pb a 24 h). Tras una caída, solo el rebote de SOL a 4 h sobrevive a Holm.
- **Uso:** no hacer fade a una subida extrema y no abrir cortos tras una caída extrema. **Automatizable:** sí.

**D10 · Selectores de régimen (HMM, Hurst, ADX con umbral fijo)** · 🗑️
- **Evidencia:**
  - un HMM con probabilidades suavizadas usa el futuro. La cifra que circula (Sharpe 1.74 frente a 0.78 con
    probabilidades filtradas, en SPY) sale de un repositorio de GitHub, no de un artículo [EVIDENCIA secundaria]; el
    mecanismo es correcto;
  - en BRK4H, quitar el filtro ADX dio mejor resultado [CÁLCULO];
  - no se encontró ningún estudio de cripto fuera de muestra y con costes que muestre que conmutar entre tendencia y
    reversión supera a la tendencia sola. Una ausencia no se puede comprobar del todo.
- **Automatizable:** sí, pero no se usa.

### 4.2 Setups de entrada (E)

**E1 · ORB de US100 solo en días con gap** · ✅ (el mejor candidato del catálogo)
- **Lógica:** el rango de apertura concentra la reacción a la información de la noche. En días con gap grande, la
  ruptura de ese rango tiende a continuar el resto del día.
- **Versiones.** Se preregistra **una**; cada versión extra es un ensayo [CÁLCULO, verif. A y
  `arith_post_verificacion.py`]:

  | Versión | Rango | Entrada | Evidencia | Stop mediano | Coste de equilibrio | Neto con 0.64 pb | Neto con 1.6 pb |
  |---|---|---|---|---|---|---|---|
  | **E1-15R** (C11) | 09:30-09:45 | Órdenes stop en el máximo y en el mínimo; solo el primer disparo | CFD US100 2013-23: +0.153 R (t 3.37) | 43.7 pb | **5.8 pb** | +0.136 R (t 3.0) | +0.111 R (t 2.4) |
  | E1-5R (C2) | 09:30-09:35 | Igual | SPY 2001-26: +0.127 R (t 3.00) | 18.3 pb | 2.1 pb | +0.088 R (t 2.1) | +0.030 R (t 0.7) |
  | E1-5D (C12) | 09:30-09:35 | A mercado a las 09:35, en el color de la primera vela | SPY 2001-26: +0.191 R (t 3.47). En el CFD (15 min): +0.115 R (t 2.04), y decae | 13.5 pb | 2.0 pb | +0.131 R (t 2.4) | +0.041 R (t 0.75) |

- **Reglas comunes:**
  - solo si |gap| ≥ 0.25 ATR (D2). Ni FOMC, ni media jornada, ni festivo;
  - MT5 no tiene OCO nativo: cuando una orden stop se ejecuta, se cancela la otra;
  - stop en el extremo opuesto del rango, en la propia orden (`sl`); sin objetivo; plano a las 15:55 ET; una
    posición de índice al día;
  - sin entradas en los primeros 60 segundos tras la apertura (16:30:00-16:31:00 de servidor); última entrada a las
    15:30 ET;
  - el rango solo se calcula si están todas sus velas M1.
  - El inside day sin gap y el open drive se quitan: no tienen respaldo (D3, D4).
- **Sirve en:** tendencia intradía tras noticias nocturnas. **Falla en:** días sin gap, días de FOMC y rupturas
  falsas en rango.
- **Costes:**
  - El "stop implícito de ≈32 pb" del borrador solo encaja con la versión de ruptura en QQQ 2024-26 (mediana 29.8 pb).
    En SPY 2001-26 los stops son de 13.5-18.3 pb, así que el coste en R es del orden del doble de lo que decía el
    borrador [CÁLCULO, verif. C].
  - Por año: el ORB-15 de ruptura suma ≈19 R de bruto frente a 2.1 R de coste con 0.64 pb y 5.3 R con 1.6 pb. El ORB-5
    de ruptura suma 15.5 R frente a 4.7 R y 11.9 R [CÁLCULO, `arith_post_verificacion.py`].
  - El spread del NAS100 se ensancha en la apertura (≈1.5-1.7 pb de ida y vuelta, fuente débil). Con ese coste, el
    ORB-5 se queda en ≈0 y el ORB-15 conserva +0.11 R. **Se mide el coste real en la demo antes de elegir versión.**
- **Puntuación de decisión:** el 80.5 % del borrador no es reproducible (se perdieron el script y la regla) y ya no se
  usa (§7.4).
- **Automatizable:** sí (`03_metatrader5.md`, R4).

**E2 · Open drive a las 10:00 (US100)** · ⚠️
- **Reglas:** si a las 10:00 se cumple D4 y ese día no hubo ORB, se entra a las 10:00 a favor del movimiento, con
  stop en el extremo de los primeros 30 minutos, sin objetivo y con cierre a las 15:55.
- **Evidencia:** D4. En los días sin gap, que son los únicos en que se usaría, no tiene respaldo (t 1.53; ≈0 desde
  2020).
- **Costes:** su stop mediano es más ancho (38.6 pb en SPY frente a 12.7-17.1 pb del ORB-5; 57.3 pb en QQQ), así que
  el coste en R es 2-3 veces menor [CÁLCULO, verif. A]. Pero entra justo cuando salen los datos de las 10:00, con más
  volatilidad y spread.
- **Automatizable:** sí. No está en ninguna combinación recomendada.

**E3 · ORB de la apertura de NY en BTC y ETH (velas de 15 min)** · ⚠️ (bruto ✅; ruptura con entrada maker 🗑️)
- **Lógica:** la misma idea que E1, aplicada a la llegada del flujo de EE. UU. a cripto.
- **Reglas:**
  - **ORB-DIR**: dirección = color de la vela de 09:30-09:45 ET; entrada en la apertura de la siguiente; stop en el
    extremo opuesto.
  - **ORB-BRK**: stop de compra en el máximo y de venta en el mínimo; solo el primer disparo; stop en el otro lado.
  - En los dos: sin objetivo y cierre al cierre de NYSE (en vivo, 1 vela antes).
- **Evidencia** [CÁLCULO, 09 §4.2, reproducido byte a byte; entrada maker simulada por el verif. B]:

  | Setup | Bruto R [IC95] | p de Holm | Neto mixto (9 pb) si todas las entradas fueran maker | Neto taker (14 pb) [IC95] | Con la orden límite simulada |
  |---|---|---|---|---|---|
  | ORB-DIR BTC | +0.300 [+0.146; +0.461] | 0.018 | +0.043 | −0.101 [−0.252; +0.063] | Límite al cierre del rango: se llena el 97 %; −0.002 R por sesión |
  | ORB-DIR ETH | +0.357 [+0.172; +0.534] | 0.006 | +0.141 | +0.021 [−0.161; +0.194] | Se llena el 98 %; **+0.119 R por sesión** (t 1.3) |
  | ORB-BRK BTC | +0.231 [+0.117; +0.357] | 0.011 | +0.073 | −0.015 [−0.130; +0.108] | Límite en el nivel roto: se llena el 27 %; +0.001 R por sesión |
  | ORB-BRK ETH | +0.248 [+0.137; +0.367] | 0.004 | +0.117 [+0.008; +0.235] | +0.044 [−0.065; +0.162] | Se llena el 27 %; −0.027 R por sesión |

  - **Por qué falla el maker en la ruptura:** la orden límite en el nivel roto solo se llena si el precio vuelve a él,
    y eso pasa sobre todo en las rupturas que fallan (66 % de stops en las llenadas de ETH). Es la selección adversa
    documentada en el BTCUSDT de Binance: 232 897 órdenes maker con correlación negativa entre la probabilidad de
    llenado y el retorno posterior (Albers, Cucuringu, Howison y Shestopaloff, arXiv 2502.18625) [EVIDENCIA]. En la
    versión de dirección, las órdenes que no se llenan (2-3 %) son las mejores (+1.4 y +2.0 R de media).
  - **Depende de la cola:** la operación mediana pierde −1 R; el 5 % mejor de las operaciones aporta el 163-186 % del
    total; sin el 1 % mejor (unas 15 operaciones), la media cae a +0.095-0.133 R. Sí sobrevive a la winsorización 1-99
    (t 3.3-3.8).
  - **El edge está en los primeros 15 minutos:** con una vela de retraso, el ORB-DIR de BTC da −0.165 R neto taker
    (t −2.05) y el de ETH −0.005 R mixto.
  - **Se debilita:** mismo signo en 2020-21, 2022-23 y 2024-26, pero por año: BTC BRK 2025 +0.075 R (t 0.65), BTC DIR
    2025 +0.165 R (t 0.85), ETH BRK 2024 +0.084 R (t 0.65). En 2024-26 el ORB-DIR de BTC baja a +0.197 R (t 1.84) y a
    −0.139 R neto taker. Placebo de dirección: p 0.0065 (BTC) y 0.002 (ETH).
  - SOL: dirección +0.078 R (t 1.08), placebo de dirección p 0.650 (🗑️); ruptura +0.139 R bruto (Holm 0.871).
- **Costes** [CÁLCULO, 09 y verif. C]:
  - stop mediano: BTC 47 pb (DIR) y 65 pb (BRK); ETH 56 y 81 pb. Al stop mediano el coste es de 0.049-0.085 R con
    maker y de 0.17-0.30 R con taker; **de media por operación**, de 0.058-0.115 R y de 0.20-0.40 R;
  - en un año, el ORB-DIR de BTC suma 75.5 R de bruto frente a 101.0 R de coste taker y 64.8 R mixto. El escenario
    "maker" (28.5 R) es inalcanzable, porque los stops y las salidas por tiempo son órdenes a mercado;
  - la puerta F1 (coste/R ≤ 0.10) con coste mixto solo deja pasar el 16-43 % de las sesiones, y son las de stop más
    ancho, cuyo bruto es ≈0. **F1 elimina justo las sesiones con edge.**
- **Apalancamiento:** con riesgo de 0.20-0.25 % y sin tope, el nocional pasa de 1x en el 12-20 % de las sesiones de
  BTC DIR (máximo 8-10x) y en el 8-14 % de las de ETH DIR [CÁLCULO, verif. C]. Hace falta el tope P3.
- **Automatizable:** sí: límite post-only (GTX) con caducidad de 1 vela y stop `STOP_MARKET` con `reduceOnly` por
  `POST /fapi/v1/algoOrder`.

**E4 · M1: momentum de la primera hora de EE. UU. (cripto)** · ✅ el bruto en ETH · ⚠️ la versión con stop · ⚠️ BTC
- **Reglas:** el signo del retorno de la primera hora de la sesión de NY (09:30-10:30 ET) fija la posición desde las
  10:30 hasta el cierre de NYSE (en vivo, 1 vela antes). En la investigación, sin stop.
- **Evidencia** [CÁLCULO, 09 §4.4; verif. B]:
  - **ETH:** +21.8 pb [+10.6; +33.0], Holm 0.013, permutación p 0.000, placebo de hora en el percentil 100, positivo
    todos los años. Robusto: con una vela de retraso, +20.2 pb (t 3.59); saliendo una vela antes, +20.5; winsorizado,
    +22.3 (t 4.06); sin el 1 % mejor, +13.3 (t 2.46); mediana +6.2 pb. Neto (funding incluido): maker +17.8, mixto
    +12.8 [+1.6; +24.0] y taker +7.8 [−3.4; +19.0]. Mixto con una vela de retraso: +11.2 [+0.5; +22.1].
  - **BTC:** +12.0 pb (Holm 0.726). Frágil: sin el 1 % mejor, +4.8 (t 1.11); en 2025, 0.0; mixto +3.0 (t 0.63).
  - Shen, Urquhart y Wang (Financial Review 2022): la primera media hora predice la última, sobre todo en caídas
    [EVIDENCIA]. Ellos definen el día por volumen, y su análogo a las 00:00 UTC aquí no da nada: la coincidencia es
    cualitativa.
- **Advertencia:** se probó **sin stop**. La constitución exige un stop protector en el exchange desde la entrada.
  Parte del edge vive en la cola (sin el 1 % mejor, de 21.8 a 13.3 pb), así que un stop puede cambiar el resultado.
  La versión operable, con stop de catástrofe, es otra estrategia y necesita su propia prueba (C13).
- **Costes:** stop implícito ancho, así que el coste en R es pequeño. El neto mixto es una cota optimista por la misma
  selección adversa que en E3.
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
- **Evidencia** [CÁLCULO, FINAL_REPORT; verif. B]:
  - Sharpe OOS de T3 en spot: 0.411 [−0.876; 1.673]; MaxDD 18.22 %, frente al 66.93 % del B&H de BTC (Sharpe 0.440);
    DSR 0.372 con N = 21 (con N = 13, la familia TREND tenía 0.581).
  - Decae: Sharpe 0.981 en los folds 0-7 (2022-23) y −0.054 en los folds 8-16 (2024-2026Q1).
  - Familia TREND por año (spot): 2022 −8.03 %, 2023 +26.85 %, 2024 +12.51 %, 2025 −8.69 %, 2026 (hasta el 03-09)
    −3.03 %.
  - **El drawdown menor no prueba la tendencia.** En la misma ventana OOS, BTC largo con volatilidad objetivo del 15 %
    (σ de 90 días, causal, sin costes) da MaxDD 23.5 % y Sharpe 0.521, más que T3; BTC con un 28.7 % fijo da MaxDD
    24.8 %. Unos 43 de los 49 puntos de reducción del drawdown se deben a la menor exposición, no a la señal.
- **Sirve en:** tendencias de semanas. **Falla en:** mercados laterales (2025-26).
- **Costes:** bajos por ser diario. Con costes ×2, el Sharpe de la familia TREND en spot queda en 0.329; esa familia
  eligió T1 en 17 de 17 folds, así que la cifra no es de T3 [CÁLCULO].
- **Capital:** con 10 monedas y una volatilidad objetivo del 15 %, el peso medio ronda el 3 % por moneda, así que un
  paso de 0.25 es ≈0.75 % del capital: hacen falta unos 650 USD para que supere el mínimo de 5 USD [CÁLCULO
  aproximado, verif. B; el mínimo de 5 USD está sin verificar].
- **Automatizable:** sí (ya existe `apps/live/portfolio_executor.py --engine T3`).

**E6 · Ruptura de 4 horas con régimen diario (BRK4H)** · ⚠️ no aguanta costes ×2
- **Reglas:**
  - largo si el cierre de 4 h supera el máximo de las n barras previas, con el cierre diario por encima de la SMA100
    y ADX ≥ 20;
  - stop de 2.5·ATR14 de 4 h y trailing chandelier de 3·ATR14;
  - riesgo del 0.5 % por operación en BTC/ETH.
- **Evidencia** [CÁLCULO, FINAL_REPORT]: spot Sharpe 0.368, que con costes ×2 pasa a −0.061; perp 0.206, que pasa a
  −0.129; DSR por debajo de T3; con el stop al peor precio de la barra, salta el kill-switch en 2 de 5 configuraciones
  en spot y en 5 de 5 en perp.
- **Automatizable:** sí. No se usa salvo en un ciclo nuevo.

**E7 · Carry delta-neutral condicional** · 🔒 hasta verificar el funding (no es day trading)
- **Reglas:** comprar spot y vender el perpetuo por el mismo nocional cuando la APR de F̄_3d supera un umbral;
  salir si baja de otro umbral o si el basis cae por debajo de −0.2 %.
- **Evidencia:**
  - familia K1-K3: Sharpe 0.145, PBO 1.000; con el funding ×0.5 el Sharpe pasa a −0.274 [CÁLCULO];
  - una carry alta predice caídas (BIS WP 1087) [EVIDENCIA]. El survey según el cual el Sharpe del carry fue negativo
    en 2025 (Borri et al., arXiv 2510.14435) no se verificó [EVIDENCIA secundaria];
  - ida y vuelta de 0.30 % con taker en las cuatro patas (0.24 % con maker): con un funding de 0.03 % al día hacen
    falta 10 días solo para cubrir el coste [CÁLCULO, `04_futuros.md`].
- **Automatizable:** sí. Hoy no está implementado en el executor.

**E8 · Rebote tras un shock bajista** · ⚠️ no operable hoy
- **Evidencia** [CÁLCULO, 09 §4.7; verif. B]: a 4 h, BTC +19.1 pb y ETH +5.1 pb, no significativos. SOL +86.1 pb, que
  **sobrevive a Holm (0.023)**: +51 pb en 2024-26 (t 2.2), +18 pb en 2022-23 (t 0.42) y −116 pb a 24 h en 2022-23.
  Se concentra en 2020-21 y tiene sesgo de supervivencia: SOL estuvo a punto de desaparecer en 2022.
- **Uso:** hipótesis aparte para SOL, con datos posteriores a 2026-09.

**E9 · Pullback de 1 hora a favor de la tendencia diaria** · ⚠️ sin probar
- **Reglas** (PLAN §2.8): cuando la señal diaria sube, se espera hasta 24 h a que RSI2 de 1 h baje de 10 o a que el
  precio caiga 0.5·ATR14 diario; si no ocurre, se entra a mercado.
- **Evidencia:** combina el momentum diario y una reversión de 1-4 h que documenta De Nicola (Ledger 2021, según
  `02_mean_reversion.md`; el PDF no se leyó) [EVIDENCIA]. Choca con 09: tras subidas extremas hay continuación a 24 h,
  y tras caídas el rebote de 1 h no es significativo en BTC/ETH. El panel la cerró (0/5).

**E10 · ORB-5 en CFD de acciones megacap** · 🗑️ para operar; solo en modo sombra
- **Evidencia** [CÁLCULO, verif. A, `verify_cfd_megacaps.py`; 2024-26, coste de CFD de acción de 8 pb de ida y
  vuelta]:
  - ninguna de las 9 acciones es significativamente positiva en neto (la mejor, TSLA en ruptura, +0.110 R con t 1.6);
    AAPL es significativamente negativa (t −3.5 y −4.2);
  - cartera equiponderada neta: −0.058 R al día (t −2.11) en ruptura y −0.099 R (t −2.86) en dirección;
  - el universo se eligió con la lista de hoy, un sesgo de supervivencia a favor, y aun así no hay edge.
- **Uso:** registrar señales (NVDA, AAPL, MSFT, GOOGL, AMZN, AVGO, TSLA, META, AMD) sin enviar órdenes, si se quiere.
  ESMA limita el apalancamiento minorista en acciones a 5:1 [EVIDENCIA].

### 4.3 Filtros de NO entrar (F)

Cada filtro tapa un riesgo concreto. Son reglas deterministas en código, no avisos, y quedan en el journal con su
motivo.

| ID | No entrar si… | Riesgo que cubre | Evidencia | Plataforma | Nivel |
|---|---|---|---|---|---|
| F1 | **coste estimado / R > 0.10** | Operar donde el coste se come el edge | US100: con el stop del ORB-15 (≈44 pb), el coste es de 0.01-0.04 R y casi siempre pasa. En QQQ con 1.6 pb no pasa el 7 % de los días (ruptura) ni el 29 % (dirección). Cripto: con coste mixto solo pasa el 16-43 % de las sesiones, las de stop más ancho y bruto ≈0, así que **elimina las sesiones con edge** [CÁLCULO, verif. C]. Stop mínimo para pasar: 90 pb mixto, 140 taker, 190-240 spot | Ambas | ✅ US100 · ⚠️ cripto (no usar en el ORB) |
| F2 | **spread > 2 × la mediana de ese minuto**, o ida y vuelta de US100 > 1.5 pb | Spread de apertura o de noticias | Decisión del panel de 5 perspectivas, no un cálculo. El umbral se calibra con los logs de la demo [OPINIÓN] | MT5 | ✅ operativo |
| F3 | **calendario caducado** | Operar a ciegas en un festivo o en un evento | D1 | Ambas | ✅ |
| F4 | **día de FOMC: no se abre el setup de apertura en todo el día** | La vela del dato y una apertura que ya pierde antes | US100: plano a las 13:55, el ORB de los días de FOMC aún pierde (−0.53 R en dirección y −0.34 R en ruptura, n 45). Cripto: vela ×3.73; el veto es de riesgo [CÁLCULO, verif. B y C] | Ambas | ✅ (muestra pequeña: se preregistra) |
| F5 | **IPC: no operar la apertura** (cripto) | Vela del dato ×2.89 | Prudencia: M1 da −23/−43 pb (t −0.9/−1.4), pero el ORB no empeora [CÁLCULO, verif. B] | Binance | ✅ por riesgo, no por edge |
| F6 | **ventana del dato de las 10:00 o de un discurso de la Fed** | Pico corto de volatilidad | ×1.57 y ×2 [CÁLCULO†]; no hay un calendario automatizable | MT5 | 🔒 |
| F7 | **día de resultados de la acción** | Gap de resultados | No hay fuente de resultados en el repo | MT5 (acciones) | 🔒 |
| F8 | **volatilidad no programada, halt, incidencia del exchange o spread anómalo** | Colas que el calendario no ve | Del 75 al 80 % de los mayores movimientos de 5 min no estaba programado [CÁLCULO, verif. C] | Ambas | ✅ operativo |
| F9 | **tercil alto de volatilidad** (cripto): mitad de riesgo o no operar | Colas | D5: sin diferencias significativas entre terciles | Binance | ⚠️ |
| F10 | **US100 sin gap: no hay ORB** | Día sin edge | Sin gap: −0.103 R (t −2.6) en SPY (ruptura) y −0.024 R en el CFD [CÁLCULO, verif. A] | MT5 | ✅ |
| F11 | **fin de semana o festivo de NYSE** (cripto): no hacer day trading | No hay apertura de NY | B8 | Binance | ✅ |
| F12 | **funding extremo en contra justo antes de una liquidación** | Coste conocido de antemano | [OPINIÓN] | Perpetuos | ⚠️ |
| F13 | **en contra de la continuación tras un shock ≥ 4σ**, o fade a una subida extrema | Continuación tras subidas extremas | D9 | Binance | ⚠️ |
| F14 | **datos incompletos o viejos**: rango con velas que faltan, tick de más de 5 s, reconciliación pendiente | Señal falsa u orden duplicada | `03_metatrader5.md` R2 y R7 | Ambas | ✅ operativo |
| F15 | **tamaño por debajo del mínimo** (`volume_min`, `MIN_NOTIONAL`): nunca se redondea hacia arriba | Riesgo mayor del previsto | `03_metatrader5.md` R6. En ETH con 100 USD y 0.25 % de riesgo, un stop > 125 pb deja el nocional por debajo de 20 USDT [CÁLCULO, verif. C] | Ambas | ✅ |
| F16 | **kill-switch activo**: −2 % en el día, drawdown ≥ 20 %, ya hay posición o se llegó al máximo de operaciones | Racha de pérdidas, bug | Constitución III; decisión del usuario | Ambas | ✅ |

**Costes:** los filtros no añaden coste; solo reducen el número de operaciones.

### 4.4 Salidas y gestión de pérdidas (S)

**Cómo se reparte el trabajo.** "Cortar pérdidas" lo hace el stop en el servidor (S1-S2). "Dejar correr" lo hace no
poner techo a las ganancias: sin objetivo fijo, con salida por tiempo en intradía (S3) y con trailing en los motores
de varios días (S4). La evidencia:
- Bajo un paseo aleatorio, un stop **siempre reduce** el retorno esperado; solo añade valor si hay momentum, es decir,
  autocorrelación positiva (Kaminski y Lo, Journal of Financial Markets 2014) [EVIDENCIA]. Los stops encajan con la
  tendencia y no con la reversión.
- En el ORB, el edge vive en la cola: la operación mediana pierde −1 R, con una asimetría de 3 a 6. El 5 % mejor de
  las operaciones aporta el 163-186 % del bruto, y sin ese 5 % la media es de −0.17 a −0.27 R [CÁLCULO, verif. C].
  Cualquier techo a las ganancias corta justo lo que paga.

| ID | Pieza | Regla | Evidencia | Nivel |
|---|---|---|---|---|
| S1 | **Stop en el servidor o exchange desde la entrada** | MT5: `sl` en la propia orden. Futuros USDT-M: `STOP_MARKET` con `reduceOnly` por `POST /fapi/v1/algoOrder` (desde ~2025-12; por `/fapi/v1/order` devuelve −4120), con `workingType=MARK_PRICE` en los motores diarios. Spot: `STOP_LOSS`, tras confirmar en `exchangeInfo` que el símbolo lo admite. Si no se puede colocar, se cierra la posición | Constitución, principio III; documentación de Binance [EVIDENCIA]. El código y el PLAN ya usan `algoOrder` | ✅ obligatorio |
| S2 | **Stop en el extremo opuesto del rango** | Define R en los ORB | Stop mediano: US100 ORB-15 43.7 pb; SPY ORB-5 13.5-18.3 pb; QQQ ORB-5 23.4-29.8 pb; BTC 47 pb (DIR) y 65 pb (BRK); ETH 56 y 81 pb [CÁLCULO] | ✅ parte del setup |
| S3 | **Sin objetivo + salida por tiempo** | US100: plano a las 15:55 ET. Cripto: 1 vela antes del cierre de NYSE | Zarattini y Aziz (SSRN 4416622) usan 10R o el cierre [EVIDENCIA]. Salir antes baja el bruto en los 4 ORB de cripto: BTC DIR +0.089 R a 1 h, +0.146 a 2 h, +0.243 a 4 h y +0.300 al cierre. Salir 1 vela antes cuesta 0.001-0.011 R [CÁLCULO, verif. C] | ✅ |
| S4 | **Trailing** | Diario: Donchian, con el stop en el punto medio del canal (Zarattini 2025). 4 h: chandelier de 3·ATR | Fuentes: `01_trend_momentum.md` y PLAN [EVIDENCIA]. En intradía no se ha probado | ✅ en diario · ⚠️ en intradía |
| S5 | **Breakeven** (subir el stop a la entrada) | Al tocar +1R | Baja el bruto en los 4 ORB de cripto (BTC DIR de +0.300 a +0.257 R; ETH BRK de +0.248 a +0.207 R) y sube las salidas por stop 10-12 puntos (de 72 a 82 % en DIR) [CÁLCULO, verif. C] | ⚠️ desaconsejado |
| S6 | **Objetivo fijo** | — | Baja el bruto, y más cuanto más cerca: BTC DIR +0.300 R sin objetivo; +0.244 con 10R, +0.159 con 5R, +0.085 con 3R, +0.055 con 2R y −0.014 con 1R. ETH BRK: de +0.248 a +0.127 con 3R. Con 3R y taker, neto de −0.08 a −0.32 R. Un objetivo de 10R casi no cambia nada: se toca en el 2-4 % de las operaciones [CÁLCULO, verif. C] | 🗑️ en setups de apertura |
| S7 | **Kill-switch diario** | −2 %: no más entradas; −5 %: cerrar todo y bloquear el día | Decisión del usuario (2026-10-15). Con una operación al día a 0.20 % solo salta en una catástrofe. Sin tope de apalancamiento, la peor operación neta taker de BTC DIR fue de −6.6 R (stop de ≈2 pb): un 1.6 % del capital con 0.25 % de riesgo [CÁLCULO, verif. C] | ✅ |
| S8 | **Kill-switch por drawdown** | 10 %: mitad de riesgo; 20 %: parada y revisión humana | Decisión del usuario | ✅ |
| S9 | **Stop de catástrofe diario** | Largos: max(stop previo, cierre − 3·ATR14), una vez al día tras el cierre | PLAN §2.0 | ✅ |
| S10 | **Cierre forzado** | Medias jornadas: no se opera el setup de apertura. Plano antes de swaps y del gap nocturno | `03_metatrader5.md` §10 | ✅ |
| S11 | **Nunca promediar a la baja ni piramidar** | Una posición por instrumento | PLAN §7 | ✅ |

**Coste de las salidas.** Toda salida por stop o por tiempo es una orden a mercado (taker). En un ORB el "maker
puro" no existe: los netos maker son inalcanzables, no solo optimistas. En futuros, el escenario realista es el mixto
(9 pb: entrada maker, salida taker), y solo cuando la entrada se llena. En US100 el coste es el spread, que se paga
al entrar y al salir. **Automatizables:** todas; el stop va en la propia orden o se coloca justo después del fill.

### 4.5 Tamaño de posición (P)

| ID | Pieza | Regla | Evidencia | Nivel |
|---|---|---|---|---|
| P1 | **Riesgo fijo por operación** | cantidad = riesgo × capital / pérdida por unidad al precio del stop. MT5: contrastar con `order_calc_profit`. US100: 0.20 % (tope 0.25 %). Cripto intradía: ≤ 0.10 %, por P4 [OPINIÓN] | El nocional es riesgo/stop y cambia cada día. Al stop mediano: BTC 0.43-0.53× el capital; US100 (QQQ 2024-26, 0.20 %) 0.67× en ruptura y 0.85× en dirección. Pero pasa de 1x en el 18-35 % de los días de US100 en ruptura y en el 41-55 % en dirección, y en el 12-20 % de las sesiones de BTC DIR, con máximos de 8-10x [CÁLCULO, verif. C]. "No hace falta apalancamiento" era falso | ✅ siempre con P3 y P4 |
| P2 | **Volatilidad objetivo** | Motores diarios: volatilidad de cartera del 15 % con σ de 90 días | Reduce las colas en todas las clases de activo y mejora el Sharpe solo en activos de riesgo (Harvey et al., JPM 2018). En 103 estrategias, la versión gestionada no supera a la original fuera de muestra (Cederburg, O'Doherty, Wang y Yan, JFE 2020) [EVIDENCIA]. Es control de riesgo, no alfa | ✅ |
| P3 | **Techos de apalancamiento y exposición** | Nocional/capital ≤ 3x en margen aislado (techo de la cuenta). El código de cripto aplica 1.5x en BTC/ETH y 1.0x en altcoins (`config/risk_limits.yml`). Por moneda: 35 % BTC/ETH y 20 % altcoins; altcoins ≤ 60 % en total. Techo absoluto de lotes y nocional en MT5. Si el tamaño pedido lo supera, se recorta | Decisión del usuario; PLAN §7. El margen del broker no frena: ESMA permite 1:20 en índices principales, Nasdaq-100 incluido (1:10 en los demás) [EVIDENCIA]. Ojo: en cripto el recorte cae justo en los días de rango estrecho, donde está el edge | ✅ |
| P4 | **Kelly solo como techo** | Riesgo ≤ ¼ de Kelly calculado sobre la mitad del edge neto | US100 ORB-15 (neto con 0.64 pb): 0.67 % a la media y 0.23 % en el límite inferior del IC, así que 0.20 % cabe. ORB-5 de ruptura: 0.20 % y 0.01 % [CÁLCULO, `arith_post_verificacion.py`]. Cripto, neto mixto: BTC DIR 0.05 %, ETH DIR 0.14 %, BTC BRK 0.17 %, ETH BRK 0.26 %; negativo con taker en 3 de 4, y en el límite inferior del IC en casi todos [CÁLCULO, verif. C] | ✅ como techo |
| P5 | **Mínimos del exchange o broker** | Si la cantidad es menor que el mínimo, no se opera | Perpetuos: 100 USDT en BTCUSDT y 20 USDT en ETHUSDT desde el anuncio de Binance del 2023-11-02. Pueden cambiar sin aviso: se leen en `/fapi/v1/exchangeInfo` [EVIDENCIA]. Spot ~5 USD: solo hay un ejemplo de Binance Academy [VERIFICAR] | ✅ |
| P6 | **Reducción por drawdown o régimen** | Mitad de riesgo con drawdown ≥ 10 %; en cripto, también en el tercil alto de volatilidad | S8 (✅) y D5 (⚠️) | ✅ / ⚠️ |
| P7 | **Presupuesto de riesgo conjunto en la apertura** | US100 y BTC/ETH se tratan como una sola apuesta: riesgo total en la apertura ≤ 0.5 % del capital consolidado | Medido con QQQ como proxy (2024-08 a 2026-08, ~500 días): retorno de 09:45 al cierre con Spearman 0.45 [0.37; 0.52] frente a BTC y 0.46 [0.39; 0.53] frente a ETH; entre los R de los ORB, 0.08-0.15; P(pierden los dos) 0.50-0.55 frente a 0.48-0.53 si fueran independientes [CÁLCULO, verif. C]. Conservador pero defendible | ✅ |

**Automatizables:** todas, y **solo** en código: ningún agente calcula el tamaño (constitución, principio III).

### 4.6 Noticias y sentimiento (N): solo veto o reductor

| ID | Pieza | Uso | Evidencia | Nivel |
|---|---|---|---|---|
| N1 | **Calendario macro** (FOMC, IPC) | Veto | F4 y F5. Las fechas de FOMC 2020-26 cuadran con el pico de las 14:00 en SPY; las de 2026 están sin comprobar | ✅ |
| N2 | **Discursos de la Fed y datos de las 10:00** | Ventana sin entradas | ×2 y ×1.57 [CÁLCULO†]; no hay fuente de calendario automatizable | 🔒 |
| N3 | **Resultados empresariales** | Bloqueo en acciones | No hay fuente en el repo | 🔒 |
| N4 | **Dirección de la sorpresa macro** | No se usa | Correlación entre la sorpresa de empleo y el gap de +0.51 (2015-19) y −0.37 (2022-23), y ≈0 con el movimiento de apertura a cierre [CÁLCULO†: necesita datos de consenso que no están en el repo]. BTC solo reacciona al IPC, con una muestra pequeña (Benigno y Rosa 2023, NY Fed SR 1052) [EVIDENCIA] | 🗑️ como señal |
| N5 | **Funding o basis extremo** | Veto o reducción de largos nuevos | D8 | ⚠️ / 🔒 |
| N6 | **Fear & Greed > 80** | Multiplicador de 0.5 a 0.75 en largos nuevos | Entre el 50 y el 60 % de sus pesos sale del precio de BTC; el multiplicador no se ha probado [EVIDENCIA] | ⚠️ |
| N7 | **Fear & Greed < 20 como compra** | No se usa | Un análisis del 3 de julio de 2026 dice que "comprar el miedo" rinde peor que comprar al azar; su método no está verificado [EVIDENCIA secundaria] | 🗑️ |
| N8 | **Noticia de evento** (hack, delisting, regulador) | Kill-switch de evento | Sin backtest auditable [OPINIÓN] | ⚠️ / 🔒 |
| N9 | **Sentimiento social como señal** | No se usa | Literatura contradictoria; parte de la causalidad va del precio al sentimiento; el plan gratis de Santiment excluye los últimos 30 días [EVIDENCIA] | 🗑️ |
| N10 | **Long/short ratio** | Solo grabar | No hay estudios independientes y la API solo da los últimos 30 días [EVIDENCIA] | 🔒 |
| N11 | **Open interest** | Contexto; grabar | En 7 cascadas de BTCUSDT, ninguna métrica de precio, apalancamiento o flujo avisó (Garcia Seuma, arXiv 2607.27070, preprint de julio de 2026) [EVIDENCIA] | 🔒 |

### 4.7 Lo que no se usa: basura (🗑️) y no comprobable (🔒)

Cada línea tiene una cifra o una ausencia de evidencia documentada detrás. No se vuelve a probar sin una razón nueva.

| Idea popular | Qué pasó al medirla | Fuente | Nivel |
|---|---|---|---|
| Máximo/mínimo del día previo y del pre-market como soporte o resistencia | Fade del primer toque tras las 09:35 frente a 300 conjuntos de niveles placebo: p(placebo ≥ real) = 1.00 y 0.99 en SPY, y 0.14 y 0.85 en QQQ. Si acaso, en SPY los niveles se rompen algo más que al azar (≈1 pb a 30 min) | verif. A [CÁLCULO] | 🗑️ |
| Pivotes clásicos, Camarilla, fade de bandas de VWAP | No se distinguían de niveles al azar (p 0.10-0.84) en la investigación original; no se re-probaron | RESUMEN §2 [CÁLCULO†] | 🗑️ |
| "First-candle rule" (el color de la primera vela marca el día) | Acierta el signo del resto del día el 52.1 % en SPY (n 6 114) y el 57.3 % en QQQ (n 499). Como operación: +0.065 R bruto (t 1.74), −0.047 R con 0.01 USD por acción y lado, +0.002 R con 0.64 pb de CFD. No es puro ruido, pero solo sirve con el gap (E1) | verif. A [CÁLCULO] | 🗑️ como disparador |
| "Los gaps siempre se llenan" | Con \|gap\| ≥ 1 ATR solo se llena el 14 % el mismo día | D2 [CÁLCULO] | 🗑️ |
| Inside day sin gap como contexto (US100) | +0.069 R (t 0.47) en SPY y −0.03 R en el CFD | D3 [CÁLCULO] | 🗑️ |
| ORB-5 por acción individual | Ninguna de 9 es significativamente positiva en neto; cartera −0.058 R al día (t −2.11) | E10 [CÁLCULO] | 🗑️ |
| ORB de las 00:00 UTC en cripto | Percentil 3-10 entre horas; neto taker de −0.43 a −0.94 R. Entre semana el bruto es ≈0: la pérdida viene del fin de semana y de stops estrechos (26-48 pb) frente al coste | 09 §4.2; verif. B [CÁLCULO] | 🗑️ |
| Filtro "gap ≥ 0.25 ATR" en cripto | Peor que días al azar (p de filtro 0.78-0.98) | 09 §4.3 [CÁLCULO] | 🗑️ |
| ORB de ruptura en cripto con entrada maker | La orden límite se llena en el 27 % de las sesiones; ETH −0.027 R por sesión | E3; verif. B [CÁLCULO] | 🗑️ |
| Objetivo fijo de 1-5R en setups de apertura | Corta la cola que paga (S6) | verif. C [CÁLCULO] | 🗑️ |
| Momentum de la última media hora (Gao) y de la primera media hora UTC (Shen) en cripto | ±1 pb bruto, nada significativo. La versión de Shen es un análogo: ellos definen el día por volumen | 09 §4.4 [CÁLCULO] | 🗑️ |
| Operar las ventanas de liquidación del funding | Bruto de −0.4 a +6.9 pb; neto taker de −7 a −14 pb; nada sobrevive a Holm | 09 §4.5 [CÁLCULO] | 🗑️ |
| "El hueco del CME se rellena", y hacerle fade | Los huecos pequeños se rellenan igual que un placebo; los grandes, más, pero después de extenderse. El fade pierde −0.269 R en BTC (Holm 0.043) | 09 §4.6; verif. B [CÁLCULO] | 🗑️ |
| Estacionalidad por horas, "dump de las 10:00", efecto lunes | Ninguna hora sobrevive a Holm (p mínimo 0.33 en BTC, 0.23 en ETH); los signos cambian entre subperiodos; lunes con t ≤ 1.07 | 09 §4.1 [CÁLCULO] | 🗑️ |
| Fade de subidas extremas | Continuación de −53 a −78 pb a 24 h (solo ETH pasa Holm) | D9 [CÁLCULO] | 🗑️ |
| Cualquier day trading en spot de Binance | 15-20 pb de comisión de ida y vuelta (19-24 pb con slippage) frente a stops de 47-81 pb: 0.23-0.51 R de coste. Lo más cercano a 0, ETH BRK con BNB (≈−0.03 R). Además, en spot no hay cortos | 09 §5; verif. B [CÁLCULO] | 🗑️ |
| SOL en la apertura de NY (dirección) | +0.078 R (t 1.08); placebo de dirección p 0.65 | 09 §4.2 [CÁLCULO] | 🗑️ (otras altcoins: 🔒, no probadas) |
| Patrones de velas con nombre como disparador | 68 patrones en las 23 criptos principales, con datos diarios: "of little use" (Ho, Chan, Pan y Li, IEEE BigData 2021; en la versión de autor, el Harami sale algo útil) | `03_velas_chart.md` [EVIDENCIA] | 🗑️ |
| Supertrend, MACD y ADX "porque sí" | Sin estudios con costes; el único preprint (MACD+ADX) no usa costes ni stops | `01_trend_momentum.md` [EVIDENCIA de ausencia] | 🗑️ |
| Estructura HH/HL, "smart money concepts", order blocks | Ningún estudio; redundante con Donchian y con riesgo de mirar el futuro | `03_velas_chart.md` [EVIDENCIA de ausencia] | 🗑️ |
| OBV, VWAP y volume profile como señal | Ningún estudio con test estadístico en cripto | `03_velas_chart.md` [EVIDENCIA de ausencia] | 🗑️ |
| Números redondos como señal | Más del 10 % de los precios de BTC acaban en .00, sin retornos anómalos después (Urquhart, Economics Letters 2017) | `03_velas_chart.md` [EVIDENCIA] | 🗑️ (sí sirven para no poner el stop en ellos) |
| Bollinger/RSI en velas de 1 minuto | El coste de ida y vuelta es del orden del movimiento esperado | `02_mean_reversion.md` [OPINIÓN fundada] | 🗑️ |
| Ranking de monedas por funding a 8 h | IC ≈ 0 y Sharpe neto negativo según SSRN 6701738, que no apareció en dos búsquedas [VERIFICAR] | `04_futuros.md` | 🗑️ |
| Selectores HMM, Hurst o ADX | D10 | — | 🗑️ |
| Dirección de la sorpresa macro; Fear & Greed < 20 como compra; sentimiento social | N4, N7 y N9 | — | 🗑️ |
| Comprar y mantener BTC o ETH con todo el capital, bajo el kill-switch | BTC cae ≥ 5 % unos 14.6 días al año (ETH, 27); su peor día fue −15.4 %; todas las ventanas de 1 año rompen el 20 % de drawdown (mediana de 72 días en BTC y 52 en ETH). Solo cabe con ≤ 26 % del capital en BTC o ≤ 18 % en ETH | verif. C [CÁLCULO] | 🗑️ tal cual |
| Pairs trading cointegrado | Retorno neto negativo tras costes (Pindza y Mba 2026); muy sensible a costes (Fil y Kristoufek 2020) | `02_mean_reversion.md` [EVIDENCIA, no re-verificada] | ⚠️ (fuera del alcance de este bot) |
| Rebote tras una cascada de liquidaciones | Sin datos de liquidaciones y sin estudio revisado por pares del retorno posterior | `04_futuros.md` | 🔒 |

---

## 5. Matrices

### 5.1 Pieza × movimiento de mercado

Leyenda: ✔✔ es donde gana; ✔ ayuda; ≈ neutral; ✖ falla o pierde; · no aplica. [OPINIÓN sobre la mecánica, con las
cifras de las fichas.]

| Pieza | Tendencia intradía | Rango o rotación | Ruptura fallida | Shock o evento | Tendencia de varios días | Lateral de varios días | Calma |
|---|---|---|---|---|---|---|---|
| E1 ORB de US100 con gap | ✔✔ | ✖ | ✖ (sale por stop) | ✖ (veto F4) | ✔ (el gap suele venir de ahí) | ≈ | · (sin gap no opera) |
| E3 ORB de NY en cripto | ✔✔ | ✖ | ✖ | ✖ (vetos F4-F5) | ≈ | ≈ | ≈ |
| E4 M1 en cripto | ✔✔ | ✖ | ✖ | ✖ | ≈ | ≈ | ≈ |
| E5 T3 diario | · | · | · | ✖ (hueco hasta el stop) | ✔✔ | ✖ | ≈ |
| E6 BRK4H | ✔ | ✖ | ✖✖ | ✖ | ✔ | ✖ | ✖ |
| D2 gap (US100) | ✔ (selecciona estos días) | ✔ (los evita) | ≈ | · | ✔ | · | · |
| F4/F5 vetos de calendario | · | · | · | ✔✔ (los evita) | · | · | · |
| S3 salida por tiempo | ✔ (deja correr) | ≈ | ≈ | ✔ (limita la exposición) | ✖ (corta la tendencia de varios días) | ≈ | ≈ |
| S4 trailing | ≈ (no probado) | ✖ (whipsaw) | ✔ | ✔ | ✔✔ | ✖ | ≈ |
| P2 volatilidad objetivo | · | · | · | ✔ (reduce colas) | ✔ | ≈ | ✖ (sube el tamaño en la calma) |

### 5.2 Pieza × plataforma

| Pieza | US100 (MT5 demo) | Binance futuros USDT-M | Binance spot |
|---|---|---|---|
| D1 Calendario con fallo seguro | ✅ | ✅ | ✅ |
| D2 Gap ≥ 0.25 ATR | ✅ (CFD t 3.37; SPY t 3.00-3.47) | 🗑️ (al revés) | · |
| D3 Inside day | ⚠️ (sin gap: 🗑️) | ⚠️ (p de filtro 0.11-0.13) | · |
| D4 Open drive | ⚠️ (≈0 desde 2020 sin gap) | no probado | · |
| D5 Tercil de volatilidad | ⚠️ [VERIFICAR] | ⚠️ (reductor) | ⚠️ (REGIME, sin probar) |
| D6 Tendencia diaria | ⚠️ [VERIFICAR] | ⚠️ | ⚠️ (T3) |
| D7 Apertura de NY | ✅ | ✅ BTC/ETH · 🗑️ SOL · 🔒 otras | · |
| D8 Funding y crowding | · | ⚠️ / 🔒 | ⚠️ (dato del perpetuo) |
| D9 Shock ≥ 4σ | no probado | ⚠️ filtro | ⚠️ filtro |
| E1 ORB con gap | ✅ (ORB-15 de ruptura, la mejor réplica) | · | · |
| E2 Open drive 10:00 | ⚠️ | · | · |
| E3 ORB de NY de 15 min | · | ⚠️ solo dirección con límite al cierre del rango · 🗑️ ruptura con maker | 🗑️ (coste) |
| E4 M1 primera hora | no probado | ✅ bruto en ETH · ⚠️ con stop · ⚠️ BTC | 🗑️ (coste) |
| E5 T3 tendencia diaria | · (swaps y gap del CFD) | ⚠️ (paga funding) | ⚠️ validación de la ejecución |
| E6 BRK4H | · | ⚠️ (costes ×2: −0.129) | ⚠️ (costes ×2: −0.061) |
| E7 Carry | · | 🔒 (pata corta) | 🔒 (pata larga) |
| E10 ORB-5 por acción | 🗑️ (solo sombra) | · | · |
| F1 Puerta de coste | ✅ pasa casi siempre con el ORB-15 | ⚠️ no usar en el ORB: deja solo sesiones sin edge | 🗑️ (stop mínimo de 190-240 pb) |
| S1 Stop en el servidor | ✅ (`sl` en la orden) | ✅ (`STOP_MARKET` reduceOnly por `algoOrder`) | ✅ (`STOP_LOSS`) |
| S3 Salida por tiempo | ✅ 15:55 ET | ✅ 1 vela antes del cierre | · |
| S4 Trailing | ⚠️ no probado | ⚠️ no probado en intradía | ✅ en T3 |
| S5 Breakeven / S6 objetivo fijo | ⚠️ / 🗑️ | ⚠️ / 🗑️ | · |
| P1 Riesgo fijo | ✅ 0.20 % (`order_calc_profit`) | ✅ ≤ 0.10 % (`exchangeInfo`) | ✅ |
| P2 Volatilidad objetivo | · | ✅ en motores diarios | ✅ en T3 |
| P3 Techo de apalancamiento | ✅ ≤ 3x | ✅ ≤ 1.5x en BTC/ETH, ≤ 1x en altcoins | ✅ 1x |
| P7 Presupuesto conjunto | ✅ | ✅ | · |
| N1 Calendario FOMC/IPC | ✅ | ✅ | ✅ |
| N2-N3 Datos de las 10:00, discursos, resultados | 🔒 | · | · |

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

La plantilla que el motor ejecuta es `catalogo/combination.schema.json`. La guía paso a paso está en
`catalogo/COMO_DISENAR_COMBINACIONES.md`, y `catalogo/validar_combinaciones.py` rechaza las combinaciones que usan
basura o piezas no comprobables, o que superan los techos de riesgo del código.

Cada combinación lleva dos niveles: el de sus piezas en este catálogo (✅/⚠️/🗑️/🔒) y el del gate (hoy, C en todas).

### C0 · No operar (efectivo) o exposición acotada a BTC · la combinación por defecto

- **Plataformas:** las dos.
- **Cuándo:** siempre que ninguna combinación esté en el nivel A o B, en los días con veto y con el kill-switch
  activo.
- **Por qué:** es el benchmark nulo. Cuando nada pasa el gate, el plan recomienda efectivo, o B&H/DCA de BTC con
  tamaño acotado; la elección es del usuario (FINAL_REPORT §0).
- **Corrección de la verificación:** con todo el capital en BTC, el −5 % diario saltaría unas 15 veces al año y el
  20 % de drawdown pararía el bot en 2-3 meses. Para que el B&H/DCA quepa en los límites, la exposición debe ser
  **≤ 26 % del capital en BTC o ≤ 18 % en ETH** [CÁLCULO, verif. C].
- **Nivel:** ✅ como benchmark y como estado por defecto.

### Recomendadas para empezar en MT5 (US100, demo)

Las tres son versiones de E1. Se preregistra **una**. La elección se hace con datos de ejecución (el coste medido en
la demo), nunca con el resultado.

#### C11 · US100 "ORB-15 de ruptura solo con gap" · ✅ / C · recomendada

- **Plataforma:** MT5 demo, CFD US100.
- **Piezas:** D1 + D2 → E1-15R. Filtros F1, F2, F3, F4 (día completo), F8, F10, F14, F15 y F16. Salidas S1, S2, S3
  (15:55 ET), S7, S8 y S10. Tamaño P1 (0.20 %), P3 (≤ 3x, recortando), P4, P5 y P7.
- **Por qué encajan:**
  - es la única versión que se replica en el propio instrumento con costes: +0.153 R bruto (t 3.37, n 1 234), +0.136 R
    neto con 0.64 pb (t 3.0) y +0.111 R con 1.6 pb (t 2.4); placebo de filtro p 0.0025; mismo signo en los tres
    subperiodos (t 1.8-2.1) [CÁLCULO, verif. A y `arith_post_verificacion.py`];
  - su stop es más ancho (mediana 43.7 pb), así que tolera hasta ≈5.8 pb de coste de ida y vuelta, frente a ≈2 pb del
    ORB-5;
  - entra a las 09:45, después de los minutos de spread más ancho [OPINIÓN];
  - sin objetivo y plano a las 15:55: deja correr dentro del día sin quedarse de noche.
- **Riesgo que cubre cada filtro:**

  | Filtro | Riesgo |
  |---|---|
  | F1/F2 coste y spread | Aperturas con spread anómalo |
  | F3 calendario | Festivos, medias jornadas, cierres extraordinarios |
  | F4 FOMC | Un día en que la apertura pierde y la vela de las 14:00 es ×4.3 |
  | F8 pausa | Eventos no programados (75-80 % de las colas) |
  | F10 sin gap | Días en que el ORB pierde (−0.024 R en el CFD) |
  | F14-F16 | Datos rotos, tamaño menor que el mínimo, kill-switch |

- **Debilidades:**
  - los datos del CFD son de Dukascopy, terminan en 2023-09 y el archivo parece truncado en 200 000 filas;
  - el ORB-15 solo se probó en el CFD (10 años), no en SPY; en QQQ 2024-26 el ORB-5 con gap da t ≈ 1;
  - el 5.3 % de los días es ambiguo dentro de la vela de 15 min (se contó el peor caso);
  - el CFD no es el índice, la demo no garantiza la ejecución real y no hay broker real;
  - las órdenes stop pendientes pueden ejecutarse en el pico de un dato de las 10:00, y no hay calendario para vetarlo
    (F6, 🔒).
- **Costes:** 0.35-0.64 pb de ida y vuelta, que es 0.008-0.015 R al stop mediano; con 1.6 pb, ≈0.04 R. Por año, ≈19 R
  de bruto frente a 2.1-5.3 R de coste [CÁLCULO].
- **Potencia:** hacen falta ≈980 operaciones para t = 3 en bruto (≈7.8 años a ≈125 al año) y ≈550 para t = 2 en neto
  (≈4.4 años). Se juzga con historia, no con la demo [CÁLCULO].
- **Tamaño:** 0.20 % de riesgo cabe en P4 incluso en el límite inferior del IC (0.23 %). Al stop mediano, el
  nocional es ≈0.46× el capital [CÁLCULO: 0.20 % / 0.437 %].
- **Tipo de día:** día hábil de NYSE con |gap| ≥ 0.25 ATR, sin FOMC ni media jornada.
- **Plantilla:** `catalogo/ejemplos/mt5_us100_orb15_brk_gap.yaml`.

#### C2 · US100 "ORB-5 de ruptura solo con gap" · ✅ / C · solo si el coste medido lo permite

- **Plataforma:** MT5 demo.
- **Piezas:** las de C11 con E1-5R: rango de 09:30 a 09:35 y órdenes stop desde las 09:35 (16:35 de servidor; nunca
  antes de las 16:31).
- **Por qué:** es la versión del veredicto de 5 perspectivas, con la muestra más larga: SPY 2001-26 +0.127 R (t 3.00,
  n 3 045), placebo de filtro p < 0.001, y el subperiodo más reciente es el más fuerte (+0.202 R, t 2.5).
- **Condición para elegirla:** que la demo mida un coste de ida y vuelta ≤ 0.64 pb entre las 09:35 y las 09:40. Con
  ese coste su neto es +0.088 R (t 2.1); con 1.6 pb cae a +0.030 R (t 0.7) [CÁLCULO].
- **Debilidades:**
  - dos de sus tres subperiodos tienen t < 1.6;
  - su coste de equilibrio es ≈2.1 pb y su stop mediano de 18.3 pb, así que el coste en R es alto;
  - en QQQ 2024-26 da t 1.03;
  - llegar a t = 3 exige ≈3 050 operaciones (≈25 años): no se puede validar en un tiempo razonable;
  - con 0.20 % de riesgo, el nocional pasa de 1x en ≈18 % de los días (QQQ, ruptura).
- **Plantilla:** `catalogo/ejemplos/mt5_us100_orb5_brk_gap.yaml`.

#### C12 · US100 "ORB-5 de dirección solo con gap" · ⚠️ / C · solo si el coste medido lo permite

- **Plataforma:** MT5 demo.
- **Piezas:** las de C2 con E1-5D: entrada a mercado a las 09:35 en el color de la vela de 09:30-09:35 y stop en el
  extremo opuesto.
- **Por qué:** es la versión más estable en SPY: +0.191 R (t 3.47), con subperiodos +0.204, +0.193 y +0.175. Es la de
  Zarattini y Aziz.
- **Debilidades:**
  - en el CFD (rango de 15 min) da +0.115 R (t 2.04) y decae (+0.21, +0.08, +0.07);
  - su stop mediano es de 13.5 pb y su coste de equilibrio ≈2.0 pb;
  - entra a mercado justo cuando el spread es más ancho;
  - con 0.20 % de riesgo, el nocional pasa de 1x en el 41 % de los días y de 3x en el 2.6 % (QQQ);
  - t = 3 exige ≈2 230 operaciones (≈18 años).
- **Condición para elegirla:** la misma que C2.
- **Plantilla:** `catalogo/ejemplos/mt5_us100_orb5_dir_gap.yaml`.

### Recomendadas para empezar en Binance

C13 y C4b capturan el mismo fenómeno: se preregistra **una**. C6 no busca edge.

#### C13 · ETH "M1 con stop de catástrofe" · ✅ bruto · ⚠️ operable / C · recomendada

- **Plataforma:** Binance futuros USDT-M, en Binance Demo Trading. Solo ETHUSDT.
- **Piezas:**
  - D1 + D7 → E4: a las 10:30 ET, el signo del retorno de la primera hora fija la dirección; entrada con límite
    post-only al cierre de la primera hora, con caducidad de 1 vela (si no se llena, no se opera y se registra);
  - stop de catástrofe en el exchange a 1.0 × ATR14 diario de D−1 desde la entrada [OPINIÓN: único parámetro nuevo,
    se fija en el preregistro], con `STOP_MARKET` `reduceOnly`;
  - salida por tiempo 1 vela antes del cierre de NYSE (15:45 ET); sin objetivo y sin breakeven;
  - filtros F3, F4 (día completo), F5, F8, F11, F14, F15 y F16;
  - tamaño P1 (0.10 %), P3 (≤ 1.5x, recortando), P4, P5 y P7.
- **Por qué encajan:**
  - es el hallazgo de cripto más robusto: +21.8 pb, Holm 0.013, placebo de hora en el percentil 100, positivo todos los
    años, mediana positiva (+6.2 pb) y robusto a una vela de retraso (+20.2 pb, t 3.59) [CÁLCULO, verif. B];
  - neto mixto +12.8 pb [+1.6; +24.0], y con una vela de retraso +11.2 pb [+0.5; +22.1];
  - el stop de catástrofe es el cambio mínimo que exige la constitución; con momentum, un stop no debería restar
    (Kaminski y Lo 2014), pero hay que probarlo;
  - P4 aplicado a M1 permite un nocional de hasta 0.32× el capital con el neto mixto medio y de 0.04× en su límite
    inferior. Con 0.10 % de riesgo y un stop de 1 ATR, el nocional es 0.10 % / ATR% (con un ATR del 4 %, 0.025×), por
    debajo de los dos [CÁLCULO, `arith_post_verificacion.py`].
- **Riesgo que cubre cada filtro:** F4/F5, las velas de FOMC (×3.7) e IPC (×2.9); F11, los días sin apertura de NY;
  F8, las incidencias del exchange; el stop de catástrofe, la cola de una sesión sin stop.
- **Debilidades:**
  - se probó **sin stop**: esta versión necesita su propia prueba;
  - el neto taker incluye el 0 (+7.8 pb [−3.4; +19.0]) y el mixto es una cota optimista (las entradas maker que no se
    llenan tienden a ser las mejores);
  - parte del edge vive en la cola: sin el 1 % mejor, 13.3 pb;
  - el tamaño es pequeño: con 0.10 % de riesgo y un stop del 4 %, llegar a los 20 USDT mínimos de ETH exige ≈800 USDT
    de capital (irrelevante en la demo) [CÁLCULO];
  - BTC queda fuera: es frágil (Holm 0.726; 0.0 pb en 2025).
- **Costes:** 9 pb de ida y vuelta en el escenario mixto y 14 pb en el taker, más el funding de las liquidaciones que
  cruce (incluido en las cifras).
- **Tipo de día:** día hábil de NYSE sin FOMC ni IPC.
- **Plantilla:** `catalogo/ejemplos/binance_futures_eth_m1_catstop.yaml`.

#### C4b · ETH "ORB de dirección con límite maker al cierre del rango" · ⚠️ / C

- **Plataforma:** Binance futuros USDT-M, en Demo Trading. Solo ETHUSDT.
- **Piezas:** D1 + D7 → E3 (versión DIR): al cierre de la vela de 09:30-09:45 ET, límite post-only al precio de cierre
  en la dirección de su color, con caducidad de 1 vela; stop en el extremo opuesto del rango (S2) con `STOP_MARKET`
  `reduceOnly`; salida 1 vela antes del cierre de NYSE. Filtros F3, F4, F5, F8, F11, F14, F15 y F16; **sin F1**, porque
  eliminaría las sesiones con edge. Tamaño P1 (0.10 %, por debajo del techo P4 de 0.14 %), P3 (≤ 1.5x, recortando),
  P5 y P7.
- **Por qué:** es la única versión del ORB de cripto que conserva algo con un modelo de llenado realista: se llena el
  98 % y deja +0.119 R mixto por sesión. El bruto tiene Holm 0.006 y placebo de dirección p 0.002 [CÁLCULO, verif. B].
- **Debilidades:** t 1.3 en neto, no significativo; la operación mediana pierde −1 R y el edge vive en la cola; muy
  sensible a la latencia (con una vela de retraso, −0.005 R mixto); se debilita en 2024-26; el tope de apalancamiento
  recorta los días de rango estrecho; en BTC la misma versión da −0.002 R.
- **Plantilla:** `catalogo/ejemplos/binance_futures_eth_orbdir_maker.yaml`.

#### C6 · Motor diario de tendencia T3 · ⚠️ / C · validación de la ejecución en spot

- **Plataforma:** Binance spot (el perpetuo, solo como comparación).
- **Piezas:** D6 → E5; salidas S4 (salida de la señal) y S9 (stop de catástrofe); tamaño P2 (15 %) y P3; kill-switch
  S7/S8.
- **Por qué:** es la familia con mejor literatura, el motor ya está programado y opera una vez al día, así que es la
  forma más barata de validar la ejecución en spot (órdenes, stops `STOP_LOSS`, reconciliación).
- **Debilidades:**
  - no tiene ventaja ajustada por riesgo: Sharpe 0.411 frente a 0.440 del B&H, con un IC que incluye el 0 y DSR 0.372;
  - su menor drawdown se debe a la menor exposición: BTC con volatilidad objetivo da Sharpe 0.521 y MaxDD 23.5 %;
  - decae en 2024-26 y tiene sesgo de supervivencia;
  - con 10 monedas necesita ≈650 USD para que un paso de 0.25 supere el mínimo de 5 USD [CÁLCULO aproximado;
    VERIFICAR el mínimo].
- **Riesgo que cubre cada pieza:** S9, el hueco o el crash entre dos cierres diarios; P2, las colas; P3, la
  concentración en altcoins, que en estrés se mueven como una sola apuesta; S7/S8, las rachas y los bugs.
- **Votos del panel:** 0/5 como finalista; recomendado solo para validar la ejecución.
- **Plantilla:** `catalogo/ejemplos/binance_spot_t3_trend.yaml`.

### Otras combinaciones (no recomendadas para empezar)

**C1 · US100 "apertura con contexto" (gap o inside day; open drive si no hubo ORB)** · ⚠️ sustituida por C11/C2
- De sus tres entradas solo se replica el ORB con gap. El inside day sin gap da t 0.47 en SPY y es negativo en el CFD;
  el open drive en días sin contexto da t 1.53 y ≈0 desde 2020, y su entrada de las 10:00 choca con los datos de las
  10:00. Añade grados de libertad sin evidencia [CÁLCULO, verif. A].

**C3 · Acciones megacap en modo sombra** · 🗑️ para operar
- MT5 demo, CFD de acciones. **No envía órdenes.** E10 con D2 y F7 (🔒: sin fuente de resultados). Solo merece la pena
  si de todos modos se programa el soporte de acciones. ESMA: apalancamiento minorista de 5:1 en acciones.

**C4 · ORB de ruptura en ETH/BTC con entrada maker (versión original)** · 🗑️
- La orden límite en el nivel roto se llena en el 27 % de las sesiones y esas pierden (ETH −0.027 R por sesión). Además,
  "apalancamiento ≤ 1x" sin F1 ni P3 no estaba garantizado: el nocional llegaba a 8-10x. La sustituye C4b.

**C5 · M1 en días bajistas** · ⚠️ hipótesis *post hoc*
- Binance futuros. D6 (cierre de D−1 por debajo de la SMA50) → E4 con stop de catástrofe.
- M1 en días bajistas: BTC +19.2 pb (t 2.45) y ETH +36.9 pb (t 3.97), frente a +6.1 y +8.9 pb en días alcistas. Es uno
  de ~2 800 t publicados sin corrección. Shen et al. encuentran las ganancias sobre todo en caídas [EVIDENCIA].
- Necesita su propio preregistro y datos posteriores a 2026-09, que hoy no se pueden descargar desde el contenedor.

**C7 · T3 + capa de riesgo** · ⚠️ hipótesis para un ciclo nuevo
- C6 más multiplicadores ≤ 1: REGIME (exposición ×0.5 si BTC cierra por debajo de su SMA200), FVETO (sin largos nuevos
  con crowding de funding) y N6 (Fear & Greed > 80).
- REGIME y FVETO quedaron cerrados por el panel (2/5 y 1/5); en BRK4H el filtro de funding dio p 0.030, 0.091 tras Holm
  [CÁLCULO]. Un overlay solo se acepta si reduce el CVaR95 o el MaxDD con p < 0.05.

**C8 · Carry delta-neutral** · 🔒 solo paper
- Binance spot + perpetuo; E7, P3 (≤ 20 % del capital por símbolo y ≤ 70 % en total) y S1. PBO 1.000 y funding sin
  verificar. Requisito previo: descargar `/fapi/v1/fundingRate` y `/fapi/v1/fundingInfo` desde la máquina del usuario.

**C9 · Módulo multiplataforma "apertura de NY"** · propuesta de arquitectura [OPINIÓN]
- Un solo motor de sesión con XNYS y adaptadores por instrumento: US100 con la versión preregistrada (C11, C2 o C12) y
  ETH con C13 o C4b; vetos de calendario compartidos; contexto distinto por instrumento.
- P7: presupuesto de riesgo conjunto ≤ 0.5 % en la apertura y kill-switch sobre el capital consolidado, porque los
  límites del usuario (20 % de drawdown total, 5 % diario) son de la cuenta total. La correlación medida (Spearman
  0.45-0.46 entre el retorno de QQQ y el de BTC/ETH desde las 09:45) justifica tratarlas como una sola apuesta.
- US100 es el instrumento natural: su coste en R es de 4 a 27 veces menor que el de BTC [CÁLCULO, con cifras de US100
  que son cotas optimistas]. MT5 solo corre en el PC Windows del usuario, y hay dos relojes (servidor NY+7 y UTC).

**C10 · Validación de la ejecución con 100 USD reales** · excepción de la constitución
- Binance, después de 4 semanas de demo sin incidencias; como mucho 100 USD por mercado, **sin apalancamiento**; es
  coste de ingeniería y **nunca cuenta como evidencia**.
- Opciones (elige el usuario):
  1. exposición a BTC de como mucho el 25 % de los 100 USD, a través del propio bot (spot). Con todo el capital no
     cabe en el kill-switch (C0);
  2. T3 restringida a BTC/ETH en spot, si los pasos de 0.25 superan el mínimo de spot [VERIFICAR].
- Por qué no el ORB de cripto, M1 ni US100: ver la aritmética de §7.7.
- Límites: −5 % diario ≈ 5 USD y drawdown del 20 % ≈ 20 USD, con parada y revisión humana.

### 6.12 Playbook "tipo de día → combinación"

Las reglas se evalúan en orden y **la primera que se cumple decide**. Todas usan solo información anterior a la
decisión (§2.1). Las filas marcadas con ⚠️ solo se aplican si se preregistraron.

**US100 (MT5).** Se evalúa a las 09:00 ET con los datos de D−1, y el gap se confirma a las 09:30.

| Orden | Si se cumple… | Entonces | Motivo |
|---|---|---|---|
| 1 | Calendario caducado, datos incompletos, kill-switch activo, festivo o cierre extraordinario | C0: no operar | Fallo seguro |
| 2 | Día de FOMC | C0 todo el día | El ORB pierde ya antes de las 14:00 (−0.53 R plano a las 13:55) |
| 3 | Media jornada | C0 [OPINIÓN: son 1-3 días al año y no merecen un parámetro] | No medido |
| 4 | \|gap\| ≥ 0.25 ATR | La versión preregistrada: C11, o C2/C12 si se cumplió su condición de coste | CFD +0.153 R; SPY +0.127/+0.191 R |
| 5 | Sin gap | C0 | SPY −0.103 R; CFD −0.024 R |

**Binance (ETH).** Se evalúa antes de la apertura de NY con los datos de D−1. El motor diario C6 va aparte, a las
00:05 UTC.

| Orden | Si se cumple… | Entonces | Motivo |
|---|---|---|---|
| 1 | Calendario caducado, kill-switch activo, fin de semana o festivo de NYSE | Sin intradía (C0) | Fallo seguro; no hay apertura de NY |
| 2 | Día de FOMC | Sin intradía en todo el día | Vela ×3.73; veto por riesgo |
| 3 | Día de IPC | No operar la apertura | Vela ×2.89; veto por riesgo |
| 4 | ⚠️ Shock ≥ 4σ en las últimas 24 h | No abrir en contra de la continuación | D9 |
| 5 | ⚠️ Tercil alto de volatilidad | Mitad de riesgo | Sin diferencias significativas: solo como reductor |
| 6 | ⚠️ Tendencia bajista (cierre de D−1 por debajo de la SMA50) | C5, solo como hipótesis aparte | *Post hoc* |
| 7 | Resto: día hábil de NYSE sin eventos | La versión preregistrada: C13 o C4b, 1 operación al día | Edge bruto de la apertura de NY |
| 8 | Cualquier día a las 00:00 UTC | Nunca un ORB UTC | Percentil 3-10; neto taker negativo |

**Horario de un día con las dos plataformas**

| Hora ET | UTC (verano / invierno de EE. UU.) | Servidor MT5 (NY+7) | Qué pasa |
|---|---|---|---|
| 08:30 | 12:30 / 13:30 | 15:30 | IPC o empleo (pre-market): fija la etiqueta del día |
| 09:30 | 13:30 / 14:30 | 16:30 | Apertura de NYSE: empiezan el rango de US100 (5 o 15 min), el de cripto (15 min) y la primera hora de M1 |
| 09:35 | 13:35 / 14:35 | 16:35 | C2/C12: órdenes stop o entrada a mercado (nunca antes de las 16:31 de servidor) |
| 09:45 | 13:45 / 14:45 | 16:45 | C11: órdenes stop en el rango de 15 min. C4b: límite post-only al cierre del rango, caducidad de 1 vela |
| 10:30 | 14:30 / 15:30 | 17:30 | C13: límite post-only al cierre de la primera hora, caducidad de 1 vela |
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

1. **Ficha** de este catálogo y **plantilla** llena (`catalogo/combination.schema.json`), validada con
   `validar_combinaciones.py`.
2. **Preregistro** de una sola especificación (§7.2).
3. **Backtest walk-forward con costes** ×1 y ×2 (§7.3).
4. **Porcentaje de decisión**, solo cuando exista un método calibrado (§7.4).
5. **Gate de la constitución** (§7.5).
6. **Demo automática** de al menos 4 semanas con límites duros (§7.6).
7. Opcional: **100 USD reales** solo para validar la ejecución (§7.7).
8. **Dinero real escalado.** La constitución exige como mínimo 4 semanas de demo o paper. El PLAN pide además nivel A
   tras la demo, o nivel B más ≥ 3 meses de paper con un tracking error dentro de 2σ.

"Ninguna pasa" es un final válido en cualquier paso.

### 7.2 Preregistro

Antes de mirar ningún resultado fuera de muestra se fija y se commitea, en la propia plantilla (`status:
preregistrada` y bloque `preregistro`):
- la hipótesis y su mecanismo (por qué debería funcionar);
- el universo e instrumento. Cada moneda o símbolo extra es un ensayo;
- las reglas exactas: tipo de día, entrada, stop, salida y tamaño, con todos los parámetros;
- los costes por escenario: mixto y taker en futuros; spread medido en la demo para US100;
- la métrica principal y la regla de decisión;
- los datos: fuente, commit, hash y tramos (desarrollo, walk-forward y holdout);
- el número acumulado de ensayos, según el log append-only (`data/trials/trials.jsonl` en cripto diario; 78 pruebas
  principales en cripto intradía, con una multiplicidad real mayor; el recuento de la investigación de acciones se
  perdió);
- qué resultado la refutaría.

Ubicación propuesta: `docs/daytrade/preregistro/` [OPINIÓN].

### 7.3 Backtest walk-forward con costes

**Reglas de simulación** [CÁLCULO; constitución II]:
- velas cerradas, y entrada en la apertura siguiente;
- stops con gap llenados al peor precio;
- si en una misma vela caen el stop y el objetivo, cuenta el stop;
- si una vela toca los dos lados del rango antes de saber en cuál se entró, cuenta −1 R. Pasa en el 5-7 % de los
  ORB-BRK de cripto en la apertura de NY, en el 9-12 % de los de las 00:00 UTC y en el 5.3 % de los días del CFD de
  US100 con velas de 15 min [CÁLCULO]. Con velas de 5 min y stop ajustado, la investigación de acciones lo situaba en
  el 5-9 % [CÁLCULO†];
- las órdenes límite solo se llenan si el precio atraviesa el nivel (modelo de llenado del verif. B), y las no
  llenadas se registran;
- las barras de MT5 son de Bid, así que en los cortos se suma el spread. El probador de MT5 en modo OHLC llena SL y TP
  exactos, lo que es optimista;
- el funding se cobra en cada liquidación que se atraviesa.

**Robustez** (no cuenta como ensayo nuevo): costes ×2; retraso de 1 vela; stop al peor precio de la vela; funding
×0.5 y ×2; sin el 1 % mejor de las operaciones (dependencia de la cola).

**Estadística:** IC95 bootstrap; corrección por el número total de pruebas (Holm o DSR con el N del log); placebos de
hora, dirección y filtro; signo por subperiodo; benchmarks nulos (entradas aleatorias, B&H y B&H con volatilidad
igualada).

**Fuera de muestra genuino:**
- cripto: datos posteriores a 2026-09-09, que hoy no se pueden descargar desde el contenedor (las APIs están
  bloqueadas): hay que bajarlos desde la máquina del usuario;
- US100: velas del CFD del broker exportadas desde la demo. Los datos de Dukascopy terminan en 2023-09.

### 7.4 Porcentaje de decisión

- **Qué era:** P(EV neto > 0) con encogimiento empírico-bayesiano y una regla de decisión (D1-D9) basada en la
  esperanza neta. Las cifras del borrador (80.5 % en el ORB-5 de índice con gap; 37-41 % en acciones) **no son
  comprobables**: se perdieron los scripts, la regla y la calibración [CÁLCULO†]. Además, un 80.5 % implicaba un
  ~20 % de probabilidad de esperanza ≤ 0.
- **Cómo se presenta:** por la constitución (principio VIII), solo como probabilidad si está calibrado fuera de
  muestra (Brier y diagrama de fiabilidad). Si no, como **puntuación**, sin el símbolo "%".
- **Hoy no hay ninguna puntuación utilizable.** Hasta reconstruir el método, la decisión la toma el gate (§7.5).

### 7.5 Gate de la constitución

| Nivel | Qué exige (PLAN §5.6) | Qué permite |
|---|---|---|
| **A, aceptada** | Todo a la vez: DSR ≥ 0.95 con el N del log; PBO ≤ 0.30; Sharpe por encima del percentil 95 de las entradas aleatorias; batir al B&H con volatilidad igualada (p < 0.05); sin catástrofe en ningún subperiodo; costes ×2 con Sharpe > 0 y ≥ 50 % del base; spot 2017-2020 congelado sin catástrofe; MaxDD ≤ 20 % (el PLAN pedía ≤ 25 % en spot; `config/risk_limits.yml` lo endureció a la tolerancia del usuario); holdout dentro de lo esperado; t ≥ 3, o n suficiente en estrategias de operaciones discretas | Dinero real tras ≥ 4 semanas de demo sin incidencias |
| **B, candidata a paper** | PSR(0) ≥ 0.90; por encima del percentil 95 aleatorio; PBO ≤ 0.30; A_k > 0; costes ×2 con Sharpe > 0; spot 2017-2020 sin catástrofe | Paper ≥ 3 meses con tracking error dentro de 2σ, y después dinero real |
| **C** | Lo demás | Nada con dinero. Si nada llega a A o B: efectivo o exposición acotada (C0) |

Situación de hoy [CÁLCULO]:
- el mejor DSR de cripto diario es 0.372 con N = 21, frente al 0.95 que exige el nivel A;
- todos los IC95 del Sharpe incluyen el 0;
- en cripto intradía, **ningún neto taker positivo** excluye el 0 (sí hay netos taker negativos que lo excluyen, como
  SOL NY DIR [−0.313; −0.022] y los ORB de las 00:00 UTC).

El gate **no se relaja** a posteriori.

### 7.6 Demo automática con límites duros

**Entornos**
- **Binance Demo Trading** (precios reales, fondos virtuales):
  - spot en `demo-api.binance.com`, que es el valor por defecto del código;
  - futuros USDT-M: la documentación oficial da `https://demo-fapi.binance.com` [EVIDENCIA]. El código usa
    `testnet.binancefuture.com` (`scripts/check_connection.py`, `tests/live/test_futures_client.py`), y no hay
    confirmación oficial de ese host [VERIFICAR];
  - solo está disponible en algunos países y regiones. La demo de futuros no tiene TWAP, grid ni exportaciones; la de
    spot no tiene bots ni copy trading [EVIDENCIA].
- **MT5 demo**, en el PC Windows del usuario:
  - paquete oficial `MetaTrader5` ≥ 5.0.4682, la primera versión con wheel para Python 3.13 y compatible con NumPy 2.
    La última es la 5.0.6231 (2026-09-27), y todos los wheels son `win_amd64` [EVIDENCIA; verif. A con PyPI];
  - el gate de entorno comprueba `trade_mode == 0` (DEMO); con Algo Trading apagado, las órdenes devuelven el retcode
    10027. Las dos cosas salen de la documentación de MQL5 y no se han probado en un terminal [EVIDENCIA];
  - el botón **Algo Trading** del terminal es el kill-switch humano;
  - el usuario inicia sesión a mano y el bot se adjunta sin contraseña.

**Límites en código**
- `config/risk_limits.yml`: riesgo por operación (0.5 % en BTC/ETH y 0.25 % en altcoins y motores tácticos),
  −2 %/−5 % diario, 10 %/20 % de drawdown, apalancamiento efectivo de 1.5x en BTC/ETH y 1x en altcoins, y 3x como
  techo de la cuenta en margen aislado. MT5 necesita su equivalente de day trading (constitución III).
- Modos: `dry_run` por defecto → demo → real. El modo real exige una confirmación explícita por variable de entorno
  (`LIVE_TRADING_CONFIRM` en Binance, `MT5_ALLOW_REAL` en MT5) y verificar el tipo de cuenta.

**Qué se mide** (journal JSONL):
- **coste de ida y vuelta de US100 por minuto entre las 09:30 y las 09:50 ET**: decide entre C11 y C2/C12;
- fills frente al precio del modelo: slippage real en pb, también el de las órdenes stop de entrada;
- comisiones reales (`/fapi/v1/commissionRate`);
- **tasa de llenado maker** y **selección adversa**: retorno a 15 y 60 minutos de las entradas llenadas frente a las
  perdidas (el modelo del verif. B predice 97-98 % en dirección y 27 % en ruptura);
- latencia entre el cierre de la vela y el envío de la orden (el ORB de dirección de cripto no aguanta una vela de
  retraso);
- stop presente en el exchange o servidor tras cada fill. Una posición sin stop es una incidencia grave;
- reconciliación al arrancar y cada 5 minutos; kill-switch forzado una vez en demo; número de vetos.

**Criterio de éxito:** 4 semanas sin incidencias de ejecución y fills dentro de 2σ del modelo. **El P&L de la demo no
es criterio**, por pura aritmética (cuatro semanas son unas 20 sesiones; en US100 solo opera la mitad con gap)
[CÁLCULO, `catalog_arithmetic.py` y `arith_post_verificacion.py`]:

| Setup | Edge por operación | t esperado tras 4 semanas | Operaciones para t = 3 | Años a su frecuencia |
|---|---|---|---|---|
| C11 · US100 ORB-15 de ruptura con gap, bruto | +0.153 R (desviación 1.59 R) | 0.30 | 980 | 7.8 |
| C2 · SPY ORB-5 de ruptura con gap, bruto | +0.127 R (desviación 2.33 R) | 0.17 | 3 051 | 24.8 |
| C12 · SPY ORB-5 de dirección con gap, bruto | +0.191 R (desviación 3.01 R) | 0.20 | 2 234 | 18.2 |
| C13 · M1 ETH, bruto | +21.8 pb (desviación 224 pb) | 0.43 | 952 | 3.8 |
| C13 · M1 ETH, neto mixto | +12.8 pb | 0.26 | 2 765 | 11.0 |
| C4b · ORB-DIR ETH con límite, neto mixto | +0.121 R por operación llenada (desviación 3.49 R) | 0.16 | 7 464 | 29.6 |
| ORB-DIR BTC, bruto | +0.300 R (desviación 3.17 R) | 0.42 | 1 007 | 4.0 |
| ORB-BRK ETH, bruto | +0.248 R (desviación 2.37 R) | 0.47 | 825 | 3.3 |

t = 3 es el listón de descubrimiento. Para una prueba preregistrada basta t ≈ 2, que exige unas 4/9 partes de esas
operaciones. La conclusión no cambia: el edge se valida con historia, y la demo valida la ejecución.

### 7.7 Excepción de 100 USD

**Qué permite la constitución** (principio I, versión 1.1.0): tras 4 semanas de demo, hasta 100 USD reales por
mercado y sin apalancamiento; solo para validar fills, slippage, stops en el broker, kill-switch y reconciliación; se
audita como cualquier operación; nunca cuenta como evidencia ni justifica ampliar el capital.

**Aritmética de los mínimos** [CÁLCULO, `catalog_arithmetic.py`, verif. C y `arith_post_verificacion.py`]:

| Caso | Resultado | ¿Cabe? |
|---|---|---|
| Perpetuo BTC (mínimo 100 USDT) con riesgo de 0.20-0.25 % | Capital necesario: 188-235 USDT (DIR) o 261-326 USDT (BRK) | No con 100 USD |
| Perpetuo BTC con 100 USD al nocional mínimo | Riesgo = distancia al stop: 0.47 % (DIR) o 0.65 % (BRK, por encima del techo de 0.5 %) | Rompe el tope de 0.25 % |
| Perpetuo ETH (mínimo 20 USDT) con 100 USD y 0.25 % de riesgo | Nocional de 44 USDT (DIR) o 31 USDT (BRK) al stop mediano. Con stops > 125 pb baja de 20 USDT y no se opera; con stops < 25 pb pasa de 100 USD | Solo algunos días, y con apalancamiento en los de rango estrecho |
| C13 (M1 ETH) con 100 USD | Con 0.10 % de riesgo y un stop del 4 %, el nocional es de 2.5 USDT | No |
| US100 con 0.01 lotes (≈282 USD de nocional) y 100 USD | 2.82x. Muchos brokers tienen un lote mínimo de 0.1 en índices (≈28x). Con un stop de ~32 pb, 0.01 lotes arriesgan ≈0.9 USD, el 0.9 % del capital | **No**: exige apalancamiento y supera el techo de 0.5 %. Tampoco hay broker |
| Spot BTC/ETH (mínimo de ~5 USD [VERIFICAR]) | Cabe | Sí, pero el day trading en spot es 🗑️ por coste: se usa C10 |

### 7.8 Lo que nunca se hace

- Cambiar parámetros por el P&L del mes. Una variante nueva es una familia preregistrada nueva.
- Elegir entre versiones (C11, C2, C12; C13, C4b) por su resultado. Se elige antes, con datos de ejecución.
- Relajar el gate o abrir el holdout más de una vez.
- Dejar que un agente o LLM calcule el tamaño, o que reintente una orden bloqueada con otros parámetros
  (constitución, principio III).
- Usar puertas de riesgo "consultivas". La auditoría de `day-trader-skill` (commit 3d0f4ef) encontró que el PASS de
  riesgo no estaba en el camino de la orden, que el LLM enviaba la orden por su cuenta y que el tamaño lo decidían
  argumentos escritos por el LLM [EVIDENCIA: auditoría del repo original].
- Operar sin stop en el servidor, o tomar los niveles del CFD de una fuente que no es el broker (Yahoo).
- Usar el apalancamiento del broker como freno: con margen 1:20 se pueden abrir 20x.
- Poner un objetivo cercano o un breakeven "por si acaso": los dos bajan el bruto medido (S5, S6).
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
- **Coste de equilibrio**: coste de ida y vuelta con el que el neto medio se queda en 0.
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
- **Modelo de llenado**: regla del backtest que decide si una orden límite se habría ejecutado (aquí, solo si el
  precio atraviesa el nivel).
- **Nivel A/B/C**: niveles del gate (§7.5).
- **Open drive**: apertura que avanza en una dirección sin retroceder.
- **OI (open interest)**: número de contratos abiertos.
- **ORB**: *opening range breakout*, ruptura del rango de apertura. **ORB-5 / ORB-15**: rango de 5 o 15 minutos.
  **ORB-DIR**: entra en la dirección de la primera vela. **ORB-BRK**: entra cuando el precio rompe el máximo o el mínimo
  del rango.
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
- **Puntuación de decisión**: número entre 0 y 1 que resume la evidencia; solo se llama probabilidad si está
  calibrado fuera de muestra.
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

1. **Coste real de US100 en la apertura** (spread por minuto de 09:30 a 09:50 ET y slippage de las órdenes stop),
   medido en la demo. Decide la versión (C11 frente a C2/C12) y calibra F2. Hasta entonces, 0.35-0.64 pb es una cota
   optimista.
2. **Datos de US100 fuera de muestra:** exportar las velas M1 del CFD del broker desde la demo. Los de Dukascopy
   terminan en 2023-09 y el archivo parece truncado en 200 000 filas.
3. **M1 con stop de catástrofe** (C13): es la prueba pendiente más importante de cripto, porque M1 solo se probó sin
   stop.
4. **Efecto en US100** del tercil de volatilidad, de la tendencia diaria y de los días de IPC. Cada uno cuesta un
   ensayo y se preregistra antes de mirarlo.
5. **Calendarios:** fechas de FOMC e IPC de 2026 (hace falta permitir www.bls.gov y federalreserve.gov en la red de la
   sesión), y una fuente automatizable para los datos de las 10:00, los discursos de la Fed y los resultados (hoy 🔒).
6. **Binance:** comisiones reales (`/fapi/v1/commissionRate`), descuento de BNB en futuros (≈10 %), `MIN_NOTIONAL`
   vigentes de BTCUSDT (100) y ETHUSDT (20), mínimo de spot (~5 USD), soporte de `STOP_LOSS` por símbolo en spot,
   funding (`/fapi/v1/fundingRate`, `/fapi/v1/fundingInfo`) y el host vigente de la demo de futuros
   (`demo-fapi.binance.com` frente a `testnet.binancefuture.com`).
7. **Datos de cripto:** contrastar los perpetuos de 15 min con data.binance.vision, porque la fuente de terceros no
   coincide con su propio manifiesto, y descargar los datos posteriores a 2026-09-09 desde la máquina del usuario.
8. **MT5:** especificación del contrato US100 del broker (USD por punto, lote mínimo), desfase del servidor (NY+7 es
   evidencia secundaria), `trade_mode` y retcode 10027 en un terminal real.
9. **Tasa de llenado maker y selección adversa** reales en la demo de Binance, frente al modelo del verif. B.
10. **Réplicas citadas sin fuente localizada:** el ORB de QQQ con 2.2 centavos, el ORB-15 de NQ con −0.014 R, el
    Sharpe 0.39 del noise area, la ausencia de Gao en 2015-26, los "avisos de 2026" de ESMA y SSRN 6701738.
11. **Porcentaje de decisión:** reconstruir el método y calibrarlo fuera de muestra antes de usar ninguna cifra.
12. **Recuento de ensayos** de la investigación de acciones, que se perdió con el contenedor, y registro de los
    ensayos nuevos que consuman las verificaciones y los preregistros.
