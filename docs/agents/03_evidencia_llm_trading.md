# Evidencia sobre LLM y multiagentes para trading

Fecha: 2026-11-30. Rama: `feature/eval-tradingagents-tradfi`. Es la tarea C de la evaluación de
TradingAgents. Completa `01_auditoria_tradingagents_v071.md` (auditoría del código) y
`02_versiones_tradingagents.md` (§7.2), y sirve de base para la spec de integración.

**Preguntas.**
1. ¿Qué demuestra el paper de TradingAgents y qué dicen las réplicas, los benchmarks y las
   competiciones en vivo?
2. ¿Qué está demostrado sobre agentes LLM que operan en mercados y qué no?
3. ¿Cómo usamos estos agentes en nuestro bot (primero en Binance) de forma efectiva y sin romper la
   constitución?

**Respuesta corta.**
- **No hay evidencia de que ningún agente LLM, simple o multiagente, tenga un edge neto de costes,
  persistente y medido fuera de su ventana de entrenamiento** [OPINIÓN basada en §1-§4].
  - **El paper de TradingAgents prueba poco:**
    - 3 acciones durante 3-5 meses, con una sola ejecución.
    - La única réplica independiente que encontré (1 año, 5 acciones, con costes) lo deja por debajo
      de comprar y mantener en 4 de las 5 (§2).
  - **En vivo, la mayoría pierde o no bate al benchmark** (DeepFund, AI-Trader, Alpha Arena,
    flotas en Hyperliquid).
    - La capacidad general del modelo no predice el resultado (LiveTradeBench).
    - Agent Market Arena discrepa en parte.
    - Las ventanas duran de 2 a 8 semanas.
    - Con tan pocos días, el IC95 del Sharpe anual es de ±4 a ±9 (§3.3): no distingue habilidad de
      suerte.
- **Sí está bien establecido:**
  - Los LLM **memorizan** datos financieros anteriores a su corte de entrenamiento.
    - Un backtest sobre esas fechas no es evidencia.
    - Ni las instrucciones ni el enmascarado lo arreglan.
  - Las ventajas publicadas **se encogen** con ventanas largas, universos amplios y costes.
  - Las cadenas multiagente **se dejan manipular** con noticias o posts envenenados.
  - Su **gestión de riesgo es mala**: los controles tienen que vivir fuera del modelo.
- **Uso recomendado [OPINIÓN]:**
  1. **Comité previo a la sesión que solo puede vetar entradas nuevas.**
     - Funciona primero **en sombra**.
     - Cada recomendación queda registrada antes de conocerse el resultado.
  2. **Asistente que redacta y critica las hipótesis** de las combinaciones del usuario.
     - No ve resultados fuera de muestra.
     - Cada variante que se pruebe consume presupuesto de ensayos.
  3. **Redactor de explicaciones a partir del journal.**
  - **Lo que nunca hace:**
    - dimensionar, abrir o cerrar posiciones, ni tocar límites (principio III);
    - servir de evidencia mediante un backtest con fechas anteriores a la publicación del modelo
      (principio I).

## Cómo leer este documento

- **Etiquetas:**
  - **[EVIDENCIA]**: URL o `archivo:línea`.
  - **[CÁLCULO]**: cálculo propio; las fórmulas están en el apéndice.
  - **[OPINIÓN]**: juicio argumentado.
  - **[VERIFICAR]**: no se pudo confirmar.
- **Cómo se buscó.** Solo con búsqueda web el 2026-11-30.
  - WebFetch no pudo abrir **arxiv.org, huggingface.co ni dev.to**: no resuelven desde este
    entorno. Por eso **no leí ningún PDF**.
  - Las cifras salen de los resúmenes y extractos que devuelve el buscador.
  - Las que vienen de resúmenes de terceros (alphaXiv, EmergentMind, Moonlight, prensa) llevan
    [VERIFICAR].
- **El código del fork se leyó como datos**, en la copia de solo lectura de v0.7.1. Se cita como
  `v0.7.1:<archivo>:<línea>`, igual que en el doc 02. No se instaló ni se ejecutó nada.
- **Revisión por pares.** Casi todas las fuentes son preprints. Solo están revisados:
  - CryptoTrade (EMNLP 2024);
  - InvestorBench (ACL 2025);
  - DeepFund (NeurIPS 2025, Datasets & Benchmarks);
  - FINSABER (aceptado en KDD 2026, según el listado de su versión 4 en arXiv).

## 1. El paper de TradingAgents (arXiv 2412.20138)

| Aspecto | Qué consta | Etiqueta |
|---|---|---|
| Autores y versiones | Xiao, Sun, Luo y Wang (UCLA, MIT y Tauric Research). v1 del 2024-12-28; v6 del 2025-04-15. alphaXiv muestra además una v7 (2412.20138v7) que no se revisó [VERIFICAR]. | [EVIDENCIA: listado de arXiv vía buscador] |
| Qué evalúa | El grafo multiagente decide a diario comprar, vender o mantener acciones de EE. UU. | [EVIDENCIA] |
| Activos | La tabla de resultados cubre **3 acciones: AAPL, GOOGL y AMZN**. El texto describe un dataset con más empresas (Apple, Nvidia, Microsoft, Meta, Google…). | [EVIDENCIA, resúmenes] |
| Periodo | **Ambiguo.** Según el buscador, el texto del paper da del 1 de enero al 29 de marzo de 2024; otros resúmenes hablan de una simulación de junio a noviembre de 2024. La réplica de dev.to usa del 2024-06-19 al 2024-11-19 (unas 105 sesiones). Una tabla de revisión de la literatura lo clasifica como "3 meses, 3 acciones". | [VERIFICAR en el PDF y la fuente de la tabla] |
| Métricas | Rentabilidad acumulada (CR), rentabilidad anualizada (ARR), Sharpe (SR) y drawdown máximo (MDD). | [EVIDENCIA] |
| Baselines | Comprar y mantener (B&H), MACD, KDJ+RSI, ZMR (reversión a la media) y cruce de SMA. | [EVIDENCIA: §5.1, citado por el buscador] |
| Resultado publicado | CR del 26.62 % (AAPL), 24.36 % (GOOGL) y 23.21 % (AMZN). SR de 8.21, 6.39 y 5.60. MDD entre 0.91 % y 2.11 %. | [EVIDENCIA: pith.science y tauric.ai, vía buscador] |
| Tamaño de muestra | 3 tickers × unas 60-105 sesiones, en **una sola ejecución, sin repetir con otras semillas**. | [EVIDENCIA secundaria (pith.science); VERIFICAR] |
| Costes | Los resúmenes no mencionan comisiones ni slippage. | [VERIFICAR] |

**Problemas.**
1. **La muestra es pequeña** [CÁLCULO]. Con unas 105 sesiones, el error estándar del Sharpe anual es
   de 1.55-1.65 (IC95 ±3.0-3.2), y eso suponiendo rendimientos iid. Una revisión indica que el propio
   paper atribuye en una nota el Sharpe más alto a una ventana "con pocos retrocesos" (consultance.ai)
   [EVIDENCIA secundaria; VERIFICAR]. El paper no da el número de operaciones [VERIFICAR].
