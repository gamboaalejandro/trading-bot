# Síntesis de la investigación de day trading (2026-11-13)

> **SUPERADO (2026-12-02). No uses este documento para decidir.** Es un registro histórico de la investigación de
> noviembre. Para decidir, usa [`CATALOGO_ESTRATEGIAS.md` v0.3](CATALOGO_ESTRATEGIAS.md), y para ver cómo se comprobó
> cada cifra, [`catalogo/VERIFICACION.md`](catalogo/VERIFICACION.md) (tablas A-C y sección v0.3). Se deja en esta
> carpeta con este aviso, en vez de moverlo a `docs/archive/` (hueco H20).
>
> **Cifras de este resumen que no se sostienen.** R es lo que se arriesga en una operación (la distancia al stop); pb
> es un punto básico (0.01 %); IC95 es el intervalo de confianza del 95 %, por bootstrap de sesiones (Wilson en las
> proporciones). Las t de este resumen no corrigen por el número de pruebas: el log de ensayos de day trading suma hoy
> N = 259 (`data/trials/daytrade/`). La última columna remite a la ficha del catálogo y a la fila de
> `VERIFICACION.md`. Lo enlazan scripts de verificación y otros informes; por eso no se mueve.
>
> | Aquí dice | Lo verificado [CÁLCULO salvo donde se indica] | Dónde |
> |---|---|---|
> | ORB-5 en SPY con gap: +0.172 R (t 3.92); sin gap −0.071 R | Ruptura +0.127 R [+0.044; +0.211] (n 3 045); dirección +0.191 R [+0.085; +0.303]. Sin gap, −0.103 R [−0.176; −0.026] y −0.055 R [−0.153; +0.043]. El t 3.92 no se reproduce | D2, E1 · A06 |
> | CFD US100 (ORB-15) con gap: +0.241 R (t 3.89); sin gap −0.001 R | Ruptura +0.153 R [+0.065; +0.243] (n 1 234); neto con 0.64 pb, +0.136 R [+0.048; +0.226]. Sin gap, −0.024 R [−0.103; +0.059]. Es la base de C11 | D2, E1 · A07 |
> | Inside day: SPY +0.361 R (t 3.37); CFD US100 +0.218 R y US500 +0.283 R | No se reproduce. SPY, ruptura: +0.252 R [+0.064; +0.444] (n 669). Sin gap: +0.069 R [−0.207; +0.374] en SPY y −0.029 R [−0.258; +0.208] en el CFD; el efecto es el del gap. US500 no se comprobó | D3 · A10 |
> | Open drive: +0.206 R (t 4.47) | +0.178 R [+0.093; +0.265] (n 1 018), pero +0.046 R [−0.103; +0.199] en 2020-26. Sin gap ni inside day, su único uso, ≈0 desde 2020 | D4 · A12 |
> | First-candle rule: +0.084 R bruto y −0.029 R neto | Acierta el signo del día el 52.1 % [50.8; 53.4] (n 6 114). Como operación, −0.047 R con 0.01 USD por acción y lado | §4.7 · A05 |
> | Los gaps ≥ 1 ATR se llenan el mismo día el 17 % | El 14 % (SPY 2001-26 y QQQ 2024-26) | D2 · A08 |
> | Coste de US100 de 0.011-0.020 R con el stop del ORB-5 | Suponía un stop de ≈32 pb. En SPY los stops son de 13.5-18.3 pb, así que el coste en R es del orden del doble | E1 |
> | Cartera de ORB-5 por acción: −0.009 R al día (t −0.32) | −0.058 R al día con 8 pb de ida y vuelta (t −2.11; sin IC95 por bootstrap [VERIFICAR]); AAPL, significativamente negativa | E10 · A13 |
> | Porcentaje de decisión: 80.5 % (índice con gap) y 37-41 % (acciones) | No reproducible: se perdieron el script, la regla y la calibración. Retirado; se decide con la esperanza neta | §7.4 · C42 |
> | FOMC: sin entradas desde las 13:30 y plano a las 13:55 | **Refutado.** Plano a las 13:55, el ORB aún pierde: −0.53 R [−0.84; −0.11] en dirección y −0.34 R [−0.63; −0.01] en ruptura (SPY 2020-26, n 45). Ahora es un veto de día completo | F4 · C32b |
> | IPC y empleo: ×6.8 en el pre-market | Sin script: no reproducible. En el CFD de US100 2013-23, la vela de las 08:30 es ×5.3 [4.2; 6.5] en IPC (n 48) y ×4.1 [3.6; 4.6] en NFP (n 104). En US100 no se vetan: se vigilan aparte | U5, §6.12 · C33 |
> | Veredicto del debate (§6): ORB-5 con gap o inside day, y open drive si no hubo ORB | Solo se replica el ORB con gap. La versión por defecto es C11 (ORB-15 de ruptura solo con gap); el inside day sin gap y el open drive se quitan | Mesa, E1 · A18 |
> | ESMA, "avisos de 2026: ~71 %" | Sin fuente localizada [VERIFICAR] | §1.4 · A01 |
> | Réplicas: ORB de QQQ con 2.2 centavos; ORB-15 de NQ −0.014 R | Sin fuente localizada [VERIFICAR]; el blog de 5 índices es [EVIDENCIA secundaria] | §9 · A03 |
> | Noise area de SPY con Sharpe 0.39; Gao ausente en 2015-26 | Ya medidos con datos propios: la noise area da +0.56 pb [−2.71; +3.99] brutos por sesión después del paper (2024-05 a 2026-04, n 480; ⚠️); Gao, −0.23 pb [−1.30; +0.85] en 2014-26 (🗑️) | E11, E12 · `research/13_indices_intradia.md` |
>
> Siguen en pie, con los matices de `VERIFICACION.md`: las tasas base de pérdida, la auditoría de `day-trader-skill`,
> la metodología de fills y el multiplicador del FOMC (×4.34 [3.49; 5.31] en SPY 2020-26).

