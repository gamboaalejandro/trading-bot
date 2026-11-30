# TradingAgents: v0.7.1 (fork, Python) frente a v1.0.1 (original, TypeScript)

Fecha: 2026-11-30. Rama: `feature/eval-tradingagents-tradfi`. Es la tarea B de la evaluación de
TradingAgents.

**Pregunta.** ¿Qué versión fijamos en `vendor/TradingAgents`? ¿Conviene sincronizar el fork del
usuario con el original?

**Respuesta corta [OPINIÓN; los argumentos están en §7].**
- Mantener **v0.7.1** (`c4544913`) fijada.
- **No sincronizar** la rama principal del fork con v1.0.1.
- v1.0.1 no es una versión nueva del mismo programa, sino otro producto:
  - un asistente de investigación en TypeScript que depende de la API de Tauric, cuyo precio no
    se conoce;
  - sin Binance;
  - con cripto solo diaria;
  - sin fecha de análisis, así que no se puede reproducir un día pasado.

## Cómo leer este documento

- **Etiquetas:**
  - **[EVIDENCIA]**: archivo:línea o URL.
  - **[CÁLCULO]**: conteo propio sobre el repositorio; se indica cómo se hizo.
  - **[OPINIÓN]**: juicio argumentado.
  - **[VERIFICAR]**: no se pudo confirmar.
- **Citas:**
  - `v0.7.1:<archivo>:<línea>` se refiere al tag `v0.7.1` de `TauricResearch/TradingAgents`,
    commit `c4544913`. Es el mismo commit que fija el submódulo.
  - `v1.0.1:<archivo>:<línea>` se refiere al tag `v1.0.1`, commit `121265d1`.
- **Cómo se leyeron:** las dos versiones se leyeron **como datos**, en copias de solo lectura. No
  se instaló ni se ejecutó nada.
- **No accesible desde este entorno:**
  - `tauric.ai` y `tauricresearch.github.io`, bloqueados por el proxy;
  - la API de GitHub para el fork del usuario.

  Lo que depende de ellos queda como [VERIFICAR].

## 1. Qué es cada versión

| | v0.7.1 (fork del usuario, submódulo) | v1.0.1 (TauricResearch, `main`) |
|---|---|---|
| Qué es | **Framework multiagente de decisión.** Un grafo de LangGraph da una calificación de 5 niveles para un ticker y una fecha. | **Asistente de investigación** en terminal. Responde preguntas y cita la fuente de cada cifra. |
| Título | "Multi-Agents LLM Financial Trading Framework" (v0.7.1:README.md:30) | "Towards Agentic Finance Research" (v1.0.1:README.md:34) |
| Salida | `propagate()` devuelve `(final_state, signal)`. `signal` es Buy, Overweight, Hold, Underweight, Sell o `REVIEW` (v0.7.1:tradingagents/graph/trading_graph.py:167-181). | Texto con fuentes numeradas, que se puede exportar a PDF o Markdown (v1.0.1:docs/usage.md:44-54). En su memoria guarda una calificación de 5 niveles (v1.0.1:src/engine/memory.ts:39). |
| Agentes | Flujo: 4 analistas en paralelo (mercado, sentimiento, noticias y fundamentales), debate alcista/bajista, gestor de investigación, trader, 3 debatientes de riesgo y gestor de cartera (v0.7.1:README.md:80-114). | Un agente principal, 4 especialistas (Equity, Macro, Quant y Risk) y 16 skills (v1.0.1:README.md:97-116). |
| ¿Opera? | No tiene código de órdenes [CÁLCULO: 0 coincidencias de `place_order`, `create_order`, `ccxt`, `alpaca` o `submit_order` en `tradingagents/` y `cli/`]. El "simulated exchange" de v0.7.1:README.md:110 describe el paper. | "TradingAgents researches and answers; it does not place trades" (v1.0.1:README.md:118-119). |
| Lenguaje | Python 3.11 o superior (v0.7.1:pyproject.toml:10) con LangChain/LangGraph, pandas 3.0.6 o superior y yfinance (pyproject.toml:11-31). | TypeScript con Node 22 o superior (v1.0.1:package.json:8-10). Se distribuye como un ejecutable **para Linux y macOS** (v1.0.1:docs/install.md:3). |
| Licencia | Apache-2.0 (v0.7.1:LICENSE) | Apache-2.0 (v1.0.1:LICENSE y package.json:6), más las fuentes tipográficas OFL de `licenses/` |
| Publicación | 2026-10-27 (v0.7.1:CHANGELOG.md:9) | 1.0.1 el 2026-11-25 y 1.0.0 el 2026-11-24 (v1.0.1:CHANGELOG.md:3,12) |