2. **El baseline es dudoso.**
   - Un blog recalculó B&H de AAPL: **+9.12 %**, frente al **−5.23 %** del paper. Si es cierto, la
     ventaja sobre B&H en AAPL está inflada en unos 14 pp [CÁLCULO: 9.12 − (−5.23) = 14.35]. Es un
     blog, no una réplica formal [EVIDENCIA secundaria; VERIFICAR].
   - [CÁLCULO] Pero el +9.12 % corresponde a la ventana del 2024-06-19 al 2024-11-19
     (226.83 / 207.88). Si la ventana del paper es enero-marzo de 2024, el blog compara periodos
     distintos y **los 14 pp no se sostienen**. Depende de aclarar la ventana.
   - No pude recalcularlo: las APIs de datos están bloqueadas.
3. **No hay costes ni repetición** (con otras semillas o en otros periodos) [VERIFICAR].
4. **Look-ahead del modelo.**
   - El issue #805 del repositorio plantea que el conocimiento de preentrenamiento filtre el futuro
     al backtest [EVIDENCIA: issue, leído solo en el extracto del buscador].
   - No consta qué fecha de corte tenían los modelos usados respecto de la ventana [VERIFICAR].
5. **Lo que dicen los propios autores** [EVIDENCIA]:
   - "designed for research purposes. Trading performance may vary based on … backbone language
     models, model temperature, trading periods, the quality of data, and other non-deterministic
     factors" (v0.7.1:README.md:78).
   - El `run_backtest` del fork:
     - "evaluates decision quality. It is not a portfolio simulator" (v0.7.1:tradingagents/backtest.py:9);
     - "One model sampling per cell, and text feeds are not archived, so these figures are
       indicative rather than repeatable" (backtest.py:124-125).
   - "no setting makes LLM output bit-identical across runs" (v0.7.1:tradingagents/default_config.py:112-116).
6. **El backtest del fork no sirve como evidencia del gate** [CÁLCULO + OPINIÓN]. Coincide con el
   doc 01 (§0.4 y §4). Le falta:
   - **costes**: 0 coincidencias de `cost|commission|slippage|fee` en `backtest.py` y
     `memory/settlement.py`;
   - **control del corte de entrenamiento**: 0 coincidencias de `knowledge cutoff`/`training cutoff`
     en `tradingagents/`. La corrección de CHANGELOG.md:403-404 solo ancla los prompts a la fecha de
     la ejecución;
   - **inputs archivados**: backtest.py:124;
   - **un benchmark de cripto**: SPY por defecto (doc 02, §2.2).

## 2. Réplicas y críticas independientes

| Fuente | Qué hicieron | Resultado | Etiqueta |
|---|---|---|---|
| **The Alpha Illusion** (arXiv 2605.16895, mayo de 2026) | Réplica de TradingAgents y QuantAgent durante **1 año**, con cartera equiponderada de TSLA, NVDA, KO, XOM y MSTR, 100 000 USD y costes que incluyen comisión y **tokens**. | B&H termina en 104.8k. TradingAgents, en **106.4k bruto y 102.3k neto**. QuantAgent, en 81.4k / 77.9k. **B&H neto supera a ambos en 4 de 5 tickers**; la excepción es MSTR, donde B&H cayó un −48.31 %. | [EVIDENCIA, alphaXiv: se confirman el periodo 2025-2026, la cartera, los 100 000 USD, el neto con comisión, tokens, spread e impacto, y que TradingAgents queda por debajo de B&H en 4 de 5 (alphaXiv da un Sharpe de 0.43 → 0.22; VERIFICAR qué compara). Las cifras en miles no aparecieron: VERIFICAR] |
| ídem | — | Neto, TradingAgents queda −2.5k frente a B&H. La fricción le cuesta 4.1k (4.1 % del capital al año). | [CÁLCULO sobre las cifras anteriores] |
| ídem | Postura | El alpha publicado no debe tratarse como evidencia de despliegue mientras no supere pruebas de integridad temporal, fricciones, robustez contrafactual, incertidumbre del Sharpe en ventanas cortas y *narrative fitting*. Propone un protocolo mínimo de reporte (P1-P6). | [EVIDENCIA, resumen] |
| **FINSABER** (arXiv 2505.07078, KDD 2026) | Backtest 2004-2024 con más de 100 símbolos, controlando supervivencia, look-ahead y data snooping. | Las ventajas publicadas "se deterioran significativamente" al ampliar el universo y el periodo. Las estrategias LLM son **demasiado conservadoras en mercados alcistas y demasiado agresivas en bajistas**. | [EVIDENCIA, resumen] |
| **Profit Mirage** (arXiv 2510.07920) | Agentes evaluados antes y después del corte de entrenamiento; FinLake-Bench con 2 000 preguntas históricas. | Los beneficios **se desploman al pasar el corte**: incluso el mejor agente pierde la mitad. Lo atribuyen a la fuga de información dentro del propio LLM. Además, GPT-4o acierta más del 85 % de FinLake-Bench, lo que se lee como memorización. | [EVIDENCIA, extractos de arXiv 2510.07920 (2025-10-09)] |
| **KTD-Fin / From Knowing to Doing** (arXiv 2605.28359) | CSI300, 2024-2026, con ticker y fecha enmascarados; atribución estilo Barra. | La mayor parte del rendimiento es **exposición pasiva a mercado y estilos**. Según un resumen de terceros, 9 de 10 agentes tienen alpha de selección negativo. Los modelos de factores de Qlib tuvieron mejor riesgo/rendimiento. | [EVIDENCIA; el 9/10 y lo de Qlib, VERIFICAR] |
| **Gençay** (arXiv 2608.27734) | Descubrimiento de estrategias con LLM, con fuga imposible por construcción y deflación por número de ensayos. Dos universos, dos modelos, hasta 100 candidatos y 5 repeticiones. | **Un oráculo con look-ahead plantado (Sharpe 35) sobrevive al DSR y al PBO.** Ninguna estrategia descubierta por el LLM quedó certificada; solo las primas de riesgo pasivas pasaron. | [EVIDENCIA, resumen] |
| **Hard to Fool** (arXiv 2611.06607) | Bucle de investigación con LLM acotado: el modelo propone datos, no código; el holdout se gasta una vez; se rechazan hipótesis duplicadas. Unas dos docenas de campañas. | Su salida más común es **un "no" bien documentado**. | [EVIDENCIA, resumen] |
| **Trading Agents or Market Crashers?** (arXiv 2609.19705) | Auditoría FARSIGHT de 15 esquemas académicos. | 12 de 15 fallan al menos una métrica de robustez y los 15 tienen al menos una debilidad de seguridad. **Ninguno de los 7 con código publicado aplica stop-loss ni límite de posición fuera del LLM.** Conclusión: "estos controles pertenecen fuera del modelo". | [EVIDENCIA: el SoK existe (2026-09-17) y evalúa robustez y seguridad. VERIFICAR: en la verificación no aparecieron ni el 12/15 ni el 0/7] |
| **TradeTrap** (arXiv 2512.02261) | Perturbaciones aisladas por componente en backtest. | Perturbaciones pequeñas se propagan: concentración extrema, exposición desbocada y drawdowns. Un resumen da rentabilidad del 7.81 % → 0.89 % y Sharpe de 5.72 → 0.29. | [EVIDENCIA; cifras, VERIFICAR] |
| **Poisoning Agentic Alpha** (arXiv 2608.24069) | Ataques por rol a una cadena de analista, investigador, trader y gestor de riesgo, **la estructura de TradingAgents**: noticias envenenadas, inyección en posts, investigador adversario y *jailbreak* del gestor de riesgo. | Con solo un **10 % de inputs envenenados**, cambia la percepción del sistema. Según un trabajo posterior, ninguna arquitectura es robusta por sí misma. | [EVIDENCIA, resumen] |
| **Adversarial News** (arXiv 2601.13082) | Titulares manipulados con homoglifos y texto oculto. | Alrededor de un −3 % de rentabilidad tras un solo día de noticias adversarias, en una simulación de 14 meses. | [EVIDENCIA; VERIFICAR] |

