# De la mesa al motor: qué falta para que una combinación opere

**Versión 1.1, 2026-12-02.** Agente: diseno-ejecutable. Rama `feature/catalogo-estrategias`. Cierra la parte de diseño
de los huecos **H02, H04, H17, H18, H21, H22, H24, H26, H33 y H34** de `docs/daytrade/catalogo/CRITICA_v02.md`.
Cambios de la 1.1: el kill-switch sigue la decisión del usuario del 2026-12-02 (§2); la elección de versión encaja con
el preregistro temprano (§8); las fuentes de §4 se comprobaron de nuevo; la retirada fija sus estadísticos (§6).

> **Resumen en tres frases.** Hoy una combinación es un documento de preregistro bien tipado
> (`combination.schema.json` v2) que un validador comprueba contra los niveles y los límites; **no existe ningún
> motor que la ejecute**. Para llegar a operar faltan el conector de órdenes de MT5, el motor de sesión con su
> laboratorio, el servicio de calendarios y el log y gate intradía, y después una demo con criterios cerrados.
> Aun con todo construido, el gate intradía no puede dar un veredicto sobre el edge antes de ~2031-2032
> (`GATE_INTRADIA.md` §7): la demo valida la ejecución, no el edge.

**Etiquetas.** [EVIDENCIA]: dato con fuente. [CÁLCULO]: sale de un script del repo (las cifras de este documento,
de `python3 tests/daytrade/aritmetica_daytrade.py`, comprobadas por `tests/daytrade/test_aritmetica_daytrade.py`).
[OPINIÓN]: juicio razonado. [VERIFICAR]: no confirmado.

**Términos que se usan mucho.**
- **Spec**: especificación de Spec Kit en `specs/NNN-nombre/` (constitución: desarrollo guiado por specs, SDD). Una
  spec nace con `/speckit-specify` y termina con `/speckit-converge`.
- **Motor de sesión**: el programa que, cada día, etiqueta la sesión, decide, envía órdenes y las vigila.
- **Laboratorio**: la parte del motor que simula una plantilla sobre datos históricos o nuevos con el **mismo código**
  que opera en vivo.
- **Journal**: registro JSONL de solo añadir (append-only) con cada decisión, orden, fill y alerta (constitución IV).
- **Fill**: ejecución de una orden. **Slippage**: diferencia entre el precio esperado y el del fill.
- **Reconciliación**: comparar el estado del bot con las posiciones y órdenes reales del broker y corregir.

---

## 1. (a) Qué existe y qué hay que construir (H04)

### 1.1 Pieza por pieza

| Pieza | Qué existe hoy [EVIDENCIA: el repo] | Qué falta | Spec |
|---|---|---|---|
| Plantilla de combinación | `combination.schema.json` v2 con tipos; 6 ejemplos; `validar_combinaciones.py`; `niveles.yml`; tests en `tests/daytrade/` | Que un motor la lea (hoy es un preregistro) | 006 |
| Límites de day trading | `config/daytrade_risk.yml` (sin confirmar: `user_confirmed: false`) | Confirmación del usuario y que el motor lo cargue con la misma regla de arranque que `risk_limits.yml` | 006 |
| Kill-switch de la cuenta | `apps/live/kill_switch.py` y `config/risk_limits.yml` (§2) | Cierre de todo lo intradía en FLATTEN (decisión del usuario, 2026-12-02); cancelar entradas pendientes en BLOCK; un kill-switch por plataforma y modo, y otro consolidado (§7) | 006 |
| Calendarios | `config/calendars/` (XNYS 2020-2027, FOMC, IPC, NFP y vencimientos) y `scripts/build_calendars.py check` | Que el motor llame a `check` cada día; alertas antes de `review_by`; actualización mensual desde la máquina del usuario (bls.gov no responde a este contenedor) | 011 [VERIFICAR número] |
| Conector de Binance | `core/binance_client.py`, `core/binance_futures_client.py` (algoOrder, MARK_PRICE, guarda de producción con `LIVE_TRADING_CONFIRM`), `core/secrets.py` (tres pares de claves) | Host de Demo Trading de futuros (`demo-fapi.binance.com`; el código usa `testnet.binancefuture.com`), post-only GTX, `commissionRate`, `bookTicker` en vivo | 006 |
| Conector de MT5 | `scripts/mt5_smoke_check.py` (solo lectura), `tests/live/fake_mt5.py` (mock), `docs/daytrade/research/03_metatrader5.md` (diseño) | Todo lo que envía órdenes: gate de cuenta, `order_send` con `sl`, OCO emulado, tamaño con `order_calc_profit`, retcodes, reconciliación, medida del reloj del servidor | 005 |
| Backtester intradía | `apps/research/engine/` (motores diario y de 4 h), `apps/research/validation/` (log de ensayos, WF, PBO, DSR, gate del PLAN, holdout) y los scripts de investigación de `docs/daytrade/research/` | Un laboratorio de sesión que lea la plantilla y reproduzca los ensayos registrados con el mismo código del vivo | 006 |
| Motor diario | `apps/live/portfolio_executor.py --engine T3`, `apps/live/reconciliation.py`, `apps/live/recorders.py` (OI, ratios, liquidaciones y funding hacia delante) | Nada para C6: ya opera en demo de spot. No lee la plantilla (la plantilla lo documenta) | — |
| Log de ensayos de day trading | `data/trials/daytrade/*.jsonl` (encadenado por hash; N = 259 el 2026-12-02) y su README | Registrar cada prueba hacia delante y las variantes en sombra | 012 [VERIFICAR número] |
| Gate intradía | `GATE_INTRADIA.md` (preregistrado) y su aritmética | Código: dos miradas, PBO de la familia, benchmarks nulos, subperiodos, N y V del log; `HoldoutLock` para las muestras de `HOLDOUT_LOCK.md` | 012 [VERIFICAR número] |
| Muestras hacia delante | `HOLDOUT_LOCK.md` (perpetuos desde el 2026-09-11 y spot 2017-2020 bloqueados) | Descarga periódica con sha256 desde data.binance.vision; exportación de velas M1 del broker de MT5 con sha256 y bloqueo | 012 |
| Noticias como veto | Calendario macro (FOMC, IPC, NFP) | Kill-switch de evento (hack, delisting, regulador) con fuente oficial y auditable; nunca señal | 008 |
| Skills de trader | Spec Kit instalado; sin skills de trading | Skills que orquestan y explican (resumen diario del journal, diseño y preregistro de combinaciones, informe de demo); nunca dimensionan | 007 |
| Comité TradingAgents | Submódulo `vendor/TradingAgents` (no se ejecuta) | Aplazado por decisión del usuario (2026-12-02); borrador de la spec en `docs/agents/04_diseno_integracion.md` §6 (rama develop) | 009 (aplazada) |
| Revisión de 5 perspectivas | Verificadores A, B y C (no son la revisión del principio VII) | La revisión adversarial de C11, C13, C4b, el riesgo de 0.10 % en cripto y el veto de FOMC de día completo, antes de preregistrar (H19) | Paso del camino (§3) |