**Relación entre las dos [EVIDENCIA + CÁLCULO].**
- v1.0.0 (`da95d50`) parte de la historia de v0.7.1: `c454491` es ancestro de `main` según
  `git merge-base --is-ancestor`.
- Pero es una reescritura (`git show --stat da95d50`):
  - cambian **437 archivos, con +75 455 y −30 644 líneas**;
  - desaparecen `cli/` y `tradingagents/`;
  - **en `main` ya no queda código Python del producto**; solo un script auxiliar de la web
    (`.github/site/build.py`).
- El original conserva la rama `0.7.x`:
  - su único commit posterior a v0.7.1 es `9fa1196` (2026-11-04), que solo cambia `README.md`
    para anunciar Trading-R1;
  - **la línea Python no tiene correcciones de código desde el 2026-10-27.**

## 2. Datos que usa cada versión

### 2.1 v1.x: casi todo pasa por la API de Tauric

- **Rutas [EVIDENCIA]** (v1.0.1:src/data/routes.ts:12-28). Tauric es el primer proveedor de todas
  las capacidades. Hay dos más:
  - **Yahoo:** solo da cotizaciones e históricos diarios, y solo de **valores cotizados**
    ("Yahoo serves listed securities only", v1.0.1:src/data/yahoo/provider.ts:208-211).
  - **Polymarket:** da los mercados de predicción.
- **Sin clave de Tauric:**
  - solo quedan Yahoo (acciones y ETF) y Polymarket;
  - con otro proveedor de LLM, `/login` pide igualmente la clave de Tauric "for filings,
    statements and news" (v1.0.1:README.md:72).
- **API de Tauric:**
  - Acceso: `https://api.tauric.ai` con una clave bearer (v1.0.1:src/data/tauric/transport.ts:24).
  - Alcance [CÁLCULO sobre `src/data/tauric/openapi.json`]: la especificación fijada es
    "Tauric API" 1.3.0 y tiene 55 rutas:

    | Grupo | Rutas |
    |---|---|
    | `markets` | 21 |
    | `securities` | 15 |
    | `series` | 5 |
    | `news` | 3 |
    | `futures` | 3 |
    | `fx` | 2 |
    | `crypto` | 2 |
    | otras | 4 |

- **Coste:**
  - La API está **medida** [EVIDENCIA]:
    - cada operación declara `x-tauric-operation: {quota: "data", entitlement: "data"}`
      (por ejemplo, openapi.json:158-161);
    - responde 429 `rate_limit_exceeded / quota_exhausted` (openapi.json:128).
  - **Precio, plan gratuito y cuotas: [VERIFICAR].**
    - El repositorio no los da.
    - `tauric.ai` está bloqueado desde aquí.
    - La búsqueda web no encontró ninguna tarifa.
  - No hay que dar por hecho que es gratis.
