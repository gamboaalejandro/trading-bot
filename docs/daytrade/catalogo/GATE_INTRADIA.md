# Gate intradía preregistrado

**Versión 1.1, 2026-12-02.** Agente: diseno-ejecutable. Rama `feature/catalogo-estrategias`. Cierra el hueco **H05** de
`docs/daytrade/catalogo/CRITICA_v02.md`. La 1.1 solo aclara la 1.0 (plazos de C2, C12 y C4b; coste ×1 sin muestra
suficiente; K cuando entra una sustituta) y llega antes de cualquier preregistro: ninguna combinación se juzgó con la
1.0.

> **Qué es.** La regla, fijada antes de ver ningún dato nuevo, que decide si una combinación intradía (C11, C2, C12,
> C13, C4b o una nueva) puede pasar de la demo a dinero real. Sustituye, solo para el intradía, al gate del PLAN §5.6
> que copia el catálogo en §7.5. **Este documento no recomienda operar nada.** Hoy todas las combinaciones están en
> nivel C.

**Etiquetas.** [EVIDENCIA]: dato con fuente. [CÁLCULO]: sale de un script del repo. [OPINIÓN]: juicio razonado.
[VERIFICAR]: no confirmado. Todas las cifras [CÁLCULO] de este documento salen de
`python3 tests/daytrade/aritmetica_daytrade.py` (solo aritmética sobre ensayos ya registrados; no lee datos de mercado)
y `tests/daytrade/test_aritmetica_daytrade.py` comprueba que coinciden con lo que aquí se cita.

---

## 0. Resumen

1. **Hace falta un gate propio.** El del PLAN está pensado para motores diarios de cripto: pide celdas de régimen de
   BTC, subperiodos de cripto y un spot 2017-2020 congelado que no existe ni en US100 ni en los perpetuos de 15 min, y
   su PBO no se puede calcular con una sola especificación (§2).
2. **La muestra que decide es la de datos posteriores al commit de preregistro.** La historia sirve para el
   walk-forward y el PBO; las muestras intactas bloqueadas solo pueden confirmar o vetar (§5).
3. **Dos miradas, no una.** La prueba principal mira los datos dos veces, a mitad de muestra y al final, con los
   umbrales de O'Brien-Fleming: z ≥ 2.797 y z ≥ 1.977, con un error total del 2.5 % en una cola (equivale al 5 % en
   dos colas) [CÁLCULO]. Si hay K combinaciones a la vez en prueba, cada una usa 2.5 %/K (§6.3).
4. **Tiempos, si el edge real es el histórico** [CÁLCULO, §7]: C11 llega a su primera mirada tras ≈542 operaciones
   (≈4.3 años) y a la final tras ≈1 084 (≈8.6 años); C13, tras ≈923 y ≈1 846 sesiones (≈4.0 y ≈8.1 años). Si las dos
   se prueban a la vez (K = 2), las primeras miradas llegan a los ≈5.2 y ≈4.9 años. C2, C12 y C4b necesitan de 8 a
   23 años para la primera mirada y de 17 a 45 para la final. **Con dinero real basado en el edge, no antes de
   ~2031**, y más tarde si el edge real es menor que el histórico (lo normal: sesgo del ganador).
5. **El DSR con el N del log deja el nivel A fuera de alcance.** Con N = 259 ensayos, el Sharpe mínimo que exige el
   DSR es 0.24 por operación o sesión (0.16 con la varianza nula). C11 tiene 0.085 y C13, 0.065: no llegan a
   DSR ≥ 0.95 en ningún plazo [CÁLCULO, §6.4]. Como en el PLAN, el único camino posible es el nivel B: prueba hacia
   delante significativa, demo prolongada y después dinero real.
6. **¿Hay que enmendar la constitución?** No. Basta con la spec del log y del gate intradía (§3). Lo que sí decide el
   usuario: si el nivel B, igual que en el PLAN, puede llevar a dinero real o no (§3.2).

---

## 1. Términos

- **Sesión**: un día de mercado de NYSE (calendario `config/calendars/xnys_sessions.csv`).
- **Operación**: una entrada y su salida. C11 opera solo en días con gap (≈49 % de las sesiones); C13 casi todos los
  días hábiles completos sin eventos.