Este documento conserva las conclusiones de la investigación de day trading y de la auditoría de
`day-trader-skill`. Los informes completos (~500 KB) y los scripts de cálculo se generaron en un
contenedor de la nube que se recicló antes de guardarlos en git. Solo se conserva íntegro
`research/03_metatrader5.md`. Todas las cifras de abajo están copiadas de las salidas verificadas
de esos agentes. Las etiquetas significan:

- **[CÁLCULO]**: cálculo propio sobre velas reales (fuentes en `DATA_SOURCES.md`).
- **[EVIDENCIA]**: dato con fuente publicada.
- **[VERIFICAR]**: no se pudo confirmar.

## 1. ¿Es el day trading "lo más rentable"? No para un minorista

**[EVIDENCIA] Tasas base de pérdida:**

| Mercado | Dato |
|---|---|
| Taiwán, 1992-2006 (Barber, Lee, Liu, Odean 2014) | Menos del 1 % gana de forma predecible tras costes. |
| Brasil, mini-índice (Chague et al.) | Pierde el 97 % de quienes persistieron más de 300 días. |
| India (SEBI) | Pierde el 71 % en intradía de contado (FY23) y el 93 % en F&O (FY22-24). |
| CFD minorista en la UE (ESMA 2018) | Pierde entre el 74 % y el 89 % de las cuentas. Avisos de 2026: ~71 % de media (51-82 %). |
| CFD en Australia (ASIC, FY24) | Pierde el 68 %. |

- Limitar el apalancamiento reduce las pérdidas: un 40 % menos en forex minorista de EE. UU.
  (Heimer y Simsek 2019). Es coherente con el tope de 3x del usuario.
- **Las pocas estrategias intradía publicadas con resultado positivo tienen un edge bruto de unos
  2-3 pb por trade:** ORB-5 en QQQ, ORB en "stocks in play", noise area en SPY y momentum de la
  última media hora. **Eso es del orden del coste real:**
  - CFD de índice: 0.3-1 pb.
  - CFD de acción: 4-12 pb.
  - **Binance: 10-20 pb.**
- **Las réplicas independientes las debilitan:**
  - El ORB de QQQ deja de ganar con ~2.2 centavos por acción de slippage.
  - CFD de 5 índices (2015-2026): neto ≈ 0.
  - ORB-15 en NQ: −0.014 R neto.
  - Noise area de SPY: Sharpe 0.39 fuera de muestra; otra réplica lo da negativo en 2025-26.
  - El momentum de la última media hora (Gao et al.) no aparece en 2015-2026.

