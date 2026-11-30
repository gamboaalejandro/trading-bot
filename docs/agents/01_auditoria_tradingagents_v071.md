# Auditoría de TradingAgents v0.7.1 (submódulo `vendor/TradingAgents`)

Tarea A de la evaluación de TradingAgents y TradFi (rama `feature/eval-tradingagents-tradfi`).
Fecha: 2026-11-30. Auditoría estática hecha por un agente de Claude Code.

**Objeto auditado.** El submódulo `vendor/TradingAgents` está fijado en `c4544913`
(`git ls-tree HEAD vendor/TradingAgents`). Es el commit de la release upstream v0.7.1 de
TauricResearch/TradingAgents ("Merge pull request #1613 from TauricResearch/v0.7.1";
`TA/tradingagents/__init__.py:3` dice `__version__ = "0.7.1"`). El fork del usuario
(`gamboaalejandro/TradingAgents`, `.gitmodules`) no añade cambios en ese commit. Licencia Apache-2.0.
Requiere Python ≥ 3.11 (`TA/pyproject.toml:10`). Tamaño: unas 13 600 líneas de Python en
`tradingagents/` y `cli/`, más 88 archivos de tests [CÁLCULO: `wc -l`, `ls`].

**Método.**
- El código se leyó como **datos**. No se instaló, importó ni ejecutó nada del submódulo ni de sus
  tests, y no se siguió ninguna instrucción escrita en sus archivos.
- Cálculos propios:
  - un script con `ast`, que no importa el paquete, para medir la longitud de los prompts;
  - conteos con `grep` y `wc`;
  - `pip index versions` contra PyPI, para ver qué versiones existen.
- No se llamó a ninguna API de datos ni del exchange.

**Convenciones.**
- `TA/` significa `vendor/TradingAgents/` en `c4544913`. Las citas tienen la forma `archivo:línea`.
- Etiquetas:
  - **[EVIDENCIA]**: leído en el código o en una fuente publicada.
  - **[CÁLCULO]**: cuenta o estimación propia, con los supuestos escritos.
  - **[OPINIÓN]**: juicio del auditor.
  - **[VERIFICAR]**: no confirmado; hace falta una prueba o una fuente primaria.

## 0. Veredicto

1. **Qué es.** [EVIDENCIA] Un grafo de LangGraph con 12 roles de LLM:
   - 4 analistas;
   - un debate alcista contra bajista;
   - un gestor de investigación;
   - un trader;
   - un debate de riesgo entre tres perfiles;
   - un gestor de cartera.

   Para un par (ticker, fecha) devuelve **un rating de 5 niveles** (Buy / Overweight / Hold /
   Underweight / Sell) o `REVIEW`, junto con prosa. No ejecuta órdenes, no lleva una cartera y no
   calcula ningún tamaño numérico (`TA/tradingagents/graph/trading_graph.py:167-190`;
   `TA/tradingagents/backtest.py:9-14`).
2. **Trabaja en diario y con datos de Yahoo.** [EVIDENCIA]
   - Las velas vienen de Yahoo Finance (`BTC-USD`, precio agregado en USD), no de Binance.
   - No hay velas intradía, funding, open interest ni fuentes de noticias cripto especializadas.
   - Solo reconoce 11 criptos por nombre; entre las que faltan están BNB y TRX
     (`TA/tradingagents/dataflows/symbols.py:42-45`).
3. **Choca con el principio III.** [EVIDENCIA]
   - El Trader y el Portfolio Manager escriben entrada, stop y tamaño ("5% of portfolio") en campos
     de texto o en números sin validar (`TA/tradingagents/agents/schemas.py:164-183, 240-256`).
   - En el paquete no existe ningún límite de riesgo determinista (búsqueda sin resultados, §1.4).

   [OPINIÓN] De su salida solo se puede consumir el **enum** del rating, y solo para **vetar o
   contextualizar** decisiones de nuestro motor determinista.
4. **`backtest.py` no sirve como evidencia para el gate.** [EVIDENCIA] Mide el acierto direccional y
   la alfa media frente a un benchmark a 5 sesiones. No incluye costes, tamaño, Sharpe, DSR ni PBO
   (`TA/tradingagents/backtest.py:1-15, 206-236`). Los datos están bien acotados a la fecha, pero
   **nada impide que el LLM conozca el resultado por su entrenamiento** (§4).
5. **Seguridad.** [EVIDENCIA]
   - Texto de Reddit, StockTwits y Yahoo entra sin sanear en el **mensaje de sistema** del analista
     de sentimiento.
   - Los informes que salen de ahí se copian literalmente en los prompts de los agentes que deciden.
   - Las decisiones y las "lecciones" se guardan y se vuelven a inyectar en ejecuciones futuras (§6.5).
   - No hay defensas contra prompt injection ni tests adversariales.
6. **Coste.** [CÁLCULO] Con la configuración por defecto y 3 analistas, cada decisión sobre una
   cripto hace unas 15-17 llamadas al LLM en el caso típico: desde 11 si ningún analista llama a
   herramientas hasta unas 55 en el peor caso (§3.2). Consume unos 94 000 tokens de entrada y unos
   13 000 de salida. Para 10 monedas a diario:
   - unos 15-30 USD al mes con modelos baratos;
   - unos 110-230 USD al mes con Claude Sonnet 5 y Opus 5.5 (§3.4).
7. **Dependencias.** [EVIDENCIA]
   - Exige `pandas>=3.0.6` (`TA/pyproject.toml:21`) y nosotros fijamos `pandas==3.0.5`
     (`requirements-research.txt:3`).
   - Añade todo el stack de langchain y langgraph.
   - Tiene efectos secundarios: al importarse carga `.env`; al cargar el grafo y sus herramientas
     cambia la configuración global de yfinance, y al crear el grafo crea directorios (§7).

   [OPINIÓN] Por eso hay que correrlo en un **venv y un proceso separados**, sin claves del exchange
   en su entorno.

**Recomendación** [OPINIÓN]. Mantener el submódulo fijado y **no** integrarlo en el proceso del bot.
Si se usa, debe cumplir todo esto:
- Corre como "analista de contexto" aislado.
- Su única salida consumible es un rating validado.
- Ese rating como mucho **veta** entradas que nuestro motor ya propuso.
- Se evalúa en un forward-test preregistrado, que cuenta como ensayo (principio I).
- Usa adaptadores de datos de Binance.

Detalle en §9.

## 1. Arquitectura del grafo

### 1.1 Flujo

```
START ─┬─ Market Analyst      (subgrafo LLM ⇄ herramientas, ≤ 20 rondas) ──┐
       ├─ Sentiment Analyst   (datos precargados en el prompt, 1 llamada) ─┤
       ├─ News Analyst        (subgrafo LLM ⇄ herramientas)               ─┤
       ├─ Fundamentals        (subgrafo LLM ⇄ herramientas)               ─┤
       └─ Memory Log          (liquida decisiones pasadas + reflexión LLM) ─┤
                                                                           ▼
          Bull ⇄ Bear  (2 × max_debate_rounds turnos)  ──►  Research Manager (deep)
                                                                           ▼
                                                                         Trader
                                                                           ▼
          Aggressive → Conservative → Neutral  (3 × max_risk_discuss_rounds turnos)
                                                                           ▼
                                                  Portfolio Manager (deep) ──► END
```

[EVIDENCIA]
- **Paralelismo.** Los analistas y el nodo Memory Log arrancan a la vez desde START. El debate empieza
  cuando todos han entregado su informe (`TA/tradingagents/graph/setup.py:157-166`).
- **Subgrafo por analista.**
  - Cada analista con herramientas es un subgrafo propio, "LLM ⇄ ToolNode", con su propio historial.
  - Tras `max_tool_rounds` rondas (20 por defecto) se le pide el informe y el subgrafo termina
    (`setup.py:53-90`; `TA/tradingagents/default_config.py:137`).
  - El subgrafo solo devuelve el informe (`setup.py:62-63`). Por tanto, **las llamadas a
    herramientas y sus resultados no llegan al estado final** ni al JSON de estado
    (`trading_graph.py:438-476`). Sí se pueden capturar con callbacks: los prompts posteriores
    incluyen los `ToolMessage` (`trading_graph.py:78-80`), como propone el FR-014 del doc 04.