### 1.2 Las specs, con su criterio de hecho

No existe `specs/` en ninguna rama [CÁLCULO: `git ls-tree` de todas las ramas remotas el 2026-12-02]. Los números 005-009
son los que usan los documentos del proyecto; 010 está propuesto para la skill `thesis-review`
(`docs/agents/04_diseno_integracion.md`, rama develop). Los números nuevos son una propuesta [VERIFICAR: el índice
`specs/README.md` debe fijarlos].

| Spec | Qué entrega | Criterio de hecho (todo a la vez) |
|---|---|---|
| **005 · Conector de órdenes de MT5** | Adaptador sobre el paquete oficial `MetaTrader5`: gate de cuenta (`trade_mode` demo, botón Algo Trading), alias del símbolo, reloj del servidor, tamaño con `tick_value_loss` y `order_calc_profit` (diferencia > 2 % → no opera), `order_send` con `sl`, OCO emulado, retcodes, reconciliación, guarda `MT5_ALLOW_REAL` | Tests con `fake_mt5.py` para cada retcode y rechazo; un día con dos fills del OCO emulado acaba con una sola posición y una incidencia I02; ninguna posición sin `sl`; 10 sesiones de demo en sombra y 20 con órdenes sin incidencias graves (§5) |
| **006 · Motor de sesión multiplataforma y laboratorio** | Lee la plantilla v2, `niveles.yml` y `config/daytrade_risk.yml`; detectores, setups, filtros, salidas y tamaño (P1-P7) con un único código para el laboratorio y el vivo; adaptadores de Binance (algoOrder, GTX) y MT5 (spec 005); journal; reserva P7 (§9); FLATTEN intradía (§2); regla de retirada (§6); variantes de la familia en sombra | El laboratorio reproduce, desde las plantillas, los ensayos `M1_OPER-01` (C13) y `ORB_NY_EJEC-02` (C4b) y el ORB-15 del CFD del verificador A (C11): mismas operaciones y mismo neto con los mismos datos; test de causalidad (truncar en t no cambia nada en t); se niega a arrancar en real con `user_confirmed: false`; pasa `/speckit-analyze` sin CRITICAL |
| **007 · Skills de trader** | Skills de Claude Code que leen el journal y explican: resumen diario, por qué se entró o no, informe de demo, ayuda para diseñar y preregistrar | Ninguna skill importa los módulos de órdenes ni calcula tamaños (test de importaciones); todas las cifras se copian del journal, no se generan |
| **008 · Noticias y sentimiento como veto** | Kill-switch de evento (N8) con fuentes oficiales; reductor de Fear & Greed (N6) solo en sombra | Solo puede vetar o reducir, nunca abrir (test de monotonía del riesgo); cada veto queda en el journal con su fuente |
| **009 · Comité TradingAgents** | — | Aplazada por el usuario (2026-12-02). No se ejecuta nada de `vendor/` |
| **011 · Servicio de calendarios** (propuesta) | `check` diario en el motor, alertas a 30 días de `review_by` y de `valid_until`, procedimiento mensual de revisión con bls.gov y federalreserve.gov desde la máquina del usuario | El motor no abre posiciones si `check` falla (test); la alerta salta en un test con fecha simulada; cada cambio de fecha queda con su fuente |
| **012 · Log y gate intradía** (propuesta) | Implementación de `GATE_INTRADIA.md`; registro de cada prueba hacia delante; captura y bloqueo de las muestras hacia delante; `HoldoutLock` generalizado | Reproduce las cifras de `GATE_INTRADIA.md` §7; tests con fixtures deterministas; una muestra bloqueada no se puede leer sin el registro de apertura |

El orden lógico es 011 → 005 y 006 en paralelo → 012 → demo (§5). 007 y 008 pueden esperar a la demo. El preregistro de las versiones por defecto no espera a ninguna (§3).

---

## 2. Kill-switch: el código frente a S7 (H02)

### 2.1 Lo que hace hoy el código [EVIDENCIA: `apps/live/kill_switch.py`, `config/risk_limits.yml`]

| Nivel | Se activa con | Qué hace | Hasta cuándo |
|---|---|---|---|
| NORMAL | — | Todo permitido | — |
| BLOCK_ENTRIES | Pérdida diaria ≤ −2 % (`daily_loss_block_entries: -0.02`) | Solo órdenes reduce-only (que solo reducen una posición) | Siguiente día UTC |
| FLATTEN | Pérdida diaria ≤ −5 % (`daily_loss_flatten: -0.05`) | Cierra las posiciones con apalancamiento efectivo L > 1 y todos los cortos (`positions_to_close`); bloquea todo salvo reduce-only; alerta. **Los largos con L ≤ 1 siguen abiertos** | Siguiente día UTC |
| HALT | Drawdown ≥ 20 % (`drawdown_halt: 0.20`) | Cierra todo y bloquea; solo una persona lo levanta (`reset_halt`) | Revisión humana |
| (multiplicador) | Drawdown ≥ 10 % | Riesgo × 0.5 | Mientras dure |

- El día se mide desde la equity de las 00:00 UTC. Un estado corrupto no desbloquea (lanza error).
- Es el diseño del PLAN: en el debate, el pesimista quería cerrar todo y el realista cerrar solo lo apalancado
  (`docs/research/PLAN.md`, línea 96); se quedó la segunda, con los umbrales del usuario.

### 2.2 El conflicto, y cómo lo resolvió el usuario

- S7 del catálogo (§4.4) dice "−5 %: cerrar todo y bloquear el día"; la constitución (III) y la fila de 2026-10-15 de
  `DECISIONES_USUARIO.md` dicen "cierra y bloquea".