- **Cripto en la API de Tauric [EVIDENCIA]:**
  - **Instrumentos:** solo pares **spot**, con el formato `crypto:BTC-USDT`
    (v1.0.1:src/data/instrument-key.ts:5,35).
  - **Histórico** (openapi.json:8-60):
    - solo **velas diarias UTC**; cualquier otro intervalo devuelve 422;
    - empieza el **2024-07-01**;
    - cada petición cubre como máximo un año.
  - **Cotización:**
    - la API la describe como "a crypto pair's quote on its exchange", **sin decir qué exchange**
      (openapi.json:164 y siguientes);
    - además, "a crypto pair has no MIC" (openapi.json:14546).
  - **Perpetuos y funding:** no hay rutas para ninguno de los dos. `perpetual` solo aparece como
    valor de un enum (openapi.json:14770).
  - **Indicadores técnicos:**
    - el servidor no los sirve para cripto (v1.0.1:src/data/tauric/provider.ts:479-483);
    - las herramientas de cálculo locales sí pueden calcularlos sobre las velas leídas
      (`src/compute/indicators.ts`).
- **Binance:** no aparece ni en el código ni en la especificación de v1.0.1 [CÁLCULO: `grep -i
  binance` = 0].
- **TradFi [EVIDENCIA]**, relevante para la evaluación de TradFi:
  - **Acciones y ETF:** velas diarias e intradía de 15 min y 1 h. El intradía solo devuelve las
    últimas `limit` barras (openapi.json:5346 y siguientes).
  - **Futuros continuos:** velas diarias de hasta 5 años, sin marcar los cambios de contrato.
  - **FX:** cotización y tipos de referencia.
  - **Otros:** tipos de interés y curva, macro, filings de la SEC, estados financieros y noticias.

### 2.2 v0.7.1: proveedores gratuitos o con clave propia

- **Proveedores por defecto [EVIDENCIA]** (v0.7.1:tradingagents/default_config.py:158-167):

  | Dato | Proveedor |
  |---|---|
  | Precios, indicadores y noticias | yfinance |
  | Fundamentales | SEC EDGAR y después yfinance |
  | Macro | FRED, con clave gratuita opcional (v0.7.1:README.md:181) |
  | Mercados de predicción | Polymarket, sin clave |
  | Opcional | Alpha Vantage |
  | Sentimiento | Reddit y StockTwits |

- **Cripto [EVIDENCIA]:**
  - **Pipeline:** existe uno específico, `propagate(..., asset_type="crypto")`
    (trading_graph.py:167-172), que lee los subforos cripto de Reddit (CHANGELOG.md:74).
  - **Precios:**
    - salen de **Yahoo `BTC-USD`**;
    - los pares en USDT/USDC se convierten al par en USD de Yahoo, porque Yahoo no lista los
      pares en stablecoin (v0.7.1:tradingagents/dataflows/symbols.py:75-79);
    - por tanto, **no son precios de Binance**.
  - **Bases reconocidas:**
    - en formato de broker reconoce BTC, ETH, SOL, XRP, ADA, DOGE, LTC, BCH, DOT, AVAX y LINK
      (symbols.py:43-45);
    - BNB, por ejemplo, no está y habría que pasarlo en formato Yahoo (`BNB-USD`). Así obtiene
      precios, pero el sentimiento busca en subforos de acciones y StockTwits recibe un símbolo que
      no existe (doc 01 §2.2).
- **Binance:** no aparece [CÁLCULO: `grep -i binance` en `*.py` = 0].
- **Liquidación de decisiones [EVIDENCIA]:**
  - el horizonte por defecto es de 5 sesiones (`holding_period_days`, default_config.py:180);
  - un ticker sin sufijo, como `BTC-USD`, se compara con **SPY** salvo que se configure
    `benchmark_ticker` (v0.7.1:tradingagents/memory/settlement.py:16-37);
  - para cripto, ese benchmark no tiene sentido [OPINIÓN].
