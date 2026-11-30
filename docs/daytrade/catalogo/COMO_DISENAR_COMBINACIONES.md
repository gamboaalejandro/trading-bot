# Cómo diseñar una combinación

Guía paso a paso para llenar la plantilla `combination.schema.json`. Lo que diseñes aquí es lo que el motor ejecutará
en automático, con los límites duros del código por encima. Antes de empezar, lee la **Mesa de trabajo** del
catálogo (`docs/daytrade/CATALOGO_ESTRATEGIAS.md`): tiene todas las piezas utilizables en una página.

## 0. Qué es una combinación

Una combinación es una frase con cinco huecos:

> "En los días **[tipo de día]**, entro con **[setup]**, salvo que **[filtros]**. Arriesgo **[tamaño]** y salgo con
> **[salidas]**."

y un **argumento** que explica por qué debería ganar dinero después de costes. En la plantilla:

| Hueco | Campo | Piezas del catálogo |
|---|---|---|
| Tipo de día | `day_types` | U1-U10 (US100), B1-B11 (Binance), R0-R1 (motor diario) |
| Setup | `setup` | E1-E10 |
| Filtros | `filters` y `news_vetoes` | F1-F16, N1-N3 |
| Tamaño | `risk` | P1-P7 |
| Salidas | `exits` | S1-S11 |
| Argumento | `hypothesis` y `costs` | Fichas de §4 y `VERIFICACION.md` |

Parte siempre de una de las seis plantillas de `catalogo/ejemplos/`: es más rápido y evita errores de formato.

## 1. Elige la plataforma por el coste

El coste se mira antes que la señal. Si el coste en R se come el bruto, la combinación no existe.

| Plataforma | Coste de ida y vuelta | Qué se puede hacer |
|---|---|---|
| MT5, CFD US100 (demo) | 0.35-0.64 pb, cota optimista: hay que medirlo en la demo | Setups de apertura con gap (E1) |
| Binance futuros USDT-M | 9 pb (entrada maker, salida taker) o 14 pb (todo taker) | Setups de la apertura de NY en ETH (E4, E3 de dirección) |
| Binance spot | 19-24 pb, y sin cortos | Solo motores diarios (E5). El day trading en spot es basura |

Un número útil es el **coste de equilibrio**, el coste con el que el neto se queda en 0. El ORB-15 de US100 aguanta
≈5.8 pb; el ORB-5, solo ≈2 pb. Si el coste medido se acerca al de equilibrio, la combinación no vale.

## 2. Elige un setup con evidencia propia en esa plataforma

- Empieza por los ✅: **E1** en US100 y **E4** (M1 de ETH) en futuros.
- Los ⚠️ (E2, E3, E5, E6, E8, E9) solo como hipótesis aparte, sabiendo que su evidencia es débil.
- Los 🗑️ y 🔒 no se usan. El validador los rechaza.
- **Un setup por combinación.** Si dudas entre dos versiones (por ejemplo, ORB-15 o ORB-5), cada una es un ensayo
  aparte. Decide antes con datos de ejecución, no con el resultado.
- **El contexto no viaja entre mercados.** El filtro de gap funciona en US100 y al revés en cripto. Un tipo de día U
  en Binance, o B en MT5, es un error.

## 3. Escribe la hipótesis (el argumento es obligatorio)

La plantilla exige seis campos. Escríbelos antes de mirar ningún resultado nuevo.

| Campo | Qué poner | Ejemplo bueno | Ejemplo malo |
|---|---|---|---|
| `claim` | Qué edge esperas, medible: setup, mercado, días y magnitud | "En días con \|gap\| ≥ 0.25 ATR, la ruptura del rango de 09:30-09:45 del US100 deja un neto positivo con el coste del broker" | "El ORB funciona" |
| `mechanism` | Por qué existiría: quién pierde el dinero que ganas, o qué fricción lo crea | "El gap es información nocturna que la subasta incorpora de golpe; quien llega tarde empuja en la misma dirección" | "Porque el precio tiene momentum" |
| `evidence` | Piezas del catálogo con su nivel **real** y la cifra | `D2 · candidate · CFD +0.153 R (t 3.37)` | Declarar `candidate` una pieza ⚠️ (el validador lo rechaza) |
| `why_this_platform` | Coste en R y evidencia en ese mercado | "El coste en R de US100 es 4-27 veces menor que el de BTC" | "Porque es donde tengo cuenta" |
| `refuted_if` | El resultado que te haría abandonarla, fijado ya | "Neto ≤ 0 o IC95 que incluye el 0 con t < 2 fuera de muestra" | "Si no me convence" |
| `counter_arguments` | Las debilidades de la ficha, copiadas tal cual | "Los datos del CFD terminan en 2023-09" | Dejarlo vacío |

