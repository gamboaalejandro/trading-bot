# Cómo diseñar una combinación

Guía paso a paso para llenar la plantilla `combination.schema.json` (versión 2, con tipos).

**Hoy una combinación es un documento de preregistro.** Ningún motor la ejecuta todavía: el motor de sesión que la
leerá es el de la spec 006 (`DE_LA_MESA_AL_MOTOR.md` §1). Cuando exista, leerá solo los campos con tipo (`day_types`,
`setup`, `filters`, `exits`, `sizing`, `costs`…), con los límites duros del código por encima. Los textos
(`hypothesis`, `risk_covered`, `comment`, `notes`) son para las personas.

Antes de empezar, lee la **Mesa de trabajo** del catálogo (`docs/daytrade/CATALOGO_ESTRATEGIAS.md`, v0.3). Tiene las
piezas utilizables, lo que rinde cada combinación y cuándo podría haber dinero real.

Cinco términos que se usan en toda la guía:
- **Pieza**: un bloque del catálogo con su ficha (U1, E1, F3…). Su **nivel** es ✅ candidato, ⚠️ débil, 🗑️ basura o
  🔒 no comprobable. Los niveles están en `catalogo/niveles.yml`, la fuente única: el validador y los tests los leen
  de ahí.
- **R**: lo que se arriesga en una operación (la distancia de la entrada al stop). **pb**: punto básico, 0.01 %.
- **Ensayo**: cada configuración probada sobre datos. Cuantos más ensayos, más fácil es que uno salga bien por azar.
  Por eso se cuentan todos en `data/trials/daytrade/` (hoy, N = 259).
- **Preregistrar**: dejar las reglas exactas en git **antes** de ver los datos que deciden.
- **Gate**: la prueba que decide si una combinación tiene edge (`GATE_INTRADIA.md` en intradía).

## 0. Qué es una combinación

Una combinación es una frase con cinco huecos:

> "En los días **[tipo de día]**, entro con **[setup]**, salvo que **[filtros]**. Arriesgo **[tamaño]** y salgo con
> **[salidas]**."

y un **argumento** que explica por qué debería ganar dinero después de costes. En la plantilla:

| Hueco | Campo | Piezas del catálogo |
|---|---|---|
| Tipo de día | `day_types`: cada regla lleva `ref`, un detector en `when` y una `action` | U1-U10 (US100), B1-B11 y B13 (Binance), R0-R1 (motor diario) |
| Setup | `setup`: `piece`, `variant`, `signal`, `entry`, `direction` y `entry_window` | E1-E13 |
| Filtros | `filters` (`ref`, un chequeo en `check` y `risk_covered`), `news_vetoes` y `news_watch` | F1-F16; F4 y F5 van en `news_vetoes`. N1 da las fechas |
| Tamaño | `sizing` | P1-P7 |
| Salidas | `exits` | S1-S12 |
| Argumento | `hypothesis` y `costs` | Fichas de §4 del catálogo y `VERIFICACION.md` |
| Retirada y preregistro | `retirement`, `preregistration` y, en Binance, `execution_condition` | `GATE_INTRADIA.md`; `DE_LA_MESA_AL_MOTOR.md` §6 y §8 |

U11-U14 y B12 (opex, cuádruple hechicería, cambio de mes, víspera de festivo y vencimientos de derivados de cripto)
no tienen detector en el esquema. Son medidas descriptivas y ninguna plantilla puede usarlas; convertir una en regla
exige su propio preregistro.

La cabecera también cuenta:
- `status`: empieza en `draft`.
- `purpose`: `edge` (busca rendimiento neto y pasa el gate) o `execution_validation` (solo valida la ejecución, como
  C6 y C10; nunca es evidencia).
- `horizon`: `intraday` (exige `exits.time_exit`) o `multi_day` (exige `exits.trailing`).
- `executable_by`: qué código la ejecutará. En todo lo intradía, hoy es `{spec: "006", status: not_built}`.
- `instruments`: cada instrumento extra es un ensayo.