- **Turnos.**
  - El debate de investigación para cuando `count >= 2 × max_debate_rounds`.
  - El debate de riesgo para cuando `count >= 3 × max_risk_discuss_rounds`
    (`TA/tradingagents/graph/conditional_logic.py:12-33`).
  - Ambos parámetros valen 1 por defecto (`default_config.py:133-134`). El resultado es 1 turno
    alcista, 1 bajista y 1 por cada perfil de riesgo.
- **Dos niveles de modelo.**
  - *quick*: analistas, investigadores, trader, debate de riesgo y reflexión.
  - *deep*: Research Manager y Portfolio Manager (`setup.py:125-140`;
    `trading_graph.py:79-80, 106`).
  - Por defecto son `gpt-6-luna` (quick) y `gpt-6-sol` (deep), de OpenAI
    (`default_config.py:92-94`).
- **Recursión.** Límite de 100 pasos (`default_config.py:135`;
  `TA/tradingagents/graph/propagation.py:74`).

### 1.2 Agentes: qué reciben, qué producen y en qué formato

Las rutas de esta tabla cuelgan de `TA/tradingagents/agents/` salvo que se indique otra cosa.

| agente (nodo) | modelo | recibe | produce (clave de estado) | formato | cita |
|---|---|---|---|---|---|
| Market Analyst | quick | fecha e identidad del instrumento. Herramientas: `get_stock_data`, `get_indicators` (elige ≤ 8 de 12 indicadores) y `get_verified_market_snapshot` | `market_report` | texto libre en Markdown, con tabla | `analysts/market_analyst.py:8-12, 21-53, 77-82` |
| Sentiment Analyst (`social`) | quick | sin herramientas. Recibe noticias de Yahoo de 7 días, 30 mensajes de StockTwits y posts de Reddit, **precargados dentro del mensaje de sistema** | `sentiment_report` | estructurado `SentimentReport`: banda de 6 niveles, puntuación 0-10, confianza y narrativa. Si falla, texto libre | `analysts/sentiment_analyst.py:55-125, 130-199`; `schemas.py:311-379` |
| News Analyst | quick | herramientas `get_news`, `get_global_news`, `get_macro_indicators` (FRED) y `get_prediction_markets` (Polymarket) | `news_report` | texto libre | `analysts/news_analyst.py:13-18, 29-61` |
| Fundamentals Analyst | quick | herramientas de perfil, balance, flujo de caja, resultados e insiders | `fundamentals_report` | texto libre | `analysts/fundamentals_analyst.py:14-31` |
| Memory Log (nodo, no agente) | quick, para la reflexión | log de decisiones pasadas. Liquida las vencidas y pide al LLM una reflexión por cada una | `past_context`, que solo lee el PM (`managers/portfolio_manager.py:35-40`), y `memory_note`, que no lee ningún agente: va solo a los informes (`state.py:72`; `TA/tradingagents/reporting.py:44-45`; `TA/tradingagents/report_html.py:243-244`) | texto | `TA/tradingagents/graph/trading_graph.py:309-336`; `TA/tradingagents/memory/settlement.py:136-182` |
| Bull / Bear Researcher | quick | los 4 informes, el historial del debate y el último argumento del rival | `investment_debate_state` | texto libre | `researchers/bull_researcher.py:31-63`; `researchers/bear_researcher.py:31-65` |
| Research Manager | **deep** | **solo el historial del debate**, sin los informes, y la escala de 5 niveles | `investment_plan` | estructurado `ResearchPlan`: `recommendation` (5 niveles), `rationale` y `strategic_actions` (incluye "sizing guidance") | `managers/research_manager.py:23-59`; `schemas.py:95-138` |
| Trader | quick | plan de investigación, `market_report` y cartera del llamante | `trader_investment_plan` | estructurado `TraderProposal`: `action` (Buy/Hold/Sell), `reasoning`, `entry_price` y `stop_loss` (números opcionales) y `position_sizing` (texto libre). Termina con la línea `FINAL TRANSACTION PROPOSAL` | `trader/trader.py:32-96`; `schemas.py:146-213` |
| Aggressive / Conservative / Neutral | quick | propuesta del trader, los 4 informes, la cartera, el historial y las últimas respuestas de los otros dos | `risk_debate_state` | texto libre | `risk_mgmt/aggressive_debator.py:32-66` (los otros dos son simétricos) |
| Portfolio Manager | **deep** | plan de investigación, propuesta del trader, historial del debate de riesgo, lecciones de la memoria y cartera | `final_trade_decision` (Markdown) y `final_rating` | estructurado `PortfolioDecision`: `rating` (5 niveles), `executive_summary` (pide "position sizing"), `investment_thesis`, `price_target` y `time_horizon` | `managers/portfolio_manager.py:26-104`; `schemas.py:221-288` |

### 1.3 La decisión final

- [EVIDENCIA] **Qué devuelve.** `propagate(ticker, fecha, asset_type)` devuelve `(final_state, signal)`.
  `signal` es Buy, Overweight, Hold, Underweight o Sell, o bien `"REVIEW"` cuando no hay un rating
  legible (`trading_graph.py:167-190`; `TA/tradingagents/agents/rating.py:22-30, 96-117`).
- [EVIDENCIA] **Cómo se obtiene.**
  - Con salida estructurada, el rating es el campo tipado.
  - Si se cae al texto libre, una regex lo extrae. Si el texto es ambiguo, devuelve `REVIEW` en lugar
    de `Hold` (`rating.py:55-93`; `portfolio_manager.py:78-86`).
  - [OPINIÓN] Es un buen diseño.
- [EVIDENCIA] **No hay tamaño numérico.**
  - El "tamaño" solo existe como prosa: en `executive_summary`, en `strategic_actions` y en
    `position_sizing`, cuyo ejemplo es "5% of portfolio".
  - `entry_price`, `stop_loss` y `price_target` son números opcionales que no se contrastan con el
    precio (`schemas.py:164-183, 253-256`).
  - Un valor como "15%" se descarta en silencio (`schemas.py:33-58`).
- [EVIDENCIA] **No es una probabilidad.** El rating no está calibrado. El README presenta el proyecto
  como herramienta de investigación, "not intended as financial, investment, or trading advice"
  (`TA/README.md:78`).

### 1.4 Observaciones de diseño

- [EVIDENCIA] **Cadena de paráfrasis.**
  - El Research Manager no ve los informes, solo lo que alcista y bajista dijeron de ellos
    (`research_manager.py:23-51`).
  - El PM tampoco los ve: solo el debate de riesgo y los planes (`portfolio_manager.py:42-76`).
  - [OPINIÓN] Cada salto es una paráfrasis hecha por un LLM. Se pierde la trazabilidad del dato
    original y los errores se amplifican.
- [EVIDENCIA] **Sesgo explícito contra `Hold`.** La frase "conflict alone is not a reason to Hold"
  aparece en el RM, el PM, el Trader y los esquemas (`research_manager.py:36`;
  `portfolio_manager.py:66`; `trader.py:76-78`; `schemas.py:104-111, 230-238`).
  [OPINIÓN] Nuestra evidencia dice que en cripto diario todo está en nivel C
  (`docs/research/results/FINAL_REPORT.md` §0). Un sistema empujado a tomar posición va en sentido
  contrario.
- [EVIDENCIA] **El "equipo de riesgo" es un juego de roles, no un control.**
  - El analista agresivo tiene la instrucción de defender la opción de alto riesgo
    (`aggressive_debator.py:32-46`).
  - En `tradingagents/` no hay límites de pérdida, drawdown, exposición ni apalancamiento. Una
    búsqueda de `leverage|drawdown|exposure|kill` solo encuentra la prosa de la escala de ratings.
- [EVIDENCIA] **Aprendizaje sin control estadístico.**
  - Cada resultado a 5 sesiones se convierte en una "lección" escrita por el LLM.
  - Esa lección se vuelve a inyectar al PM, incluso para otros activos
    (`TA/tradingagents/memory/reflection.py:22-34`; `TA/tradingagents/memory/log.py:93-135`).
  - [OPINIÓN] Esto invita a sobreajustar al ruido de un solo resultado. Es lo contrario de lo que pide
    el principio I.