## 3. Benchmarks y competiciones

### 3.1 Benchmarks sobre históricos (backtest)

| Benchmark | Mercado y periodo | Resultado | Limitaciones |
|---|---|---|---|
| **StockBench** (arXiv 2510.02209) | 20 valores de peso alto del Dow Jones, unos 4 meses, decisión diaria. | **La mayoría de modelos no bate el B&H equiponderado.** Casi todos empeoran al pasar de 5 a 30 acciones [EVIDENCIA; el escalado, VERIFICAR]. | Sin costes, slippage ni liquidez (lo dicen los autores); una sola ventana. |
| **InvestorBench** (arXiv 2412.18174, ACL 2025) | Acciones, cripto y ETF; 13 LLM. | No pude confirmar los resultados por modelo [VERIFICAR]. | Históricos: expuesto al look-ahead del §4. |
| **CryptoTrade** (arXiv 2407.09546, EMNLP 2024) | BTC, ETH y SOL diarios, con GPT-4 y GPT-4o, en tramos alcistas, laterales y bajistas. | El resumen afirma superioridad. El cuerpo dice que supera a las series temporales (Informer, PatchTST) y que es **comparable al MACD**. En el tramo alcista de ETH, B&H ganó un 22.59 % y CryptoTrade unos 3 pp más. Un trabajo posterior del mismo grupo (arXiv 2410.12464) dice que **las señales tradicionales rinden mejor en la mayoría de condiciones**. | Diario, no intradía; históricos. |
| **FINSABER** | Ver §2. | — | — |

### 3.2 Evaluaciones hacia delante y competiciones en vivo

| Evaluación | Mercado y duración | Resultado | Etiqueta |
|---|---|---|---|
| **DeepFund**, "Time Travel is Cheating" (arXiv 2505.11065, NeurIPS 2025, Datasets & Benchmarks) | Acciones; **24 días** en vivo [VERIFICAR]. | **Solo Grok 3 mini Beta acabó en positivo (+1.1 %)** [VERIFICAR]. Los demás tuvieron pérdidas netas, incluidos DeepSeek-V3 y Claude 3.7 Sonnet. | [EVIDENCIA, resumen: las pérdidas de DeepSeek-V3 y Claude 3.7 Sonnet. Los 24 días y el +1.1 % no aparecieron en la verificación] |
| **LiveTradeBench** (arXiv 2511.03628) | Acciones de EE. UU. y Polymarket; **50 días** en vivo; 21 LLM. | **Un buen puesto en LMArena no implica mejores resultados.** Un resumen de terceros da ρ ≈ 0.05 en acciones, ρ ≈ −0.38 en Polymarket y una correlación del Sharpe entre los dos mercados ≈ 0. | [EVIDENCIA: resumen de arXiv y alphaXiv (Yu, Li y You, noviembre de 2025)] |
| **AI-Trader** (arXiv 2512.10971) | Acciones de EE. UU., acciones A de China y cripto, en vivo; 6 LLM. | La capacidad general **no se traslada** al trading. La mayoría logra rentabilidades pobres y gestiona mal el riesgo; el control de riesgo decide la robustez. Un resumen da −18.63 % para Gemini en cripto. | [EVIDENCIA; cifra, VERIFICAR] |
| **Agent Market Arena** (arXiv 2510.11695) | Acciones (TSLA…) y cripto (BTC, ETH) en vivo; unos 2 meses, según el resumen. | Es el más favorable: los agentes **a menudo baten a B&H** y la arquitectura pesa más que el modelo. Pero los resultados varían mucho por activo; un agente tipo hedge fund perdió en BTC. Ejemplo: InvestorAgent con GPT-4.1 logró +40.83 % y Sharpe 6.47 en TSLA. | [EVIDENCIA secundaria; VERIFICAR] |
| **Alpha Arena, temporada 1** (nof1; del 2025-10-18 al 2025-11-03) | **Perpetuos cripto en Hyperliquid**; 6 modelos con 10 000 USD reales cada uno; mismo prompt y mismos datos. | Qwen3 Max **+22.3 %** (12 231.82 USD) y DeepSeek V3.1 **+4.89 %**; **4 de 6 con pérdidas**. Para Claude Sonnet 4.5 y Grok 4 hay dos series: ≈ −42 % y ≈ −58 % (5 799 y 4 208 USD, según forklog) o −30.81 % y −45.3 % (según iWeaver). Gemini 2.5 Pro −56.71 % y GPT-5 entre −59 % y −63 % según el medio. | [EVIDENCIA, prensa: Qwen y "4 de 6". VERIFICAR el resto: nof1 no publicó una clasificación final] |
| ídem | — | Media simple de los 6: **≈ −32 %** con la primera serie y **≈ −28 %** con la segunda [CÁLCULO]. Según Datawallet, el apalancamiento llegó a 12-17x (por ejemplo, Qwen3 Max 16.7x con 1 565 USD en comisiones) [VERIFICAR]. | — |
| ídem | Lo que reconoce nof1 | Sesgo del prompt, muestra pequeña, **falta de rigor estadístico** y periodo corto. Los buenos resultados "pueden deberse a la suerte". Una sola ejecución no declara al mejor modelo. Además, las primeras pruebas "murieron por costes": muchas idas y vueltas, ganancias pequeñas y comisiones mayores que el edge. | [EVIDENCIA, recogido por forklog y moby.win; VERIFICAR la redacción] |
| **Alpha Arena, temporada 1.5** (desde el 2025-11-19; acciones de EE. UU.) | 4 formatos de competición. | Ganó el "modelo misterioso" (Grok 4.20), con un +12 % de media; después GPT-5.1 y Gemini 3. Qwen3 Max, campeón de la temporada 1, perdió en los 4 formatos. Una fuente dice que **solo 6 de 32 entradas acabaron en positivo**. | [EVIDENCIA, prensa; VERIFICAR] |
| **Flotas en producción** (arXiv 2609.05663; "seis meses" según el título, de junio a agosto de 2026 según Hugging Face [VERIFICAR]) | 3 505 vaults en Base y entre 500 y 599 agentes en **perpetuos de Hyperliquid**. | **Sin edge direccional.** La flota DXAP no es rentable y queda por detrás de un benchmark minorista equivalente de Hyperliquid: 41 % frente a 50 % de idas y vueltas ganadoras. **Apalancamiento mediano de 5x en todos los sextiles de volatilidad**, determinado sobre todo por un control de riesgo de la interfaz, no por el texto de la estrategia. Una posición de ese control con el 11 % del libro concentra el 62 % de las liquidaciones. Los modelos punteros son estadísticamente indistinguibles en 416 escenarios repetidos. Los autores recomiendan poner un bracket en la ruta de la orden y escalar el apalancamiento con la volatilidad realizada. | [EVIDENCIA, resumen] |