Parte siempre de una de las seis plantillas de `catalogo/ejemplos/`: es más rápido y evita errores de formato. Las
versiones por defecto son **C11** en MT5 (`mt5_us100_orb15_brk_gap.yaml`) y **C13** en Binance
(`binance_futures_eth_m1_catstop.yaml`).

## 1. Elige la plataforma por el coste

El coste se mira antes que la señal. Si el coste en R se come el bruto, la combinación no existe.

| Plataforma | Coste de ida y vuelta | Qué se puede hacer |
|---|---|---|
| MT5, CFD US100 (solo demo) | 0.35-0.64 pb, una cota optimista: hay que medirlo en la demo | Setups de apertura con gap (E1) |
| Binance futuros USDT-M | 9 pb con entrada maker (2 de comisión) y salida taker (5 de comisión y 2 de slippage), o 14 pb todo taker | Apertura de NY en ETH: E4 con stop de catástrofe (C13) o E3 de dirección (C4b) |
| Binance spot | 19-24 pb, y sin cortos | Solo motores diarios (E5). El day trading en spot es basura |

Los pisos de coste están en `config/daytrade_risk.yml` (`costs`): una plantilla no puede declarar menos.

Un número útil es el **coste de equilibrio**: el coste con el que el neto se queda en 0. El ORB-15 de US100 aguanta
≈5.8 pb [2.5; 9.3]; el ORB-5, solo ≈2.1 pb [0.7; 3.5]; C13, 23 pb [11.8; 34.3] frente a sus 9 pb [CÁLCULO, fichas E1
y E4 del catálogo]. Si el coste medido se acerca al de equilibrio, la combinación no vale.

## 2. Elige un setup con evidencia propia en esa plataforma

- Empieza por los ✅. En US100, **E1** (versión por defecto `E1-15R`, C11). En futuros, E4 (M1 de ETH) es ✅ en bruto,
  pero su versión ejecutable con stop de catástrofe (`E4-M1-CATSTOP`, C13) es ⚠️.
- Los ⚠️ (E2, E3, E5, E6, E7, E8, E9 y E11) solo como hipótesis aparte, sabiendo que su evidencia es débil. El
  validador lo avisa.
- Los 🗑️ (E10, E12 y E13) y los 🔒 no se usan. El validador los rechaza.
- Declara `piece` y `variant`. La variante tiene que estar en `niveles.yml` (`variantes_setup`), y su definición con
  tipo tiene que coincidir con la de la plantilla. Hoy hay siete: `E1-15R`, `E1-5R`, `E1-5D`, `E3-DIR-LIMIT-CLOSE`,
  `E3-BRK-LIMIT-LEVEL` (🗑️), `E4-M1-CATSTOP` y `E5-T3`. Una variante nueva es un ensayo.
- **Un setup por combinación.** Si dudas entre dos versiones (por ejemplo, ORB-15 u ORB-5), cada una es un ensayo
  aparte. Se elige antes, con datos de ejecución y no con el resultado (`DE_LA_MESA_AL_MOTOR.md` §8).
- **El contexto no viaja entre mercados.** El filtro de gap funciona en US100 y al revés en cripto. Un tipo de día U
  en Binance, o B en MT5, es un error.

## 3. Escribe la hipótesis (el argumento es obligatorio)

La plantilla exige seis campos. Escríbelos antes de mirar ningún resultado nuevo.