- **Causalidad [EVIDENCIA]:**
  - desde 0.5.x, la capa de datos sirve solo lo que se conocía en la fecha del análisis;
  - SEC EDGAR se lee tal como se presentó;
  - en fechas pasadas no entrega los estados financieros de Yahoo ni las operaciones de insiders
    (README.md:300-306);
  - el README dice que noticias, StockTwits y Reddit "still reflect now" (README.md:391), pero el
    código recorta cada fuente a la ventana de la fecha y declara "no disponible" lo que el feed no
    cubre (v0.7.1:tradingagents/dataflows/vendors/reddit.py:38-48, 280-292;
    `vendors/stocktwits.py:44-55, 108-120`; `vendors/yahoo/news.py:119-133`;
    `dataflows/date_window.py:24-32, 45-69`);
  - por eso **una ejecución con fecha pasada no ve el presente: recibe esos datos como ausentes**.
    No es una fuga, sino otro sistema, con menos datos que el que operaría en vivo (doc 01 §4.3).

## 3. Proveedores de LLM

| | v0.7.1 | v1.0.1 |
|---|---|---|
| Proveedores | OpenAI, Google, Anthropic, xAI, DeepSeek, Qwen, GLM, MiniMax, OpenRouter, Mistral, Kimi, Groq, NVIDIA NIM, Azure OpenAI, AWS Bedrock, Ollama, cualquier servidor compatible con OpenAI y el plan de ChatGPT (v0.7.1:README.md:160-196, 252) | Tauric AI (con la misma clave que los datos), OpenAI, Anthropic, Google, DeepSeek, OpenRouter, servidores compatibles con OpenAI (vLLM, Ollama, LM Studio) y el plan de ChatGPT (v1.0.1:docs/models.md:9-18) |
| Selección de modelo | Un proveedor por nivel. El modelo "quick" atiende analistas, debate y trader; el "deep", los gestores (README.md:289-296). Por defecto: `openai` con `gpt-6-luna` (quick) y `gpt-6-sol` (deep) (default_config.py:92-94). | Opciones `--model provider/id` y `--reasoning` (docs/models.md:26-34) |

Las dos admiten modelos locales. Eso nos importa por coste y privacidad, no por calidad, que habría
que medir [OPINIÓN].

## 4. Ejecución desatendida (headless)

### v0.7.1 [EVIDENCIA]

- **Formas de uso:**
  - **API de Python** dentro del proceso: `TradingAgentsGraph(config).propagate(ticker, fecha)`
    (README.md:254-287).
  - **CLI** sin preguntas, con flags y variables `TRADINGAGENTS_*`. Sin terminal, si falta un dato
    se detiene antes de empezar (README.md:212-218).
- **Utilidades:**
  - `run_backtest` sobre una rejilla de tickers × fechas (README.md:365-383);
  - `settle_all_pending()` para tareas programadas (README.md:345);
  - checkpoints (README.md:347-363).
- **Acepta una fecha de análisis**, así que se puede reproducir un día concreto.
- **Agentes por decisión** [CÁLCULO: `tradingagents/agents/*`, `graph/conditional_logic.py:16-26`
  y `max_tool_rounds` en default_config.py:137]. Con la configuración por defecto, cada decisión
  pasa por **12 roles de agente**:

  | Rol | Cantidad |
  |---|---|
  | Analistas: Market, News y Fundamentals, con un bucle de hasta 20 rondas de herramientas; Sentiment, sin herramientas y con los datos precargados en 1 llamada (sentiment_analyst.py:57-125; setup.py:66-68) | 4 |
  | Turnos de debate | 2 |
  | Gestor de investigación | 1 |
  | Trader | 1 |
  | Turnos de riesgo | 3 |
  | Gestor de cartera | 1 |

- **Coste en tokens por decisión:** el repositorio no lo da. El doc 01 (§3.2-3.4) lo estima en unas
  15-17 llamadas y ≈ 0.05-0.36 USD por decisión cripto, según los modelos. Hay que medirlo
  [VERIFICAR].

### v1.0.1 [EVIDENCIA]

- **Uso desatendido** (docs/usage.md:56-66 y 165-182):
  - `tradingagents -p "pregunta" --json` emite eventos JSONL;
  - `--limit` limita tiempo, tokens y pasos;
  - los códigos de salida son 0, 1, 2, 3 y 130.