### 3.3 ¿Cuánto dicen ventanas tan cortas? [CÁLCULO]

Error estándar del Sharpe anualizado con rendimientos iid (Lo 2002). La fórmula está en el apéndice.

| Evaluación | Observaciones | Error estándar del Sharpe anual | IC95 |
|---|---|---|---|
| Alpha Arena T1 | 17 días (cripto, 365 al año) | 4.63 | ±9.1 |
| DeepFund | 24 sesiones [VERIFICAR] | 3.24 | ±6.4 |
| Agent Market Arena (Sharpe 6.47) | ~42 sesiones | ≈ 2.5 | ≈ ±5 |
| LiveTradeBench | 50 sesiones | 2.24 | ±4.4 |
| Paper de TradingAgents (Sharpe 0 / 8.21) | ~105 sesiones | 1.55 / 1.65 | ±3.0 / ±3.2 |
| Réplica de 1 año (Alpha Illusion) | 252 sesiones | 1.00 | ±2.0 |

- **Cuánto historial hace falta** (una cola, 5 %):
  - Sharpe anual de 1: unas 682 sesiones (**2.7 años**).
  - Sharpe de 0.5: unos **10.8 años**.
- Es la misma conclusión del informe E10: "4 semanas de demo dan t ≈ 0.11"
  (`docs/research/results/FINAL_REPORT.md`, §4).
- **Ninguna evaluación en vivo publicada tiene potencia para separar habilidad de suerte.**

## 4. Look-ahead y memorización de los LLM en finanzas

| Fuente | Hallazgo | Etiqueta |
|---|---|---|
| **Glasserman y Lin** (arXiv 2309.17322) | Separan el look-ahead del **efecto distracción**: lo que el modelo sabe de la empresa empeora la lectura del sentimiento. Anonimizar los titulares mejoró el backtest dentro de muestra con GPT-3.5; los autores sugieren que también puede ayudar fuera de muestra. | [EVIDENCIA, resumen] |
| **Lopez-Lira, Tang y Zhu**, "The Memorization Problem" (arXiv 2504.14765) | Los LLM recuerdan **valores exactos** de variables económicas anteriores a su corte e identifican casi perfectamente la fecha de portadas importantes. **Ocultar fechas y entidades no basta**: reconstruyen la entidad con muy poco contexto. Antes del corte no se puede distinguir predicción de memoria. | [EVIDENCIA, resumen] |
| **Gao, Jiang y Yan** (arXiv 2512.23847) | Test estadístico (*Lookahead Propensity*): el poder predictivo se amplifica en los pares empresa-fecha más probables en el entrenamiento y **pierde significación después del corte**. | [EVIDENCIA, resumen] |
| **FinCAD**, "Summoning the Oracle to Slay It" (arXiv 2605.24564) | "Look-ahead paramétrico": un modelo con corte en 2025 ya "sabe" 2010-2020. La corrección en inferencia reduce hasta un **67.1 %** los rendimientos de backtest en fechas memorizadas; esa cifra sale de cinco LLM de 7-14B sobre cinco megacaps. En 11 LLM, la correlación de Spearman entre los rankings de Sharpe dentro y fuera de muestra pasa de 0.779 a 0.846. | [EVIDENCIA, resumen. Que sea "sobre el S&P 500" no aparece en lo consultado: VERIFICAR] |
| **FinDendro**, "LLMs Don't Know What They Know" (arXiv 2611.06808) | En la mayoría de modelos punteros, lo que el modelo dice saber **subestima lo que sabe**. **Ni la autodeclaración, ni las instrucciones, ni el corte declarado certifican** que un backtest dentro de la ventana de entrenamiento esté libre de fuga: hay que medirlo con su comportamiento. | [EVIDENCIA, resumen] |
| **ExAnte** (arXiv 2505.19533) | Con prompts que imponen la fecha de corte, los LLM siguen usando conocimiento posterior. | [EVIDENCIA, resumen] |
| **Profit Mirage** (arXiv 2510.07920) | Ver §2: el beneficio se desploma al pasar el corte. | [EVIDENCIA, resumen] |
| **ChronoBERT y ChronoGPT** (arXiv 2502.21206) | Contrapunto: modelos entrenados año a año sin datos futuros. En su prueba de *asset pricing* el sesgo fue **modesto**, pero los autores advierten que depende del modelo y de la aplicación. | [EVIDENCIA, resumen] |

**Consecuencias para nosotros:**
1. Un backtest de un LLM sobre fechas anteriores a la publicación del modelo **no es evidencia**
   (principios I y II), aunque la capa de datos sea causal.
   - La causalidad de datos de v0.7.1 (doc 02, §2.2) **no protege del look-ahead paramétrico**, que
     está en los pesos.
2. **Cota práctica y verificable** [OPINIÓN]:
   - Solo cuentan las fechas **posteriores a la publicación del snapshot del modelo**: nadie entrena
     con datos posteriores a su propio lanzamiento.
   - No vale el corte que declara el proveedor (FinDendro).
   - Tampoco valen alias como `*-latest`, porque cambian de pesos sin aviso.
3. **El DSR y el PBO de nuestro gate no detectan una fuga** (Gençay). La causalidad se garantiza por
   construcción: velas cerradas, inputs fechados y archivados y test de truncado.
4. **TradFi es el caso peor** [OPINIÓN]. Las grandes tecnológicas de EE. UU. son las entidades más
   memorizadas:
   - FinCAD mide el sesgo en megacaps;
   - el efecto crece en los pares empresa-fecha más presentes en el entrenamiento (2512.23847).

## 5. Qué está demostrado y qué no

**Escala:**
- *Fuerte*: 3 o más fuentes independientes con métodos distintos.
- *Moderada*: 1-2 fuentes, o solo resúmenes de terceros.