- Con el código actual, un largo intradía de ETH de C13 tiene un apalancamiento efectivo de ≈0.02 (0.10 % de riesgo con
  un stop de ≈5.4 %): con −5 % en el día **seguiría abierto** hasta su stop o su salida por tiempo.
- **Decisión del usuario del 2026-12-02** [EVIDENCIA: `DECISIONES_USUARIO.md`, rama develop], que sustituye la
  redacción "−5 % cierra y bloquea": FLATTEN cierra lo apalancado (L > 1), los cortos y **todas las posiciones
  intradía**, y bloquea las órdenes nuevas (salvo reduce-only) hasta el día UTC siguiente. Los largos spot 1x del motor
  diario **siguen abiertos con su stop en el exchange**: tras caídas extremas en cripto suele haber rebote, y vender en
  pánico fija la pérdida. El cierre de lo intradía es un requisito del motor de sesión (spec 006); el motor diario y
  `apps/live/kill_switch.py` no cambian. Ya no es una pregunta pendiente.

### 2.3 Requisitos para el motor intradía (spec 006)

1. **FLATTEN cierra TODAS las posiciones intradía de su ámbito**, sea cual sea su lado y su apalancamiento [decisión
   del usuario, 2026-12-02]: las de su plataforma si salta el kill-switch de la plataforma, y las de todas las
   plataformas del mismo modo si salta el consolidado (§7). Una posición es intradía si la abrió una combinación con
   `horizon: intraday` (queda en el journal).
2. **BLOCK_ENTRIES cancela las órdenes de entrada pendientes**, por ejemplo el par de órdenes stop de C11. Hoy el
   kill-switch solo filtra órdenes nuevas; una orden stop ya colocada es una entrada en espera. [OPINIÓN] Es la lectura
   de "−2 % bloquea entradas"; FLATTEN hace lo mismo.
3. Los stops protectores y las salidas son reduce-only y siempre se permiten (como hoy y como dice la decisión).
4. En MT5, además, el botón Algo Trading del terminal sigue siendo el kill-switch humano [EVIDENCIA: catálogo §7.6].
5. `config/daytrade_risk.yml` ya lo recoge: `flatten_closes_all_intraday: true` y `flatten_keeps_daily_spot_longs:
   true`. `apps/live/kill_switch.py` no cambia.

### 2.4 Textos que quedan por alinear con la decisión

Quedan dos textos que todavía dicen otra cosa (no son de este agente):
- S7 en el catálogo debe decir: "−5 %: cerrar lo apalancado, los cortos y todo lo intradía, y bloquear el día; los
  largos spot 1x del motor diario siguen con su stop" (lo hace el editor).
- La constitución, principio III, dice todavía "−5 % cierra y bloquea". [OPINIÓN] Una aclaración PATCH (1.1.1) que
  diga qué se cierra evitaría la contradicción. Tocar la constitución lo decide el usuario (§12, pregunta 5).

---

## 3. El camino completo, con fechas realistas

| Paso | Qué es | Bloquea | Fecha más temprana [OPINIÓN, salvo cifras CÁLCULO] |
|---|---|---|---|
| 1 | Revisión de 5 perspectivas de C11, C13 y los límites (principio VII, H19) | El preregistro | Cuando se haga |
| 2 | **Preregistro de C11 y C13** (las versiones por defecto, §8): el commit fija las reglas y la fecha | El reloj del gate | Justo después del paso 1. No necesita el motor: la historia (WF y PBO) se calcula antes de la primera mirada, y los datos hacia delante se acumulan desde la fecha del commit |
| 3 | Specs 011, 005, 006 y 012 (calendarios, MT5, motor y gate) | La demo y la evaluación | 2027 (meses de trabajo) |
| 4 | El usuario confirma `config/daytrade_risk.yml` y elige broker de MT5 (§10) | La demo con órdenes | Cuando quiera |
| 5 | Demo: 1 semana en sombra y al menos 4 semanas con órdenes sin incidencias graves (§5) | El paso 6 | ~5 semanas tras el paso 3 |
| 6 | Opcional: 100 USD reales en Binance para validar la ejecución (constitución I, excepción) | Nada: nunca es evidencia | Tras el paso 5 |
| 7 | Mediciones de la demo con su n (coste, llenado, latencia) | La elección de versión (§8) y el coste ×1 del gate | C13: ≈69 sesiones (≈16 semanas); C11: 20 fills de stop (≈8 semanas) [CÁLCULO] |
| 8 | Primera mirada del gate intradía | El dinero real por el edge | Probando C11 y C13 a la vez (K = 2): ≈5.2 y ≈4.9 años después del paso 2 (≈4.3 y ≈4.0 si se prueba una sola) [CÁLCULO]: ~2031-2032 |
| 9 | Nivel B → demo prolongada ≥ 3 meses → dinero real escalado | — | Solo si el gate da B y el usuario lo decide (`GATE_INTRADIA.md` §3.2) |

Recomendación [OPINIÓN]: no esperar al motor ni a la demo para preregistrar las versiones por defecto. El coste ×1 del
gate es el que se mida después en la demo (`GATE_INTRADIA.md` §6.2), así que el preregistro puede fijar la regla del
coste sin conocer aún su valor, y cada mes de espera retrasa la primera mirada un mes. Si después la demo dice que la
versión por defecto no se puede ejecutar (§8), la alternativa necesita su propio preregistro y su reloj empieza de cero.

---

## 4. (c) Lo que la demo puede no medir (H17)