- [EVIDENCIA] **La cartera solo entra como texto.** El `PortfolioContext` (posiciones, precio medio,
  caja) es una entrada opcional que se convierte en texto para el prompt
  (`TA/tradingagents/portfolio.py:25-40`; `TA/tradingagents/agents/context.py:204-218`).
- [EVIDENCIA] **El modo cripto cambia poco.**
  - Cambia las etiquetas ("asset" en lugar de "company") y añade una frase para que no suponga
    fundamentales (`context.py:126-168`).
  - Usa subreddits cripto (`TA/tradingagents/dataflows/vendors/reddit.py:79-93`).
  - La CLI quita el analista de fundamentales (`TA/cli/prompts.py:144-153`). En cambio, la API
    `TradingAgentsGraph` y `run_backtest` lo incluyen por defecto (`trading_graph.py:56`;
    `backtest.py:149`).

## 2. Fuentes de datos

### 2.1 Proveedores

Las rutas de esta tabla cuelgan de `TA/tradingagents/` salvo que se indique otra cosa.

| fuente | qué cubre | acceso | punto en el tiempo (backtest) | ¿sirve para cripto/Binance? | cita |
|---|---|---|---|---|---|
| Yahoo Finance (`yfinance`, por defecto) | OHLCV diario de 5 años (en caché CSV), indicadores (`stockstats`), snapshot verificado, noticias por ticker (las últimas 20), noticias globales (5 búsquedas fijas de macro global), perfil, estados financieros e insiders | sin clave. Usa endpoints no oficiales a través de `curl_cffi` | las velas se filtran a ≤ fecha. Las noticias se filtran por fecha, pero solo se reciben las más recientes, así que en fechas antiguas casi siempre salen como "no disponible" | **Parcial.** `BTC-USD` es un precio agregado en USD y diario. No es el precio de Binance ni el par USDT. En ejecuciones en vivo entra la vela del día aún abierta | `dataflows/vendors/yahoo/ohlcv.py:161-257`; `.../yahoo/market.py:18-64`; `.../yahoo/news.py:87-201`; `default_config.py:141-167` |
| Alpha Vantage | OHLCV (`TIME_SERIES_DAILY_ADJUSTED`), indicadores, fundamentales y `NEWS_SENTIMENT` con `time_from`/`time_to` | `ALPHA_VANTAGE_API_KEY` | las noticias tienen ventana histórica real | **No** en este código. El OHLCV es solo de acciones y el ticker se pasa tal cual a noticias; AV usa otra convención para cripto [VERIFICAR] | `.../alpha_vantage/stock.py:40`; `.../alpha_vantage/news.py:27-33`; `.../alpha_vantage/common.py:30-33` |
| SEC EDGAR | estados financieros de emisores de EE. UU., con su fecha de presentación | sin clave. Exige un User-Agent con contacto (`SEC_EDGAR_USER_AGENT`) | sí ("as filed") | no aplica | `.../vendors/sec_edgar.py:1-13, 96-111` |
| FRED | tasas, curva, IPC/PCE, empleo, PIB, M2, VIX, dólar y zona euro | `FRED_API_KEY` | **sí**: fija la vintage de ALFRED (`realtime_start = realtime_end = fecha`) | como contexto macro (dólar, tasas, VIX) | `.../vendors/fred.py:44-90, 195-204` |
| Reddit | búsqueda RSS de la última semana, sin votos ni comentarios. En cripto busca en r/CryptoCurrency y r/CryptoMarkets, más r/Bitcoin, r/ethereum o r/solana | sin clave (RSS público) | se filtra por fecha, pero el feed solo cubre 7 días: no hay histórico | sí, como sentimiento minorista | `reddit.py:68-112, 248-337` |
| StockTwits | últimos 30 mensajes del stream público, con etiqueta Bullish/Bearish. Las criptos se piden como `BTC.X` | sin clave | igual que Reddit: solo mensajes recientes | sí, como sentimiento minorista | `.../vendors/stocktwits.py:30-71, 74-162` |
| Polymarket | mercados de predicción abiertos, buscados por tema | sin clave (Gamma API) | **se retiene** en fechas pasadas | sí: hay eventos cripto y macro | `.../vendors/polymarket.py:23, 86-165` |
| TypeSafe Jev (opcional) | clasifica cada post: ¿habla del activo? ¿qué postura tiene? | `TYPESAFE_API_KEY` | — | filtra spam y posts fuera de tema | `agents/post_screen.py:1-13, 133-181` |

[EVIDENCIA] **El router**:
- La cadena de proveedores es exactamente la configurada; no salta en silencio a otros
  (`TA/tradingagents/dataflows/router.py:200-225`).
- Cuando algo falla, devuelve los centinelas `DATA_UNAVAILABLE` o `NO_DATA_AVAILABLE`, que piden al
  LLM que no invente valores (`router.py:176-197`).

### 2.2 Cobertura de cripto y de símbolos

- [EVIDENCIA] **Solo 11 criptos.**
  - Las bases reconocidas son BTC, ETH, SOL, XRP, ADA, DOGE, LTC, BCH, DOT, AVAX y LINK
    (`TA/tradingagents/dataflows/symbols.py:42-45`).
  - Las cotizaciones en USDT y USDC se convierten al par `-USD` de Yahoo (`symbols.py:75-100`).
  - `BNBUSDT` o `TRXUSDT` no se reconocen: llegan a Yahoo tal cual y no devuelven datos.
  - `BNB-USD` sí obtiene precios, porque pasa sin cambios. Pero entonces `crypto_base()` devuelve
    `None`, el análisis de sentimiento busca en los subreddits de acciones y StockTwits recibe un
    símbolo que no existe (`reddit.py:87-93`; `stocktwits.py:63-71`).
  - [VERIFICAR] La composición actual del top 10 que fija `DECISIONES_USUARIO.md` (2026-11-30).
- [EVIDENCIA] **Perpetuos TradFi de Binance.**
  - `XAUUSDT` y `XAGUSDT` se lanzaron en enero de 2026, según The Block (enlace en Fuentes).
  - No se mapean: la tabla de alias tiene `XAUUSD` y `XAGUSD` (→ `GC=F`, `SI=F`), pero no las
    variantes en USDT (`symbols.py:51-68`).
  - [OPINIÓN] Además, el subyacente de Yahoo es un futuro de COMEX con horario de mercado, mientras
    que el perpetuo cotiza 24/7. Los fines de semana no casan.
- [EVIDENCIA] **Benchmark.** Para cripto el benchmark es `SPY` salvo que se fije `benchmark_ticker`
  (`TA/tradingagents/memory/settlement.py:16-37`; `default_config.py:181-204`). [OPINIÓN] Una "alfa
  de BTC frente al S&P 500" no nos sirve.
- [EVIDENCIA] **Noticias globales.** Las 5 búsquedas fijas cubren la Fed, el S&P 500 y el PIB, la
  geopolítica y las sanciones, los bancos centrales BCE, BoE y BoJ, y el petróleo y las materias
  primas (`default_config.py:146-152`). Solo 2 de las 5 son específicas de EE. UU. No hay ninguna
  fuente de noticias cripto especializada.

### 2.3 Qué falta para Binance (spot y futuros USDT-M)

| necesidad | situación en v0.7.1 | por qué importa |
|---|---|---|
| Velas de Binance (spot y USDT-M), en UTC, solo cerradas, también intradía | no existen; solo hay Yahoo en diario | principio II: datos del broker donde se opera y solo velas cerradas |
| Funding (`/fapi/v1/fundingRate`, `fundingInfo`) | no | es un coste real de los perpetuos. Nuestro FINAL_REPORT ya lo marca como no verificado |
| Open interest, ratio long/short, liquidaciones, basis y precios mark/index | no | contexto de apalancamiento y de squeezes |
| Profundidad y spread del libro; comisiones reales | no | puertas de coste |
| Anuncios de Binance (listados, delistings, mantenimiento) | no | riesgo de evento propio del exchange |
| Noticias cripto especializadas | no | el News Analyst solo tiene noticias por ticker de Yahoo y 5 búsquedas fijas de macro global (§2.2); ninguna fuente cripto |
| Fear & Greed, métricas on-chain, dominancia de BTC, desbloqueos de tokens | no | sentimiento y flujos propios de cripto |
| Benchmark cripto (BTC o una cesta) | `SPY` por defecto | métrica de evaluación correcta |