- **Preregistro**: la plantilla de la combinación (`combination.schema.json`, `status: preregistered`) subida a git
  **antes** de mirar datos nuevos. La fecha de ese commit separa lo visto de lo no visto.
- **Fuera de muestra (OOS) hacia delante**: los datos posteriores al commit de preregistro. Nadie los ha visto cuando
  se fijan las reglas.
- **Muestra intacta**: datos que nadie ha mirado con ninguna estrategia, bloqueados por `HOLDOUT_LOCK.md` (spot de
  ETH y BTC de 15 min de 2017-2020; perpetuos desde el 2026-09-11; velas del broker de MT5 si se exportan y se
  bloquean).
- **Walk-forward (WF)**: avanzar por bloques de tiempo; en cada bloque se elige con el pasado y se mide en el bloque
  siguiente.
- **z**: media dividida por su error estándar, con el error estándar del bootstrap por sesión.
- **IC95**: intervalo de confianza del 95 %. Bootstrap por sesión (se remuestrean sesiones completas) o Wilson en
  proporciones. Si incluye el 0, el efecto no está demostrado.
- **DSR** (Deflated Sharpe Ratio): probabilidad de que el Sharpe sea real después de descontar cuántas cosas se
  probaron (N, el número de ensayos del log) y la forma de la distribución.
- **PBO** (probabilidad de sobreajuste) por **CSCV**: se parte la historia en 16 bloques, se combinan de todas las
  formas posibles en mitades "de elección" y "de prueba", y se mide con qué frecuencia la variante elegida en una mitad
  queda por debajo de la mediana en la otra. 0.5 es puro azar.
- **Benchmark nulo**: lo que haría una regla sin información (dirección al azar, otra hora del día). La combinación
  tiene que ganarle.
- **Nivel A, B, C**: el resultado del gate (§8). Igual que en el PLAN: A aceptada, B candidata a demo prolongada, C
  rechazada.

---

## 2. Por qué no vale el gate del PLAN tal cual

[EVIDENCIA: `docs/research/PLAN.md` §5.6 y `apps/research/validation/gate.py`; CRITICA_v02.md, H05]

| Pieza del PLAN §5.6 | Problema en intradía | Cómo lo resuelve este gate |
|---|---|---|
| PBO de la familia | Una combinación preregistrada es una sola especificación: no hay familia que comparar | PBO por CSCV sobre la **familia de variantes registradas en el log** que compiten por la misma decisión (§6.5) |
| A_k (adaptabilidad por celdas de régimen de BTC) | Las celdas son de cripto diario; no existen para US100 ni para una sesión de NY | No se usa. Su papel (que no gane solo en un régimen) lo cubren los subperiodos por instrumento (§6.7) |
| Subperiodos 2022, 2023-24 y 2025-26 | Son de cripto diario | Subperiodos propios de cada instrumento (§6.7) |
| Spot 2017-2020 congelado | No existe en US100; en cripto, los perpetuos de 15 min empiezan en 2020-09 | Muestras intactas de `HOLDOUT_LOCK.md`, solo como confirmación o veto (§5.3) |
| Comparación con comprar y mantener BTC | Una combinación intradía está plana por la noche y puede ir corta | Benchmarks nulos intradía: dirección al azar, hora placebo y "largo en la misma ventana" (§6.6) |
| Holdout de 6 meses de futuros | La investigación intradía ya usó esos meses (`HOLDOUT_LOCK.md`) | Muestra hacia delante posterior al preregistro (§5.2) |

---

## 3. Relación con la constitución

### 3.1 Cada elemento del principio I

| Principio I pide | Este gate |
|---|---|
| Gate preregistrado | Este documento (versión 1.1) y la plantilla con `status: preregistered`, ambos en git antes de ver datos nuevos. El gate no cambia después: una versión nueva solo vale para combinaciones preregistradas después de ella |
| Validación walk-forward fuera de muestra | WF por bloques de sesiones con selección dentro de la familia (§6.1) y, sobre todo, la muestra hacia delante (§5.2) |
| Costes reales ×1 y ×2 (comisión, spread, slippage, funding) | Coste ×1 = el medido en la demo; ×2 = el doble (§6.2) |
| DSR con el número total de ensayos del log | DSR con el N de `data/trials/daytrade/*.jsonl` al evaluar, publicado siempre; obligatorio ≥ 0.95 para el nivel A (§6.4) |
| PBO | CSCV sobre la familia registrada (§6.5) |
| Benchmarks nulos (comprar y mantener, entradas aleatorias) | Dirección al azar, hora placebo y largo en la misma ventana (§6.6) |
| "Ninguna pasa" es válido; el gate no se relaja | Sí. Si nada llega a A o B, se queda en C0 (no operar) |
| 4 semanas de demo antes del dinero real | Sí, y con los criterios cerrados de `DE_LA_MESA_AL_MOTOR.md` §5 |