| Qué debería medir la demo | Por qué puede no medirlo | Alternativa |
|---|---|---|
| **Llenado maker y selección adversa en Binance** (deciden entre C13 y C4b) | No hay documentación oficial de cómo empareja Demo Trading las órdenes de futuros. La de spot dice que sus precios y libros "se parecen" a los reales pero no son los reales [EVIDENCIA: Binance, *Demo Mode for SPOT Trading*]. Una fuente no oficial dice que el slippage simulado es nulo o mínimo [EVIDENCIA secundaria]. Si la cola es simulada, la tasa de llenado de la demo sería optimista [VERIFICAR] | **Estimar el llenado con datos oficiales en una muestra histórica** (no la bloqueada): los `aggTrades` diarios de futuros de ETHUSDT están en data.binance.vision hasta el 2026-12-01 (por ejemplo, 2026-08-03 pesa 11.7 MB) [EVIDENCIA: peticiones HEAD a data.binance.vision, 2026-12-02]. Cota inferior: la orden se llena solo si hay operaciones a un precio estrictamente mejor que el límite; cota superior: si hay operaciones al precio límite. Con `bookTicker` (mejor bid y ask con su cantidad) se estima además la cola por delante, pero solo hasta el 2024-03-30: desde el 2024-03-31 da 404, y en marzo de 2024 pesa de 78 a 322 MB por día [EVIDENCIA: HEAD, 2026-12-02]. Es robustez del ensayo `M1_OPER-01`, no un ensayo nuevo; la registra quien escribe `cripto_intradia.jsonl` |
| **Órdenes algo y post-only en la demo de futuros** | La documentación de `POST /fapi/v1/algoOrder` (STOP_MARKET con reduceOnly) es de producción; no se encontró nada sobre `demo-fapi.binance.com` [VERIFICAR]. La demo de futuros no tiene TWAP, que también es una orden algo [EVIDENCIA, catálogo §7.6]. El código usa otro host (`testnet.binancefuture.com`) | **Prueba de humo el primer día** desde la máquina del usuario: abrir una posición mínima en la demo, colocar un STOP_MARKET reduceOnly por algoOrder, consultarlo y cancelarlo; colocar un límite GTX lejos del precio (debe aceptarse) y otro que cruce (debe rechazarse). Si algo falla: probar en `testnet.binancefuture.com` (libro independiente); si tampoco, la ejecución de esos tipos de orden solo se valida con los 100 USD reales en una posición de 1x por encima del mínimo de 20 USDT de ETH [OPINIÓN] |
| **Slippage de las órdenes stop en MT5** (decide entre C11 y C2/C12) | Muchas demos llenan las órdenes stop exactamente en el precio de disparo, sin el slippage ni el spread ancho del real [EVIDENCIA secundaria: foros y blogs de MQL5]. Algunos brokers dan cotizaciones distintas a demo y real [EVIDENCIA secundaria] | **Modelo de llenado pesimista con los ticks del propio broker**: el bot guarda los ticks (`copy_ticks_range`) de cada disparo y calcula el fill como el peor precio de compra (o de venta) en el segundo siguiente. El coste ×1 del gate es el mayor de los dos: el fill de la demo o el del modelo de ticks. Si la demo sale siempre mejor que el modelo de ticks, se registra como "demo idealizada" y manda el modelo. **Riesgo residual:** el modelo usa los ticks de la propia demo; si el broker cotiza distinto en demo y en real, solo una cuenta real lo vería, y MT5 real no está previsto (decisión de 2026-11-13). [OPINIÓN] Se contrasta el spread de la demo con el spread típico que el broker publica para su cuenta real, y si este es mayor, manda el publicado |

---

## 5. (b) Plan de demo con criterios de éxito cerrados (H34)

### 5.1 Fases

1. **Semana 0, pruebas de humo:** `scripts/mt5_smoke_check.py` en el PC Windows; la prueba de algoOrder y GTX (§4);
   `scripts/build_calendars.py check`; lectura de `commissionRate`; reinicio con reconciliación.
2. **Semana 1, sombra:** el motor decide y registra, pero no envía órdenes.
3. **Desde la semana 2, órdenes en demo:** empieza el reloj de las 4 semanas (constitución I).
4. **Prueba del kill-switch forzado**, una vez por plataforma, con un archivo de límites de prueba en una ejecución
   aparte: debe pasar por BLOCK_ENTRIES (cancela entradas pendientes) y FLATTEN (cierra lo apalancado, los cortos y
   todo lo intradía) y alertar. En Binance spot, además, un largo 1x del motor diario debe seguir abierto con su stop
   en el exchange (decisión del 2026-12-02).

### 5.2 Lista cerrada de incidencias

Solo cuenta como incidencia lo que está en esta lista. Una situación nueva se añade a la lista con fecha antes de
contarla.

| Código | Incidencia | Gravedad |
|---|---|---|
| I01 | Posición sin stop confirmado en el broker más tiempo que `max_unprotected_s` (MT5: 0 s, el `sl` va en la orden; Binance: 5 s) | Grave |
| I02 | Orden o posición duplicada: dos entradas para una señal, o los dos lados del OCO emulado ejecutados | Grave |
| I03 | Entrada fuera de la ventana o en un día vetado (calendario, FOMC, IPC, fin de semana, media jornada) | Grave |
| I04 | Tamaño distinto del que calcula el código (más allá del redondeo hacia abajo al paso), o riesgo por encima de P1, P4 o P7 | Grave |
| I05 | Posición abierta más de 60 s después de su salida por tiempo | Grave |
| I06 | El kill-switch no actúa como dice la configuración en la prueba forzada | Grave |
| I07 | Divergencia de posiciones entre el bot y el broker sin resolver en un ciclo de reconciliación (5 min) | Grave |
| I08 | Reloj: desfase del servidor de MT5 distinto del modelo sin que el motor pare, o una vela usada antes de cerrar | Grave |
| I09 | Caída del proceso que, al reiniciar, opera antes de reconciliar | Grave |
| I10 | Error de la API que impide colocar o mover un stop, o salir | Grave |
| I11 | Orden rechazada por una causa evitable (precisión, filtros, mínimo, parámetro) | Leve (grave si deja una posición sin stop) |
| I12 | Hueco en el journal: decisión, orden o fill sin registro, o una decisión sin motivo | Leve |
| I13 | Orden huérfana (sin posición) que la reconciliación cancela en el mismo ciclo | Leve |
| I14 | Latencia entre el cierre de la vela y el acuse de la orden por encima del límite de la plantilla | Leve |

- **Grave:** se corrige con un test de regresión y **el reloj de 4 semanas vuelve a cero**.
- **Leve:** se corrige y se documenta. Tres leves del mismo código en 4 semanas cuentan como una grave.

### 5.3 Métricas, con su n mínimo