| # | Afirmación | Estado | Fuerza | Fuentes |
|---|---|---|---|---|
| D1 | Los LLM recuerdan datos financieros anteriores a su corte, y eso infla los backtests en esas fechas. | **Demostrado** | Fuerte | 2504.14765, 2512.23847, 2510.07920, 2605.24564, 2611.06808 |
| D2 | Ni instrucciones, ni corte declarado, ni enmascarado eliminan ese sesgo de forma fiable. | **Demostrado** | Moderada-fuerte | 2504.14765, 2611.06808, 2505.19533 |
| D3 | Las ventajas publicadas se encogen o desaparecen con ventanas largas, universos amplios, costes o fechas posteriores al corte. | **Demostrado** | Fuerte | FINSABER, Alpha Illusion, Profit Mirage, StockBench, KTD-Fin |
| D4 | En vivo, la mayoría de agentes LLM no bate un benchmark pasivo, y su ranking no se predice por la capacidad general del modelo. | **Bien respaldado** (ventanas cortas) | Moderada | Lo primero: DeepFund, AI-Trader, Alpha Arena, 2609.05663. Lo segundo: LiveTradeBench, AI-Trader. AMA discrepa en parte. |
| D5 | Las cadenas multiagente se dejan manipular con datos envenenados o agentes adversarios, y las perturbaciones acaban en concentración y drawdowns. | **Demostrado** (simulación y backtest) | Moderada-fuerte | 2608.24069, 2512.02261, 2601.13082, 2609.19705 |
| D6 | La gestión de riesgo del LLM es débil: conservadora en mercados alcistas, agresiva en bajistas y con un apalancamiento que no se ajusta a la volatilidad. | **Bien respaldado** | Moderada | FINSABER, AI-Trader, 2609.05663, 2609.19705 |
| D7 | El DSR y el PBO no detectan una fuga de información. | **Demostrado** con un caso construido | Moderada (un paper) | 2608.27734 |
| N1 | TradingAgents, o cualquier marco multiagente, tiene un edge neto y persistente. | **No demostrado** | — | §1 y §2 |
| N2 | Los agentes LLM aportan en cripto intradía o en perpetuos. | **No demostrado**; la evidencia es negativa o anecdótica | — | Alpha Arena T1, 2609.05663, CryptoTrade, AI-Trader |
| N3 | El debate multiagente supera a un LLM único o a reglas simples. | **No demostrado** | — | AMA (~2 meses); CryptoTrade ≈ MACD |
| N4 | Las calificaciones o "confianzas" del agente son probabilidades calibradas. | **Sin estudios que lo midan** | — | [VERIFICAR] |
| N5 | Un veto de un LLM mejora una estrategia de reglas. | **Sin estudios preregistrados**; es una hipótesis que hay que probar | — | [VERIFICAR] |
| P1 | El sentimiento de titulares puntuado por un LLM predijo rendimientos diarios de acciones de EE. UU. (más en small caps y tras malas noticias), y el efecto **cae a medida que se extiende el uso de LLM**. | Evidencia positiva **acotada** | Moderada | Lopez-Lira y Tang (2304.07619). Son acciones diarias, no cripto intradía [VERIFICAR la ventana respecto del corte]. |
| P2 | Algunos agentes en vivo baten a B&H en algunos activos y ventanas. | Evidencia positiva **débil** | Débil | AMA; híbrido LLM + reglas en FinMMEval 2026 (alphaXiv 2607.12233). IC95 del Sharpe ≈ ±5. |

**Lectura [OPINIÓN].** Encaja con lo que ya sabíamos:
- noticias como **filtro de riesgo, no como señal** (`docs/daytrade/RESUMEN_INVESTIGACION.md`, §4);
- todo el cripto diario en **nivel C** (`FINAL_REPORT.md`, §0).

Un LLM no convierte una estrategia de nivel C en una de nivel A. Su valor plausible está en:
- **restar riesgo**;
- **mejorar la calidad de las hipótesis**;
- **explicar**.

Y ese valor también hay que medirlo.

## 6. Cómo usar los agentes en nuestro sistema [OPINIÓN, propuesta para la spec]

### 6.1 De la evidencia a reglas de diseño

| Evidencia | Regla | Principio |
|---|---|---|
| D1, D2 | Solo es evidencia lo registrado **hacia delante**, con fecha posterior a la **publicación del snapshot** fijado. El `run_backtest` del fork no es evidencia. Se prohíben los alias que cambian de pesos. | I, II |
| D3 | Toda evaluación es **neta** de costes de trading **y de tokens**. Se compara contra nulos (veto aleatorio a la misma tasa, "nunca vetar" y un filtro determinista barato), con preregistro y DSR con la N del log. | I |
| D4 | El modelo no se elige por rankings generales. Cada combinación (modelo, prompt, analistas, correspondencia, k muestras) es **un ensayo**. **Cambiar de modelo reinicia el registro.** El fork ya retiró modelos (v0.7.1:CHANGELOG.md:399-400), así que el registro útil puede acortarse por obsolescencia. | I |
| D5 | El LLM **solo puede restar riesgo**: en el peor caso, no se opera. Entradas en lista blanca, saneadas y archivadas; salida validada contra un enum cerrado. | III |
| D6 | Tamaño, apalancamiento (≤ 3x aislado), stops y kill-switch siguen en código determinista. El proceso del LLM **no recibe herramientas** de órdenes ni de configuración. | III, VI |
| D7 | La causalidad se garantiza por construcción: velas cerradas de Binance, inputs con marca de tiempo y hash, y test de truncado. | II |
| Variabilidad (default_config.py:112-116) | Temperatura `None` (doc 01, §9.4), salvo que el modelo admita fijarla; los de razonamiento la ignoran. La variabilidad se mide guardando k muestras y su autoconsistencia. | IV |
| N4 | La calificación es una **puntuación**, no una probabilidad. | VIII |

### 6.2 Papel A: comité previo a la sesión, solo veto

- **Cuándo:**
  - una vez por día UTC, tras el cierre diario, para cada moneda del universo;
  - con fecha de análisis igual al último día cerrado (como en el doc 02, §7.2);
  - vale para ese día UTC.
- **Entradas:**
  - velas cerradas de **nuestro pipeline de Binance**: no Yahoo `BTC-USD` (doc 02, §2.2);
  - noticias de fuentes en lista blanca, archivadas con URL, hora y hash. El fork no archiva sus
    feeds (backtest.py:124), así que lo hace nuestro envoltorio;
  - **en la fase 1, sin Reddit ni StockTwits**: son la entrada más manipulable en cripto (D5).
    Activarlos más tarde es otro ensayo.
- **Salida:**
  - la calificación de v0.7.1 y su traducción **determinista** a un enum cerrado;
  - el LLM no escribe ninguna cifra que use el bot.

  | Calificación | Acción |
  |---|---|
  | Sell, Underweight | `VETO_LONG` ese día (doc 02, §7.2) |
  | Hold | ninguna; vetar largos con `Hold` sería otra variante (doc 01, §9) |
  | Buy, Overweight | ninguna; `VETO_SHORT` solo como variante (ensayo aparte, solo en futuros) |
  | `REVIEW`, error, timeout o salida inválida | ninguna, con alerta |