**Cómo argumentar bien:**
1. **Nombra al perdedor.** Todo edge es dinero que alguien deja: el que llega tarde a una noticia, el que paga por
   liquidez, el que cubre una posición. Si no sabes quién es, probablemente el edge es ruido.
2. **Cuantifica con la cifra verificada**, no con la del borrador. Están en las fichas de §4 y en `VERIFICACION.md`.
3. **Incluye el coste en el argumento.** "Gana +0.15 R bruto" no basta; "gana +0.15 R y el coste es 0.015 R" sí.
4. **Escribe la refutación como un número.** Si no puedes decir qué resultado la mataría, no es una hipótesis.

## 4. Define los tipos de día ex ante

- Cada regla usa solo información conocida **antes** de la decisión: el cierre de D−1, el calendario, la apertura
  (para el gap) o el cierre de una vela intradía. Indícalo en `known_at` y lista los datos en `inputs`.
- **El orden importa:** la primera regla que se cumple decide. Pon los vetos primero (festivo, FOMC, IPC, fin de
  semana) y al final la regla que dice `trade`.
- `action` puede ser `trade`, `skip` o `half_risk`. Usa `half_risk` solo con piezas ⚠️ que quieras probar como
  reductor (D5, por ejemplo), y cuenta que es un parámetro más.
- **Nunca reclasifiques un día por su resultado.** Si una etiqueta salió de mirar resultados, márcala `post_hoc:
  true`: necesitará datos nuevos y su propio preregistro.
- Un tipo de día que no está en el catálogo se escribe `NEW_<NOMBRE>` y cuenta como ensayo.

## 5. Añade solo los filtros que tapan un riesgo distinto

- **Obligatorios** (los exige la plantilla): F3 calendario, F14 datos, F15 mínimos y F16 kill-switch. En intradía,
  además, el veto de FOMC de día completo en `news_vetoes`; en futuros, el fin de semana (B8 → `skip`).
- Por cada filtro, escribe en `risk_covered` qué riesgo tapa. Si dos filtros tapan el mismo, quita uno.
- **No añadas filtros para arreglar un backtest malo.** Eso es data snooping: cada umbral nuevo es un ensayo y el
  Deflated Sharpe lo cobra.
- Cuidado con F1 en cripto: en el ORB elimina justo las sesiones con edge. El validador te avisa.

## 6. Diseña las salidas: cortar pérdidas y dejar correr

| Decisión | Qué poner | Por qué |
|---|---|---|
| Stop | `placement: server_side` y `if_cannot_place: close_position` (fijos en la plantilla) | Constitución III: toda posición tiene stop en el broker desde la entrada |
| Objetivo | `take_profit_r: null` | Un objetivo de 1-5R corta la cola que paga: es basura (S6). Por debajo de 10R la plantilla lo prohíbe |
| Intradía | `time_exit`: 15:55 ET en US100; 15:45 ET en cripto | Salir antes baja el bruto medido |
| Varios días | `trailing` (S4) y stop de catástrofe (S9) | El trailing solo tiene respaldo en diario |
| Breakeven | `enabled: false` | Bajó el bruto en los 4 ORB de cripto (S5) |

## 7. Fija el riesgo dentro de los límites

- `per_trade_pct`: 0.20 % en US100; ≤ 0.10 % en cripto intradía, porque Kelly como techo (P4) da 0.05-0.26 % según
  el setup. La plantilla no admite más de 0.25 %, y el validador aplica los techos de `config/risk_limits.yml`.