| Métrica | Plataforma | Estadístico | n mínimo | Tiempo aproximado [CÁLCULO] |
|---|---|---|---|---|
| Incidencias | Las dos | Ninguna grave | 20 sesiones seguidas en modo órdenes, con o sin operación | 4 semanas |
| Stop confirmado tras cada fill | Las dos | 100 % de los fills | Todos los fills (al menos 10 por combinación) | C11: ≈9.7 operaciones en 4 semanas |
| Spread de US100 por minuto, 09:30-09:50 ET | MT5 | Límite superior del IC95 (bootstrap por sesión) del spread medio de cada minuto | 20 sesiones (cuentan todas, con o sin gap) | 4 semanas |
| Slippage de las entradas stop | MT5 | Ídem, del slippage medio, junto al modelo de ticks (§4) | 20 fills | ≈8.2 semanas |
| Tasa de llenado de la entrada post-only | Binance | Límite inferior de Wilson ≥ 0.90 | 69 sesiones: con un llenado real del 98 % es el n que da un 80 % de probabilidad de superar 0.90. Con 20 sesiones, aunque se llenen las 20, el límite es 0.839 | ≈16 semanas |
| Selección adversa | Binance | Retorno a 15 y 60 min de las entradas llenadas frente a las no llenadas | Las mismas 69 sesiones | ≈16 semanas |
| Latencia | Las dos | Máximo observado (con una operación al día no hay muestra para un percentil 99) | 20 entradas (la condición de versión de C13 y C4b usa las 69 sesiones de §8.2) | MT5: ≈8.2 semanas; Binance: ≈4.5 semanas |
| Comisión real | Binance | `commissionRate` y la comisión de cada fill | Todos los fills | — |
| Reconciliación tras reinicio | Las dos | Sin divergencias abiertas | 1 reinicio por semana (4) | 4 semanas |
| Kill-switch forzado | Las dos | BLOCK y FLATTEN como dice la configuración | 1 por plataforma | Semana 0-1 |

**Fills "dentro de 2σ del modelo"** (PLAN §7), dicho con precisión: el límite superior del IC95 del coste medio medido
(con su n mínimo) no supera el coste del escenario de decisión de la plantilla × 2, ni el límite inferior del IC95 del
coste de equilibrio. Con menos fills que el n mínimo, el criterio no se evalúa: un IC ancho no es una aprobación.

### 5.4 Qué pasa si una métrica no reúne muestra

- **Las 4 semanas son un mínimo, no un plazo.** La demo sigue hasta que cada métrica llega a su n, con un tope de
  26 semanas.
- **El paso de 100 USD** (excepción de la constitución) solo exige 4 semanas sin incidencias graves y las métricas de
  ejecución básicas (stop tras cada fill, reconciliación, kill-switch). No necesita la tasa de llenado ni el slippage:
  esos deciden la versión y el coste del gate, no la seguridad.
- **Si a las 26 semanas una métrica no llega a su n:** se marca "sin muestra suficiente" y no decide nada. La versión
  por defecto sigue (§8): sin muestra no se puede decir que no cumpla, y tampoco entra la alternativa. El coste ×1 del
  gate es el mayor entre el de la plantilla × 2 y el medido (si hay al menos 5 observaciones; `GATE_INTRADIA.md`
  §6.2).
- **El P&L de la demo no es criterio de nada.** Tras 4 semanas, la probabilidad de que la prueba principal del gate
  saliera positiva con un edge real es del 3.7-5.7 % [CÁLCULO].

---

## 6. (f) Regla de retirada por combinación (H21)

Cada plantilla preregistrada trae su bloque `retirement`, con valores que el validador recalcula. Se aplica en demo y
en real. Hay dos salidas distintas:

**Suspensión (problema de ejecución, reversible).** Una incidencia grave de §5.2 suspende la combinación hasta
corregirla. Vuelve tras 4 semanas de demo sin incidencias graves. Dos suspensiones en 6 meses la retiran.

**Retirada (`status: retired`, revisión humana, no vuelve sin un preregistro nuevo).** La primera que se cumpla:
1. **Bloque estadístico.** La media neta en R de cada bloque de 50 operaciones consecutivas, sin solapar, queda por
   debajo del percentil 5 de lo que se espera si el edge es el histórico (aproximación normal: media − 1.645 ×
   desviación / √50).
2. **Pérdida máxima.** La pérdida acumulada de la combinación desde su máximo llega al 5 % del capital (25 R con 0.20 %
   de riesgo; 50 R con 0.10 %). [OPINIÓN] El 5 % es la mitad del umbral de "mitad de riesgo" de la cuenta (10 %): una
   sola combinación no puede llevar la cuenta hasta ahí.
3. **Ejecución** (`execution_triggers` de la plantilla). Se mide sobre una ventana móvil con el n mínimo de §5.3 y
   §8, y solo salta con evidencia clara, para no retirar por ruido:
   - coste (`measured_cost_above_breakeven_ci95_low`): el límite **inferior** del IC95 del coste medio de las últimas
     20 sesiones supera el límite inferior del IC95 del coste de equilibrio (C11: 2.5 pb; C2: 0.7; C12: 0.9);
   - llenado (`fill_rate_below_floor`): el límite **superior** de Wilson de la tasa de llenado de las últimas 69
     sesiones queda por debajo de su suelo (C13 y C4b: 0.90);
   - latencia (`latency_above_limit`): por la vía de las incidencias. Cada entrada por encima del límite de la plantilla
     (C13 y C4b: 5 s) es una I14 leve; tres en 4 semanas son una grave y suspenden, y dos suspensiones en 6 meses
     retiran.
4. **Gate.** La primera mirada da un neto ≤ 0, o la mirada final no pasa (`GATE_INTRADIA.md` §8).

| Combinación | Suelo del bloque de 50 | Meses por bloque | P(salta en un bloque) si el edge es el histórico | Ídem si el edge es 0 | En 5 bloques, edge 0 | En 5 bloques, edge histórico (retirada injusta) |
|---|---|---|---|---|---|---|
| C11 | −0.234 R | 4.8 | 5 % | 15 % | 55 % | 23 % |
| C13 (en R por operación) | −0.068 R | 2.6 | 5 % | 10 % | 40 % | 23 % |

[CÁLCULO] **Lectura honesta:** la regla estadística detecta un sistema roto, no un edge que se apagó. Si el edge real
es 0, la de C11 salta en 2 años solo con un 55 % de probabilidad; y si el edge es el histórico, retira por error en
esos mismos 5 bloques con un 23 % de probabilidad. Por eso la retirada pasa por una revisión humana. Lo que decide si
el edge existe es el gate; la retirada evita seguir operando algo que pierde claramente o que se ejecuta mal.

