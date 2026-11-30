# TradingAgents y TradFi de Binance: resumen para decidir

Fecha: 2026-11-30. Rama: `feature/eval-tradingagents-tradfi`. Resume y enlaza los documentos de la
evaluación (lista al final). **No cambia código del bot ni ejecuta nada de TradingAgents.**

**Estado.** Una verificación independiente revisó cada afirmación de los documentos. Lo refutado se
corrigió y lo incierto lleva [VERIFICAR]. El último apartado resume qué cambió.

**Etiquetas.** **[EVIDENCIA]**: dato con fuente (archivo:línea o URL, en el documento enlazado).
**[CÁLCULO]**: cuenta propia. **[OPINIÓN]**: recomendación argumentada. **[VERIFICAR]**: sin
confirmar.

## Respuesta corta

1. **TradingAgents ya está en el proyecto** como submódulo `vendor/TradingAgents`, fijado en
   `c4544913`. Es tu fork `gamboaalejandro/TradingAgents` en la versión v0.7.1 (Python,
   Apache-2.0). **No se ejecuta** hasta que exista su spec (`vendor/README.md`, regla 3).
2. **Versión: quedarnos en v0.7.1 y no sincronizar el fork con v1.0.1.** v1.0.1 es otro producto: un
   asistente de investigación en TypeScript que depende de una API de pago con precio desconocido y
   no acepta una fecha de análisis.
3. **Lo demostrado sobre los LLM que operan es sobre todo negativo** [OPINIÓN basada en evidencia]:
   - no hay ningún agente con un edge neto, persistente y medido fuera de su entrenamiento;
   - los LLM memorizan el pasado, así que un backtest suyo no vale como evidencia;
   - se dejan manipular con texto envenenado.
4. **Uso efectivo y seguro:** un **comité diario por moneda**, aislado y sin claves, que **solo
   puede vetar entradas largas nuevas**. Empieza **en sombra** (sin efecto en las órdenes), con una
   evaluación preregistrada que cuenta como un ensayo. Es gasto de investigación (~18-37 USD/mes),
   no una inversión.
5. **TradFi en Binance: "aún no".** Casi todo lo que estudiamos para MT5 existe como perpetuo
   (QQQ y megacaps). Pero, en el escenario realista, solo la comisión ya cuesta 0.25 R por
   operación, frente al ≤ 0.10 R que pide el gate, y la historia es de menos de un año. Recomendamos **registrar datos y hacer una
   sombra determinista**, sin órdenes, con revisión preregistrada hacia el **2027-04-02**.
6. **Cripto:** el universo es el top 10 de Binance, elegido con una regla ex-ante (§5.4).
   Recordatorio: todo el cripto diario está en nivel C (`FINAL_REPORT.md` §0), y **un LLM no cambia
   eso**.

## 1. Qué es TradingAgents

- [EVIDENCIA] Un grafo de LangGraph con **12 papeles de LLM**:
  - 4 analistas que trabajan en paralelo: mercado, sentimiento, noticias y fundamentales;
  - un debate entre un investigador alcista y otro bajista;
  - un gestor de investigación y un trader;
  - un debate de riesgo entre tres perfiles;
  - un gestor de cartera.
- Para un par (ticker, fecha) devuelve **una calificación de 5 niveles** (Buy, Overweight, Hold,
  Underweight o Sell), o `REVIEW` si no está clara, junto con informes en prosa
  ([01 §0-§1](01_auditoria_tradingagents_v071.md)).
- [EVIDENCIA] **Lo que no hace:**
  - no envía órdenes ni lleva una cartera;
  - no tiene límites de riesgo deterministas;
  - su trader escribe tamaño y stop como texto o números sin validar.

  Por el principio III, de su salida **solo se puede leer la calificación**
  ([01 §1.3-§1.4](01_auditoria_tradingagents_v071.md)).
- [EVIDENCIA] **Datos:**
  - usa velas **diarias de Yahoo** (`BTC-USD`), no precios de Binance;
  - reconoce 11 criptos por nombre; faltan BNB y TRX;
  - no ve funding, open interest ni noticias cripto especializadas;
  - para cripto compara contra SPY (el S&P 500) si no se configura otro benchmark
  ([01 §2](01_auditoria_tradingagents_v071.md)).