| Campo | Qué poner | Ejemplo bueno | Ejemplo malo |
|---|---|---|---|
| `claim` | Qué edge esperas, medible: setup, mercado, días y magnitud | "En días con \|gap\| ≥ 0.25 ATR, la ruptura del rango de 09:30-09:45 del US100 deja un neto positivo con el coste del broker" | "El ORB funciona" |
| `mechanism` | Por qué existiría: quién pierde el dinero que ganas, o qué fricción lo crea | "El gap es información nocturna que la subasta incorpora de golpe; quien llega tarde empuja en la misma dirección" | "Porque el precio tiene momentum" |
| `evidence` | Piezas con su nivel **real** (`candidate` = ✅, `weak` = ⚠️) y la cifra con su IC95 | `{ref: D2, level: candidate, summary: "CFD US100 2013-23: +0.153 R [+0.065; +0.243] (n 1 234)"}` | Declarar `candidate` una pieza ⚠️: el validador lo compara con `niveles.yml` y lo rechaza |
| `why_this_platform` | Coste en R y evidencia en ese mercado | "El coste en R de US100 es de 4 a 27 veces menor que el de BTC" | "Porque es donde tengo cuenta" |
| `refuted_if` | El resultado que te haría abandonarla, fijado ya | "Con los datos posteriores al preregistro y el coste medido en la demo, el gate intradía no se cumple: neto medio ≤ 0 o IC95 que incluye el 0" | "Si no me convence" |
| `counter_arguments` | Las debilidades de la ficha, copiadas tal cual | "Los datos del CFD terminan en 2023-09" | Dejarlo vacío |

**Cómo argumentar bien:**
1. **Nombra al perdedor.** Todo edge es dinero que alguien deja: el que llega tarde a una noticia, el que paga por
   liquidez, el que cubre una posición. Si no sabes quién es, probablemente el edge es ruido.
2. **Cuantifica con la cifra verificada y su IC95** (constitución VIII), no con la del borrador ni solo con t. Están en
   las fichas de §4 del catálogo y en `VERIFICACION.md`.
3. **Incluye el coste en el argumento.** "Gana +0.15 R bruto" no basta; "gana +0.15 R y el coste es 0.015 R" sí.
4. **Escribe la refutación como un número.** Si no puedes decir qué resultado la mataría, no es una hipótesis.

## 4. Define los tipos de día ex ante

- Cada regla es un **detector** con tipo en `when`, y el detector fija cuándo se conoce el dato:
  - por calendario: `xnys_session`, `xnys_closed`, `xnys_early_close`, `weekend_utc` y `event_day`;
  - antes de la apertura: `inside_day`, `vol_tercile`, `trend_sma`, `btc_below_sma` y los de funding;
  - en la apertura: `gap_atr`;
  - al cierre de una vela intradía: `open_drive` y `shock_sigma`;
  - al cierre de la vela diaria: `daily_bar_close`.

  Ninguno usa información posterior a la decisión.
- El detector tiene que ser uno de los de la pieza en `niveles.yml`. Por ejemplo, U1 solo admite `gap_atr`.
- **El gap de US100 tiene una sola definición** (H15): `gap_atr` con `atr: atr14_rth_wilder`,
  `open_price: cfd_rth_open_m1` y `prev_close: cfd_rth_prev_close_m1`. Es el ATR14 de Wilder de la sesión regular
  (09:30-16:00 ET), calculado con las velas M1 del broker, nunca con velas D1 de 24 h. El validador rechaza otra en
  MT5.
- `event_day` solo admite eventos con fechas en `config/calendars/us_events.csv`: FOMC, FOMC_ESTRATEGIA, CPI y NFP.
  Los datos de las 10:00, los discursos de la Fed y los resultados empresariales no tienen calendario (🔒), y el
  validador los rechaza.
- **El orden importa:** la primera regla que se cumple decide. Pon los vetos primero (festivo, media jornada, FOMC,
  IPC en cripto, fin de semana) y al final la regla que dice `trade`.
- `action` puede ser `trade`, `skip` o `half_risk`. Usa `half_risk` solo con piezas ⚠️ que quieras probar como
  reductor (D5, por ejemplo), y cuenta que es un parámetro más.
- **Nunca reclasifiques un día por su resultado.** Si una etiqueta salió de mirar resultados, márcala `post_hoc:
  true`: necesitará datos nuevos y su propio preregistro.