---

## 7. (e) Capital consolidado en un sistema multiplataforma (H22)

1. **Demo y real nunca se suman.** Son dos sistemas contables separados. Una pérdida en la demo nunca bloquea el real ni
   al revés (`config/daytrade_risk.yml`, `never_sum_demo_and_real: true`).
2. **Capital de referencia por plataforma y modo**, fijado por el usuario en `config/daytrade_risk.yml`
   (`reference_capital_usd`). El tamaño se calcula sobre el mínimo entre la equity de la cuenta y esa referencia. Así la
   demo de MT5, con un saldo virtual arbitrario (por ejemplo, 100 000 USD), se dimensiona como la cuenta real que se
   planea y los mínimos de lote (F15) se comportan igual.
3. **Corte diario: 00:00 UTC en todas las plataformas**, como el kill-switch actual. La sesión de NY (09:30-16:00 ET)
   cae siempre dentro de un mismo día UTC: 13:30-20:00 UTC en horario de verano de EE. UU. y 14:30-21:00 en invierno.
   El "día" del servidor de MT5 (que corta a las 17:00 de Nueva York) no se usa para el P&L: el motor guarda la equity a
   las 00:00 UTC.
4. **Dos niveles de kill-switch, y manda el más estricto:**
   - uno por plataforma y modo, sobre su equity medida contra su capital de referencia;
   - uno consolidado por modo, sobre la suma de las pérdidas en USD dividida por la suma de los capitales de
     referencia de ese modo. Hoy, en real solo hay Binance; en demo, MT5 y Binance.
   Con −5 % consolidado, el motor de sesión cierra todo lo intradía de todas las plataformas de ese modo. Lo
   apalancado y los cortos del motor diario los cierra su propio kill-switch, que no cambia; sus largos spot 1x siguen
   con su stop (decisión del 2026-12-02, §2).
5. **P7** usa el capital consolidado del mismo modo (§9).
6. **Divisas.** MT5 en USD y Binance en USDT: se cuentan 1 a 1 [OPINIÓN]; si USDT se separa de USD más de un 0.5 %, el
   motor alerta.
7. **Mínimos que dependen del capital** [CÁLCULO, fórmula: capital mínimo = nocional mínimo × distancia al stop /
   riesgo por operación]: C13, con el mínimo de 20 USDT de ETH, un stop mediano del 5.45 % y 0.10 % de riesgo, necesita
   unos 1 090 USDT de capital de referencia; por debajo, F15 no deja operar la mayoría de los días. C11, con 0.01 lotes
   (≈282 USD de nocional con el supuesto de `03_metatrader5.md` [VERIFICAR con el broker]) y un stop de 43.7 pb, necesita
   unos 616 USD; con lote mínimo de 0.1, unos 6 160 USD.

---

## 8. (h) Elección de versión (H24)

Por plataforma opera **una** sola versión. La regla tiene tres pasos y no cambia:
1. **La versión por defecto (C11 en MT5 y C13 en Binance) se preregistra primero**, sin esperar al motor ni a la demo
   (§3, paso 2).
2. **La demo dice si se puede ejecutar.** Un script que solo lee métricas de ejecución del journal (nunca el P&L)
   comprueba su condición cuando llega al n mínimo. Si la cumple, sigue. Si no la cumple, se retira por ejecución (§6).
3. **La alternativa solo entra si la por defecto no cumple y la alternativa cumple la suya**, medida en la misma demo.
   Necesita su propio preregistro, y su reloj del gate empieza de cero (con la misma K, `GATE_INTRADIA.md` §6.3).

En demo se pueden medir varias versiones a la vez (el dinero es virtual). Una alternativa que cumple su condición no
sustituye a una versión por defecto que también la cumple: el cambio no aporta evidencia y reinicia el reloj.

### 8.1 MT5: C11 por defecto

| Versión | Condición (medida en la demo) | Estadístico | n mínimo |
|---|---|---|---|
| **C11** (ORB-15 de ruptura) | Coste de ida y vuelta entre las 09:45 y las 09:50 ET ≤ 1.5 pb (F2). Si no la cumple, C11 se retira | Límite superior del IC95 (bootstrap por sesión) del coste medio: spread de esos minutos + slippage de las entradas stop | 20 sesiones y 20 fills |
| **C2** (ORB-5 de ruptura) | Solo si C11 no cumple la suya (`fallback_id` de la plantilla de C11) y el coste entre las 09:35 y las 09:40 ET es ≤ 0.64 pb, por debajo del límite inferior del IC95 de su coste de equilibrio (0.7 pb). Es la condición del catálogo ("úsala solo si la demo mide ≤ 0.64 pb") | Ídem, con el spread de 09:35-09:40 | 20 sesiones y 20 fills |
| **C12** (ORB-5 de dirección) | Nunca por defecto: es ⚠️ y decae en el CFD. Solo en lugar de C2 (es decir, si C11 no cumple y la condición de C2 se cumple) y si el usuario la prefiere antes de ver resultados | Ídem, con el slippage de sus entradas a mercado | 20 sesiones |

[CÁLCULO] Aunque C2 o C12 cumplieran su condición, su primera mirada del gate llegaría a los 22.6 y 17.0 años
(`GATE_INTRADIA.md` §7). [OPINIÓN] Además, si C11 no cumple a las 09:45-09:50, es muy difícil que C2 cumpla a las
09:35-09:40, porque el spread suele ser más ancho cuanto más cerca de la apertura. En la práctica, C11 es la única
versión de US100 que el gate puede juzgar en un plazo razonable; si no cumple, no hay versión de US100.

### 8.2 Binance: C13 por defecto

| Versión | Condición (medida en la demo) | Estadístico | n mínimo |
|---|---|---|---|
| **C13** (M1 de ETH con stop) | Límite inferior de Wilson de su tasa de llenado ≥ 0.90; latencia máxima ≤ 5 s; stop confirmado en ≤ 5 s en el 100 % de los fills. Si no la cumple, C13 se retira | Wilson y máximo | 69 sesiones |
| **C4b** (ORB-DIR de ETH con límite) | Solo si C13 no cumple la suya y C4b sí (`fallback_id` de la plantilla de C13) | Los mismos | 69 sesiones |