- [CÁLCULO] **Coste por decisión cripto:** unas 15-17 llamadas al LLM en el caso típico (hasta ~55
  en el peor) y ≈ 0.05 USD con los modelos baratos ([01 §3](01_auditoria_tradingagents_v071.md)).
- [EVIDENCIA] **Riesgos al integrarlo:**
  - al importarse carga el `.env` que encuentre al subir desde el directorio de trabajo, y el del
    bot tiene las claves de Binance;
  - pide `pandas>=3.0.6` (nosotros fijamos 3.0.5);
  - mete en los prompts, sin sanear, texto de Reddit, StockTwits y Yahoo.

  Por eso **solo puede correr aislado** ([01 §6-§7](01_auditoria_tradingagents_v071.md)).

## 2. Qué versión usar y por qué

**Recomendación [OPINIÓN]: v0.7.1 (`c4544913`), fijada, sin sincronizar el fork con v1.0.1**
([02 §7](02_versiones_tradingagents.md)).

| | v0.7.1 (Python, la que usamos) | v1.0.1 (TypeScript, el original actual) |
|---|---|---|
| Qué devuelve | una calificación estructurada por instrumento y **fecha** | prosa con fuentes; **no acepta fecha de análisis**, así que no se puede reproducir un día pasado |
| Datos | proveedores gratuitos o con clave propia (Yahoo, SEC, FRED…) | casi todo pasa por la **API de Tauric**, medida y con precio desconocido [VERIFICAR] |
| Cripto | diaria vía Yahoo; sin Binance | diaria, solo spot y desde 2024-07-01; sin Binance |
| Lenguaje | Python, igual que el bot | Node 22; binarios solo para Linux y macOS (tu PC es Windows) |
| Madurez | 17 versiones; 88 archivos de test con 1 009 tests | 2 versiones de noviembre de 2026; 0 tests públicos |

**Lo que cuesta elegir v0.7.1** [OPINIÓN]:
- **Mantenimiento.** La línea Python del original no tiene cambios de código desde el 2026-10-27, así
  que el mantenimiento pasa a ser nuestro.
- **Parches.** Lo que haya que parchear (leer nuestros datos de Binance, el benchmark de cripto) irá
  en una rama `bot/0.7.x` de tu fork, revisado y con un cambio de SHA del submódulo cada vez.
- **Sin `--remote`.** Nunca se usa `git submodule update --remote`, que saltaría a TypeScript.

## 3. Qué está demostrado sobre los LLM operando

Detalle y fuentes en [03 §1-§5](03_evidencia_llm_trading.md).

| | afirmación | fuerza |
|---|---|---|
| **Demostrado** | Los LLM **memorizan** datos financieros anteriores a su corte; eso infla cualquier backtest en esas fechas, y ni las instrucciones ni el enmascarado lo arreglan de forma fiable | fuerte (lo segundo, moderada-fuerte) |
| **Demostrado** | Las ventajas publicadas **se encogen o desaparecen** con ventanas largas, más activos, costes o fechas posteriores al corte | fuerte |
| **Demostrado** (simulación) | Las cadenas multiagente con la estructura de TradingAgents **se dejan manipular**: con un 10 % de noticias envenenadas cambia lo que "perciben" | moderada-fuerte |
| **Bien respaldado** | En vivo, la **mayoría no bate a un benchmark pasivo**, y la calidad general del modelo no predice el resultado | moderada (ventanas cortas) |
| **Bien respaldado** | Su **gestión de riesgo es mala**: los controles tienen que vivir fuera del modelo | moderada |
| **No demostrado** | Que TradingAgents, o cualquier sistema multiagente, tenga un **edge neto y persistente** | — |
| **No demostrado** | Que aporten algo en **cripto intradía o perpetuos** (la evidencia es negativa o anecdótica) | — |
| **Sin estudios** | Que un **veto** de un LLM mejore una estrategia de reglas, o que sus calificaciones sean probabilidades calibradas | — |

**Ejemplos** [EVIDENCIA, con matices en el doc 03]:
- **El paper de TradingAgents** prueba 3 acciones durante unos meses, en una sola ejecución. La
  ventana exacta es ambigua [VERIFICAR].
- **La única réplica independiente** encontrada (1 año, 5 acciones, costes incluidos los tokens) lo
  deja por debajo de comprar y mantener en 4 de 5.