- **"Reducir tamaño":**
  - no entra en la fase 1 (YAGNI): el veto binario es más fácil de evaluar.
  - Si se añade, sería un enum `REDUCE` que el motor de riesgo traduce a un multiplicador fijo de
    `config/risk_limits.yml` (por ejemplo, el modo "mitad de riesgo"). El número nunca lo da el
    LLM.
  - Aun así, es un camino por el que el LLM, y el texto externo que lee, cambia el tamaño, aunque
    solo a la baja. Ese multiplicador es el del drawdown del 10 % y se aplica a toda la cartera a
    través del kill-switch (`config/risk_limits.yml:23-26`; `apps/live/kill_switch.py:498`;
    `apps/live/portfolio_executor.py:236`): una noticia sobre una moneda podría bajar el riesgo de
    todas, y no está definido cómo se acumula con el drawdown. Es limítrofe con el principio III.
  - Cuenta como ensayo aparte, con diseño propio, y pasa el Constitution Check del principio III.
- **Efecto:**
  - **Fase 1 (sombra):** ninguno.
  - **Fase 2:** solo si pasa la prueba preregistrada (§6.6). Bloquea **entradas nuevas** en la
    dirección vetada. Nunca cierra posiciones, nunca mueve stops, nunca amplía nada.
  - **Cómo se implementa** (doc 04 §1.2): como una máscara **posterior** al dimensionado que solo
    impide aumentar la exposición larga. Poner a cero la señal antes de dimensionar haría que el
    objetivo de volatilidad reescalara las demás monedas: un texto externo **agrandaría** posiciones
    ajenas.
- **Qué pasa si falla** (precisa el doc 02, §7.2): la política tiene que coincidir con la
  configuración que pasó el gate.
  - Si el gate se pasó **sin** veto, la caída del comité deja el sistema en la configuración
    validada: se opera sin veto y salta una alerta. Así una API externa no se convierte en un punto
    único de fallo.
  - Si el veto **forma parte** de lo validado, o si la estrategia base no pasó el gate por sí sola,
    la caída bloquea las entradas nuevas, igual que un calendario desactualizado.
  - Hoy todo el cripto diario está en nivel C (`FINAL_REPORT.md` §0), así que la única opción
    aplicable sería esta última.
- **Coste:**
  - **Llamadas** [CÁLCULO]:
    - unas 15-17 por decisión cripto con 3 analistas (desde 11 si ningún analista llama a
      herramientas; máximo ≈ 55, más las reflexiones; doc 01, §3.2);
    - con 10 monedas, **≈ 150-170 llamadas al día**.
  - **USD:**
    - el doc 01 (§3.4) estima ≈ 0.05-0.36 USD por decisión, es decir ≈ 15-107 USD al mes, según los
      modelos;
    - k muestras multiplican el coste por k;
    - [VERIFICAR] midiéndolo en sombra.
  - **Techo:** se preregistra un techo mensual. Si se supera, ese día no se ejecuta: no hay efecto,
    y la ausencia queda en el journal.
- **Memoria del fork:**
  - El log de decisiones inyecta en los prompts futuros "lecciones" de decisiones ya liquidadas
    (v0.7.1:tradingagents/graph/trading_graph.py:130-138 y default_config.py:86-90). Eso hace que
    el sistema evaluado cambie con el tiempo.
  - **Fase 1: memoria efímera** (doc 01, §9.4), o un log propio del comité, sin "cross-ticker
    lessons" y con su hash registrado en cada ejecución. Lo que se elija va al preregistro.
- **Horizonte:**
  - La calificación mira 5 sesiones (`holding_period_days`, default_config.py:180), pero el veto
    afecta a operaciones intradía.
  - Se registran las dos cosas, pero **la métrica de decisión es el R neto de las operaciones del
    día**, no el alpha a 5 días contra SPY.

### 6.3 Papel B: asistente para redactar y criticar hipótesis

- **Herramienta:**
  - Una **skill de Claude Code del repositorio** (por ejemplo, `thesis-review`), no TradingAgents,
    que está pensado para un par ticker-fecha.
  - Puede reutilizar el patrón de debate alcista/bajista y las definiciones de v1.0.1 como
    referencia (doc 02, §7.3).
- **Entradas:**
  - la idea del usuario;
  - la constitución;
  - `RESUMEN_INVESTIGACION.md` y `FINAL_REPORT.md`;
  - del TrialsLog, **solo el número de ensayos usados**, nunca métricas fuera de muestra.
- **Salida: un borrador de preregistro** con:
  - la hipótesis y su **mecanismo económico** (quién está al otro lado);
  - reglas ex-ante, con los grupos "tipo de día → combinación" definidos antes de ver resultados
    (`DECISIONES_USUARIO.md`, 2026-11-13);
  - parámetros fijos, universo y costes ×1 y ×2;
  - benchmarks nulos;
  - efecto mínimo y potencia (§6.6);
  - qué resultado la refutaría;
  - **choques con lo ya medido**. Por ejemplo:
    - PDH/PDL y pivotes son folklore en nuestros tests;
    - en Binance, el coste es de 10-20 pb frente a un edge intradía publicado de 2-3 pb.
- **Crítica:** las cinco perspectivas del principio VII.
- **Barreras:**
  - **No ve resultados fuera de muestra ni el holdout.**
  - No lanza ensayos.
  - Cada variante que el usuario apruebe **entra en el TrialsLog** antes de ejecutarse.
  - Tras ver resultados no puede proponer retoques sin consumir ensayos nuevos.
  - El gate no se relaja.
- **Por qué** [EVIDENCIA]:
  - en una búsqueda conducida por LLM, el umbral de deflación sube más rápido que el mejor Sharpe
    dentro de muestra, y ninguna estrategia quedó certificada (2608.27734);
  - la deflación dentro del bucle puede ser explotada por la propia búsqueda (arXiv 2611.14539)
    [VERIFICAR detalle];
  - los bucles "difíciles de engañar" producen sobre todo "no" (2611.06607);
  - el riesgo de *narrative fitting* (2605.16895).

### 6.4 Papel C: explicaciones y briefing

- **Qué hace:**
  - redacta por qué el motor entró o no entró, a partir de los **campos del journal**;
  - el briefing diario de riesgo de noticias para el usuario.
- **Reglas:**
  - las cifras se copian del journal, el LLM no las calcula;
  - el texto queda marcado como generado por un LLM;
  - no tiene ningún efecto en las órdenes;
  - la explicación es una narración, no la causa de la decisión.

### 6.5 Lo que queda prohibido

- Calcular o sugerir tamaño, apalancamiento, stops u objetivos.
  - El trader y el gestor de cartera del fork hablan de "magnitude": **se descarta todo menos la
    calificación** (doc 02, §6).
- Abrir, cerrar o modificar órdenes.
- Reintentar una orden bloqueada.
- Editar límites o configuración.
- Usar un backtest del LLM con fechas anteriores a la publicación del snapshot, o el
  `run_backtest` del fork, como evidencia del gate.