## 2. Apertura, máximos y mínimos: qué tiene evidencia y qué es folklore

**Datos [CÁLCULO]:**
- SPY 1m 2000-2026: 6 250 sesiones.
- QQQ + 9 megacaps 1m 2024-2026 con pre-market: 501 sesiones.
- CFD Dukascopy US100/US500 15m 2013-2023.
- Placebos de 2 000 permutaciones, robustez por subperiodo y por costes.

**Conclusión: hoy ningún setup de apertura tiene un edge neto demostrado.** Tres candidatos tienen
el mismo signo en los tres subperiodos de SPY y en CFD:

1. **ORB-5 solo con |gap| ≥ 0.25 ATR.** Es el filtro de "NO entrar" mejor respaldado.
   - SPY 2001-26: +0.172 R (t = 3.92, n = 3 064, +4.4 pb), con subperiodos +0.176 / +0.178 / +0.157.
   - Con |gap| < 0.25 ATR: −0.071 R.
   - CFD US100 2013-23 (ORB-15): −0.001 R sin gap frente a +0.241 R (t = 3.89) con gap.
2. **ORB-5 tras un inside day** (Crabel 1990).
   - SPY: +0.361 R (t = 3.37, n = 631) frente a +0.016 R el resto de días.
   - Subperiodos +0.47 / +0.28 / +0.34; neto con 2 pb: +0.22 R.
   - CFD: US100 +0.218 R (t = 2.06), US500 +0.283 R (t = 2.38).
3. **Open Drive** (definición operativa: de 09:30 a 10:00 no retrocede más de 0.05 ATR y a las
   10:00 está ≥ 0.20 ATR a favor; entrada a las 10:00 con stop en el extremo de los 30 min).
   - +0.206 R (t = 4.47, n = 998).
   - Subperiodos +0.35 / +0.20 / +0.05 (t = 0.66 en 2020-26): **se está debilitando**.

**Folklore o sin edge neto** (no se distinguen de niveles aleatorios; placebo p = 0.10-0.84):
- Máximo/mínimo del día previo (PDH/PDL).
- Máximo/mínimo del pre-market.
- Pivotes clásicos y Camarilla.
- Fade de las bandas de VWAP.
- La first-candle rule neta de costes: en SPY da +0.084 R bruto y −0.029 R con 0.01 USD/acción.
  El color de la primera vela de 5 min acierta el signo del resto del día un 52.1 %.
- "Los gaps siempre se llenan" es falso. Relleno en el mismo día en SPY según |gap|/ATR:

  | \|gap\|/ATR | < 0.1 | 0.1-0.25 | 0.25-0.5 | 0.5-0.75 | 0.75-1 | ≥ 1 |
  |---|---|---|---|---|---|---|
  | Se llena el mismo día | 92 % | 77 % | 53 % | 35 % | 20 % | 17 % |

## 3. Activos tecnológicos (MT5)

**Lista principal:**
- **Núcleo operable: CFD del Nasdaq-100 (US100/NAS100/USTEC).** Coste de 0.35-0.64 pb
  (0.011-0.020 R con el stop del ORB-5). Es el más barato por unidad de volatilidad. En días de
  FOMC: 1.6 pb.
- **En modo sombra** (solo registran señales): NVDA, AAPL, MSFT, GOOGL, AMZN, AVGO, TSLA, META, AMD.
  - Liquidez (mediana de 12 meses, USD/día): QQQ 30.0 bn, NVDA 29.4, TSLA 20.8, MSFT 12.8,
    AAPL 12.7, AMD 10.9, AMZN 9.8, META 9.7, AVGO 8.4, GOOG 6.4.
- **Reserva:** MU, PLTR, SMH, TSM, NFLX, ORCL, INTC.
- **Excluidos por ahora:** BTCUSD, ETHUSD, COIN, MSTR, ASML, CRWD, ADBE, CRM, INTU, LRCX, MRVL, SOXX.