### 3.2 ¿Hace falta enmendar la constitución?

**No. Basta con la spec** [OPINIÓN, argumentada]:
- Este gate contiene todos los elementos que enumera el principio I (tabla de arriba).
- Copia la estructura de dos niveles del PLAN §5.6, que es la que ya aplica el proyecto al motor diario: el nivel A
  exige DSR ≥ 0.95; el nivel B no lo exige, pero lo calcula y lo publica, y solo lleva a dinero real tras una demo
  prolongada.
- El principio III ya prevé "su equivalente de day trading" de `config/risk_limits.yml`: es `config/daytrade_risk.yml`.
- La forma correcta de adoptarlo es la spec del log y del gate intradía (`DE_LA_MESA_AL_MOTOR.md` §1), que pasa
  `/speckit-analyze` sin hallazgos CRITICAL. No hace falta tocar la constitución.

**Lo que sí decide el usuario.** Con N = 259, el nivel A no está al alcance de ningún edge del tamaño medido (§6.4).
El único camino a dinero real es el B, igual que en el PLAN. Hay dos lecturas posibles, y las dos caben en la
constitución:
1. **Como en el PLAN (lo que este gate aplica por defecto):** B → demo prolongada (≥ 3 meses con los criterios de
   ejecución) → dinero real escalado desde poco.
2. **Más estricta:** solo el nivel A lleva a dinero real. Con los edges de hoy, eso equivale a no operar nunca el
   intradía con dinero salvo la excepción de 100 USD para validar la ejecución.

Elegir la 2 es endurecer, no relajar: no necesita enmienda, solo una fila en `DECISIONES_USUARIO.md`. Si el usuario
quiere dejarlo escrito en la constitución, sería un cambio PATCH (aclaración), no MINOR.

---

## 4. Qué se fija antes de ver datos nuevos

Todo va en la plantilla preregistrada (esquema v2) y en un solo commit:
- las reglas con tipo: tipos de día, setup, filtros, salidas, tamaño y costes (sin prosa que el motor tenga que
  interpretar);
- la versión: primero la por defecto (C11 o C13); una sustituta (C2 o C12; C4b) solo con la regla de
  `DE_LA_MESA_AL_MOTOR.md` §8, que solo lee datos de ejecución, y con su propio preregistro;
- la métrica principal (`preregistration.primary_metric`): neto medio por operación o por sesión, en R o en pb, con
  el escenario de coste de decisión;
- `trials_n`: el N del log en el momento del commit;
- la familia del PBO: la lista de ensayos del log (sus `id`) que compiten por la misma decisión (§6.5);
- la muestra hacia delante (`out_of_sample.forward_source`) y las muestras intactas que se abrirán como confirmación;
- K, el número de combinaciones en prueba hacia delante al mismo tiempo (§6.3), y el n de cada mirada (§7);
- la versión de este gate (hoy, 1.1).

Ninguna de estas cosas cambia después. Cambiar una regla es una variante nueva: un ensayo más y un preregistro nuevo.

---

## 5. Muestras

### 5.1 Historia (ya vista)

Sirve para el WF (§6.1), el PBO (§6.5), los subperiodos (§6.7) y los insumos de Kelly. **No decide**: en ella se
descubrieron las combinaciones.

| Instrumento | Datos | Rango |
|---|---|---|
| US100 | CFD de Dukascopy de 15 min (las velas del broker de la demo, cuando se exporten) | 2013-09 a 2023-09 |
| ETH (perpetuo) | 15 min de `/home/user/harness/data/futures` | 2020-09 a 2026-09-09 |

### 5.2 Hacia delante (decide)

- **Qué es:** las sesiones posteriores al commit de preregistro.
- **De dónde sale:** US100, velas M1 del broker exportadas de la demo de MT5 (`copy_rates_range`). ETH, velas de
  15 min y funding de data.binance.vision, contrastados con su `.CHECKSUM`.