- **Sin fecha de análisis:**
  - las únicas opciones son `prompt`, `limit`, `json`, `yes`, `continue`, `resume`, `model` y
    `reasoning` (v1.0.1:src/cli/args.ts:22-33);
  - el calendario de cada turno es el "hoy" del reloj (v1.0.1:src/engine/calendar.ts:22-24). El
    motor admite un reloj inyectable (`options.now`, v1.0.1:src/engine/engine.ts:283), pero la CLI
    no lo expone;
  - por tanto, **no se puede reproducir un día pasado ni hacer backtest de sus respuestas**.
- **Salida:** prosa con fuentes, sin un campo estructurado de decisión.
- **Integración desde Python:**
  - hay que lanzarlo como subproceso y leer el JSONL;
  - no hay binario para Windows (docs/install.md:3), que es el sistema del PC del usuario.
- **Conexiones con Tauric:**
  - la sincronización con la cuenta de Tauric viene desactivada (docs/usage.md:151-163);
  - la comprobación de versiones se apaga con `TRADINGAGENTS_NO_UPDATE_CHECK`
    (docs/configuration.md:43).

## 5. Madurez

| | v0.7.1 | v1.0.1 |
|---|---|---|
| Historial | 17 versiones, de 0.1.0 (2025-06-05) a 0.7.1 (2026-10-27) [CÁLCULO: cabeceras de CHANGELOG.md] | 2 versiones: 1.0.0 (2026-11-24) y 1.0.1 (2026-11-25). Hoy tiene **5 días**. |
| Tests | 88 archivos de test (90 `.py` en `tests/`) con 1 009 funciones `test_`, sin red y con 1 test de integración; CI en Python 3.11-3.14 [CÁLCULO] | **0** archivos de test en el repositorio público [CÁLCULO]. La CI hace typecheck, lint, compilación y un smoke test (.github/workflows/build.yml:33-38). |
| Mantenimiento | La rama `0.7.x` no tiene cambios de código desde v0.7.1. Probablemente está congelada [OPINIÓN]; no consta si tiene soporte [VERIFICAR]. | Es la línea activa del original. |
| Señales de calidad | El CHANGELOG muestra muchas correcciones de look-ahead y causalidad (0.3.1, 0.4.0, 0.5.0, 0.5.2, 0.7.0 y 0.7.1). Indica cuidado, pero también que esos fallos eran frecuentes: hay que auditarlo, no fiarse [OPINIÓN]. | Diseño cuidado: fuentes citadas, respuestas validadas contra la especificación y skills sin acceso a la shell (docs/usage.md:147). Pero está recién publicada. |

## 6. Encaje con la constitución

| Principio | v0.7.1 | v1.0.1 |
|---|---|---|
| I. Evidencia | Permite backtest por fechas, pero el **look-ahead del propio LLM** contamina cualquier fecha anterior a su corte de entrenamiento. Solo cuenta como evidencia lo registrado en sombra después de ese corte [OPINIÓN, apoyada en arXiv 2605.24564 y 2512.23847, según sus resúmenes]. | Sin fecha de análisis, la evidencia solo puede acumularse hacia delante. |
| II. Datos causales | Precios, SEC y feeds recortados a la fecha de análisis; en fechas pasadas, el sentimiento y parte de las noticias llegan como "no disponible" (§2.2). En vivo entra la vela diaria aún abierta (doc 01 §4.3). Además, Yahoo `BTC-USD` ≠ Binance `BTCUSDT`. | Cripto diaria desde 2024-07, de un exchange que no se nombra. |
| III. Riesgo determinista | Su trader y su gestor de cartera hablan de "magnitude" y de cartera. **Nada de eso puede llegar al tamaño de una orden**: solo se lee la calificación. | Solo investiga. No crea riesgo de órdenes, pero tampoco da una señal estructurada. |
| IV. Auditabilidad | Guarda el informe, `run_settings` y el estado (CHANGELOG.md:117). Se puede registrar el hash del informe en el journal. | Eventos JSONL con sus fuentes. |
| VI. Credenciales | Claves en variables de entorno o `.env`. | Variables de entorno o `credentials.json`. Añade la clave de un tercero (Tauric). |
| VII. Tests | Trae sus propios tests en Python. Nuestra integración necesita los suyos, con mocks. | Sin tests públicos. |
| VIII. Honestidad | La calificación es una puntuación, **no una probabilidad calibrada**. | Igual. |