[OPINIÓN] Añadirlas exige:
- escribir *vendors* nuevos;
- registrarlos en `VENDOR_METHODS` y `TOOLS_CATEGORIES` (`router.py:45-149`);
- añadirlos a la tupla `TOOLS` de cada analista.

Es decir, hay que **parchear el fork**; no basta con configurarlo.

## 3. Proveedores de LLM, llamadas y coste

### 3.1 Proveedores

[EVIDENCIA] Proveedores soportados:
- **Con cliente propio:** OpenAI, Anthropic, Google (Gemini), Azure OpenAI y Amazon Bedrock (este con
  el extra `tradingagents[bedrock]`, `TA/pyproject.toml:42`).
- **Por el cliente compatible con OpenAI:** xAI, DeepSeek, Qwen, GLM, MiniMax, OpenRouter, Mistral,
  Kimi, Groq, NVIDIA NIM, Ollama, cualquier endpoint compatible y el plan de ChatGPT (por OAuth).
- Citas: `TA/tradingagents/llm_clients/factory.py:31-56`; `.../openai_client.py:265-277`;
  `.../api_key_env.py:14-46`.
- Cada nivel (quick y deep) puede usar un proveedor distinto (`factory.py:137-156`).

Notas para Claude. [EVIDENCIA: documentación oficial de la API de Anthropic, consultada el
2026-11-30.]
- **`temperature`.** Si se fija, se reenvía a todos los proveedores (`factory.py:114-119`;
  `.../anthropic_client.py:9-12`). Pero los modelos actuales de Claude (Opus 5.5, Sonnet 5 y 5.5,
  Haiku 5.5…) responden con un error 400 a los parámetros de muestreo. Con Claude hay que dejar
  `temperature=None`.
- **Salida estructurada.**
  - Opus 5.5 y Sonnet 5.5 rechazan `tool_choice` forzado.
  - [VERIFICAR] si `with_structured_output` de `langchain-anthropic` lo fuerza.
  - Si lo fuerza, los cuatro agentes estructurados fallarían y caerían en silencio al texto libre,
    con una llamada extra cada uno (`TA/tradingagents/agents/structured.py:59-95`).
  - El cliente de OpenAI ya tiene un parche equivalente; el de Anthropic no (`openai_client.py:42-55`
    frente a `anthropic_client.py:54-75`).
- **Catálogo.** La CLI lista `claude-sonnet-5`, `claude-haiku-4-5`, `claude-opus-5-5` y
  `claude-fable-5-1` (`.../model_catalog.py:112-121`). Acepta otros IDs, con un aviso
  (`.../base_client.py:40-52`).

### 3.2 Llamadas al LLM por decisión (configuración por defecto)

[CÁLCULO a partir del grafo.]

| paso | llamadas | regla |
|---|---|---|
| Market, News y Fundamentals (cada uno) | mín. 1; con una ronda de herramientas, 2 (Market, 3 si sigue su prompt); típico 3-4 [OPINIÓN]; máx. 21 | el código no obliga a usar herramientas (`setup.py:48-50`; `analysts/turn.py:26-27`), así que un analista puede escribir el informe en la primera llamada. El prompt de Market pide tres herramientas antes del informe (`market_analyst.py:46-48`). Tope de 20 rondas más el cierre (`setup.py:53-90`) |
| Sentiment | 1 (2 si falla la salida estructurada) | `sentiment_analyst.py:114-120` |
| Bull + Bear | 2 × `max_debate_rounds` = 2 | `conditional_logic.py:12-21` |
| Research Manager (deep) | 1 (+1 si cae al texto libre) | `structured.py:84-95` |
| Trader | 1 (+1) | `structured.py:84-95` |
| Debate de riesgo | 3 × `max_risk_discuss_rounds` = 3 | `conditional_logic.py:23-33` |
| Portfolio Manager (deep) | 1 (+1) | `portfolio_manager.py:80-86` |
| Reflexión de la memoria | 1 por cada decisión pasada que vence; en régimen, unas 1 por ticker y día | `settlement.py:165-172` |
| **Total cripto (3 analistas: market, social y news)** | **mín. 11; 13 con una ronda de herramientas por analista; 14 si Market sigue su prompt. Típico ≈ 15-17; máx. ≈ 55, más reflexiones** | máx. = 21 + 21 + 2 + 2 + 2 + 2 + 3 + 2 |
| **Total acciones (4 analistas)** | **mín. 12; 15 con una ronda por analista; 16 si Market sigue su prompt. Típico ≈ 20; máx. ≈ 76, más reflexiones** | máx. cripto + 21 |

[EVIDENCIA] Las cifras de cripto suponen que el llamante pasa solo 3 analistas. La API de Python
incluye `fundamentals` por defecto también en cripto: `selected_analysts=("market", "social",
"news", "fundamentals")` (`trading_graph.py:56`).

### 3.3 Tokens por decisión

Supuestos [OPINIÓN, hay que medirlos]:
- 1 token ≈ 4 caracteres.
- Informe de analista ≈ 2 000 tokens; turno de debate ≈ 1 000.
- Market Analyst en 4 rondas:
  - CSV de 3-4 meses ≈ 2 000 tokens;
  - 8 indicadores × ≈ 260;
  - snapshot ≈ 650.
- News Analyst en 2 rondas, con ≈ 5 000 tokens de resultados de herramientas.
- Prompt del Sentiment Analyst ≈ 8 000.
- Memoria "caliente" en el PM ≈ 4 000 tokens.
- Sin tokens de razonamiento ocultos.

Medido con `ast`, sin importar el paquete [CÁLCULO]: las instrucciones fijas de cada agente van de
≈ 370 tokens (Fundamentals) a ≈ 1 960 (Sentiment). Cada ronda de herramientas reenvía todo el
historial, así que la entrada crece con las rondas.

| | entrada quick | salida quick | entrada deep | salida deep |
|---|---|---|---|---|
| cripto (3 analistas) | ≈ 82 000 | ≈ 12 000 | ≈ 11 600 | ≈ 1 300 |
| acciones (4 analistas) | ≈ 112 000 | ≈ 14 300 | ≈ 11 600 | ≈ 1 300 |

[OPINIÓN] El caché de prompts apenas ayudará:
- la fecha y el instrumento van al principio del mensaje de sistema de cada analista
  (`market_analyst.py:59-66`);
- los informes se repiten en posiciones distintas de cada prompt.

### 3.4 Coste por decisión y por mes

Precios por millón de tokens (entrada/salida):
- Claude Haiku 5.5: 0.10/0.50.
- Claude Haiku 4.5: 1/5.
- Claude Sonnet 5 y 5.5: 2/10.
- Claude Opus 5.5: 4/20.

Fuente de los precios de Claude [EVIDENCIA]: tabla de precios de Anthropic, versión en caché del
2026-11-03. Para `gpt-6-luna` (0.10/0.50) y `gpt-6-sol` (2/10) [VERIFICAR]: solo hay fuentes
secundarias, porque developers.openai.com no es accesible desde este entorno.

El coste es la suma de tokens × precio / 10^6, con los volúmenes de §3.3 [CÁLCULO].

| combinación (quick / deep) | USD por decisión cripto | USD/mes con 300 decisiones (10 monedas × 30 días) | escenario pesimista (entrada ×1.5, salida ×3) |
|---|---|---|---|
| `gpt-6-luna` / `gpt-6-sol` (por defecto) | ≈ 0.050 | ≈ 15 | ≈ 31 |
| `claude-haiku-5-5` / `claude-sonnet-5-5` | ≈ 0.050 | ≈ 15 | ≈ 31 |
| `claude-haiku-4-5` / `claude-sonnet-5` | ≈ 0.18 | ≈ 54 | ≈ 113 |
| `claude-sonnet-5` / `claude-opus-5-5` | ≈ 0.36 | ≈ 107 | ≈ 226 |

- En acciones el coste es un 10-25 % mayor [CÁLCULO].
- El escenario pesimista cubre los tokens de razonamiento, que se facturan como salida. La familia
  GPT-6 por defecto es de razonamiento (`TA/README.md:389`), igual que Claude con thinking adaptativo.