- Presentar la calificación como probabilidad.
- Que el proceso del LLM tenga claves de exchange.
  - Corre en un proceso o venv aparte (doc 02, §7.1) y devuelve JSON.

### 6.6 Protocolo de evaluación hacia delante

1. **Preregistro**, antes de la primera ejecución en sombra, en la spec de integración. Fija:
   - modelo y snapshot, con su fecha de publicación;
   - proveedor y temperatura;
   - k muestras y la regla de agregación (por ejemplo, vetar solo si al menos 2 de 3 coinciden);
   - analistas y política de memoria;
   - hashes de prompts y configuración;
   - commit del fork (`c4544913`);
   - correspondencia calificación → acción;
   - métricas y nulos;
   - N mínima;
   - regla de decisión;
   - techo de coste;
   - condiciones de parada.
2. **Registro antes del resultado.** Cada ejecución escribe en el journal JSONL append-only:

   ```json
   {"type": "advisor_run", "ts_utc": "...", "session_date": "...", "symbol": "BTCUSDT",
    "advisor_commit": "c4544913", "model": "<provider>/<snapshot>", "model_release_date": "...",
    "config_hash": "...", "prompt_hash": "...", "inputs_hash": "...", "inputs_archive": "...",
    "samples": ["Underweight", "Hold", "Underweight"], "action": "VETO_LONG",
    "tokens": "...", "cost_usd": "...", "latency_s": "...", "effect": "shadow"}
   ```

   - Al cerrar el día se añade un `advisor_settlement` con:
     - las operaciones de la estrategia determinista afectadas, con su R neto;
     - el alpha a 5 días como dato secundario.
   - En sombra, todas las señales se ejecutan, así que **se observan tanto las operaciones que se
     habrían vetado como las permitidas**.
3. **Dónde se evalúa:** en **Binance Demo Trading** o en `dry_run`, sobre las señales de la
   estrategia determinista. Esto no exige dinero real.
4. **Métricas:**
   - **Primaria:** diferencia de R neto medio entre operaciones vetadas y permitidas, con costes ×1
     y ×2.
   - **Secundarias:**
     - qué parte del peor decil se veta, frente a lo que vetaría el azar;
     - qué parte del mejor decil se pierde;
     - estabilidad de la tasa de veto;
     - autoconsistencia entre las k muestras;
     - coste por día.
5. **Nulos:**
   - veto aleatorio a la misma tasa, con permutaciones **dentro de cada día**, porque las cripto se
     mueven juntas;
   - "nunca vetar";
   - un filtro determinista barato, por ejemplo de volatilidad. Así se ve si el LLM aporta algo que
     una regla no dé.
6. **Tamaño de muestra** [CÁLCULO]: σ = 1 R por operación, α = 5 % a una cola, potencia del 80 % y
   operaciones independientes.

   | Tasa de veto | Efecto (Δ R neto medio) | Vetadas | Permitidas | Total |
   |---|---|---|---|---|
   | 20 % | 0.1 R | 773 | 3 092 | 3 865 |
   | 20 % | 0.2 R | 194 | 773 | 967 |
   | 20 % | 0.3 R | 86 | 344 | 430 |
   | 30 % | 0.1 R | 884 | 2 061 | 2 945 |
   | 30 % | 0.2 R | 221 | 516 | 737 |
   | 30 % | 0.3 R | 99 | 229 | 328 |

   - **Plazos con la frecuencia real de los motores** (doc 04 §4.5): con ≈ 2.05 entradas al día
     (TREND), un efecto de 0.2 R necesita unos **470 días** y uno de 0.1 R unos **5.2 años**; con
     ≈ 1.29 al día (BRK4H), unos 750 días y 8.2 años.
   - Esas frecuencias cuentan cada orden, rebalanceos y stops incluidos
     (`apps/research/engine/portfolio_bt.py:282`), así que **los plazos reales serán más largos**.
   - Como las 10 monedas están correlacionadas, la N efectiva es menor y hacen falta más días
     [OPINIÓN].
   - **No se activa antes de alcanzar la N preregistrada**: nada de mirar los resultados a mitad de
     camino.
7. **Decisión:**
   - **Se activa** solo si se cumplen las dos condiciones:
     - la diferencia primaria es significativa tras la corrección de Holm entre variantes y con el
       DSR del log;
     - el veto supera al nulo aleatorio y al filtro determinista, con costes ×2 incluidos los tokens.
   - **Si no:** se queda como información en el journal o se retira. "No aporta" es un resultado
     válido (principio I).
8. **Revisión:**
   - mensual: tasa de veto, coste e incidencias;
   - cambio de modelo, de prompt o de fuentes: **ensayo nuevo y vuelta a la fase 1**.

### 6.7 Seguridad de las entradas (D5)

Las vías concretas de inyección del fork y sus mitigaciones mínimas están en el doc 01 (§6.5). Por
ejemplo, Reddit y StockTwits se interpolan sin escapar en el mensaje de sistema. Aquí solo se añade
lo que pide la evidencia externa:

- **Texto externo:** noticias, posts y la respuesta de cualquier API se tratan como **datos no
  confiables**:
  - se normaliza el Unicode (homoglifos) y se quita el texto oculto y el HTML;
  - se limita la longitud;
  - las fuentes van en lista blanca.
- **Corroboración:** una sola fuente solo genera una alerta. Una acción exige al menos 2 fuentes
  independientes. 2609.19705 echa en falta procedencia y corroboración en todos los esquemas que
  revisó.
- **Peor caso:** con el diseño de solo veto, un atacante puede, como mucho, **impedir operar**, que
  es un ataque a la disponibilidad. No puede abrir ni ampliar posiciones.
  - Una tasa de veto fuera de la banda preregistrada dispara una alerta y una revisión humana.
- **Aislamiento del proceso:** sin claves de exchange, sin escritura fuera de su directorio de
  resultados y sin herramientas de shell.
  - Esto sigue la auditoría de seguridad del fork, que es otra tarea.

### 6.8 Binance primero; TradFi después

- **Binance (spot y USDT-M):**
  - La evidencia en cripto es la más débil y la más negativa (N2):
    - en Alpha Arena, el apalancamiento llegó a 12-17x (Datawallet [VERIFICAR]);
    - en las flotas de Hyperliquid fue de 5x de mediana, con cualquier volatilidad;
    - nuestro techo es de 3x aislado y está en código.
  - Conclusión: el comité **no opera**, como mucho veta.
- **TradFi:**
  - Casi toda la evidencia publicada es de acciones de EE. UU.: StockBench, FINSABER, el paper de
    TradingAgents y Alpha Arena T1.5.
  - Justo ahí el look-ahead paramétrico es mayor, porque son las entidades más memorizadas (§4).
  - Para los activos TradFi que se evalúen en Binance valen las mismas reglas: solo cuenta lo
    registrado hacia delante y **ningún backtest de LLM sirve para elegir activos**.
  - Las noticias siguen siendo un filtro de riesgo determinista (calendario con fallo seguro); el LLM
    solo ayuda a leer y marcar eventos no programados.