**ORB-5 por acción 2024-26, neto: ninguna de las 9 es significativa.** La cartera equiponderada da
−0.009 R/día (t −0.32).

**Porcentaje de decisión** = P(EV neto > 0), con shrinkage empírico-bayesiano:
- Índice ORB-5 en días con |gap| ≥ 0.25 ATR: **80.5 %** (2024-26, coste medio). Está en el límite.
- Acciones: **37-41 %**.
- Solo el índice pasaría a demo.

## 4. Noticias y sentimiento: filtro de riesgo, no señal

**[CÁLCULO, SPY 2015-26 / QQQ 2024-26] Multiplicadores de volatilidad frente a días sin evento:**

| Evento | Multiplicador |
|---|---|
| FOMC, 14:00-14:05 | ×4.40 (IC [3.77; 5.06]); ×6.5 en el minuto de las 14:00 |
| Rueda de prensa del FOMC | ×2.56 |
| Dato de las 10:00 | ×1.57 (se disipa en 5-7 min) |
| IPC/empleo a las 08:30, en el pre-market | ×6.8 |
| Discursos del presidente de la Fed | ×2 |

- **La dirección no es explotable.** El signo de la reacción a la sorpresa cambia con el régimen:
  la correlación entre la sorpresa de empleo y el gap fue +0.51 en 2015-19 y −0.37 en 2022-23. La
  correlación con el movimiento de apertura a cierre es ≈ 0.
- **Los días de FOMC empeoran la apertura.** ORB-5 en SPY: −0.366 R frente a +0.067 R
  (IC95 de la diferencia [−0.81; −0.03]).
  - Regla: sin entradas desde las 13:30 y plano a las 13:55.
- **El 75 % de los 100 mayores movimientos de 5 min no estaba programado.** Un calendario no
  protege de las colas: hacen falta un stop en el servidor y un tamaño pequeño.
- **Uso recomendado:** calendario con fallo seguro (si no está actualizado, no se opera), bloqueo
  por resultados en acciones y pausa por volatilidad no programada.

## 5. Metodología intradía (para el motor de backtest y el porcentaje de decisión)

**Calendario y horarios:**
- Calendario XNYS 2026-2027 sin escribir horas a mano. Cierres a las 13:00 ET: 2026-11-27,
  2026-12-24 y 2027-11-26.
- Hay cierres no programados, como el 2025-01-09.
- Servidor MT5 NY+7: las 09:30 ET son siempre las 16:30 de servidor. Con reglas de horario de la
  UE hay 34 sesiones con desfase en 2026-27.

**Fills:**
- Barras cerradas y entrada en la apertura siguiente.
- Stops con gap al peor precio.
- Si en la misma barra caen el stop y el objetivo, se asume el stop (peor caso).
- Las barras de MT5 son de Bid: en los cortos hay que sumar el spread.
- El probador de MT5 en modo OHLC llena SL/TP exactos, lo que es optimista.

**Ambigüedad intrabarra:** con velas de 5 min y stop ajustado, el 5-9 % de los trades es ambiguo.
Puede cambiar el signo del resultado (MSFT −0.035 frente a +0.111 R).

**Porcentaje de decisión:**
- Jerárquico: beta-binomial empírico-bayesiano, normal-normal (DerSimonian-Laird) y logística L2
  calibrada fuera de muestra (Brier, BSS, pendiente).
- Regla de decisión única (D1-D9) basada en la **esperanza neta**, no solo en la probabilidad.

## 6. Veredicto del debate de 5 perspectivas (2 rondas)

**Unánime:** el day trading **no** es "lo más rentable". Hay un **nicho estrecho que merece
validarse**. La combinación núcleo preregistrable es:

- **Entrada:** ORB-5 de ruptura en US100 **solo en días con contexto** (inside day o
  |gap| ≥ 0.25 ATR). Open Drive a las 10:00 si no hubo ORB.
- **Posición y salida:**
  - 1 posición de índice al día.
  - **Sin objetivo fijo**: se deja correr y se cierra a las 15:55 ET.
  - **Stop duro en el servidor.**