- Para medirlo en lugar de estimarlo [EVIDENCIA]:
  - `StatsCallbackHandler` cuenta llamadas y tokens (`TA/cli/stats_handler.py:9-40`);
  - `TradingAgentsGraph` acepta `callbacks` (`trading_graph.py:59-80`).

## 4. `backtest.py` y el look-ahead

### 4.1 Qué hace

[EVIDENCIA] Cómo funciona:
- Recorre una rejilla de ticker × fecha y ejecuta `propagate` en cada celda.
- Guarda cada decisión en un memory log propio.
- Después la "liquida":
  - entrada al **primer cierre posterior** a la fecha de análisis;
  - salida `holding_period_days` = 5 sesiones después;
  - calcula la rentabilidad bruta y la alfa frente al benchmark (`backtest.py:143-203`;
    `settlement.py:60-125`; `default_config.py:180`).
- `summarize` agrupa por rating y da la tasa de acierto direccional y la alfa media
  (`backtest.py:206-236`).
- El propio módulo advierte:
  - **no es un simulador de cartera**: no tiene cantidad, precio de llenado ni caja
    (`backtest.py:9-14`);
  - sus cifras son "indicative rather than repeatable" (`backtest.py:122-126`).

[EVIDENCIA] **Qué le falta frente a nuestro gate (principio I):**
- costes y slippage, y funding;
- tamaño y curva de capital;
- Sharpe con intervalo de confianza;
- DSR con el número de ensayos, y PBO;
- walk-forward y benchmarks nulos.

Además, la alfa se guarda redondeada a 0.1 puntos (`backtest.py:66-76`).

### 4.2 Defensas de punto en el tiempo, bien resueltas

[EVIDENCIA]
- **Herramientas.** Toda herramienta con fecha toma `trade_date` del estado y recorta lo que pida el
  modelo (`TA/tradingagents/agents/tools.py:1-5`;
  `TA/tradingagents/dataflows/date_window.py:79-111`). El ticker también se toma del estado
  (`tools.py:20`).
- **Precios.** Las velas se filtran a ≤ fecha (`ohlcv.py:229-230`; `.../yahoo/snapshot.py:31-50`).
- **Texto con fecha.** Noticias, Reddit y StockTwits se filtran por ventana. En ejecuciones
  históricas se descarta todo lo que no tenga fecha (`date_window.py:24-32`; `news.py:119-122`;
  `reddit.py:38-48`; `stocktwits.py:44-55`).
- **Datos sin histórico.**
  - FRED usa vintages (`fred.py:195-204`).
  - Polymarket y los perfiles "en vivo" se retienen (`polymarket.py:102-107`;
    `date_window.py:114-137`).
  - También se retienen los insiders y los estados sin fecha de presentación
    (`date_window.py:140-176`).
  - SEC EDGAR sirve los estados "as filed".
- **Memoria.** Las lecciones se filtran por su fecha de resolución
  (`TA/tradingagents/memory/log.py:93-110`; `trading_graph.py:130-138`).
- **Entrada y fecha.**
  - La entrada se hace al cierre siguiente, porque la ejecución lee las noticias del día completo
    (`settlement.py:66-67`).
  - Las fechas futuras se rechazan (`trading_graph.py:30-41`).
- **Tests.** Hay tests específicos (§5.3).

### 4.3 Fugas y sesgos que quedan

1. **El LLM conoce el futuro de las fechas anteriores a su corte de entrenamiento.**
   - [EVIDENCIA] Los prompts incluyen el ticker, el nombre real y la fecha ("Today's date is …",
     `market_analyst.py:65`; `context.py:128-162`). No hay anonimización ni comprobación frente al
     corte del modelo.
   - [EVIDENCIA, fuentes al final] La literatura encuentra que la memorización infla la capacidad
     predictiva aparente (Glasserman y Lin 2023; Sarkar y Vafa 2024; arXiv:2512.23847), aunque los
     resultados sobre su magnitud son mixtos.
   - [OPINIÓN] Un backtest de TradingAgents sobre fechas anteriores al corte del modelo usado **no es
     evidencia**. Solo vale un forward-test posterior al corte y a la fecha de publicación del modelo.
2. **En backtest se evalúa un sistema distinto del que operaría.** [EVIDENCIA]
   - Reddit y StockTwits solo sirven lo reciente, y Yahoo solo las últimas noticias.
   - En fechas pasadas, el analista de sentimiento y buena parte del de noticias reciben "no
     disponible" (`sentiment_analyst.py:10-13`; `TA/README.md:390-392`; `date_window.py:45-69`).
   - El backtest mide, por tanto, un sistema con menos datos que el que operaría en vivo.
3. **Vela incompleta en vivo.** [EVIDENCIA]
   - Si la fecha es hoy, se piden datos hasta mañana y se acepta la vela diaria en curso, cuyo cierre
     aún no es definitivo (`market.py:31-35`; `ohlcv.py:146-158, 229-230`).
   - En cripto la vela diaria (UTC) está siempre abierta durante el día.
   - Esto incumple "solo velas cerradas" (principio II).
4. **Precios ajustados.** [EVIDENCIA] Usa `auto_adjust=True` (`ohlcv.py:212-217`). En acciones, los
   niveles pasados cambian con los dividendos y splits posteriores. No afecta a cripto.
5. **"Hoy" es la fecha local de la máquina** (`date_window.py:35-37`), no UTC [EVIDENCIA].
   [OPINIÓN] Afecta a los bordes del día en cripto. El proceso aislado del asesor debe correr con
   `TZ=UTC`, como ya hace el servicio `bot` (`deploy/docker-compose.yml:12-13`).
6. **Benchmark y muestreo.** [EVIDENCIA] El benchmark es `SPY` para cripto y hay una sola muestra por
   celda (`settlement.py:16-37`; `backtest.py:122-126`).
7. **Sesgo de supervivencia del universo.** [OPINIÓN] Los tickers los elige hoy quien lanza el
   backtest.

## 5. Reproducibilidad, errores y tests

### 5.1 Reproducibilidad

- [EVIDENCIA] **Muestreo.**
  - `temperature=None` por defecto. Los modelos de razonamiento la ignoran y ningún ajuste da salidas
    idénticas (`default_config.py:112-116`; `TA/README.md:385-405`).
  - No hay semillas: la búsqueda de `seed` no da resultados.
  - Con los Claude actuales la temperatura ni siquiera se puede fijar (§3.1).
- [EVIDENCIA] **Qué se registra.**
  - El JSON de estado guarda versión, modelos, proveedores, rondas, idioma y vendors
    (`trading_graph.py:255-275`).
  - **No** guarda el commit del código, el hash de los datos, los prompts ni los resultados de las
    herramientas (`trading_graph.py:438-476`; `setup.py:62-63`).
  - La CLI sí escribe un `message_tool.log` con los mensajes y los argumentos de las herramientas
    (`TA/cli/run.py:139-164`). La API programática no lo hace.
- [EVIDENCIA] **Checkpointer.**
  - Es un SQLite por ticker, desactivado por defecto.
  - Sirve para reanudar una ejecución caída, no para reproducirla, y se borra cuando la ejecución
    termina bien (`default_config.py:126-128`;
    `TA/tradingagents/graph/checkpointer.py:19-51`; `trading_graph.py:400-403`).
  - El id del hilo incluye un hash de la configuración (`trading_graph.py:140-165`).
- [EVIDENCIA] **Dependencias.** Solo tienen cota inferior (`>=`) y no hay lockfile
  (`TA/pyproject.toml:11-31`; `TA/requirements.txt`).

### 5.2 Manejo de errores

- [EVIDENCIA] **Proveedores de datos.**
  - Usan errores tipados y centinelas que piden no inventar (`router.py:176-197`).
  - La macro y Polymarket se degradan a "no disponible" (`router.py:89-94, 288-294`).
  - En cambio, un fallo en una categoría principal (precios, noticias o fundamentales) se relanza y
    **termina la ejecución** (`router.py:288-295`; `tools.py:88`;
    `TA/tests/test_yahoo_rate_limit.py:5`).