- Un tipo de día que no está en el catálogo se escribe `NEW_<NOMBRE>` y cuenta como ensayo.

## 5. Añade solo los filtros que tapan un riesgo distinto

- **Obligatorios** (los exige la plantilla): F3 calendario (`calendar_valid`), F14 datos (`data_complete`), F15
  mínimos (`min_size`) y F16 kill-switch (`kill_switch`). En intradía, además, el veto de FOMC de día completo; en
  cripto, el fin de semana (B8 → `skip`).
- Cada filtro lleva en `check` el chequeo con tipo que le corresponde en `niveles.yml`, y en `risk_covered`, qué
  riesgo tapa. Los umbrales tienen que ser iguales o más estrictos que los de `config/daytrade_risk.yml`. Si dos
  filtros tapan el mismo riesgo, quita uno.
- **Vetos de noticias** (`news_vetoes`): cada uno con `event`, `scope` y `fail_safe: true` (si el calendario no cubre
  la fecha, no se opera). `scope` es `full_day` (ningún setup en todo el día), `opening_setup` (no se abre el setup de
  apertura) o `window` (no se entra en una ventana alrededor del dato).
  - El FOMC exige `full_day` en las dos plataformas (F4).
  - El IPC en cripto exige como mínimo `opening_setup` (F5). Con un solo setup al día, `full_day` da lo mismo, y es
    lo que declaran C13 y C4b.
- **Subgrupo vigilado** (`news_watch`): eventos que no se vetan pero cuyo resultado se publica aparte. En US100, el IPC
  y el NFP (U5): el catálogo explica en §6.12 por qué no se vetan allí.
- **No añadas filtros para arreglar un backtest malo.** Eso es data snooping: cada umbral nuevo es un ensayo y el
  Deflated Sharpe lo cobra.
- Cuidado con F1 en cripto: en el ORB elimina justo las sesiones con edge. El validador te avisa.

## 6. Diseña las salidas: cortar pérdidas y dejar correr

| Decisión | Qué poner | Por qué |
|---|---|---|
| Stop | `exits.stop`: `ref` (S1, S2 o S9), `kind` (`range_opposite`, `atr_multiple` o `daily_catastrophe_atr`), `placement: server_side`, `order_type` (`mt5_sl`, `stop_market_reduce_only` o `stop_loss_spot`), `if_cannot_place: close_position` y `max_unprotected_s` | Constitución III: toda posición tiene stop en el broker desde la entrada. En MT5 el stop va en la propia orden (`max_unprotected_s: 0`); en futuros hay que fijar `working_type` |
| Objetivo | `take_profit_r: null` | Un objetivo de 1-5R corta la cola que paga: es basura (S6). Por debajo de 10R la plantilla lo prohíbe |
| Intradía | `time_exit: {tz: America/New_York, at: "15:55", order: market}` en US100; `"15:45"` en cripto | Salir antes baja el bruto medido (S3). Son las horas máximas de `config/daytrade_risk.yml` |
| Varios días | `trailing: {ref: S4, kind: …}` (`signal_exit`, `chandelier_atr` o `donchian_mid`) y stop S9 | El trailing solo tiene respaldo en diario. Mantener las ganadoras de M1 después del cierre de NY no aporta nada (S12) |
| Breakeven | `breakeven: {enabled: false}` | Bajó el bruto en los 4 ORB de cripto (S5) |

## 7. Fija el tamaño dentro de los límites

El tamaño lo calcula solo el código (constitución III). El motor aplica el mínimo entre el riesgo declarado, el techo
de Kelly (P4), los techos de `config/daytrade_risk.yml` y de `config/risk_limits.yml`, y el multiplicador del
kill-switch.

- `method`: `fixed_fractional` (riesgo fijo, P1) o `vol_target` (volatilidad objetivo, P2, en motores diarios).
- `per_trade_risk_pct`: 0.20 en US100 (tope de 0.25); como mucho 0.10 en cripto intradía. La plantilla no admite más
  de 0.25, y el validador aplica los techos de los dos archivos de config. `r_definition: entry_to_stop`.