- **Cómo se guarda:** cada descarga se anota con su URL o su origen y su sha256, y queda bloqueada con la regla de
  `HOLDOUT_LOCK.md` hasta la mirada que toque. Nadie calcula nada antes.
- **Qué se simula:** la plantilla tal cual, con el mismo código que la ejecutará en vivo (spec 006), velas cerradas,
  entrada en la vela siguiente, stops al peor precio de la vela y modelo de llenado.

### 5.3 Muestras intactas (solo confirman o vetan)

| Muestra | Para qué | Regla |
|---|---|---|
| Spot ETHUSDT de 15 min, 2017-08 a 2020-08 (765 sesiones) | Confirmar la **señal bruta** de C13 o C4b (es spot y otro régimen: no sirve para el neto) | Veto si el IC95 del bruto queda entero por debajo de 0 |
| Perpetuo ETHUSDT de 15 min desde el 2026-09-11 hasta el preregistro (bloqueado por `HOLDOUT_LOCK.md`) | Confirmar C13 o C4b con el neto | Veto si el IC95 del neto queda entero por debajo de 0. Es intacto, pero anterior al preregistro: no forma parte de la muestra que decide |
| Velas M1 del broker de MT5 posteriores al 2026-08-21 y anteriores al preregistro, si se exportan y se bloquean sin mirarlas | Confirmar C11, C2 o C12 | Veto si el IC95 del neto queda entero por debajo de 0. Antes de esa fecha no hay nada intacto: el mismo fenómeno ya se miró en SPY (hasta el 2026-04-09) y en QQQ (2024-08-22 a 2026-08-21), índices muy correlacionados con el Nasdaq-100 [OPINIÓN] |

Se abren una sola vez, justo después del preregistro, y el resultado se publica sea cual sea. Un buen resultado en una
muestra intacta **no** sustituye a la muestra hacia delante.

---

## 6. Pruebas

### 6.1 Walk-forward por bloques de sesiones (historia)

- Bloques de **126 sesiones** (medio año) consecutivas.
- Los dos primeros bloques solo entrenan. En cada bloque siguiente se elige la variante de la familia (§6.5) con el
  mejor neto medio en **todos los bloques anteriores**, y se mide en ese bloque.
- La serie de los bloques medidos es el WF de la combinación. Si en algún bloque la familia elige otra variante, cuenta
  lo que habría dado esa: así se mide el proceso de elección, no solo la combinación ganadora. Se publica su neto medio
  con IC95 y la fracción de bloques positivos.
- Hace falta un neto medio del WF > 0 **antes de la primera mirada**. Es un filtro de entrada, no la prueba que decide.
  Como la historia no cambia, se puede calcular después del preregistro sin contaminar nada: las reglas ya están
  fijadas.

### 6.2 Costes ×1 y ×2

- **×1 = el coste medido en la demo**: el límite superior del IC95 del coste medio de ida y vuelta (mismo estadístico
  que la elección de versión, H24), con al menos 20 sesiones. En Binance, además, la comisión real de
  `/fapi/v1/commissionRate`. Mientras no haya medida, el coste de la plantilla, que no puede ser menor que los pisos de
  `config/daytrade_risk.yml`. Si la demo termina (tope de 26 semanas) sin el n mínimo, el ×1 es el mayor entre el
  coste de la plantilla × 2 y el medido, si hay al menos 5 observaciones (`DE_LA_MESA_AL_MOTOR.md` §5.4).
- **×2 = el doble del coste ×1**, incluido el funding en los perpetuos.
- El **llenado** de las entradas post-only se simula con el modelo de la plantilla. Como robustez (no es un ensayo
  nuevo), se repite con la tasa medida en la demo, quitando las sesiones llenadas de mayor resultado hasta igualarla:
  las órdenes que no se llenan suelen ser las mejores.

### 6.3 Prueba principal hacia delante: dos miradas

- **Estadístico:** z del neto medio de la métrica principal con el coste ×1 (bootstrap por sesión, 10 000
  remuestras).
- **Miradas:** la primera al llegar a la mitad del n final (§7); la segunda al llegar al n final. Entre medias no se
  mira el resultado (solo la ejecución y la regla de retirada).