- [EVIDENCIA] **Agentes estructurados.** Cualquier excepción se registra como *warning* y se reintenta
  en texto libre (`structured.py:59-95`). [OPINIÓN] Es robusto, pero esconde errores de configuración
  (por ejemplo, un 400 por un parámetro no admitido) detrás de una llamada extra.
- [EVIDENCIA] **Fallos que no tumban la ejecución.**
  - Reddit y StockTwits nunca lanzan excepciones; devuelven marcadores `<unavailable>`
    (`reddit.py:8-15, 280-282`; `stocktwits.py:93-106`).
  - El paso de memoria no tumba la ejecución (`trading_graph.py:309-336`).
  - El backtest captura el fallo de cada celda (`backtest.py:184-189`).
- [EVIDENCIA] **Reintentos.**
  - Los del SDK, configurables con `llm_max_retries` (`default_config.py:117-120`).
  - Yahoo, con backoff exponencial (`.../yahoo/common.py:64-91`).
  - Reddit espera hasta 60 s ante un 429 (`reddit.py:137-142, 208-219`).
  - No hay tiempo máximo por ejecución ni presupuesto de tokens (no aparecen en `default_config.py`).
- [EVIDENCIA] **Recursión.** Se limita a 100 pasos y se valida contra `max_tool_rounds`
  (`trading_graph.py:88-95`).

### 5.3 Tests

- [CÁLCULO] **Tamaño.** 88 archivos y 1 009 funciones `test_*`.
- [EVIDENCIA] **Sin red.**
  - Por defecto los tests corren sin red: un fixture bloquea los sockets y `curl_cffi`
    (`TA/tests/conftest.py:59-75`).
  - Solo un test está marcado como `integration`.
- [EVIDENCIA] **CI.** Python 3.11 a 3.14, una variante con `TZ=America/New_York`, ruff estricto y una
  prueba de instalación limpia (`TA/.github/workflows/ci.yml`; matriz en la línea 19).
- [EVIDENCIA] **Qué cubren:**
  - look-ahead: `test_news_lookahead.py`, `test_social_lookahead.py`,
    `test_fundamentals_lookahead.py`, `test_memory_pointintime.py`, `test_tool_date_enforcement.py`,
    `test_undated_tools_as_of.py`, `test_statement_knowledge_time.py` y `test_date_boundaries.py`;
  - ratings: `test_rating_integrity.py`;
  - rutas seguras: `test_safe_ticker_component.py`;
  - borrado de claves en los errores: `test_get_scrubbed.py`.
- [EVIDENCIA] **Qué no cubren:**
  - prompt injection: las menciones a "injection" se refieren a inyectar la memoria en el prompt
    (`test_memory_log.py:770-885`);
  - calidad o calibración de las decisiones;
  - pruebas con proveedores reales.
- [OPINIÓN] Es lógico en una librería. Pero significa que lo que a nosotros nos importa (si decide bien
  y si es manipulable) no está probado.

## 6. Seguridad

### 6.1 Llamadas de red

[EVIDENCIA]

| destino | cuándo | cita |
|---|---|---|
| El proveedor de LLM elegido (unas 19 opciones) | en cada llamada de un agente | `factory.py:31-56`; `openai_client.py:265-277` |
| `query2.finance.yahoo.com` (yfinance) | precios, noticias, perfil | `.../yahoo/common.py:16` |
| `www.alphavantage.co` | si se configura | `.../alpha_vantage/common.py:11` |
| `www.sec.gov`, `data.sec.gov` | estados financieros de EE. UU. | `sec_edgar.py:37-38` |
| `api.stlouisfed.org` | macro (FRED) | `fred.py:22` |
| `www.reddit.com` (RSS) | sentimiento | `reddit.py:68` |
| `api.stocktwits.com` | sentimiento | `stocktwits.py:30` |
| `gamma-api.polymarket.com` | eventos | `polymarket.py:23` |
| `api.typesafe.ai` u OpenRouter | solo con `TYPESAFE_API_KEY`. **Envía el texto de cada post** | `post_screen.py:27, 75-87, 139-140` |
| `api.github.com`, `api.tauric.ai` | solo en la CLI interactiva, una vez al día. Se desactiva con `TRADINGAGENTS_NO_UPDATE_CHECK` | `TA/cli/updates.py:1-8, 30-31, 43-46` |
| `auth.openai.com` y un servidor local en 127.0.0.1 | login con el plan de ChatGPT | `.../chatgpt_auth.py:29-37, 341` |
| `openrouter.ai/api/v1/models` | en la CLI, al elegir un modelo de OpenRouter | `TA/cli/prompts.py:245` |

[EVIDENCIA] Además, la cartera del llamante (posiciones y caja) viaja dentro de los prompts al
proveedor del LLM (`context.py:204-218`).

### 6.2 Claves

- [EVIDENCIA] **Al importar el paquete se carga `.env`**, buscándolo desde el directorio de trabajo
  hacia arriba. También se carga `.env.enterprise` (`TA/tradingagents/__init__.py:5-13`).
  - Si se importara desde el proceso del bot, leería el `.env` del repo, que contiene las claves de
    Binance.
  - Esas claves quedarían en el entorno de un proceso que procesa texto no confiable y habla con unos
    10 hosts externos.
  - [OPINIÓN] El riesgo es medio, aunque ningún agente tiene una herramienta para leer el entorno.
- [EVIDENCIA] **Buenas prácticas que sí tiene:**
  - claves en variables de entorno (`api_key_env.py:14-46`);
  - la clave que va en la URL (FRED, Alpha Vantage) se borra de los mensajes de error
    (`TA/tradingagents/dataflows/net.py:6-24`);
  - `backend_url` no se guarda en los informes (`trading_graph.py:255-260`);
  - los tokens OAuth de ChatGPT se guardan en un archivo con permisos 0600
    (`chatgpt_auth.py:5-8, 75`).
- [EVIDENCIA] **SEC.** Exige un User-Agent con nombre y contacto reales (`sec_edgar.py:96-111`).
  [OPINIÓN] Es un dato personal que sale hacia la SEC. Da igual si no se usa SEC (cripto).

### 6.3 Ejecución de código

- [EVIDENCIA] **Sin ejecución dinámica.**
  - Ni en `tradingagents/` ni en `cli/` hay `eval`, `exec`, `pickle`, `yaml.load` ni `shell=True`
    (`grep`).
  - El único `subprocess` relanza el propio login de la CLI (`TA/cli/prompts.py:686-688`).
  - El aviso de actualización solo *muestra* el comando; no lo ejecuta
    (`TA/cli/updates.py:181-207`).
- [EVIDENCIA] **Herramientas de los LLM.**
  - Los LLM no tienen herramientas de código, shell ni escritura; solo lectores de datos.
  - El ticker y la fecha de las herramientas salen del estado, no del modelo (`tools.py:18-38`).
  - El ID de serie de FRED se valida (`fred.py:113-133`).
  - Sí sale hacia terceros texto libre elegido por el modelo: el `topic` de Polymarket y la búsqueda
    de Yahoo.
  - [OPINIÓN] El riesgo de exfiltración es bajo, porque el contexto de esos agentes no contiene
    secretos.
- [OPINIÓN] **XML de Reddit.** Se parsea con `xml.etree.ElementTree` y un tope de 5 MB
  (`reddit.py:172-182, 207`). Con el expat moderno de Python 3.13 el riesgo de expansión de entidades
  es bajo, pero lo correcto sería `defusedxml`.

### 6.4 Escritura de archivos

- [EVIDENCIA] **Dónde escribe.**
  - Por defecto en `~/.tradingagents/`: logs, caché CSV por símbolo, memoria en Markdown con su
    `.lock`, checkpoints SQLite e informes en MD y HTML.
  - Se puede cambiar con `TRADINGAGENTS_RESULTS_DIR`, `TRADINGAGENTS_CACHE_DIR` y
    `TRADINGAGENTS_MEMORY_LOG_PATH`.
  - Citas: `default_config.py:3, 84-86`; `ohlcv.py:190-224`; `trading_graph.py:468-476`;
    `checkpointer.py:19-25`.
- [EVIDENCIA] **Protecciones:**
  - contra path traversal en tickers y en ids de ejecución (`symbols.py:147-180`;
    `backtest.py:161-165`);
  - escrituras atómicas con archivo temporal y bloqueo
    (`TA/tradingagents/dataflows/files.py:14-49`);
  - el informe HTML escapa los valores y desactiva el HTML crudo y las imágenes en el Markdown que
    escriben los LLM (`TA/tradingagents/report_html.py:188, 211-273`).