- **Alpha Arena** (perpetuos cripto con dinero real, 17 días): 4 de los 6 modelos perdieron, con una
  media de ≈ −28 % a −32 % según la serie de datos.

**Ventanas tan cortas no separan habilidad de suerte.** [CÁLCULO] Con 2-8 semanas, el IC95 del
Sharpe anual es de ±4 a ±9.

**Lectura** [OPINIÓN]. Encaja con lo que ya sabíamos: las noticias sirven como **filtro de riesgo,
no como señal** (`docs/daytrade/RESUMEN_INVESTIGACION.md` §4). El valor plausible de un LLM está en
**restar riesgo, mejorar hipótesis y explicar**, y también hay que medirlo.

## 4. Cómo lo usaremos de forma efectiva y segura

Diseño completo y borrador de la spec 009 en [04](04_diseno_integracion.md).

### 4.1 Papel

| papel | qué hace | efecto máximo |
|---|---|---|
| **A. Comité diario por moneda** | Tras el cierre UTC lee lo que nuestras reglas no leen (noticias, anuncios del exchange, contexto de derivados) y emite `NO_ACTION` o `VETO_LONG` | fase 1: **ninguno** (sombra). Solo tras pasar un gate preregistrado: bloquear **entradas largas nuevas** de esa moneda ese día |
| B. Asistente de hipótesis (spec 010, opcional) | Ayuda a argumentar y criticar tus combinaciones y redacta borradores de preregistro | ninguno; no ve resultados fuera de muestra |
| C. Briefing diario en español | Explica veredictos y decisiones copiando cifras del journal | ninguno |

**Nunca** [EVIDENCIA de diseño, 04 §1.3]:
- abre, cierra, dimensiona ni modifica posiciones, stops o límites;
- recibe claves de Binance o MT5;
- recuerda resultados entre ejecuciones;
- cuenta como evidencia con un backtest de fechas pasadas.

### 4.2 Cómo se protege [OPINIÓN, 04 §2-§3]

- **Aislamiento:**
  - contenedor o venv aparte, sin claves del exchange y con `TZ=UTC`;
  - red solo hacia el proveedor del LLM;
  - la imagen no copia el repositorio ni ningún `.env`.
- **Datos causales de Binance:**
  - nuestro código prepara una instantánea de velas **cerradas**, noticias saneadas y contexto, con
    sha256;
  - el fork se parchea para leer solo esa instantánea, **incluidos dos caminos que hoy van
    directos a Yahoo** (el snapshot de mercado y la identidad del instrumento).
- **Salida mínima:**
  - de toda la respuesta solo se lee un enum, validado con un esquema estricto;
  - si alguien inyecta texto, lo peor que consigue es un veto, es decir, **no operar**.
- **Fallo seguro:**
  - en sombra, cualquier fallo da `NO_ACTION` y una alerta, y no se reintenta para buscar otro
    veredicto;
  - si algún día el veto se activa, falla abierto solo si la estrategia base pasó el gate sin él.
    Si no, falla cerrado (bloquea las entradas nuevas). Hoy, con todo en nivel C, sería cerrado.
- **Veto que solo resta:**
  - se aplicará como una máscara **después** del dimensionado;
  - si se aplicara antes, el objetivo de volatilidad agrandaría las demás monedas.

### 4.3 Cómo se evalúa [OPINIÓN + CÁLCULO, 04 §4]

- **Preregistro y presupuesto de ensayos:**
  - se preregistra (`ADVISOR-1`) antes de la primera ejecución que cuenta, incluida la hora a la que
    estaría disponible el veredicto en un uso real;
  - consume 1 de los 19 ensayos que quedan de 40.
- **Nivel 1, sobre las 10 monedas cada día:**
  - mide si el comité tiene alguna información (IC, Brier);
  - si no la tiene, se apaga por futilidad en el **día 180 o 365**.
- **Nivel 2, sobre las operaciones de la estrategia consumidora:**
  - es lo único que puede activar el veto;
  - [CÁLCULO] para un efecto de 0.2 R hacen falta ≈ 470-750 días, y es una cota optimista;
  - **la activación es improbable antes de 2028.**