- **Umbrales de O'Brien-Fleming** para un error total del 2.5 % en una cola [CÁLCULO; los valores coinciden con las
  tablas publicadas de O'Brien y Fleming (1979), EVIDENCIA]:

  | Combinaciones a la vez (K) | Error por combinación | Primera mirada | Mirada final |
  |---|---|---|---|
  | 1 | 2.5 % | z ≥ 2.797 | z ≥ 1.977 |
  | 2 | 1.25 % | z ≥ 3.183 | z ≥ 2.250 |
  | 3 | 0.83 % | z ≥ 3.394 | z ≥ 2.400 |

- **K** es el número de combinaciones preregistradas que están a la vez en prueba hacia delante (por ejemplo, C11 en
  MT5 y C13 en Binance: K = 2). Se fija en el preregistro y no baja aunque una combinación se retire.
- **Sustitutas por ejecución** (C4b en lugar de C13; C2 o C12 en lugar de C11; `DE_LA_MESA_AL_MOTOR.md` §8): si la
  sustituida se retiró por ejecución antes de su primera mirada, no gastó error, y la sustituta ocupa su lugar con la
  misma K. Si se retiró en una mirada o después, la sustituta cuenta como una combinación más y K sube en 1.
- **Parada por inutilidad:** si en la primera mirada el neto medio es ≤ 0, la combinación pasa a C y se retira. No
  hace la prueba más fácil; solo ahorra tiempo.
- La mirada final con z ≥ umbral implica un IC95 del neto que excluye el 0.

### 6.4 DSR con el N del log

- **Definición** (la de `apps/research/validation/stats.py::dsr`, igual que en el motor diario): DSR = PSR(SR0), con
  SR0 = √V × E[máx Z_N]. N es el número de ensayos de `data/trials/daytrade/*.jsonl` en el momento de evaluar (con los
  pesos del README del log, §6). V es la varianza de los Sharpe por operación o por sesión de esos ensayos. Se calcula
  sobre la serie hacia delante.
- **Qué se publica, siempre:** el DSR con V empírica (el que decide el nivel A), con V nula (la media de 1/n de los
  ensayos) y con N alto (README del log, §6).
- **Cifras de hoy** [CÁLCULO; N = 259 el 2026-12-02, 219 ensayos con Sharpe por operación, sesión o día]:

  | Varianza | SR0 por operación o sesión |
  |---|---|
  | Empírica (decide el nivel A) | 0.2405 |
  | Nula (media de 1/n de los ensayos) | 0.1604 |

  E[máx Z] con N = 259 vale 2.849.
- **Consecuencia:** el DSR solo puede llegar a 0.95 si el Sharpe real supera SR0. C11 tiene 0.0854 por operación y
  C13, 0.0655 por sesión: **ninguna llega a DSR ≥ 0.95 en ningún plazo** [CÁLCULO]. Incluso con la varianza nula de la
  propia muestra (V = 1/T), haría falta t ≥ 4.49: unas 2 770 operaciones de C11 (≈22 años) o 4 710 sesiones de C13
  (≈21 años).
- Es la razón por la que el nivel A queda fuera de alcance (§0, punto 5). No es un fallo del gate: con 259 ensayos, el
  azar ya produce Sharpe de ese tamaño. Cada ensayo nuevo del log sube el listón para todas las combinaciones.

### 6.5 PBO por CSCV sobre la familia registrada

- **Familia:** los ensayos del log que compiten por la misma decisión, medidos sobre las mismas sesiones. Se listan
  por su `id` en el preregistro. Por ejemplo:
  - apertura de NY en ETH (C13 o C4b): M1 (`MOM`) y sus versiones operables (`M1_OPER`), ORB-DIR y ORB-BRK
    (`ORB_NY`) y sus entradas maker (`ORB_NY_EJEC`), todos en ETH;
  - US100 (C11, C2 o C12): las versiones del ORB del CFD de `ORB_INDICE` (ORB-15 de ruptura y de dirección, con y sin
    gap).
- **Cálculo:** matriz de resultados por sesión (sesiones × variantes), 16 bloques, `pbo_cscv(M, S=16)` de
  `apps/research/validation/pbo.py`.
- **Dónde:** en la historia, antes de la primera mirada. En la mirada final, otra vez sobre la muestra hacia delante:
  el motor de la spec 006 calcula en sombra todas las variantes de la familia, sin enviar órdenes.