- [EVIDENCIA] **El memory log no es append-only.** Las decisiones se añaden al final, pero los
  resultados se escriben reescribiendo el archivo, y existe una poda opcional
  (`memory/log.py:59, 137-202, 276-308`).

### 6.5 Prompt injection (el riesgo principal)

**Vías de entrada** [EVIDENCIA]:

1. **El mensaje de sistema del Sentiment Analyst.**
   - Entran titulares y resúmenes de Yahoo.
   - Entran los cuerpos de 30 mensajes de StockTwits (hasta 280 caracteres, con el nombre de usuario).
   - Entran los títulos de posts de Reddit, con 240 caracteres del cuerpo.
   - Todo se interpola **sin escapar**, entre marcadores `<start_of_…>` y `<end_of_…>`, dentro del rol
     `system` (`sentiment_analyst.py:88-103, 147-170`; `stocktwits.py:132-151`;
     `reddit.py:323-335`). Lo único que se quita son los saltos de línea.
   - Un post puede cerrar el marcador y añadir instrucciones. Cualquiera puede publicar con el
     cashtag `$BTC`.
2. **Los resultados de herramientas del News Analyst**: noticias de Yahoo y Alpha Vantage, y el texto
   de las preguntas de Polymarket (`news.py:75-84`; `polymarket.py:143-163`).
3. **Propagación.**
   - Los informes los escribe un LLM que pudo ser manipulado.
   - Se copian literalmente en los prompts de Bull, Bear y los tres perfiles de riesgo
     (`bull_researcher.py:41-47`; `aggressive_debator.py:38-43`).
   - De ahí pasan al RM y al PM.
4. **Persistencia.**
   - Las decisiones y las reflexiones se guardan y se reinyectan en el PM de ejecuciones futuras,
     incluidas las "cross-ticker lessons" (`memory/log.py:93-135`; `portfolio_manager.py:35-40`).
   - Una inyección exitosa puede sobrevivir a su ejecución y contaminar otros activos.

**Defensas que existen** [EVIDENCIA]:
- la instrucción "Use only the evidence provided in this prompt" (`structured.py:36-39`), que no es
  una defensa contra la inyección;
- el ticker y las fechas, fijados desde el estado;
- el cribado opcional de Jev, que solo quita los posts que no tratan del activo
  (`post_screen.py:36-38, 144-157`);
- la salida tipada, que limita la **forma** del rating final, pero no su contenido.

**Impacto para nosotros** [OPINIÓN]:
- Con posts coordinados, un atacante podría mover el rating (la única salida que consumiría una
  máquina) y el texto de tamaño y stop.
- Si el rating solo puede **vetar** entradas que nuestro motor ya validó, lo peor que consigue es que
  dejemos de operar. Es un fallo seguro.
- Si el rating pudiera abrir o agrandar posiciones, sería una vía para manipular el dinero.

**Mitigaciones mínimas** [OPINIÓN]:
1. Consumir solo el enum validado; nunca texto.
2. Desactivar `social` por defecto. Si se quiere usar:
   - mover los datos al rol `user`;
   - sanearlos: quitar los marcadores, los caracteres de control, las URLs y cadenas del tipo
     "ignore previous instructions", y limitar la longitud.
3. Memoria efímera en cada ejecución, o sin "cross-ticker lessons".
4. Guardar los prompts y los resultados de las herramientas para poder auditarlos.
5. Escribir tests adversariales en nuestro wrapper, con posts inyectados simulados.

### 6.6 Resumen de riesgos

| # | riesgo | severidad [OPINIÓN] | evidencia | mitigación |
|---|---|---|---|---|
| S1 | Inyección vía Reddit, StockTwits o noticias que llega a los agentes que deciden | alta | §6.5 | enum + veto; sin `social`; saneado |
| S2 | Inyección persistente vía memory log | media-alta | `memory/log.py:93-135` | memoria efímera |
| S3 | El LLM propone tamaño, stop y entrada | alta si se consume | `schemas.py:164-183, 240-256` | ignorar esos campos (principio III) |
| S4 | `load_dotenv` al importar mezcla las claves | media | `__init__.py:12-13` | proceso y entorno separados |
| S5 | Dependencias sin lock y endpoints no oficiales (Yahoo, RSS de Reddit) | media (operativa) | `pyproject.toml:11-31` | lock con hashes; adaptadores propios |
| S6 | Los posts se envían a TypeSafe y la cartera al proveedor de LLM | baja-media (privacidad) | `post_screen.py:75-87`; `context.py:204-218` | sin `TYPESAFE_API_KEY`; no pasar la cartera |
| S7 | Archivos en `~/.tradingagents`, fuera del repo | baja | `default_config.py:3, 84-86` | apuntar las variables `TRADINGAGENTS_*` a un directorio propio |

## 7. Dependencias y aislamiento

[EVIDENCIA] Dependencias de ejecución (`TA/pyproject.toml:11-31`):
- `langchain-core>=1.6.5`, `langchain-anthropic>=1.7.4`, `langchain-google-genai>=4.4.0` y
  `langchain-openai>=1.6.6`;
- `langgraph>=1.2.12` y `langgraph-checkpoint-sqlite>=3.1.1`;
- `pandas>=3.0.6`;
- `yfinance>=1.7.0`, que trae `curl_cffi`;
- `stockstats`, `rich`, `typer`, `questionary`, `cryptography>=42`, `requests`, `python-dotenv`,
  `pytz`, `markdown-it-py`, `packaging` y `typing-extensions`.

| punto | nuestro entorno | TradingAgents | ¿conflicto? |
|---|---|---|---|
| Python | 3.13.18 (CI y nube en 3.13) | ≥ 3.11, CI hasta 3.14 | no |
| pandas | `requirements-research.txt:3` fija `pandas==3.0.5` (instalado: 3.0.5). `requirements.txt:12` pide `pandas>=2.0.0` | `pandas>=3.0.6` | **sí**: no pueden convivir en el mismo entorno sin cambiar nuestro pin. La 3.0.6 existe en PyPI y la última es la 3.1.2 [EVIDENCIA: `pip index versions`, 2026-11-30] |
| langchain / langgraph | no instalados | langchain-core ≥ 1.6.5 y langgraph ≥ 1.2.12 (en PyPI: 1.8.5 y 1.2.24) | no, pero añade un árbol grande: SDK de OpenAI, Anthropic y Google, httpx, etc. [VERIFICAR con un resolver] |
| yfinance | no está en `requirements.txt` | ≥ 1.7.0 (en PyPI: 1.8.0) | además, al importarse `yahoo/common.py`, que cargan el grafo y las herramientas, cambia la configuración global de yfinance (`.../yahoo/common.py:45`) |
| pydantic, requests, python-dotenv, cryptography | 2.13.5, 2.34.2, 1.2.3 y 50.0.1 | compatibles por cota | [VERIFICAR con un resolver] |

Efectos secundarios [EVIDENCIA]:
- **al importar el paquete:** carga `.env` y `.env.enterprise` (`__init__.py:5-13`);
- **al importar el grafo o las herramientas**, que cargan `yahoo/common.py`: fija
  `yf.config.debug.hide_exceptions = False` (`.../yahoo/common.py:45`). Un `import tradingagents`
  desnudo no lo hace;
- **al crear `TradingAgentsGraph`:** crea los directorios de caché y de resultados, por defecto en
  `~/.tradingagents` (`trading_graph.py:75-76`). `load_ohlcv` también crea el de caché
  (`.../yahoo/ohlcv.py:190`);
- la configuración global es mutable y la comparten todos los grafos del proceso
  (`TA/tradingagents/dataflows/config.py:33-41`; `trading_graph.py:70-73`).

**Conclusión** [OPINIÓN]. Aislarlo en un **venv y un proceso separados** es necesario, no opcional:
- **Venv propio** (por ejemplo `vendor/.venvs/tradingagents`, ignorado por git), con un lockfile con
  hashes.
- **Invocación** por subprocess o por la CLI, con timeout. La entrada va por argumentos y la salida es
  un JSON que nuestro código valida con su propio esquema.