- `max_effective_leverage`: ≤ 3x en MT5; ≤ 1.5x en BTC/ETH y ≤ 1x en altcoins en Binance; 1x en spot. Con riesgo fijo
  el nocional cambia cada día (riesgo / distancia al stop), así que este techo sí actúa.
- `on_leverage_cap`: `reduce_size` (opera con menos tamaño) o `skip_trade` (no opera ese día).
- `joint_budget_group: ny_open` en todo lo que opere la apertura de NY: US100 y ETH se tratan como una sola apuesta,
  con ≤ 0.5 % de riesgo conjunto (P7).
- **El kill-switch no está en la plantilla a propósito:** −2 %/−5 % diario y 10 %/20 % de drawdown viven en el código y
  no se pueden relajar desde una combinación.

## 8. Declara los costes con honestidad

- `decision_scenario`: el escenario con el que se decide.
  - MT5: `measured_spread`, el coste medido en la demo.
  - Futuros: `mixed_with_fill_model` si entras con límite post-only (la orden solo cuenta si el precio atraviesa el
    nivel; si no, no hay operación) o `taker`.
  - No existe un escenario "maker": las salidas por stop o por tiempo son siempre taker.
- `robustness`: siempre `costs_x2` (constitución I), y además lo que aplique: `taker_entry`, `delay_1_bar`,
  `stop_worst_price`, `funding_x2`, `drop_top_1pct`.
- `condition`: la condición de ejecución que tiene que cumplirse para preregistrarla. Por ejemplo, "coste medido ≤
  0.64 pb a las 09:35".

## 9. Valida

```bash
python docs/daytrade/catalogo/validar_combinaciones.py docs/daytrade/catalogo/ejemplos/mi_combinacion.yaml
```

- **✖ error:** la combinación no se puede preregistrar. Por ejemplo: usa basura, una pieza no comprobable, un contexto
  de otro mercado, un objetivo < 10R, falta el veto de FOMC o supera un techo de riesgo.
- **⚠ aviso:** se puede preregistrar, pero sabiendo el porqué. Por ejemplo: pieza débil, varios instrumentos (= varios
  ensayos), riesgo por encima de 0.10 % en cripto.
- El `id` tiene que coincidir con el nombre del archivo.

## 10. Qué piezas combinan bien

| Combina bien | No combina |
|---|---|
| D2 (gap) + E1 en US100 | D2 en cripto: allí el gap empeora el ORB |
| D7 (apertura de NY) + E4 o E3 de dirección en ETH | E3 de ruptura con entrada maker: se llena en las rupturas que fallan |
| P1 (riesgo fijo) + P3 (techo de apalancamiento) + P4 (Kelly) | P1 solo: el nocional llega a 8-10x los días de rango estrecho |
| S2 (stop en el rango) + S3 (salida por tiempo) en intradía | S4 (trailing) en intradía: no está probado |
| E5 (T3) + P2 (volatilidad objetivo) + S9 (catástrofe) en diario | E5 en spot como apuesta de edge: no supera a BTC con volatilidad objetivo |
| Vetos de calendario (F4, F5) en cualquier intradía | Vetos sin fallo seguro: si el calendario caduca, no se opera |
| C13 **o** C4b (mismo fenómeno) | C13 **y** C4b a la vez: son dos ensayos sobre la misma apuesta |
| C11 **o** C2 **o** C12 | Las tres a la vez sin contar tres ensayos |

## 11. Errores típicos

1. **Llevar un contexto de un mercado a otro** sin probarlo (el gap de acciones en cripto).
2. **Definir el tipo de día mirando el resultado** y no marcarlo como *post hoc*.
3. **Probar varias versiones y quedarse con la mejor** sin contarlas todas como ensayos.
4. **Poner un objetivo fijo o un breakeven "por si acaso".** Los dos bajan el bruto medido.
5. **Elegir la versión por su P&L** en vez de por un dato de ejecución fijado antes (coste, tasa de llenado).
6. **Creer que la demo valida el edge.** Tras 4 semanas, t ≈ 0.2-0.5: la demo valida la ejecución.
7. **Suponer entradas maker sin modelo de llenado.** Las órdenes que no se llenan suelen ser las mejores.
8. **Olvidar el apalancamiento implícito** del riesgo fijo con stops estrechos.
9. **Añadir filtros hasta que el backtest salga bien.** Cada filtro es un ensayo.
10. **Hacer day trading en spot**, o suponer 3 cobros de funding al día sin leer `fundingIntervalHours`.
11. **Tomar los niveles del CFD de Yahoo** en vez de los del broker.
12. **Usar cifras del borrador 0.1.** Usa las de la v0.2 y `VERIFICACION.md`.