## 7. Recomendación [OPINIÓN]

### 7.1 Versión que fijar: v0.7.1 (`c4544913`), sin cambios

1. **Da lo que necesitamos: una señal estructurada y reproducible por fecha.**
   - `propagate()` devuelve, para un instrumento y una fecha, una de las 5 calificaciones o
     `REVIEW`.
   - Eso encaja con el papel de asesor o veto que permite el principio III.
   - v1.0.1 devuelve prosa y no acepta fecha de análisis.
2. **Está en el mismo lenguaje que el bot.**
   - Es Python 3.11 o superior con pandas 3, igual que el repositorio (Python 3.13).
   - v1.0.1 necesita Node 22 o un binario, y no hay binario para Windows.
3. **No depende de una API de pago con precio desconocido.** En v1.0.1, la cripto solo llega con
   la clave de Tauric, y aun así es diaria, spot y sin Binance.
4. **Es más madura.** Tiene 17 versiones y 88 archivos de test, con 1 009 tests. v1.0.1 tiene 5 días y ningún test
   público.
5. **Ninguna de las dos cubre lo que necesitamos de Binance.**
   - Falta en ambas: datos de Binance, futuros USDT-M, funding e intradía cripto.
   - En los dos casos, los datos de mercado del bot vienen de nuestro propio pipeline de Binance.
   - v0.7.1 al menos permite elegir proveedor por categoría (`data_vendors` y `tool_vendors`,
     default_config.py:158-171). Un proveedor de Binance sería un parche de Python auditable.
   - Ese parche es código nuevo y necesita su propia spec.

**Lo que cuesta elegir v0.7.1:**
- **Mantenimiento:** la línea Python parece congelada, así que **el mantenimiento pasa a ser
  nuestro**.
- **Dependencias:** LangChain, LangGraph, yfinance y los SDK de LLM deben vivir **fuera del entorno
  del bot**, en un venv o un proceso aparte. El bot lo invoca y lee un JSON.

### 7.2 Cómo usar los agentes sin romper la constitución (propuesta para la spec de integración)

- **Papel:**
  - Es un asesor diario de contexto por activo (las 10 primeras cripto en Binance).
  - **Solo puede restar riesgo**: vetar entradas nuevas o no hacer nada.
  - Nunca suma tamaño, nunca abre operaciones y nunca toca límites.
  - Las reglas del bot y el gate siguen siendo deterministas.
  - Ejemplo de correspondencia, a decidir en la spec:
    - `Sell` o `Underweight`: veto de largos ese día.
    - `Hold`: sin efecto.
    - `REVIEW`: sin efecto, con alerta.
- **Fase 1 (sombra):**
  - Se ejecuta una vez al día, tras el cierre UTC, con fecha de análisis igual al último día
    cerrado.
  - La calificación y el hash del informe van al journal, **sin efecto en las órdenes**.
  - Se miden el coste en tokens y el tiempo de cada ejecución.
- **Gate:**
  - El veto solo se activa si mejora las operaciones según una prueba preregistrada:
    - se comparan las operaciones filtradas con las no filtradas;
    - con costes, DSR y el número de ensayos del log.
  - Solo cuentan las **fechas posteriores a la publicación del snapshot del modelo**, una cota más
    segura que el corte de entrenamiento que declara el proveedor (doc 03 §4).
  - Cada variante (modelo, analistas, correspondencia) cuenta como un ensayo.