- **Coste** [CÁLCULO]:
  - con el nivel barato, unos 18 USD/mes en el caso típico y 37 en el pesimista (10 monedas más una
    submuestra de consistencia en BTC);
  - **techo recomendado: ≈ 40 USD/mes**.
  - Solo se paga a sí mismo con cuentas de unos 1 200-2 500 USD o más, sin contar la submuestra
    de consistencia (con ella, un 20 % más). Con los 100 USD de validación, nunca.

### 4.4 Un problema previo que conviene arreglar ya

[EVIDENCIA] El repositorio no tiene `.dockerignore` y `deploy/Dockerfile:10` hace `COPY . .`. Si
existe un `.env` al construir, **la imagen del bot lo contiene, con las claves de Binance**
(principio VI). No depende de TradingAgents: es un hotfix pequeño, que se suma a la **rotación de
claves pendiente** de `DECISIONES_USUARIO.md` ([04 §2.3](04_diseno_integracion.md)).

## 5. Binance TradFi: qué ofrece y qué recomendamos

Detalle, fuentes y fechas en [`docs/daytrade/10_binance_tradfi.md`](../daytrade/10_binance_tradfi.md).

### 5.1 Qué ofrece (a 2026-11-30) [EVIDENCIA]

| producto | qué es | desde |
|---|---|---|
| **Perpetuos TradFi** | futuros perpetuos USDⓈ-M liquidados en USDT sobre metales, energía, acciones y ETF de EE. UU., acciones asiáticas y divisas. Los ofrece Nest Exchange Limited (regulada en ADGM, Abu Dabi) a usuarios elegibles, nunca de EE. UU. **Exigen firmar un acuerdo aparte** | 2026-01 (oro y plata) |
| Acciones y ETF de EE. UU. con bróker | más de 7 000 valores, desde 5 USD y sin comisión (Nest Trading y Alpaca) | 2026-06-01 |
| bStocks | acciones tokenizadas 1:1, negociables 24/7 en spot | 2026-06-12 |
| Opciones sobre acciones | más de 1 000 acciones y ETF de EE. UU., con entrega física | 2026-09-01 |

**Condiciones de los perpetuos:**
- **Catálogo:** más de un centenar; el número exacto está sin confirmar [VERIFICAR].
- **Horario:** acciones y ETF 24/7; materias primas 24/5.
- **Funding:** cada 8 h, con tope de ±2 % en acciones.
- **Comisión de un usuario normal:** 0 % maker y 0.04 % taker, con la promoción vigente.
- **Apalancamiento:** en acciones, casi siempre hasta 10x. Nuestro tope sigue siendo 3x aislado.

**Lo que estudiamos para MT5 y existe en Binance:**
- QQQ, NVDA, AAPL, MSFT, GOOGL, AMZN, META, TSLA, AMD y AVGO;
- SMH, con poca liquidez;
- **no encontré un perpetuo del índice US100**: el sustituto es el ETF QQQ.

### 5.2 Por qué "aún no" [CÁLCULO + EVIDENCIA]

1. **Coste.** En un ORB-5 sobre QQQUSDT, la comisión taker en la entrada y en la salida suma
   8 pb, es decir, **0.25 R**. El gate pide ≤ 0.10 R; el CFD US100 de MT5 cuesta 0.011-0.020 R.
2. **Historia.** QQQUSDT tiene unas 165 sesiones NYSE y TSLAUSDT, el más antiguo, unas 211. No
   alcanza para el walk-forward del gate.
3. **Reglas que cambian.** Hubo al menos 8 cambios de reglas en 10 meses (funding, horarios,
   cálculo del índice, comisiones).
4. **Incidentes recientes:**
   - un desplome en fin de semana de los perpetuos de chips (2026-10-17);
   - la caída del proveedor nocturno de precios (2026-10-20);
   - el **hackeo de Binance de ~6.3 bn USD** (2026-10-29);
   - restricciones en el EEE desde 2026-07-01.
5. **Microestructura sin medir.** La composición del índice no se puede auditar por API, y los
   stops pueden expirar con la protección de precio. Esto último se controla en código, pero hay
   que detectarlo.
6. **Demo Trading.** No consta que Binance Demo Trading tenga perpetuos TradFi [VERIFICAR].

### 5.3 Qué recomendamos hacer con esos activos [OPINIÓN]

1. **La lista de símbolos ejecutables sigue siendo solo cripto.** El código rechaza cualquier
   contrato con `contractType = TRADIFI_PERPETUAL` en `exchangeInfo`, nunca por el nombre: por
   ejemplo, `SPXUSDT` es un memecoin, no el S&P 500.