- `leverage_cap`: `max_effective` ≤ 3x en MT5; ≤ 1.5x en BTC y ETH y ≤ 1x en altcoins en Binance; 1x en spot. Con
  riesgo fijo, el nocional cambia cada día (riesgo / distancia al stop), así que este techo sí actúa. `on_cap`:
  `reduce_size` (opera con menos tamaño) o `skip_trade` (no opera ese día).
- `kelly_p4` (P4, H23): edge neto medio en R, su desviación, su IC95, n, escenario de coste y fuente. El techo es
  `kelly_fraction × edge_haircut × edge / desviación²` (`config/daytrade_risk.yml`). Con el edge medio, un riesgo
  por encima del techo es un error y un techo ≤ 0 no deja operar. Con el límite inferior del IC95, el validador solo
  avisa (le pasa, por ejemplo, a C13 y a C4b). Va `null` solo con `purpose: execution_validation`.
- `joint_budget: {group: ny_open}` (P7) en todo lo que opere la apertura de NY: US100 y ETH se tratan como una sola
  apuesta, con un riesgo conjunto ≤ 0.5 %. El reparto es por prioridad a las 09:30 ET, sin prorrateo, y las órdenes
  stop pendientes cuentan como riesgo (`DE_LA_MESA_AL_MOTOR.md` §9).
- `min_size: skip_below_minimum` (P5 y F15): si la cantidad no llega al mínimo, no se opera; nunca se redondea hacia
  arriba. Con poco capital, la combinación casi no opera: C13 necesita ≈1 090 USDT de capital de referencia, y C11
  ≈616 USD con lotes de 0.01 (≈6 160 con lotes de 0.1) [CÁLCULO, `DE_LA_MESA_AL_MOTOR.md` §7].
- **El kill-switch no está en la plantilla a propósito.** −2 % en el día bloquea entradas y cancela las órdenes de
  entrada pendientes. −5 % cierra lo apalancado, los cortos y todo lo intradía, y bloquea hasta el día UTC siguiente
  (decisión del usuario del 2026-12-02). 10 % de drawdown: mitad de riesgo; 20 %: parada. Vive en el código y no se
  puede relajar desde una combinación.

## 8. Declara los costes con honestidad

- `decision_scenario`: el escenario con el que se decide.
  - MT5: `measured_spread`, el coste medido en la demo.
  - Futuros: `mixed_with_fill_model` si entras con límite post-only (la orden solo cuenta si el precio atraviesa el
    nivel; si no, no hay operación), o `taker`.
  - No existe un escenario "maker": las salidas por stop o por tiempo son siempre taker.
- `entry` y `exit`: el coste de cada lado en pb, en tres campos. `commission_bp` es la comisión; `spread_bp`, el medio
  spread que se paga al cruzar (0 en una entrada maker); `slippage_bp`, el deslizamiento más allá del medio spread.
- `round_trip_bp` es la suma de los seis campos, y el validador la comprueba: nada se cuenta dos veces ni se omite
  (H25). Ejemplo de C13: entrada maker 2 + 0 + 0 y salida taker 5 + 0 + 2, en total 9 pb.
- `funding`: `per_settlement_crossed` en perpetuos (se paga en cada liquidación que cruza la posición; lee
  `fundingIntervalHours` de cada símbolo) y `not_applicable` en el resto. Va aparte de `round_trip_bp`.
- `breakeven_round_trip_bp` y `breakeven_ci95_bp`: el coste de equilibrio y su IC95. Si el coste declarado lo iguala,
  la combinación no vale.
- `robustness`: siempre `costs_x2` (constitución I), y además lo que aplique: `taker_entry`, `delay_1_bar`,
  `stop_worst_price`, `funding_x0.5`, `funding_x2` y `drop_top_1pct`.