- **Entorno mínimo.**
  - Solo la clave del LLM elegido (y la de FRED, si se usa). Nunca las de Binance o MT5.
  - `TRADINGAGENTS_RESULTS_DIR`, `TRADINGAGENTS_CACHE_DIR` y `TRADINGAGENTS_MEMORY_LOG_PATH` dentro de
    un directorio de datos del bot.
  - `TRADINGAGENTS_NO_UPDATE_CHECK=1`.
- **Red.** Si el despliegue lo permite, una lista blanca de salida: el proveedor del LLM y los vendors
  que se usen.

Esto cumple además la regla 3 de `vendor/README.md`: el bot no importa nada de `vendor/` sin una spec.

## 8. Compatibilidad con la constitución

| principio | situación | qué haría falta |
|---|---|---|
| I. Evidencia antes que dinero | `backtest.py` no produce las métricas del gate, y el look-ahead por memorización lo invalida (§4) | todo uso es un **ensayo nuevo**, preregistrado y evaluado en forward-test |
| II. Datos reales y causales | datos de Yahoo en lugar del broker; vela diaria incompleta en vivo; feeds sin archivo; ningún hash de los datos vistos | adaptadores de Binance con velas cerradas; registrar fuente y hash |
| III. Riesgo determinista | el LLM propone tamaño, stop y entrada, y no hay límites | consumir solo el rating y solo para vetar; el tamaño lo calcula nuestro motor |
| IV. Auditabilidad | guarda informes y debates, pero no prompts ni resultados de herramientas; la memoria se reescribe | capturarlo todo con callbacks en nuestro journal JSONL |
| V. Una sola fuente de verdad | tiene su propia configuración global y un `DEFAULT_CONFIG` compartido | generar su configuración desde la nuestra; no duplicar ningún límite |
| VI. Credenciales fuera del código | carga `.env` al importar | entorno separado y sin claves del exchange |
| VII. Calidad verificable | 1 009 tests sin red, pero ninguno de calidad de decisión ni de inyección | tests propios del wrapper: LLM simulado, inyección y esquema |
| VIII. Simplicidad y honestidad | el rating no está calibrado y el propio README lo presenta como orientativo | presentarlo como puntuación, nunca como probabilidad |

## 9. Recomendaciones para un uso efectivo (Binance primero)

1. **Rol: analista de contexto con poder de veto, nunca de iniciativa** [OPINIÓN].
   - `Sell` y `Underweight` (y, si se decide, `Hold`) significan "vetar las entradas largas" de
     nuestras estrategias deterministas.
   - `REVIEW` o un error significan "no hacer nada".
   - Su salida nunca abre, aumenta ni dimensiona una posición.
2. **Evaluarlo como un ensayo más** (principio I):
   - hipótesis, métrica y regla de decisión preregistradas. Por ejemplo: "¿el veto mejora la
     esperanza neta, tras costes, de la estrategia X?";
   - forward-test en Binance Demo Trading, solo con fechas posteriores al corte de entrenamiento del
     modelo fijado;
   - registrar el ID exacto del modelo;
   - contar el ensayo en `data/trials/trials.jsonl`.
3. **Adaptadores de datos de Binance**, antes de cualquier prueba:
   - nuevos *vendors* y herramientas con velas cerradas de nuestro feed (spot y USDT-M), funding, OI,
     Fear & Greed y noticias cripto;
   - ampliar `_CRYPTO_BASES` (BNB, TRX…) y fijar `benchmark_ticker`;
   - hacerlo en una rama propia del fork del usuario, conservando la licencia Apache-2.0 y
     `THIRD_PARTY_NOTICES.md`.
4. **Configuración segura por defecto:**
   - `selected_analysts=("market", "news")` hasta que exista el saneado;
   - memoria efímera;
   - `checkpoint_enabled=False` y `temperature=None`;
   - `max_tool_rounds` bajo (por ejemplo 5), para acotar coste y latencia.
5. **Coste y modelos:**
   - empezar con un nivel quick barato (`gpt-6-luna` o `claude-haiku-5-5`);
   - medir los tokens con callbacks durante una semana de demo antes de fijar el presupuesto;
   - con Claude, comprobar en el entorno aislado la salida estructurada con Opus 5.5 y Sonnet 5.5
     (§3.1).
6. **Integración: primero la spec.** Con `/speckit-specify`, un "contrato del adaptador de
   TradingAgents" con su esquema JSON, timeouts, aislamiento y tests, como pide la regla 3 de
   `vendor/README.md`.
7. **TradFi** (para la tarea correspondiente):
   - TradingAgents encaja mejor con acciones de EE. UU. (SEC EDGAR, StockTwits, r/wallstreetbets)
     que con cripto.
   - Pero trabaja en diario, con un horizonte de 5 sesiones. Nuestro nicho con evidencia es intradía
     (ORB-5 en US100).
   - La investigación concluye que las noticias sirven como **filtro de riesgo, no como señal**
     (`docs/daytrade/RESUMEN_INVESTIGACION.md` §4).
   - Como mucho aportaría contexto de eventos al calendario de vetos.
   - Los perpetuos TradFi de Binance (`XAUUSDT`, `XAGUSDT`) necesitan un mapeo de símbolos (§2.2).
8. **Upstream.**
   - TauricResearch reescribió el proyecto en TypeScript: la v1.0.1 es una CLI que exige una clave de
     Tauric y Node ≥ 22 (README y `package.json` de upstream).
   - El pin en v0.7.1 (Python) es una base razonable, pero dejará de recibir correcciones de upstream
     [VERIFICAR si habrá parches para la línea Python].
   - El mantenimiento y los parches de seguridad de las dependencias quedan de nuestra parte.

## 10. Pendiente de verificar

- [VERIFICAR] Los precios oficiales de `gpt-6-luna` y `gpt-6-sol`; solo hay fuentes secundarias.
- [VERIFICAR] Si `langchain-anthropic` fuerza `tool_choice` en `with_structured_output`, y qué efecto
  tiene con Opus 5.5 y Sonnet 5.5. Afecta al nivel barato del doc 04 (§7, P1): Sonnet 5.5 atiende al
  Research Manager y al Portfolio Manager, que usan salida estructurada. Se mide en el rodaje.
- [VERIFICAR] Los tokens reales por decisión: medirlos con `StatsCallbackHandler` en el entorno
  aislado, con datos simulados o en demo.
- [VERIFICAR] La resolución completa de dependencias en un venv aislado, sin ejecutar el paquete.
- [VERIFICAR] La convención de Alpha Vantage para noticias cripto y la composición actual del top 10.

## Fuentes externas

- Glasserman, P. y Lin, C. (2023). *Assessing Look-Ahead Bias in Stock Return Predictions Generated
  by GPT Sentiment Analysis*. https://arxiv.org/abs/2309.17322
- Sarkar, S. y Vafa, K. (2024). *Lookahead Bias in Pretrained Language Models*. Enlace obtenido por
  búsqueda [VERIFICAR]: https://conference.nber.org/conf_papers/f205530/f205530.pdf
- *Detecting Lookahead Bias in LLM Forecasts* (v1: *A Test of Lookahead Bias in LLM Forecasts*).
  https://arxiv.org/abs/2512.23847
- Xiao, Sun, Luo y Wang. *TradingAgents: Multi-Agents LLM Financial Trading Framework*.
  https://arxiv.org/abs/2412.20138
- Precios de GPT-6, solo fuentes secundarias:
  - https://www.thepricer.org/how-much-do-gpt-6-sol-and-luna-cost/
  - https://www.developersdigest.tech/models/gpt-6-luna
  - https://propakistani.pk/2026/09/24/openai-launches-gpt-6-sol-and-luna-with-50-lower-api-costs/amp/
- Precios y restricciones de la API de Claude: documentación oficial de Anthropic
  (https://platform.claude.com/docs), tabla de modelos en caché del 2026-11-03.
- Perpetuos TradFi de Binance: The Block, 2026-01-08.
  https://www.theblock.co/post/384743/binance-gold-silver-perpetual-contracts-usdt-settled
- TradingAgents upstream (v1.0.1, TypeScript): https://github.com/TauricResearch/TradingAgents