2. **No firmes todavía el acuerdo TradFi-Perps.** Ni el bot ni los agentes lo firmarán nunca, porque
   es un acto jurídico tuyo.
3. **Registro de solo lectura** desde tu PC o VPS, sin claves y sin órdenes:
   - velas del contrato, del mark y del índice; funding; spread por minuto; horarios y parámetros;
   - para QQQUSDT, SPYUSDT, NVDA, AAPL, MSFT, GOOGL, AMZN, META, TSLA, AMD y XAUUSDT.
4. **Sombra determinista** del ORB-5 sobre QQQUSDT en paralelo con US100 en MT5 demo. Mide coste/R,
   base en la apertura, funding de las 16:00 UTC y spread por sesión.
5. **Revisiones preregistradas:**
   - ≈ **2027-04-02** (≈ 250 sesiones): estudio de costes y base;
   - ≈ **2028-03-29** (≈ 500 sesiones): primera prueba de edge en el propio perpetuo, como ensayo
     nuevo.
6. **Excluidos hasta una spec propia:** ETF apalancados, pre-IPO, materias primas, divisas,
   bStocks, el bróker de acciones y las opciones.
7. **TradingAgents tampoco analiza TradFi por ahora.** Las megacaps de EE. UU. son las empresas que
   más memorizan los LLM; como pronto, después de la revisión de 2027-04.
8. **Binance como contraparte.** Tras el hackeo, mantener en el exchange solo el capital necesario.

### 5.4 Top 10 cripto

- **Regla ex-ante** ([10 §10.2](../daytrade/10_binance_tradfi.md)):
  - mediana del volumen spot en USDT en 90 días;
  - par spot y perpetuo USDT-M activos;
  - sin stablecoins, envoltorios ni TradFi;
  - al menos 3 años de historia;
  - lista congelada con sha256, y cada alta es un ensayo.
- **Lista provisional:** BTC, ETH, BNB, SOL, XRP, ADA, DOGE, AVAX, LINK y DOT. Es el universo de la
  investigación, **no una medición** [VERIFICAR ejecutando la regla]. TRX, LTC, BCH, SUI o ZEC
  podrían entrar.

## 6. Siguientes pasos (SDD)

1. **Tus decisiones** (§7) se anotan en `docs/daytrade/DECISIONES_USUARIO.md`.
2. **Comprobaciones de solo lectura** desde tu PC o VPS ([10 §12](../daytrade/10_binance_tradfi.md)):
   - acceso de tu cuenta a Spot y Futuros USDT-M;
   - `exchangeInfo` en producción y en Demo Trading, incluido el recuento de `TRADIFI_PERPETUAL`;
   - `tradingSchedule`, `fundingInfo` y `commissionRate`;
   - órdenes condicionales (`algoOrder`) en Demo Trading.
3. **Hotfix de seguridad** (gitflow `hotfix/…` o `fix/…`): `.dockerignore` con `.env*` y `data/`,
   y la rotación de claves pendiente.
4. **Spec del registro de datos y del universo:** registrador de solo lectura de Binance (TradFi y
   derivados) y regla del top 10. Pasa por `/speckit-specify` → `/speckit-clarify` →
   `/speckit-plan` → `/speckit-tasks` → `/speckit-analyze` → `/speckit-implement` →
   `/speckit-converge`.
5. **Spec 009, comité TradingAgents en sombra** (el número es provisional [VERIFICAR en el índice de
   specs]):
   - parte del borrador de [04 §6](04_diseno_integracion.md), con tres historias: comité en
     sombra (P1), evaluación y apagado (P2) y briefing (P3);
   - sigue el mismo flujo; el Constitution Check y `/speckit-analyze` deben quedar sin hallazgos
     CRITICAL.
6. **Parche del fork** en la rama `bot/0.7.x` (si lo autorizas) y cambio revisado del SHA del
   submódulo (`vendor/README.md`, regla 1).
7. **Puesta en marcha:**
   - rodaje de 14 días, que no cuenta como evidencia;
   - preregistro `ADVISOR-1` en el TrialsLog;
   - sombra que cuenta, con puntos de control en los días 180 y 365.
8. **Más adelante:** spec 010 (`thesis-review`), si la quieres, y la revisión de TradFi hacia el
   2027-04-02.