Por qué C13 [CÁLCULO, `11_cripto_pendientes.md` §3]: aguanta una vela de retraso (+12.4 pb [+1.8; +23.8]) y C4b no
(−0.035 R [−0.152; +0.082]); su primera mirada llega antes (4.0 años frente a 8.4). No es por rendimiento: la diferencia
de Sharpe entre las dos incluye el 0 (+0.06 [−0.76; +0.94]).

---

## 9. (g) Reparto de P7 cuando hay varias combinaciones (H33)

P7 dice que todo lo que opera la apertura de NY es una sola apuesta, con un riesgo conjunto ≤ 0.5 % del capital
consolidado del mismo modo (`config/daytrade_risk.yml`, `joint_budget.ny_open`).

1. **Reserva por prioridad ex ante a las 09:30 ET.** Antes de que se conozca ninguna señal, el motor recorre la lista
   `priority` del config en orden. Para cada combinación preregistrada que puede operar ese día (su tipo de día ya se
   conoce: calendario, vetos y, en US100, el gap, que se sabe con el primer precio de las 09:30), reserva su riesgo
   (P1, recortado por P4 y por el multiplicador del kill-switch).
2. **Si no cabe entera, no opera ese día.** Nada de prorrateos: una combinación con la mitad de su riesgo es otra
   combinación. Queda en el journal con el motivo "sin presupuesto P7".
3. **Las órdenes stop pendientes cuentan.** El par de órdenes stop de C11 es riesgo comprometido desde que se coloca
   (09:45) hasta que se cancela o se ejecuta. Cuenta el riesgo de un lado: el OCO emulado solo deja ejecutar uno (si se
   ejecutan los dos es la incidencia I02 y el segundo se cierra al momento).
4. **El riesgo liberado no se reasigna en el día.** Si C11 no se dispara, su reserva no pasa a otra combinación: así el
   tamaño no depende del orden en que pasan las cosas.
5. **Hoy no ata.** P7 compara la suma de los riesgos en USD con el 0.5 % de la suma de los capitales de referencia. C11
   arriesga el 0.20 % del capital de MT5 y C13 el 0.10 % del de Binance, así que el cociente es una media ponderada de
   los dos porcentajes y nunca pasa del 0.20 % (si los dos capitales fueran iguales, sería el 0.15 %). El orden de la
   lista importa en cuanto se añada otra combinación de la apertura (por ejemplo, la noise area de
   `13_indices_intradia.md`, que se solapa con C11).

---

## 10. (i) Lista para elegir el broker de la demo de MT5 (H26)

Todas las cifras de US100 dependen del broker. Se comprueba **antes** de exportar datos o de medir costes. Casi todo
se lee con la API (`scripts/mt5_smoke_check.py` imprime buena parte).

| # | Qué comprobar | Cómo | Criterio |
|---|---|---|---|
| 1 | Que la demo sea gratis y sin fondear | Web del broker | Obligatorio (decisión del usuario, 2026-11-13) |
| 2 | Símbolo del Nasdaq-100 **de contado**, no un futuro con vencimiento (FxPro usa `US100_U26`, un futuro [EVIDENCIA secundaria, `03_metatrader5.md` §5.1]) | `symbol_info`: nombre, descripción, `expiration_time` | Obligatorio: un futuro cambia de contrato y tiene base |
| 3 | Especificación del contrato: USD por punto y lote | `trade_contract_size`, `trade_tick_value_loss` / `trade_tick_size`, contraste con `order_calc_profit` | Conocida y estable; el bot no opera si la diferencia supera el 2 % |
| 4 | Lote mínimo y paso | `volume_min`, `volume_step` | 0.01 para poder dimensionar con un capital de referencia pequeño (§7: 0.1 lotes exigen ≈6 160 USD para C11) |
| 5 | Distancia mínima del stop | `trade_stops_level`, `trade_freeze_level` | Muy por debajo del stop de C11 (mediana 43.7 pb); si no, el `sl` se rechaza |
| 6 | Hora del servidor | Comparar la hora de los ticks con UTC en sesión | NY+7 ("New York close"); si cambia la hora en otra fecha que EE. UU., el bot debe detectarlo |
| 7 | Horario del símbolo | Horario publicado y ticks | Cotiza de 09:30 a 16:00 ET sin cortes; los cortes de mantenimiento, fuera de la sesión |
| 8 | Spread de 09:30 a 09:50 ET | Ticks de varios días antes de elegir | Mediana muy por debajo de 1.5 pb (F2) a las 09:45 |
| 9 | Comisión | Tipo de cuenta (estándar o "raw") | Conocida por lado; entra en `costs.entry/exit.commission_bp` |
| 10 | Modo de ejecución y de llenado | `trade_exemode`, `filling_mode` | Ejecución a mercado; política de slippage de las órdenes stop por escrito |
| 11 | Cuenta en modo netting (una posición por símbolo) | `account_info().margin_mode` | Netting, coherente con S11 |
| 12 | Profundidad del histórico M1 exportable | `copy_rates_range` desde fechas antiguas | Cuantos más años mejor: es el OOS intacto de US100 (`HOLDOUT_LOCK.md`) |
| 13 | Velas de Bid y precio de los cortos | `symbol_info().chart_mode` y documentación | Conocido: en los cortos se suma el spread |
| 14 | Regulación y apalancamiento | Licencia (ESMA u otra) | 1:20 en índices principales para clientes minoristas en la UE [EVIDENCIA: ESMA, Decisión (UE) 2018/796; hoy lo aplican medidas nacionales, VERIFICAR la vigente con el regulador del broker]; el techo real lo pone el bot (3x) |
| 15 | Paquete `MetaTrader5` para Python 3.13 | `pip install MetaTrader5>=5.0.4682` en el PC Windows | Funciona con el terminal del broker |
| 16 | Divisa de la cuenta | `account_info().currency` | USD |

---

## 11. (d) Precondiciones de credenciales (H18)

Constitución VI y PLAN §7.9. Cada paso del camino exige lo anterior más lo suyo.