- **La condición de ejecución** se mide en la demo y se fija antes (H24):
  - en MT5, `costs.measured_condition`: estadístico `mean_upper_ci95` (límite superior del IC95 de la media), ventana
    de minutos, coste máximo, n mínimo de sesiones y de fills de stop, y `fallback_id`. C11: ≤ 1.5 pb entre las 09:45 y
    las 09:50 ET, con al menos 20 sesiones;
  - en Binance, `execution_condition`: límite inferior de Wilson de la tasa de llenado, latencia máxima, stop
    confirmado en el exchange y `fallback_id`. C13: ≥ 0.90 con 69 sesiones, latencia ≤ 5 s y stop en ≤ 5 s.

  La versión por defecto se preregistra primero. Si no cumple su condición, se retira, y solo entonces entra su
  alternativa (`fallback_id`), con su propio preregistro (`DE_LA_MESA_AL_MOTOR.md` §8).

## 9. Fija la retirada y el preregistro

Los dos bloques son obligatorios desde `status: preregistered`.

- `retirement` (H21): la combinación se retira (con revisión humana; no vuelve sin un preregistro nuevo) si:
  - la media neta en R de un bloque de `block_trades` operaciones seguidas queda por debajo de `block_floor_r`. Con
    `floor_method: normal_approx_p05`, el suelo es edge − 1.645 × desviación / √`block_trades`, con los insumos de
    `kelly_p4`. C11: bloques de 50 operaciones y suelo de −0.234 R;
  - su pérdida desde el máximo llega a `max_drawdown_capital_pct` del capital (5 % en C11 y C13);
  - salta un disparador de ejecución (`execution_triggers`).

  Un problema de ejecución que se puede corregir solo la suspende; dos suspensiones en 6 meses la retiran
  (`DE_LA_MESA_AL_MOTOR.md` §6).
- `preregistration`:
  - `trials_log: data/trials/daytrade` en intradía, y `trials_n`, el N del log al preregistrar (hoy 259; es el N del
    Deflated Sharpe). El validador avisa si el log ha crecido;
  - `counts_as_trials`: los ensayos que añade, uno por versión e instrumento nuevos (0 si la configuración ya está en
    el log; al menos 1 en un diseño `NEW`);
  - `primary_metric`, con el mismo escenario de coste que `costs.decision_scenario`;
  - `gate: docs/daytrade/catalogo/GATE_INTRADIA.md` en intradía (el del PLAN §5.6 en diario);
  - `out_of_sample`: `starts: after_preregistration_commit`. La muestra que decide son los datos **posteriores** al
    commit de preregistro. Las muestras bloqueadas de `HOLDOUT_LOCK.md` solo confirman o vetan, y se abren una sola
    vez;
  - `data` y `decision_rule`, en prosa.

## 10. Valida

```bash
python3 docs/daytrade/catalogo/validar_combinaciones.py                    # las seis plantillas de ejemplos/
python3 docs/daytrade/catalogo/validar_combinaciones.py ejemplos/mi_combinacion.yaml
python3 -m pytest tests/daytrade -q                                        # si tocas niveles.yml o el validador
```

- **✖ error:** la combinación no se puede preregistrar. Por ejemplo, si:
  - usa una pieza basura o no comprobable, o un contexto de otro mercado;
  - usa un detector que no es de la pieza, o un evento sin calendario;
  - mide el gap de US100 sin la definición de H15;
  - le falta un filtro obligatorio, el veto de FOMC o, en cripto, el de fin de semana;
  - pone un objetivo fijo, supera un techo de riesgo o el techo P4 con el edge medio;
  - declara un coste por debajo del piso, o un `round_trip_bp` que no es la suma de los lados;
  - el `id` no coincide con el nombre del archivo.
- **⚠ aviso:** se puede preregistrar, pero sabiendo el porqué. Por ejemplo: una pieza débil, varios instrumentos
  (= varios ensayos), el techo P4 negativo en el límite inferior del IC95, un coste sin slippage (cota optimista),
  `config/daytrade_risk.yml` sin confirmar por el usuario, o que el motor de la spec 006 aún no existe.