- **Umbral:** PBO ≤ 0.30 en los dos cálculos (el del PLAN).

### 6.6 Benchmarks nulos

| Nulo | Cómo se construye | Qué se exige |
|---|---|---|
| **Dirección al azar** | Mismas sesiones, mismas horas de entrada y salida y la misma distancia al stop; el lado (largo o corto) se sortea. 1 000 sorteos con semilla fija | El neto real ≥ percentil 95 de los sorteos (niveles A y B) |
| **Hora placebo** | Misma regla, mismos días y misma duración, anclada en cada otra franja de 15 min del día (cripto: 96 franjas; CFD de US100: las de su sesión de casi 23 h, unas 90), sin la hora real ni la anterior ni la siguiente | El neto real ≥ percentil 95 de las franjas placebo (niveles A y B) |
| **Largo en la misma ventana** | Largo cada sesión operable, de la hora de entrada a la de salida, con el mismo tamaño medio y el mismo coste | La diferencia con la combinación, con p < 0.05 en bootstrap por sesión (solo nivel A, como el comprar y mantener del PLAN) |

### 6.7 Subperiodos por instrumento

- **Historia:** US100 2013-16, 2017-19 y 2020-23; ETH 2020-21, 2022-23 y 2024-26 (los de las fichas del catálogo).
- **Hacia delante:** las dos mitades de la muestra.
- **Criterio de "sin catástrofe":** en cada subperiodo, neto medio > −1 error estándar. En la historia, además, el
  neto medio del WF > 0 en al menos dos de los tres subperiodos.

### 6.8 Robustez (no son ensayos nuevos; se publican siempre)

Costes ×2, una vela de retraso, stop al peor precio de la vela, funding ×2, sin el 1 % mejor de las sesiones, llenado
medido en la demo (§6.2) y el subgrupo vigilado de IPC y NFP en US100 (H28).

---

## 7. n mínimo y calendario

El **n final** es el que da un 80 % de probabilidad de pasar la mirada final si el edge real es igual al histórico; la
**primera mirada** es a la mitad. Nada se decide antes de la primera mirada [CÁLCULO; Sharpe = neto medio / desviación
en la unidad de la métrica principal]:

| Combinación | Unidad | Sharpe por unidad | Primera mirada (n) | Años | n final | Años |
|---|---|---|---|---|---|---|
| C11 | R por operación | 0.0854 | 542 | 4.3 | 1 084 | 8.6 |
| C2 | R por operación | 0.0378 | 2 773 | 22.6 | 5 545 | 45.2 |
| C12 | R por operación | 0.0435 | 2 088 | 17.0 | 4 176 | 34.0 |
| C13 | pb por sesión | 0.0655 | 923 | 4.0 | 1 846 | 8.1 |
| C4b | R por sesión | 0.0454 | 1 918 | 8.4 | 3 837 | 16.7 |

- Con K = 2 (C11 y C13 a la vez), los n finales suben a 1 308 operaciones de C11 (≈10.4 años) y 2 227 sesiones de C13
  (≈9.7 años), y las primeras miradas, a los ≈5.2 y ≈4.9 años [CÁLCULO].
- Ritmos: C11, ≈125.5 operaciones al año; C13 y C4b, ≈229 sesiones operables al año [CÁLCULO, fichas del catálogo y
  `11_cripto_pendientes`].
- Estos n suponen que el edge real es el histórico. Es optimista: el edge que se elige entre muchos suele ser menor
  fuera de muestra (sesgo del ganador). Con la mitad del edge, cada n se multiplica por 4.
- **Suelo absoluto:** ninguna mirada con menos de 250 operaciones o sesiones, por las colas gruesas (el 5 % mejor de
  las operaciones aporta más del 100 % del resultado).
- **La demo no acorta nada:** tras 4 semanas, la probabilidad de que la prueba principal dé positiva con un edge real
  es del 3.7-5.7 %, apenas por encima del 2.5 % de error [CÁLCULO]. La demo valida la ejecución.

---

## 8. Regla de decisión

### 8.1 Secuencia

1. **Antes de la primera mirada:** WF de la historia con neto > 0 (§6.1), PBO de la historia ≤ 0.30 (§6.5) y las
   muestras intactas sin veto (§5.3). Si falla algo, C y retirada. El preregistro no tiene que esperar a estos cálculos:
   la fecha del commit es la que pone en marcha el reloj de la muestra hacia delante.