## 7. Pendiente de verificar

- [VERIFICAR] **Paper de TradingAgents, en el PDF (v6 y v7):**
  - ventana exacta: ¿ene-mar o jun-nov de 2024?;
  - modelos usados y su corte de entrenamiento;
  - si descuenta costes;
  - número de operaciones;
  - B&H de AAPL publicado (−5.23 %) frente al recalculado (+9.12 %).
  - Hace falta permitir **arxiv.org** en la red de la sesión.
- [VERIFICAR] **The Alpha Illusion:** tablas por ticker, Sharpe bruto y neto, ventana y definición de
  P1-P6. El arnés está en `github.com/hj1650782738/Trading`.
- [VERIFICAR] **Alpha Arena:**
  - cifras finales de la temporada 1: hay dos series para Claude y Grok;
  - el "6 de 32" de la temporada 1.5;
  - si existe una temporada 2 en 2026: no encontré resultados.
  - nof1 no publicó una clasificación oficial.
- [VERIFICAR] **Resúmenes de terceros:** las cifras de StockBench, AI-Trader, KTD-Fin y TradeTrap;
  los 24 días y el +1.1 % de DeepFund; el 12/15 y el 0/7 de FARSIGHT (2609.19705); las cifras de
  Agent Market Arena.
- [VERIFICAR] **Calibración:** no encontré ningún estudio que mida si las calificaciones de agentes LLM
  están calibradas (N4).
- [VERIFICAR] **Veto LLM:** tampoco encontré uno que pruebe, con preregistro, un veto LLM sobre una
  estrategia de reglas (N5).
- [VERIFICAR] **Coste por ejecución:** tokens y USD de v0.7.1 con el modelo elegido.

## Apéndice: fórmulas de los cálculos

- **Error estándar del Sharpe anual** (rendimientos iid, Lo 2002):

  `SE ≈ sqrt((1 + SR_d²/2) / T) · sqrt(P)`, con `SR_d = SR_anual / sqrt(P)`

  - `P` = 252 (acciones) o 365 (cripto).
  - `T` = número de observaciones.
- **Historial mínimo para que un Sharpe sea significativo** (una cola, 5 %):

  `T ≈ (1.645 / SR_anual)² · P`
- **Potencia de la diferencia de medias** (vetadas frente a permitidas):
  - Asignación `k = permitidas / vetadas`.
  - `n_vetadas = (1 + 1/k) · (z₀.₉₅ + z₀.₈₀)² · σ² / δ²`
  - `n_permitidas = k · n_vetadas`
  - Con `z₀.₉₅ = 1.645` y `z₀.₈₀ = 0.842`.
- **Media de Alpha Arena T1:** media simple de +22.30, +4.89, −42.01 (5 799 USD), −57.92 (4 208 USD),
  −56.71 y −62.66 = −32.0 %. Con la segunda serie (−30.81 y −45.3 para Claude y Grok): −28.1 %.

## Fuentes

**Paper y repositorio de TradingAgents**
- https://arxiv.org/abs/2412.20138 (paper)
- https://tauric.ai/research/tradingagents (página del proyecto)
- https://pith.science/paper/2412.20138 (revisión)
- https://consultance.ai/blog/tradingagents-review-2026 (revisión)
- https://dev.to/trow126/the-most-starred-llm-trading-paper-claims-buy-and-hold-lost-523-it-actually-gained-912-1jj6
  (recálculo del B&H)
- https://github.com/TauricResearch/TradingAgents/issues/805 (fuga por preentrenamiento)
- Copia de solo lectura de v0.7.1 (`c4544913`):
  - README.md:78
  - CHANGELOG.md:399-404
  - tradingagents/backtest.py:9, 124-125
  - tradingagents/default_config.py:86-90, 112-116, 180
  - tradingagents/graph/trading_graph.py:130-138

**Réplicas, críticas y seguridad**
- https://arxiv.org/abs/2605.16895 (The Alpha Illusion)
- https://arxiv.org/abs/2505.07078 (FINSABER)
- https://arxiv.org/abs/2510.07920 (Profit Mirage)
- https://arxiv.org/abs/2605.28359 (KTD-Fin)
- https://arxiv.org/abs/2608.27734 (Gençay)
- https://arxiv.org/abs/2611.06607 (Hard to Fool)
- https://arxiv.org/abs/2611.14539 (deflación dentro del bucle)
- https://arxiv.org/abs/2606.08285 (auditoría del realismo de ejecución)
- https://arxiv.org/abs/2609.19705 (FARSIGHT)
- https://arxiv.org/abs/2512.02261 (TradeTrap)
- https://arxiv.org/abs/2608.24069 (Poisoning Agentic Alpha)
- https://arxiv.org/abs/2601.13082 (Adversarial News)
- https://arxiv.org/abs/2610.26438 (Fake News, Real Crashes)

**Benchmarks y evaluaciones en vivo**
- https://arxiv.org/abs/2510.02209 (StockBench)
- https://arxiv.org/abs/2412.18174 (InvestorBench)
- https://arxiv.org/abs/2407.09546 y https://aclanthology.org/2024.emnlp-main.63/ (CryptoTrade)
- https://arxiv.org/abs/2410.12464 (continuación de CryptoTrade)
- https://arxiv.org/abs/2511.03628 (LiveTradeBench)
- https://arxiv.org/abs/2505.11065 (DeepFund)
- https://arxiv.org/abs/2510.11695 (Agent Market Arena)
- https://arxiv.org/abs/2512.10971 (AI-Trader)
- https://arxiv.org/abs/2609.05663 (flotas en producción)
- https://www.alphaxiv.org/abs/2607.12233 (FinMMEval 2026)

**Alpha Arena (prensa y análisis; nof1 no publicó una clasificación oficial)**
- https://forklog.com/en/four-out-of-six-ai-models-suffer-losses-in-trading-tournament/
- https://www.gncrypto.news/news/qwen-wins-alpha-arena-season-1-with-22-percent-returns/
- https://iweaver.ai/blog/alpha-arena-ai-trading-season-1-results
- https://www.datawallet.com/crypto/alpha-arena-nof1-ai-explained
- https://moby.win/learn/alpha-arena/
- https://magnusross.github.io/posts/nof1-analysis
- https://forklog.com/en/ai-model-grok-4-2-triumphs-in-trading-tournament/
- https://powerdrill.ai/blog/alpha-arena-season

**Look-ahead y memorización**
- https://arxiv.org/abs/2309.17322 (Glasserman y Lin)
- https://arxiv.org/abs/2504.14765 (Lopez-Lira, Tang y Zhu)
- https://arxiv.org/abs/2512.23847 (Gao, Jiang y Yan)
- https://arxiv.org/abs/2605.24564 (FinCAD)
- https://arxiv.org/abs/2611.06808 (FinDendro)
- https://arxiv.org/abs/2505.19533 (ExAnte)
- https://arxiv.org/abs/2502.21206 (ChronoGPT)
- https://arxiv.org/abs/2304.07619 (Lopez-Lira y Tang)