## 11. Qué piezas combinan bien

| Combina bien | No combina |
|---|---|
| D2 (gap) + E1 en US100 | D2 en cripto: allí el gap empeora el ORB |
| D7 (apertura de NY) + E4 o E3 de dirección en ETH | E3 de ruptura con entrada maker: se llena en las rupturas que fallan |
| P1 (riesgo fijo) + P3 (techo de apalancamiento) + P4 (Kelly) | P1 solo: el nocional llega a 8-10x los días de rango estrecho |
| S2 (stop en el rango) + S3 (salida por tiempo) en intradía | S4 (trailing) en intradía: no está probado. Mantener las ganadoras de la noche (S12) no aporta nada |
| E5 (T3) + P2 (volatilidad objetivo) + S9 (catástrofe) en diario | E5 en spot como apuesta de edge: no supera a BTC con volatilidad objetivo |
| Vetos de calendario (F4, F5) en cualquier intradía | Vetos sin fallo seguro: si el calendario caduca, no se opera |
| C13 **o** C4b (mismo fenómeno) | C13 **y** C4b a la vez: son dos ensayos sobre la misma apuesta |
| C11 **o** C2 **o** C12 | Las tres a la vez sin contar tres ensayos |
| C11 y la noise area (E11), si algún día se preregistra, dentro del mismo presupuesto P7 | Contarlas como dos apuestas independientes: su resultado diario se correlaciona (Spearman 0.32 [0.25; 0.38]) |
| Tipos de día con detector y fechas en `config/calendars/` | U11-U14 y B12 (sin detector), o eventos sin calendario (datos de las 10:00, discursos de la Fed, resultados) |

## 12. Errores típicos

1. **Llevar un contexto de un mercado a otro** sin probarlo (el gap de acciones en cripto).
2. **Definir el tipo de día mirando el resultado** y no marcarlo como *post hoc*.
3. **Probar varias versiones y quedarse con la mejor** sin contarlas todas como ensayos.
4. **Poner un objetivo fijo o un breakeven "por si acaso".** Los dos bajan el bruto medido.
5. **Elegir la versión por su P&L** en vez de por un dato de ejecución fijado antes (coste, tasa de llenado).
6. **Creer que la demo valida el edge.** Tras 4 semanas, t ≈ 0.2-0.5; con 1 año de datos nuevos, la probabilidad de
   llegar a t ≥ 2 es del 15-16 %. La demo valida la ejecución.
7. **Suponer entradas maker sin modelo de llenado.** Las órdenes que no se llenan suelen ser las mejores.
8. **Olvidar el apalancamiento implícito** del riesgo fijo con stops estrechos.
9. **Añadir filtros hasta que el backtest salga bien.** Cada filtro es un ensayo.
10. **Hacer day trading en spot**, o suponer 3 cobros de funding al día sin leer `fundingIntervalHours`.
11. **Tomar los niveles del CFD de Yahoo** en vez de los del broker.
12. **Usar cifras del borrador 0.1 o de `RESUMEN_INVESTIGACION.md`**, que está superado. Usa las de la v0.3 y
    `VERIFICACION.md`.
13. **Medir el gap de US100 con velas D1 del CFD**, que son de 24 h: el umbral de 0.25 ATR cambia de significado.
14. **Creer que la plantilla ya se ejecuta.** Hoy es un preregistro; el motor es la spec 006.

## 13. Qué pasa después