- **Datos:**
  - `benchmark_ticker` = BTC para cripto, no SPY.
  - Los precios para decidir salen del broker (Binance), nunca de Yahoo, como exigen las
    restricciones del dominio.
- **Fallos** (regla común con el doc 03 §6.2 y el doc 04 §2.8):
  - En sombra no tienen efecto: cualquier fallo da `NO_ACTION`.
  - Si el veto llega a activarse, la política tiene que coincidir con lo que pasó el gate:
    - si la estrategia base pasó el gate **sin** veto, un fallo del asesor la deja operar con todas
      sus reglas deterministas (fallo abierto);
    - si no, o si el veto forma parte de lo validado, el fallo **bloquea las entradas nuevas**
      (fallo cerrado), igual que el calendario con fallo seguro.
  - Hoy todo el cripto diario está en nivel C (`FINAL_REPORT.md` §0). Ninguna estrategia base ha
    pasado el gate, así que la única opción aplicable sería el fallo cerrado.

### 7.3 ¿Sincronizar el fork con v1.0.1? No

- **Qué haría la sincronización:**
  - "Sync fork" en `main` **cambiaría el código Python por el TypeScript** (437 archivos en
    `da95d50`).
  - El submódulo no se rompería: fija un SHA, y `c4544913` sigue siendo ancestro de `main` en el
    original.
  - Pero la rama del fork ya no representaría lo que usamos.
  - Además, `git submodule update --remote` saltaría a TypeScript.
- **Higiene propuesta:**
  1. En el fork, crear la rama `bot/0.7.x` desde `v0.7.1` para nuestros parches auditados
     (proveedor de Binance, benchmark cripto, liquidación 24/7).
  2. No usar `--remote` con este submódulo.
  3. Cada cambio de SHA es un cambio revisado (regla 1 de `vendor/README.md`).
  4. Vigilar la rama `0.7.x` del original solo por si publica correcciones.
- **v1.0.1 no entra ahora como submódulo (YAGNI):**
  - Si el usuario quiere un asistente para su propia investigación de TradFi (filings, macro,
    valoraciones), puede instalarlo **fuera del bot**, con su propia clave de Tauric y después de
    conocer la tarifa.
  - Sus definiciones de agentes y skills (`specs/agents/*.md` y `specs/skills/*/SKILL.md`, con
    licencia Apache-2.0 y en el estándar Agent Skills) pueden servir **de referencia** para skills
    propias de Claude Code, como `risk-assessment` o `thesis-review`.

## 8. Pendiente de verificar

- [VERIFICAR] **API de Tauric:**
  - tarifa, plan gratuito, cuotas y términos de uso;
  - de qué exchange salen sus cotizaciones cripto.
- [VERIFICAR] **Rama `0.7.x`:** si Tauric la va a mantener, por ejemplo con correcciones de
  seguridad.
- [VERIFICAR] **Fork en GitHub:**
  - no se pudo comprobar el estado real de `gamboaalejandro/TradingAgents`, porque la API de GitHub
    no está habilitada para ese repositorio en esta sesión;
  - el submódulo fija `c4544913` (`git submodule status`).
- [VERIFICAR] **Ejecución de v0.7.1 con el modelo elegido:**
  - coste en tokens y latencia;
  - fecha de corte del entrenamiento del modelo.

## Fuentes

- `https://github.com/TauricResearch/TradingAgents`, leído en copias de solo lectura:
  - tag `v0.7.1`: `c4544913a14ed3df5f1ed7b9e8483270ce20682a`;
  - tag `v1.0.1`: `121265d18d467ac717f7af99cb0d669c15d2e73c`;
  - rama `origin/0.7.x`: `9fa1196`.
- `.gitmodules` y `vendor/README.md` de este repositorio.
- Look-ahead de los LLM en backtests financieros (solo se leyeron los resúmenes):
  - https://arxiv.org/abs/2605.24564
  - https://arxiv.org/abs/2512.23847