- **Vetos de calendario con fallo seguro:**
  - FOMC: sin entradas desde las 13:30 y plano a las 13:55.
  - Ventanas alrededor de los datos de las 10:00 y de los discursos de la Fed.
  - Resultados (en acciones).
  - Pausa por volatilidad, halts y spread anómalo.
- **Puertas de coste:**
  - coste/R ≤ 0.10;
  - spread ≤ 2× la mediana del minuto;
  - ida y vuelta en US100 ≤ 1.5 pb.
- **Riesgo:**
  - 0.20 % por operación (tope 0.25 %, techo en código 0.5 %);
  - mitad de riesgo al 10 % de drawdown y parada al 20 %.
- **Tamaño:** se calcula con `order_calc_profit` al precio del SL, con techo absoluto de lotes y
  nocional.

## 7. Auditoría de `github.com/jakeschincariol/day-trader-skill` (MIT, 11 skills)

Cada auditor revisó el código, el SKILL.md, los tests y la metodología, y un verificador
independiente intentó refutar cada hallazgo:

| skill | decisión | hallazgos | confirmados |
|---|---|---|---|
| trader-scanner | reemplazar | 22 | 16 |
| trader-news | adaptar | 19 | 16 |
| trader-entry | adaptar | 16 | 14 |
| trader-exit | adaptar | 19 | 13 |
| trader-timemachine | reemplazar | 20 | 10 |
| trader-budget | reemplazar | 19 | 14 |
| trader-risk | reemplazar | 32 | 27 |
| trader-broker | reemplazar | 20 | 14 |
| trader-alerts | reemplazar | 16 | 11 |
| trader-analyst | adaptar | 20 | 9 |
| trader-pelosi | descartar | 16 | 13 |
| (transversal) | — | 22 | sin verificar |

**Problemas críticos confirmados** (todos chocan con el principio III de la constitución):

1. **Las puertas de seguridad son consultivas.**
   - El PASS de `trader-risk` no está en el camino de la orden: el LLM puede saltárselo.
   - Un PASS de otro día u otra hora se puede revivir con `--today`/`--now`.
   - La huella del PASS es un sha256 público y reproducible.
2. **El tamaño lo deciden argumentos que escribe el LLM** (`--budget`, `--config`).
3. **El modelo de unidades no sirve para CFDs en MT5.** Trabaja con acciones enteras y centavos,
   sin lotes, tamaño de contrato ni tick value.
4. **Los niveles salen de Yahoo**, que da el precio de la acción en bolsa y no el del CFD del broker.
   Una vela se da por cerrada 60 s después de su hora aunque el dato de Yahoo esté atrasado. Si
   faltan barras del rango de apertura, se calcula igual.
5. **La Time Machine ignora el setup**: el Monte Carlo no lo conoce y da una precisión falsa
   (29.4 % calculado sobre 59 sesiones).
6. **`trader-exit` calcula el R:R en bruto**, sin costes, y su `min_reward_risk` solo avisa.
7. **`trader-news`** marca como vistos ítems que no mostró, y un código de salida ambiguo mezcla
   "nada nuevo" con un error.
8. **`trader-alerts`** adelanta dos veces el "flat by close" en los días de cierre a las 13:00.
9. **`trader-analyst`**: la protección frente al gap de resultados es solo una instrucción al LLM.

**Destino:** se conserva la experiencia de uso del paquete (nombres `trader-*` y el flujo
scanner → … → broker). Los cálculos, el riesgo y la ejecución pasan al motor determinista del
repo. El original se guarda intacto en `vendor/` con su licencia MIT.

## 8. Skills y hooks de Claude Code (documentación oficial verificada)

- Las skills de proyecto van en `.claude/skills/<nombre>/SKILL.md`.
- Frontmatter: `name`, `description`, `when_to_use`, `argument-hint`, `disable-model-invocation`,
  `allowed-tools`, etc.
- Argumentos: `$ARGUMENTS`, `$ARGUMENTS[N]` o `$N`.
- **Una skill que coloca órdenes debe llevar `disable-model-invocation: true`.** La lógica y los
  límites van en código determinista. La auditoría de cada invocación se hace con hooks
  (PreToolUse/PostToolUse en `.claude/settings.json`).
- **No documentado (no asumir):** el matcher `Skill` con `tool_input`.