## 12. Qué pasa después

| Paso | Quién | Qué ocurre | Cuándo termina |
|---|---|---|---|
| 1. **Diseño** | Tú | Llenas la plantilla (`status: draft`) y la validas | El validador no da errores |
| 2. **Preregistro** | Tú, con el agente | Se completa el bloque `preregistration` (ensayos previos, métrica, regla de decisión, datos, tramo fuera de muestra), `status: preregistered`, y se commitea **antes** de mirar datos nuevos. Ubicación propuesta: `docs/daytrade/preregistro/` | Commit hecho |
| 3. **Backtest walk-forward** | El sistema | Simula con velas cerradas, entrada en la vela siguiente, stops al peor precio, modelo de llenado, funding y costes ×1 y ×2. Calcula IC95, Holm o DSR con el N del log, placebos, subperiodos y benchmarks nulos (B&H, B&H con volatilidad igualada, entradas aleatorias) | Informe reproducible con commit de código y hash de datos |
| 4. **Porcentaje de decisión** | El sistema | Hoy **no existe**: las cifras antiguas se perdieron y no estaban calibradas. Cuando se reconstruya, solo se llamará probabilidad si está calibrado fuera de muestra (constitución VIII); si no, puntuación | — |
| 5. **Gate** | El sistema | Nivel A, B o C según el PLAN §5.6 y la constitución. "Ninguna pasa" es un resultado válido, y el gate no se relaja después | Nivel asignado (`status: gate_a`, `gate_b` o `gate_c`) |
| 6. **Demo automática** | El sistema, con tu supervisión | Al menos 4 semanas en Binance Demo Trading o en la demo de MT5, en automático y con los límites duros. Se mide el coste real, la tasa de llenado, la latencia, el stop en el broker tras cada fill, la reconciliación y el kill-switch. El P&L **no** cuenta | 4 semanas sin incidencias y fills dentro de 2σ del modelo (`status: demo`) |
| 7. **100 USD reales** (opcional) | Tú decides | Solo para validar la ejecución, sin apalancamiento, hasta 100 USD por mercado. Nunca cuenta como evidencia | Ejecución validada |
| 8. **Dinero real escalado** | Tú decides | Solo con nivel A tras la demo, o con nivel B más ≥ 3 meses de paper con tracking error ≤ 2σ (PLAN). El modo real exige confirmación por variable de entorno | — |

**Tiempos realistas.** Incluso la mejor combinación (C11) necesita unas 980 operaciones para t = 3 en bruto, ≈8 años
de historia. Por eso el edge se juzga con datos históricos preregistrados y la demo solo comprueba que el bot ejecuta
lo que dice.

## 13. Lista de comprobación final

- [ ] Parte de una plantilla de `ejemplos/` y el `id` coincide con el archivo.
- [ ] La hipótesis nombra al perdedor, da la cifra verificada y una refutación numérica.
- [ ] Todas las piezas son ✅, o ⚠️ asumidas y escritas en `counter_arguments`.
- [ ] Los tipos de día se conocen antes de decidir y los vetos van primero.
- [ ] Cada filtro tapa un riesgo distinto.
- [ ] Stop en el servidor, sin objetivo, con salida por tiempo o trailing, sin breakeven.
- [ ] Riesgo dentro de los techos y grupo de presupuesto conjunto si opera la apertura de NY.
- [ ] El escenario de coste es el que de verdad se ejecutará, con `costs_x2`.
- [ ] `validar_combinaciones.py` no da errores.
- [ ] Sabes cuántos ensayos añade y cuál es la única versión que vas a preregistrar.