2. **Primera mirada** (n de §7): si el neto ≤ 0, C y retirada. Si z ≥ umbral de la primera mirada y se cumple todo lo
   del nivel B, nivel B. Si no, se sigue.
3. **Mirada final:** si z ≥ umbral final y se cumple todo lo del nivel B, nivel B (o A si además se cumple lo de A).
   Si no, C.
4. En cualquier momento, la regla de retirada (`DE_LA_MESA_AL_MOTOR.md` §6) puede retirar la combinación antes de la
   mirada.

### 8.2 Niveles

| Nivel | Qué exige (todo a la vez) | Qué permite |
|---|---|---|
| **A, aceptada** | Todo lo de B, más: DSR ≥ 0.95 con el N del log y la V empírica; t ≥ 3 en la mirada final, o el n de la fórmula del PLAN §5.6 (punto 10); costes ×2 con neto ≥ 50 % del de ×1; una vela de retraso con neto ≥ 50 % del base; gana al "largo en la misma ventana" (p < 0.05) | Dinero real tras ≥ 4 semanas de demo sin incidencias (`DE_LA_MESA_AL_MOTOR.md` §5) |
| **B, candidata a demo prolongada** | n ≥ el de la mirada (§7); z ≥ el umbral de esa mirada con el coste ×1 medido; neto con coste ×2 > 0; PBO ≤ 0.30 en la historia y en la muestra hacia delante; dirección al azar y hora placebo superadas (percentil 95); sin catástrofe en ningún subperiodo; sin veto de las muestras intactas; DSR calculado y publicado | Demo ≥ 3 meses con los criterios de ejecución (tracking dentro de la tolerancia), y después dinero real escalado desde poco (PLAN §5.6), si el usuario lo decide (§3.2) |
| **C** | Lo demás | Nada con dinero. Si nada llega a A o B: C0 (no operar o exposición acotada) |

- El gate **no se relaja** después: ni se cambian umbrales, ni se añaden miradas, ni se alarga la muestra porque "casi
  pasa". Una prueba nueva es un ensayo nuevo, con su preregistro y con K actualizado.
- El P&L de la demo nunca cuenta como evidencia: valida la ejecución.

---

## 9. Lo que este gate no resuelve

- **No acorta la espera.** Con los edges medidos, la respuesta honesta a "¿cuándo se opera con dinero por el edge?" es
  "no antes de ~2031, y probablemente nunca para C2, C12 y C4b" [CÁLCULO, §7].
- **No arregla los datos.** El CFD de Dukascopy termina en 2023-09 y parece truncado; el OOS de US100 depende de la
  profundidad del histórico M1 del broker [VERIFICAR al elegir broker, `DE_LA_MESA_AL_MOTOR.md` §10].
- **No mide el libro de órdenes.** El llenado hacia delante se simula con velas; la tasa real solo la da la demo.
- **La familia del PBO depende de lo registrado.** Si una variante se probó y no se registró, el PBO la ignora. Por eso
  todo cálculo con datos se registra antes (README del log).

---

## 10. Cómo se implementa

En la spec del **log y del gate intradía** (`DE_LA_MESA_AL_MOTOR.md` §1). Reutiliza `pbo_cscv`, `dsr`, `psr` y el
bootstrap de `apps/research/validation/`, generaliza `HoldoutLock` a las muestras de `HOLDOUT_LOCK.md` y añade:
- el cálculo de N y V desde `data/trials/daytrade/*.jsonl` (hoy lo hacen `validar_combinaciones.py` y
  `tests/daytrade/aritmetica_daytrade.py`);
- las dos miradas con sus umbrales y K;
- los tres benchmarks nulos y los subperiodos por instrumento;
- tests con fixtures deterministas pequeñas (constitución II y VII) y la revisión de 5 perspectivas (principio VII).

## 11. Reproducción

```bash
python3 tests/daytrade/aritmetica_daytrade.py            # umbrales, n, años, DSR y aritmética de la demo
python3 -m pytest tests/daytrade -q                       # comprueba que este documento cita esas cifras
```

El script lee `data/trials/daytrade/*.jsonl` (N y Sharpe de los ensayos). Si el log crece, las cifras del DSR cambian:
se vuelve a correr y se actualiza este documento en el mismo commit.