| Paso | Precondición | Cómo se comprueba |
|---|---|---|
| Demo | Claves de demo propias (Binance Demo Trading), separadas de testnet y de real; sin permiso de retiro; con lista blanca de IP; solo en variables de entorno o en un `.env` fuera de git | `core/secrets.py` (lee solo variables de entorno y rechaza valores de ejemplo); nunca en el repo, en logs ni en el chat. Hoy tiene un par para spot demo y otro para el testnet de futuros: la spec 006 debe fijar qué par usa la demo de futuros (`demo-fapi.binance.com`) [VERIFICAR si Demo Trading da una sola clave para spot y futuros] |
| Demo de MT5 | El usuario inicia sesión a mano en el terminal; el bot se adjunta sin contraseña | La contraseña nunca está en el repo ni en variables del bot |
| **Antes de cualquier dinero real** | **Rotar en Binance las claves que siguen en el historial de git** (decisión del usuario, 2026-11-13; hotfix 2.2.1) | El usuario lo confirma con una fila con fecha en `DECISIONES_USUARIO.md` (nunca la clave) |
| 100 USD reales | Una clave real **nueva**, creada para esto, sin permiso de retiro, con lista blanca de IP y solo con el permiso del mercado que se valida; en el exchange solo el capital del paso (recomendación tras el hackeo de 2026-10-29, `DECISIONES_USUARIO.md`) | `TRADING_MODE=live`, `LIVE_TRADING_CONFIRM=I_UNDERSTAND`, `user_confirmed: true` en `risk_limits.yml` y en `daytrade_risk.yml`, y comprobación del tipo de cuenta en el arranque |
| Dinero real escalado | Lo anterior, más el nivel del gate (`GATE_INTRADIA.md` §8) y la decisión del usuario | Ídem |
| MT5 real | No está previsto (solo demo, decisión de 2026-11-13). Si algún día lo estuviera: `MT5_ALLOW_REAL` y `trade_mode` real comprobado | — |

Recomendaciones [OPINIÓN]: doble factor y lista blanca de retiro en la cuenta; anotar en `DECISIONES_USUARIO.md` la
fecha de creación y de rotación de cada clave (nunca su valor); revocar la clave de los 100 USD al terminar.

---

## 12. Preguntas para el usuario

La pregunta de qué cierra el −5 % ya está respondida (decisión del 2026-12-02) y no se repite.

1. **Gate intradía, nivel B:** ¿el nivel B, como en el PLAN, puede llevar a dinero real tras una demo prolongada, o
   solo el nivel A? Con N = 259 el nivel A no está al alcance de los edges medidos (`GATE_INTRADIA.md` §3.2 y §6.4).
2. **`config/daytrade_risk.yml`:** ¿confirmas sus valores (riesgo de 0.20 % en US100 con tope de 0.25 %, 0.10 % en
   cripto intradía, P7 de 0.5 %, horas, vetos, pisos de coste y regla de retirada)? Hasta entonces sigue con
   `user_confirmed: false`.
3. **Capital de referencia** por plataforma y modo (`reference_capital_usd`), en demo y en real. Con menos de ≈1 090
   USDT, C13 no llega al mínimo de 20 USDT de ETH en más de la mitad de los días (§7).
4. **Broker de MT5:** con la lista de §10.
5. **Constitución, principio III:** tu decisión del 2026-12-02 ya manda. ¿Quieres además que el texto de la
   constitución, que aún dice "−5 % cierra y bloquea", se alinee con ella mediante una aclaración PATCH (1.1.1)?
6. **¿C11 junto a C13 (K = 2) o solo C13 (K = 1)?** MT5 es solo demo por tu decisión, así que C11 no tiene hoy camino a
   dinero real. Probarlas juntas retrasa la primera mirada de C13 de ≈4.0 a ≈4.9 años [CÁLCULO, `GATE_INTRADIA.md`
   §7]; a cambio, C11 acumula evidencia por si algún día decides operar MT5 en real. Este documento supone K = 2 (§3).

## 13. Reproducción y fuentes

```bash
python3 tests/daytrade/aritmetica_daytrade.py        # n, años, Wilson, retirada, DSR
python3 docs/daytrade/catalogo/validar_combinaciones.py
python3 -m pytest tests/daytrade -q
```

- Fuentes del repo: `apps/live/kill_switch.py`, `config/risk_limits.yml`, `docs/research/PLAN.md` (§1.4, §5.6, §7),
  `core/secrets.py`, `.env.example`, `docs/daytrade/research/03_metatrader5.md`, `11_cripto_pendientes.md`,
  `13_indices_intradia.md`, `HOLDOUT_LOCK.md`, `config/calendars/README.md` y `DECISIONES_USUARIO.md` (rama develop).
- Web [EVIDENCIA, leída a través del buscador el 2026-12-02; developers.binance.com no se puede abrir desde este
  contenedor]:
  [Binance, Demo Mode for SPOT Trading](https://developers.binance.com/docs/binance-spot-api-docs/demo-mode/general-info)
  (precios y libros "parecidos" a los reales; datos realistas no son datos reales);
  [Binance, New Algo Order (USDⓈ-M)](https://developers.binance.com/docs/derivatives/usds-margined-futures/trade/rest-api/New-Algo-Order);
  [Binance, futuros USDⓈ-M, información general](https://developers.binance.com/docs/derivatives/usds-margined-futures/general-info);
  [ESMA, Decisión (UE) 2018/796](https://eur-lex.europa.eu/eli/dec/2018/796/oj/eng) y
  [ESMA, medidas finales sobre CFD](https://www.esma.europa.eu/press-news/esma-news/esma-adopts-final-product-intervention-measures-cfds-and-binary-options).
  Secundarias: [la precisión del mock trading de Binance (blog)](https://eathealthy365.com/the-accuracy-of-binance-mock-trading/);
  [deslizamiento del stop en MT5 (blog de MQL5)](https://www.mql5.com/en/blogs/post/780734);
  [demo frente a real en MT5 (guía de un broker)](https://hw.online/faq/metatrader-5-not-demo/).
- data.binance.vision (`data/futures/um/daily/`), peticiones HEAD del 2026-12-02 [EVIDENCIA]: `aggTrades` de ETHUSDT
  del 2026-08-03 (11 684 960 bytes) y del 2026-12-01 (19 409 314 bytes); `bookTicker` de ETHUSDT del 2024-03-01
  (321 987 020 bytes), del 2024-03-29 (101 927 678) y del 2024-03-30 (78 526 884); 404 en `bookTicker` del
  2024-03-31, 2024-04-01, 2024-04-15, 2024-06-03 y 2025-06-02. No se descargó nada; no hay sha256 que anotar.