| Paso | Quién | Qué ocurre | Cuándo termina |
|---|---|---|---|
| 1. **Diseño** | Tú | Llenas la plantilla (`status: draft`) y la validas | El validador no da errores |
| 2. **Revisión de 5 perspectivas** | Revisores independientes | Intentan refutar la plantilla y sus límites (constitución VII) | Sin objeciones abiertas |
| 3. **Preregistro** | Tú, con el agente | Se completan `preregistration` y `retirement`, `status: preregistered`, y se commitea **antes** de mirar datos nuevos. El commit fija la fecha desde la que cuentan los datos hacia delante; no hace falta esperar al motor ni a la demo. Ubicación propuesta: `docs/daytrade/preregistro/` [OPINIÓN] | Commit hecho |
| 4. **Motor y demo** | El sistema (specs 011, 005, 006 y 012), con tu supervisión | Una semana en sombra y al menos 4 semanas con órdenes en la demo, con los límites duros. Se miden el coste, el llenado, la latencia, el stop en el broker tras cada fill, la reconciliación y el kill-switch. El P&L **no** cuenta. Los criterios están cerrados en `DE_LA_MESA_AL_MOTOR.md` §5 | Sin incidencias graves de la lista cerrada (`status: demo`) |
| 5. **Condición de ejecución** | El sistema | La demo dice si la versión por defecto se puede ejecutar (§8). Si no, se retira y su alternativa necesita su propio preregistro | n mínimo alcanzado |
| 6. **100 USD reales** (opcional) | Tú decides | Solo en Binance (MT5 es solo demo), sin apalancamiento y solo para validar la ejecución. Nunca cuenta como evidencia | Ejecución validada |
| 7. **Gate intradía** | El sistema | Dos miradas (O'Brien-Fleming) con los datos posteriores al preregistro y el coste medido ×1 y ×2 (`GATE_INTRADIA.md`). "Ninguna pasa" es un resultado válido, y el gate no se relaja después | Nivel A, B o C (`status: gate_a`, `gate_b` o `gate_c`) |
| 8. **Dinero real escalado** | Tú decides | Con nivel A tras la demo. Con nivel B, solo tras ≥ 3 meses de demo prolongada y si aceptas que el nivel B lleve a dinero real. El modo real exige confirmación por variable de entorno | — |

No hay "porcentaje de decisión": las cifras antiguas se perdieron y no estaban calibradas. Si se reconstruye, solo se
llamará probabilidad si está calibrado fuera de muestra (constitución VIII).

**Tiempos realistas** [CÁLCULO, `GATE_INTRADIA.md` §7 y `results/rentabilidad_y_potencia.md` §6]. Si C13 se
preregistra hoy, su primera mirada llega hacia 2030-12 si se prueba sola (K = 1) y hacia 2031-10 si se prueba junto
con C11 (K = 2). El nivel A (DSR ≥ 0.95 con N = 259) queda fuera del alcance de los edges medidos: el único camino es
el nivel B. Por eso el edge se juzga con datos preregistrados hacia delante, y la demo solo comprueba que el bot
ejecuta lo que dice.

## 14. Lista de comprobación final

- [ ] Parte de una plantilla de `ejemplos/` y el `id` coincide con el archivo.
- [ ] La hipótesis nombra al perdedor, da la cifra verificada con su IC95 y una refutación numérica.
- [ ] Todas las piezas son ✅, o ⚠️ asumidas y escritas en `counter_arguments`.
- [ ] Cada tipo de día usa un detector de su pieza, se conoce antes de decidir, y los vetos van primero. En US100, el
      gap usa la definición de H15.
- [ ] Cada filtro tapa un riesgo distinto, con umbrales iguales o más estrictos que los de la config.
- [ ] Stop en el servidor, sin objetivo, con salida por tiempo o trailing, sin breakeven.
- [ ] Riesgo dentro de los techos (P4 incluido) y grupo `ny_open` si opera la apertura de NY.
- [ ] Costes por lado, con `round_trip_bp` igual a su suma, sin bajar de los pisos y con `costs_x2`.
- [ ] Condición de ejecución, `retirement` y `preregistration` completos, con `trials_n` igual al N del log.
- [ ] `validar_combinaciones.py` no da errores.
- [ ] Sabes cuántos ensayos añade y cuál es la única versión que vas a preregistrar.