## 7. Decisiones que necesitamos de ti

1. **TradFi.** ¿Aceptas "aún no": solo cripto ejecutable, y para TradFi registro de datos y sombra,
   con revisión en 2027-04?
2. **Binance.** Tras el hackeo y las restricciones del EEE, ¿mantenemos Binance como plataforma
   principal con el capital mínimo en el exchange? Antes de construir, confirmas desde tu cuenta
   que puedes operar Spot y Futuros USDT-M desde tu país.
3. **Modelo y presupuesto del comité.** Recomendado: Claude barato (Haiku 5.5 y Sonnet 5.5), k = 1 y
   un techo de 40 USD/mes. Con Sonnet 5.5 hay un posible fallo de la salida estructurada que se mide
   en el rodaje [VERIFICAR].
4. **Fork.** ¿Autorizas la rama `bot/0.7.x` en tu fork con el parche que lee nuestra instantánea?

El resto de preguntas de diseño (dónde corre, analistas, idioma, fuentes de noticias, estrategia
consumidora, retención, alertas) tienen una recomendación por defecto en [04 §7](04_diseno_integracion.md).

## Documentos de la evaluación

| documento | qué contiene |
|---|---|
| [01_auditoria_tradingagents_v071.md](01_auditoria_tradingagents_v071.md) | auditoría estática de v0.7.1: grafo, datos, llamadas y coste, look-ahead, seguridad y dependencias |
| [02_versiones_tradingagents.md](02_versiones_tradingagents.md) | v0.7.1 frente a v1.0.1 y qué versión fijar |
| [03_evidencia_llm_trading.md](03_evidencia_llm_trading.md) | evidencia sobre LLM y multiagentes en trading, y protocolo de uso |
| [04_diseno_integracion.md](04_diseno_integracion.md) | diseño de integración y borrador de la spec 009 |
| [../daytrade/10_binance_tradfi.md](../daytrade/10_binance_tradfi.md) | productos TradFi de Binance, riesgos, datos y top 10 cripto |

## Qué cambió con la verificación

**Corregido** (lo que se había afirmado y era falso):
- **TradFi:**
  - AVGO y SMH **sí existen** como perpetuos en Binance;
  - MSFTUSDT se lanzó el 2026-04-20, no el 04-16 (155 sesiones, no 157);
  - "unos 200 perpetuos TradFi" pasa a "más de un centenar" [VERIFICAR];
  - la cuota spot del 34.58 % no se pudo confirmar, y el ranking de Kaiko no es de liquidez;
  - los stops de USDⓈ-M van por `algoOrder`, y la protección de precio se controla por orden.
- **TradingAgents:**
  - el analista de sentimiento no tiene herramientas;
  - `memory_note` no lo lee ningún agente;
  - solo 2 de las 5 búsquedas de noticias globales son de EE. UU.;
  - una ejecución con fecha pasada recibe los feeds sociales como "no disponible", no datos de hoy;
  - los efectos secundarios no ocurren todos al importar;
  - el mínimo de llamadas al LLM es 11, no 14.
- **Diseño:**
  - el parche del fork tiene que cubrir dos caminos directos a Yahoo;
  - la submuestra de consistencia son 2 ejecuciones extra, no 2 llamadas, y el techo sube de 30 a
    ≈ 40 USD/mes;
  - la política de fallo queda unificada en los tres documentos;
  - los plazos de evaluación se unifican con la frecuencia real de los motores.

**Sigue sin confirmar** [VERIFICAR]:
- el número exacto de perpetuos TradFi;
- los topes de funding de oro y plata;
- el índice de acciones fuera de horario;
- ORCLUSDT y NFLXUSDT;
- si hay TradFi en Demo Trading;
- la lista real del top 10;
- la ventana del paper de TradingAgents y varias cifras de benchmarks (DeepFund, FARSIGHT, Alpha
  Arena);
- el comportamiento de Sonnet 5.5 con salida estructurada en el fork.

**Límites de la verificación.** Desde esta sesión no resuelven `www.binance.com`,
`developers.binance.com`, `academy.binance.com` ni `arxiv.org`, y las APIs de Binance están
bloqueadas. Lo oficial de Binance se leyó en el SDK oficial (`binance-connector-python@da0538e`) y
en el índice del buscador.
