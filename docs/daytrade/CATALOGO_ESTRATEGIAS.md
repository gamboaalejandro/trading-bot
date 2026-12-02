# Catálogo de estrategias de day trading multiplataforma (verificado)

**Versión 0.3, 2026-12-02.** Rama `feature/catalogo-estrategias`. Sustituye a la versión 0.2 (2026-11-30).

> **Estado: ninguna pieza ni combinación ha pasado el gate de la constitución. Todas las combinaciones están en
> nivel C (exploratorio).** El catálogo no recomienda operar con dinero. Separa lo que tiene evidencia de lo que no,
> tira la basura y deja las piezas listas para que el usuario diseñe combinaciones y las preregistre. **Hoy ningún
> motor las ejecuta**: una combinación es un documento de preregistro hasta que exista el motor de sesión (spec 006;
> Mesa, pregunta 5).
>
> **Verificación.** En la v0.2, tres verificadores independientes revisaron cada afirmación del borrador: A (acciones
> y US100), B (cripto) y C (riesgo, costes, salidas y noticias). En la v0.3, seis agentes trabajaron los 35 huecos que
> la crítica de la v0.2 encontró (`catalogo/CRITICA_v02.md`, H01-H35): 30 quedan cerrados y 5 parciales (H01, H16,
> H17, H19 y H20), porque lo que falta queda fuera del catálogo: una web bloqueada, la demo, la revisión de 5
> perspectivas o textos de otros archivos (§9). El estado de cada hueco, con su evidencia, está en
> `catalogo/VERIFICACION.md`, sección v0.3.

**Plataformas**
- **Binance**: plataforma principal. Spot y futuros USDT-M (perpetuos liquidados en USDT). Las pruebas se hacen en
  Binance Demo Trading.
- **MetaTrader 5** con el CFD del Nasdaq-100 (US100/NAS100/USTEC): **solo demo**, por decisión del usuario. La demo
  es gratis; no hay broker elegido.

**De dónde sale cada cifra** (todo está en el repo):

| Documento | Qué aporta |
|---|---|
| `docs/daytrade/research/09_cripto_intradia.md` y `09_cripto/` | Cripto intradía en Binance: las 78 pruebas originales, scripts y resultados |
| `docs/daytrade/research/11_cripto_pendientes.md` y `11_cripto_pendientes/` | C13 completa (stop y modelo de llenado), BNB y XRP, IC95 de las cifras de cripto, mantener las ganadoras (S12), vencimientos y NFP en cripto |
| `docs/daytrade/research/12_basura_minorista.md` y `12_basura/` | Basura minorista medida: Fibonacci, figuras, Heikin-Ashi, Ichimoku, Keltner, Bollinger, momentum transversal, bots de grid y DCA, copy trading y canales |
| `docs/daytrade/research/13_indices_intradia.md` y `13_indices/` | Noise area, Gao y VWAP en índices; pivotes, Camarilla y bandas de VWAP; días de calendario, IPC y NFP en US100; IC95 de E1, D2 y U1-U3 |
| `docs/research/results/FINAL_REPORT.md` y `docs/research/PLAN.md` | Cripto diario (TREND, BRK4H, CARRY), gate y votos del panel |
| `docs/research/01…07_*.md` | Literatura de cripto: tendencia, reversión, velas, futuros, sentimiento, régimen y riesgo, metodología |
| `docs/daytrade/research/03_metatrader5.md` | MT5: API, horarios, tamaño de posición, CFD |
| `docs/daytrade/catalogo/VERIFICACION.md` y `catalogo/verificacion/{A,B,C}/` | Verificación de cada afirmación (v0.2) y estado de cada hueco (v0.3) |
| `docs/daytrade/catalogo/results/rentabilidad_y_potencia.md` | Rentabilidad al tamaño prescrito, en % del capital y en dinero; potencia y fechas del gate |
| `docs/daytrade/catalogo/GATE_INTRADIA.md` | Gate intradía preregistrado: dos miradas, n mínimo, DSR con el N del log |
| `docs/daytrade/catalogo/DE_LA_MESA_AL_MOTOR.md` | Qué existe y qué falta (specs), kill-switch, plan de demo, retirada, capital consolidado, preguntas al usuario |
| `config/calendars/` | Calendarios canónicos (sesiones de NYSE, FOMC, IPC, NFP y vencimientos) con fallo seguro |
| `docs/daytrade/catalogo/CONTRASTE_DATOS_OFICIALES.md` y `HOLDOUT_LOCK.md` | Contraste de los perpetuos con data.binance.vision y muestras intactas bloqueadas |
| `data/trials/daytrade/` | Log de ensayos de day trading, encadenado por hash (N = 259) |
| `docs/daytrade/catalogo/catalog_arithmetic.py` y `arith_post_verificacion.py` → `results/` | Aritmética: coste en R, potencia, techo de Kelly, coste de equilibrio de cada versión del ORB de US100 |
| `docs/daytrade/catalogo/combination.schema.json`, `ejemplos/`, `niveles.yml`, `validar_combinaciones.py` y `COMO_DISENAR_COMBINACIONES.md` | Plantilla de combinación (v2), ejemplos validados, niveles que lee el validador y guía para diseñar |
| `docs/daytrade/RESUMEN_INVESTIGACION.md` | **Superado.** Registro histórico de la investigación de acciones; sus cifras refutadas están listadas en su cabecera |

**Contenido**
- Mesa de trabajo: las cinco respuestas y las piezas
- Qué cambió en la v0.3
0. Lo esencial
1. Cómo leer el catálogo
2. Movimientos de mercado y tipos de día ex ante
3. Datos disponibles por plataforma
4. Piezas para combinar
5. Matrices
6. Combinaciones y playbook "tipo de día → combinación"
7. Del papel a operar
8. Glosario
9. Pendientes

---

## Mesa de trabajo

Todo está en nivel C del gate: es material para preregistrar, no permiso para operar. Las fichas de §4 tienen las
cifras; `catalogo/VERIFICACION.md`, el porqué de cada nivel.

Cuatro términos que se usan en toda la Mesa:
- **Edge**: ganancia media por operación o por sesión. **Bruto** es antes de costes; **neto**, después.
- **R**: resultado en múltiplos de lo que se arriesga en la operación. **pb** (punto básico): 0.01 %.
- **IC95**: intervalo de confianza del 95 %. Si incluye el 0, el efecto no está demostrado.
- **Preregistrar**: dejar escritas y subidas a git las reglas exactas **antes** de ver los datos que deciden.

### 1. ¿Conviene Binance para day trading?

| Modalidad | Veredicto | Por qué |
|---|---|---|
| **Spot intradía** | **No.** 🗑️ | El coste de ida y vuelta (19-24 pb) frente a los stops del ORB (47-81 pb) es de 0.23 a 0.51 R por operación, y en spot no hay cortos [CÁLCULO, 09 §5; verif. B] |
| **Futuros USDT-M intradía** | **Solo ETH, y solo como hipótesis en demo.** ⚠️ | Hay edge bruto en la apertura de NY (C13: +22.5 pb por sesión [+11.6; +34.8], n 1 371; Holm 0.010 en los 126 ensayos de cripto intradía). El neto es pequeño: +13.8 pb [+3.0; +26.1], que al tamaño prescrito son **+0.40 % del capital al año [−0.04; +0.85]**. BTC es frágil, BNB débil, y SOL y XRP no tienen edge [CÁLCULO, 11 y `rentabilidad_y_potencia.md`] |
| **Motor diario T3** (spot) | **No como fuente de rentabilidad. Sí para validar la ejecución.** ⚠️ | Sharpe fuera de muestra 0.41 [−0.88; +1.67], por debajo de BTC con volatilidad objetivo (0.52 [−0.44; +1.52]). Su menor drawdown viene de estar menos expuesto [CÁLCULO, FINAL_REPORT; verif. B; 11 §7] |
| **Carry delta-neutral** (cobrar el funding con spot largo y perpetuo corto) | **No.** ⚠️ sin ventaja | Ya se puede comprobar: el funding local coincide con el oficial (H14). No rinde: Sharpe fuera de muestra 0.145 [−0.53; +3.60] y PBO 1.000; con el funding a la mitad, −0.274. No es day trading [CÁLCULO, FINAL_REPORT; `CONTRASTE_DATOS_OFICIALES.md`] |

**Con dinero real, hoy** [OPINIÓN, con estas cifras y la constitución, principio I]:
- **C0**: efectivo, o exposición acotada a BTC (pregunta 3). La elección es del usuario.
- **C10**: tras 4 semanas de demo sin incidencias, hasta 100 USD por mercado, sin apalancamiento y solo para validar
  la ejecución. Nunca cuenta como evidencia.
- Ninguna combinación intradía tiene permiso para dinero real.

### 2. ¿Funciona elegir la estrategia según el movimiento del mercado?

**Hoy, no.** La idea "tipo de día → combinación" se reduce a **"tipo de día → operar, no operar o mitad de riesgo"**
[OPINIÓN, con las cifras de §2 y §4]. Por qué:
- **No hay ningún detector ex ante de rango ni de ruptura fallida** (§2.2). Esos movimientos solo se reconocen a
  posteriori, así que no se puede elegir de antemano una estrategia "de rango".
- **Los selectores de régimen son basura** (D10: HMM, Hurst, ADX con umbral fijo). Las celdas de régimen del motor
  diario solo sirven para reducir exposición (§2.5).
- **Solo hay un setup con evidencia propia por plataforma:** el ORB con gap en US100 (E1) y la apertura de NY en ETH
  (M1, E4; o el ORB de dirección, E3). La noise area de índices (E11) también es tendencia intradía: su resultado
  diario se correlaciona con el de C11 (Spearman 0.32 [0.25; 0.38]). No hay un segundo setup que gane cuando el
  primero pierde [CÁLCULO, 13 §2].
- **Lo que sí funciona es vetar:** sin gap no hay ORB en US100 (F10); el FOMC veta el día (F4); sin intradía en
  cripto los fines de semana y festivos (F11); con el calendario caducado no se opera (D1, F3). La mitad de riesgo
  llega con un drawdown ≥ 10 % (S8) y, como mucho, con el tercil alto de volatilidad (F9, ⚠️).
- La matriz de §5.1 es una [OPINIÓN]: usa movimientos que solo se identifican a posteriori.

Para que "dinámico" signifique algo haría falta un detector ex ante que separe los días en que gana un setup de los
días en que gana otro. Hoy no existe. Buscarlo cuesta ensayos, y cada uno se preregistra antes (§1.3).

### 3. ¿Cuánto rinde cada combinación?

Rentabilidad esperada **al tamaño que prescribe su plantilla**, en % del capital al año, si el edge histórico fuera
real. IC95 por bootstrap de bloques de 20 sesiones (30 días en C6 y C0). En dinero, la media y su IC escalan con el
capital: el IC en USD es el del % multiplicado por el capital / 100. "Ejecutable" es el % de operaciones cuyo
nocional supera el mínimo del mercado (20 USDT en ETH; 0.01 lotes ≈ 282 USD en US100 [VERIFICAR: depende del
broker]) [CÁLCULO, `catalogo/results/rentabilidad_y_potencia.md`].

| Combinación | Nivel | % del capital al año [IC95] | Con costes ×2 | 100 USD | 1 000 USD | 10 000 USD |
|---|---|---|---|---|---|---|
| **C11** · US100 ORB-15 de ruptura con gap (MT5, solo demo) | ✅ / C | **+3.37 [+1.34; +5.45]** | +2.95 [+0.90; +5.03] | +3.4 USD · 0 % ejecutable | +34 USD · 82 % | +337 USD [+134; +545] · 100 % |
| C2 · US100 ORB-5 de ruptura con gap | ✅ / C | +2.16 [+0.23; +4.16] | +1.23 [−0.68; +3.24] | +2.2 · 2 % | +22 · 98 % | +216 [+23; +416] · 100 % |
| C12 · US100 ORB-5 de dirección con gap | ⚠️ / C | +2.85 [+0.75; +5.04]; en el CFD, +2.01 [−0.25; +4.39] | +1.70 [−0.42; +3.84] | +2.8 · 12 % | +28 · 99 % | +285 [+75; +504] · 100 % |
| **C13** · ETH M1 con stop de catástrofe (futuros) | ⚠️ / C | **+0.40 [−0.04; +0.85]** | +0.02 [−0.43; +0.46] | +0.40 · 0 % | +4.0 · 41 % | +40 [−4; +85] · 100 % |
| C4b · ETH ORB de dirección con límite maker (futuros) | ⚠️ / C | +3.27 [−0.80; +7.70] | −1.50 [−5.71; +2.91] | +3.3 · 42 % | +33 · 100 % | +327 [−80; +770] · 100 % |
| C6 · Motor diario T3 (spot) | ⚠️ / C | +4.05 [−7.94; +18.42] | — | no ejecutable (hacen falta ≈650 USD [VERIFICAR]) | +41 | +405 [−794; +1 842] |
| **C0** · efectivo | ✅ referencia | 0 | — | 0 | 0 | 0 |
| C0 · BTC al 26 % con rebalanceo mensual | ✅ referencia | +13.07 [+0.01; +26.76] | — | +13 | +131 | +1 307 [+1; +2 676] |

Cómo leerla [CÁLCULO, salvo lo marcado]:
- **Rinden poco.** La mejor combinación intradía, C11, deja +3.37 % al año, y es solo demo por decisión del usuario.
  En Binance, C13 deja +0.40 %: su stop de catástrofe es ancho (mediana 545 pb), así que arriesgar el 0.10 % da un
  nocional medio de 0.019 veces el capital, 12 veces menos que C4b.
- **Son optimistas.** Salen de la misma historia en la que se eligieron. Con la mitad del edge (lo normal por el
  sesgo del ganador), todo se divide por dos [OPINIÓN].
- **Frente a C0.** Ninguna diferencia entre una combinación y BTC al 26 % excluye el 0 (bootstrap de bloques de 3
  meses). BTC al 26 % rinde más de media, con mucho más riesgo: su MaxDD (caída máxima desde un pico) de un año es de
  22.6 % en el percentil 95, frente al 4.8 % de C11 y el 0.9 % de C13. Elegir entre ellas es cuestión de cuánto riesgo
  acepta el usuario, no de evidencia [OPINIÓN].
- **El tope de BTC en C0.** El 26 % sale de 0.20 / 0.767: si BTC repite su peor caída (−76.7 %), la cuenta pierde el
  20 %. Eso vale **comprando una vez y sin rebalancear**. Con rebalanceo mensual el MaxDD histórico fue del 28.2 %, y
  con DCA hasta el 26 %, del 27.7 %: los dos por encima del 20 % de parada [CÁLCULO].
- **Las cuentas pequeñas no ejecutan.** Con 100 USD, C11 y C13 no llegan al mínimo de ninguna operación: la plantilla
  salta la operación en vez de redondear al alza (F15). C13 necesita ≈1 090 USDT para ejecutarse en más de la mitad
  de las sesiones [CÁLCULO, `DE_LA_MESA_AL_MOTOR.md` §7].
- La letra del Tesoro de EE. UU. a 3 meses daba un 4.21 % anual el 2026-11-30 [EVIDENCIA: Fed, H.15]. Está fuera del
  bot; sirve de referencia para el efectivo.

### 4. ¿Cuándo habría dinero real por el edge, y qué se hace mientras?

**No antes de 2031, y solo en Binance** [CÁLCULO, `GATE_INTRADIA.md` §7 y `rentabilidad_y_potencia.md` §6]:
- La prueba que decide usa solo datos posteriores al commit de preregistro, con dos miradas: una a mitad de muestra y
  otra al final. Si C13 se preregistra hoy, su primera mirada llega hacia **2030-12** si se prueba sola (K = 1) y hacia
  **2031-10** si se prueba a la vez que C11 (K = 2). La final, hacia 2034-12 o 2036-08. Después hacen falta ≥ 3 meses
  de demo prolongada: dinero real, no antes de 2031-03 (K = 1) o 2032-01 (K = 2).
- Eso, si el edge real es el histórico: entonces aprueba con un 80 % de probabilidad. Con la mitad del edge, un
  24-28 %; con el recorte de Harvey y Liu para N = 259 ensayos, un 11-15 %.
- Con 1 año de datos nuevos, la probabilidad de llegar a t ≥ 2 es del 15 % (C11) y del 16 % (C13). El 80 % de potencia
  exige 9.0 y 8.2 años.
- El nivel A del gate (DSR ≥ 0.95 con N = 259) queda fuera del alcance de estos edges. El único camino es el nivel B,
  y el usuario decide si el B puede llevar a dinero real (`GATE_INTRADIA.md` §3.2).
- MT5 es solo demo por decisión del usuario: hoy C11 no tiene camino a dinero real.

**Mientras tanto** [OPINIÓN, apoyada en lo anterior y en la constitución, principio I]:
1. Con dinero real, solo C0 y, tras la demo, C10.
2. Preregistrar ya la versión por defecto (C13; y C11, si se elige K = 2). El reloj del gate solo empieza con el
   commit del preregistro, y cada mes de espera retrasa la primera mirada un mes.
3. Mantener bloqueados los datos hacia delante (`catalogo/HOLDOUT_LOCK.md`) y abrir cada muestra intacta una sola vez.
4. Construir el motor (pregunta 5) y hacer la demo. La demo valida la ejecución, no el edge: con 4 semanas, la
   probabilidad de que la prueba principal salga positiva es del 3.7-5.7 % [CÁLCULO, `GATE_INTRADIA.md`].
5. No gastar más ensayos: cada prueba nueva sube el N del log y el listón de todas.

### 5. ¿Qué existe y qué hay que construir?

Hoy una combinación es un **documento de preregistro** con tipos (`catalogo/combination.schema.json` v2), que
`validar_combinaciones.py` comprueba contra `catalogo/niveles.yml` y `config/daytrade_risk.yml`. **Ningún motor la
ejecuta.** El detalle, con el criterio de hecho de cada spec (especificación de Spec Kit), está en
`catalogo/DE_LA_MESA_AL_MOTOR.md` §1 [EVIDENCIA: el repo]:

| Existe | Falta | Spec |
|---|---|---|
| Plantilla v2, 6 ejemplos, `niveles.yml`, validador y tests | Que un motor la lea | 006 |
| `config/daytrade_risk.yml` (sin confirmar: `user_confirmed: false`) | La confirmación del usuario y que el motor la cargue | 006 |
| `config/calendars/` y `scripts/build_calendars.py check` | Que el motor llame a `check` cada día y avise antes de `review_by` | 011 [VERIFICAR número] |
| Conectores de Binance (spot y futuros) y motor diario T3 en demo de spot | Host de la demo de futuros, post-only GTX, `commissionRate` | 006 |
| MT5: un script de solo lectura y un simulador para tests | Todo lo que envía órdenes | 005 |
| Backtester diario y de 4 h | Laboratorio de sesión con el mismo código que el vivo | 006 |
| Log de ensayos (N = 259) y `GATE_INTRADIA.md` | El gate en código y la captura de datos hacia delante | 012 [VERIFICAR número] |
| Kill-switch de la cuenta (`apps/live/kill_switch.py`) | FLATTEN de todo lo intradía (S7) y un kill-switch por plataforma y modo | 006 |

Orden: 011 → 005 y 006 en paralelo → 012 → demo. No existe el directorio `specs/` en ninguna rama.

### Piezas que se pueden usar

| Categoría | ✅ Candidato | ⚠️ Débil: solo como hipótesis aparte o como reductor de riesgo |
|---|---|---|
| **Tipo de día (D, U, B)** | D1 calendario con fallo seguro · D2 gap ≥ 0.25 ATR (solo US100) · D7 apertura de NY en BTC/ETH · B8 fin de semana (para no operar) | D3 inside day · D4 open drive · D5 tercil de volatilidad · D6 tendencia diaria · D7 en BNB · D8 funding · D9 shock ≥ 4σ · U5 IPC y NFP en US100 (vigilados) · U11-U14 y B12-B13 de calendario (descriptivos, sin uso) |
| **Entrada (E)** | E1 ORB de US100 con gap (mejor réplica: ORB-15 de ruptura en el CFD) · E4 M1 de ETH (el bruto) | E2 open drive · E3 ORB de NY en BTC/ETH (solo dirección con límite maker al cierre del rango) · E4 con stop de catástrofe (C13, pendiente de reproducción independiente) y M1 en BTC y BNB · E5 T3 diario · E6 BRK4H · E7 carry · E8 rebote tras shock (SOL) · E9 pullback · E11 noise area de índices (pendiente de reproducción independiente) |
| **No entrar (F)** | F1 coste/R (US100) · F2 spread · F3 calendario · F4 FOMC día completo · F5 IPC en cripto (por riesgo) · F8 pausa por volatilidad · F10 US100 sin gap · F11 fin de semana · F14 datos · F15 mínimos · F16 kill-switch | F1 en cripto · F9 tercil alto · F12 funding · F13 shock |
| **Salidas (S)** | S1 stop en el servidor · S2 stop al otro lado del rango · S3 sin objetivo + salida por tiempo · S4 trailing en diario · S7-S8 kill-switch · S9 stop de catástrofe · S10 cierre forzado · S11 sin promediar | S4 trailing en intradía · S5 breakeven (desaconsejado: baja el bruto) · S12 mantener las ganadoras de M1 tras el cierre (sin efecto) |
| **Tamaño (P)** | P1 riesgo fijo, siempre con P3 · P2 volatilidad objetivo · P3 techos de apalancamiento · P4 Kelly como techo · P5 mínimos del exchange · P7 presupuesto conjunto de la apertura | P6 reducción por tercil |
| **Noticias (N)** | N1 calendario FOMC, IPC y NFP | N5 funding · N6 Fear & Greed > 80 · N8 noticia de evento |

### Basura (🗑️): no se usa ni se vuelve a probar sin una razón nueva

| Idea | Por qué |
|---|---|
| Máximo/mínimo del día previo y del pre-market | Re-probados: no se distinguen de niveles placebo (p 0.99-1.00 en SPY; 0.14-0.85 en QQQ) |
| Pivotes, Camarilla, fade de bandas de VWAP | Re-probados en SPY 2001-26: no se distinguen de niveles al azar (placebo p 0.95, 0.08 y 0.99) |
| Fibonacci, figuras chartistas, Heikin-Ashi, Keltner, Bollinger en 1 h y en 1 min | Medidos: igual que el placebo, o pierden neto (§4.7). Ondas de Elliott: no comprobables como método |
| Bots de grid y de DCA con multiplicador, martingala, copy trading y canales de señales | Pierden frente a no hacer nada, o la aritmética y la literatura los descartan (§4.7) |
| Rotación top-k y reversión transversal de monedas | No mejoran a elegir al azar, o pierden (−140 pb por semana) |
| Momentum de la última media hora (Gao) y tendencia con VWAP en índices | Gao ≈0 desde 2014; la tendencia con VWAP solo gana con menos de 0.3 pb de coste |
| First-candle rule como disparador | Acierta el 52.1 % [50.8; 53.4], pero como operación da −0.047 R con 0.01 USD por acción y lado |
| "Los gaps siempre se llenan" | Con \|gap\| ≥ 1 ATR solo se llena el 14 % el mismo día (SPY) |
| Inside day sin gap (US100) | +0.069 R [−0.207; +0.374] en SPY y −0.029 R en el CFD: no añade nada |
| ORB-5 por acción megacap | Cartera neta −0.058 R al día (t −2.1; sin IC95 publicado [VERIFICAR]); AAPL significativamente negativa |
| Filtro de gap en cripto | Peor que días al azar (p de filtro 0.78-0.98) |
| ORB de las 00:00 UTC en cripto | Neto taker de −0.43 a −0.94 R |
| ORB de ruptura en cripto con entrada maker (C4 original) | La orden límite se llena en el 27 % de las sesiones y esas pierden (ETH −0.027 R [−0.083; +0.038] por sesión) |
| ORB de NY en SOL, BNB y XRP; M1 en XRP | No se distinguen del azar; neto taker negativo |
| Objetivo fijo de 1-5R en setups de apertura | Corta la cola que paga: BTC DIR +0.300 R sin objetivo, +0.085 R [+0.003; +0.165] con 3R |
| Day trading en spot de Binance | 19-24 pb de ida y vuelta frente a stops de 47-81 pb, y sin cortos |
| Gao y Shen en cripto · ventanas de funding · estacionalidad horaria · efecto lunes | ±1 pb; ninguna hora sobrevive a Holm |
| Fade del hueco del CME y de subidas extremas | Pierde: −0.269 R (Holm 0.043) y −53 a −78 pb a 24 h |
| Velas con nombre, Supertrend/MACD/ADX "porque sí", HH/HL y SMC, OBV/VWAP como señal, números redondos, ranking por funding | Sin estudios con costes, o estudios que no encuentran nada |
| Selectores HMM/Hurst · dirección de la sorpresa macro · Fear & Greed < 20 como compra · sentimiento social | El HMM suavizado mira el futuro; los demás no tienen señal medible |
| Comprar y mantener BTC con todo el capital bajo el kill-switch | Rompe el −5 % diario unas 15 veces al año y el 20 % de drawdown en 2-3 meses |

**No comprobable hoy (🔒):** open interest, ratio long/short, liquidaciones y libro de órdenes; calendarios de datos
de las 10:00, discursos de la Fed y resultados; las 5 monedas del top 10 sin datos intradía locales (ADA, DOGE, AVAX,
LINK y DOT); el llenado maker real (se mide en la demo); la prueba directa del copy trading y de los canales. Se
graban hacia delante y se revisan en 6-12 meses.

### Las combinaciones para empezar, por plataforma

**MT5, US100 en demo.** Hay un único concepto con respaldo: el ORB solo en días con gap. Las tres son versiones de
ese concepto; se preregistra **una**, la versión por defecto (C11). C2 o C12 solo sustituyen a C11 si la demo dice
que C11 no se puede ejecutar, y con su propio preregistro (`DE_LA_MESA_AL_MOTOR.md` §8).

| # | Combinación | Nivel | Argumento | Plantilla |
|---|---|---|---|---|
| 1 | **C11 · ORB-15 de ruptura solo con gap** (versión por defecto) | ✅ / C | Es la mejor réplica en el propio CFD: +0.153 R [+0.065; +0.243] y neto +0.136 R [+0.048; +0.226] con 0.64 pb (n 1 234). Su stop es más ancho (mediana 44 pb) y su coste de equilibrio, ≈5.8 pb [2.5; 9.3]. Rinde +3.37 % del capital al año [+1.34; +5.45] | `catalogo/ejemplos/mt5_us100_orb15_brk_gap.yaml` |
| 2 | **C2 · ORB-5 de ruptura solo con gap** | ✅ / C | Es la versión del veredicto, con la muestra más larga (SPY 2001-26: +0.127 R [+0.044; +0.211]), pero su coste de equilibrio es ≈2.1 pb [0.7; 3.5]. Solo si la demo mide ≤ 0.64 pb de ida y vuelta a las 09:35 | `catalogo/ejemplos/mt5_us100_orb5_brk_gap.yaml` |
| 3 | **C12 · ORB-5 de dirección solo con gap** | ⚠️ / C | La más estable en SPY (+0.191 R [+0.085; +0.303]), pero débil en el CFD (+0.115 R [+0.008; +0.227], y decae). Misma condición de coste que C2 | `catalogo/ejemplos/mt5_us100_orb5_dir_gap.yaml` |

**Binance.** Las dos primeras capturan el mismo fenómeno, el flujo de EE. UU. en la apertura de NY: se preregistra
una, la versión por defecto (C13). La tercera no busca edge.

| # | Combinación | Nivel | Argumento | Plantilla |
|---|---|---|---|---|
| 1 | **C13 · M1 de ETH con stop de catástrofe** (futuros; versión por defecto) | ⚠️ / C | Probada completa, con stop y modelo de llenado: neto mixto +13.8 pb por sesión [+3.0; +26.1] (n 1 371) y +12.4 [+1.8; +23.8] con una vela de retraso. Pendiente de reproducción independiente. Rinde +0.40 % del capital al año [−0.04; +0.85] | `catalogo/ejemplos/binance_futures_eth_m1_catstop.yaml` |
| 2 | **C4b · ORB de dirección de ETH con límite maker al cierre del rango** (futuros) | ⚠️ / C | En las mismas condiciones, +0.157 R por sesión [−0.017; +0.341]; con una vela de retraso, −0.035 R [−0.152; +0.082]. Rinde +3.27 % al año [−0.80; +7.70] | `catalogo/ejemplos/binance_futures_eth_orbdir_maker.yaml` |
| 3 | **C6 · Motor diario T3** (spot) | ⚠️ / C | No es un edge. Sirve para validar la ejecución en spot con un motor ya programado. Su referencia honesta es BTC con volatilidad objetivo (Sharpe 0.52 [−0.44; +1.52] frente a 0.41 [−0.88; +1.67]) | `catalogo/ejemplos/binance_spot_t3_trend.yaml` |

**C13 frente a C4b.** Ninguna domina: Sharpe por sesión 0.76 frente a 0.70, diferencia +0.06 [−0.76; +0.94]
[CÁLCULO, 11 §3]. C13 es la versión por defecto por un argumento **de ejecución**, no de rentabilidad: aguanta una
vela de retraso y C4b no [OPINIÓN].

**Regla de oro.** Cada versión o moneda extra es un ensayo más en el log (hoy N = 259 en day trading), y el Deflated
Sharpe lo cobra. Para diseñar o modificar una combinación: `catalogo/COMO_DISENAR_COMBINACIONES.md` y
`python docs/daytrade/catalogo/validar_combinaciones.py`.

---

## Qué cambió en la v0.3

1. **La Mesa responde a las cinco preguntas del usuario:** si conviene Binance (H09), si funciona elegir la
   estrategia según el mercado (H11), cuánto rinde cada combinación (H10), cuándo habría dinero real (H06) y qué falta
   por construir (H04).
2. **C13 se probó completa** (stop de catástrofe y modelo de llenado; H12). Pasa sus criterios preregistrados, con
   tres avisos: sin los vetos de FOMC e IPC el neto incluye el 0; con costes ×2 o sin el 1 % mejor, también; y su DSR
   dentro de muestra es bajo. Queda ⚠️ hasta una reproducción independiente. Ya no se llama "recomendada": es la
   versión por defecto por ejecución.
3. **BNB y XRP, probados** (H13): el ORB de NY es 🗑️ en los dos; M1 es ⚠️ en BNB y 🗑️ en XRP. No se amplía el universo:
   cada moneda cuesta 3 ensayos y las cuotas del ORB de NY están agotadas.
4. **Los datos de cripto coinciden con los oficiales** (H14): OHLC idéntico en 1 054 663 velas de 5 perpetuos, y
   funding idéntico. D8, B9 y N5 pasan de 🔒 a ⚠️; el carry (E7, C8) pasa de 🔒 a ⚠️ sin ventaja.
5. **Calendarios canónicos** en `config/calendars/` (H01): sesiones de NYSE, FOMC, IPC, NFP y vencimientos de 2020 a
   2027, válidos hasta el 2027-12-31 y con revisión antes del 2027-01-02.
6. **S7 sigue la decisión del usuario del 2026-12-02** (H02): con −5 % en el día, FLATTEN cierra lo apalancado, los
   cortos y todo lo intradía, y bloquea hasta el día UTC siguiente; los largos spot 1x del motor diario siguen con su
   stop.
7. **F5 unificado** con las plantillas (H20): en cripto, el día de IPC no se abre el setup de apertura, que con una
   operación al día es el día completo. **NFP:** sin veto en ningún mercado (B13, U5). **IPC y NFP en US100:** sin veto
   y vigilados; la asimetría con cripto se explica en §6.12 (H28).
8. **Fichas nuevas:** E11 noise area de índices (⚠️), E12 Gao en índices (🗑️), E13 tendencia con VWAP (🗑️), S12
   mantener las ganadoras de M1 (⚠️), U11-U14 y B12-B13 de calendario (⚠️ descriptivos) (H27, H29, H35).
9. **§4.7 con la basura minorista medida** (H30) y pivotes, Camarilla, bandas de VWAP y Bollinger/RSI en 1 min
   re-probados (H31).
10. **IC95 en las cifras centrales que solo tenían t** (H32); las pocas que siguen sin él llevan [VERIFICAR]. Y N = 259
    del log de ensayos de day trading (H07).
11. **La plantilla es un documento de preregistro** hasta la spec 006 (H03). El gate intradía (H05) y el plan de demo
    (H34) tienen documentos propios: `GATE_INTRADIA.md` y `DE_LA_MESA_AL_MOTOR.md`.
12. **Muestras intactas bloqueadas** (H16): spot de BTC y ETH de 2017-08 a 2020-08 y perpetuos desde el 2026-09-11.

Lo que cambió de la v0.1 a la v0.2 (ORB con gap confirmado con cifras menores, FOMC de día completo, C4 a basura,
techos de apalancamiento, objetivo fijo a basura) está en `catalogo/VERIFICACION.md`.

---

## 0. Lo esencial

1. **Hoy nada tiene un edge neto demostrado fuera de muestra.** "Ninguna estrategia pasa" es un resultado válido, y
   el gate no se relaja a posteriori (constitución, principio I).
2. **Sobrevive un solo fenómeno, en dos mercados: la apertura de Nueva York.**
   - **US100:** el ORB solo en días con gap ≥ 0.25 ATR. En el propio CFD (ORB-15 de ruptura, 2013-23): +0.153 R
     [+0.065; +0.243] bruto y +0.136 R [+0.048; +0.226] neto con 0.64 pb (n 1 234). En SPY 2001-26 (ORB-5): +0.127 R
     [+0.044; +0.211] en ruptura y +0.191 R [+0.085; +0.303] en dirección. Sin gap, pierde [CÁLCULO, verif. A; 13 §5].
   - **Cripto:** M1 en ETH (+21.8 pb [+10.6; +33.0]; Holm 0.019 en la familia de 126 ensayos) y el ORB bruto de
     BTC/ETH (Holm 0.006-0.027). En neto, todo es débil: C13 completa deja +13.8 pb [+3.0; +26.1] por sesión [CÁLCULO,
     09, verif. B y 11].
   - **Una segunda forma de tendencia intradía en índices:** la noise area (E11), +3.9 pb netos por sesión [+1.8; +6.0]
     en el CFD. Es ⚠️ hasta una reproducción independiente, y después del paper se debilita [CÁLCULO, 13].
3. **Al tamaño prescrito, rinden poco.** C11 +3.37 % del capital al año [+1.34; +5.45]; C13 +0.40 % [−0.04; +0.85]
   (Mesa, pregunta 3) [CÁLCULO].
4. **La tendencia diaria (T3) no tiene ventaja demostrada.** Su drawdown del 18 % frente al 67 % de BTC se debe sobre
   todo a estar menos expuesta: BTC largo con volatilidad objetivo del 15 % da un MaxDD del 23.5 % y Sharpe 0.52
   [−0.44; +1.52], más que T3 (0.41 [−0.88; +1.67]) [CÁLCULO, verif. B; 11 §7].
5. **El coste decide la versión y la plataforma.** Ida y vuelta: US100 0.35-0.64 pb, que es una **cota optimista**
   (no incluye slippage y el spread se ensancha en la apertura); futuros USDT-M, de 9 pb (entrada maker, salida taker)
   a 14 pb (taker); spot, de 19 a 24 pb. El ORB-15 de ruptura de US100 aguanta hasta ≈5.8 pb [2.5; 9.3] de coste, y el
   ORB-5 solo ≈2.1 pb [0.7; 3.5] [CÁLCULO, `arith_post_verificacion.py`; 13 §5].
6. **En cripto, el "maker" no salva el ORB de ruptura.** Con una orden límite real, la ruptura se llena en el 27 % de
   las sesiones ([25.0; 29.5] en BTC) y esas pierden. La de dirección se llena el 97-98 % y deja +0.157 R por sesión
   [−0.017; +0.341] en ETH. Las salidas siempre son taker [CÁLCULO, verif. B; 11].
7. **Los contextos no viajan entre mercados.** El filtro de gap es el mejor de US100 y en cripto funciona al revés.
8. **Las noticias solo vetan. Nunca dan la señal.** El FOMC veta el día entero: el ORB pierde antes del dato. El IPC
   se veta en cripto por prudencia (F5). En US100, el IPC y el NFP no se vetan: el dato sale antes de la apertura y
   queda en el gap, que es justo lo que usa C11; se vigilan aparte [CÁLCULO, verif. C; 13 §4].
9. **Cortar pérdidas y dejar correr, medido:**
   - stop en el servidor desde la entrada;
   - sin objetivo: un objetivo de 3R baja el bruto del ORB-DIR de BTC de +0.300 R a +0.085 R [+0.003; +0.165];
   - sin breakeven: lo baja a +0.257 R y añade 10-12 puntos de salidas por stop;
   - salida por tiempo al cierre de NY: salir antes baja el bruto, y mantener las ganadoras de M1 después del cierre no
     añade nada medible (S12: +5.7 pb [−10.7; +22.4]) [CÁLCULO, verif. C; 11].
10. **El tamaño se acota en código.** Con riesgo fijo, el nocional cambia cada día: sin techo llega a 8-10x en cripto.
    Por eso P1 va siempre con el tope de apalancamiento (P3) y con Kelly como techo (P4) [CÁLCULO, verif. C].
11. **La demo valida la ejecución, no el edge.** Con 1 año de datos nuevos, la probabilidad de llegar a t ≥ 2 es del
    15-16 %. Dinero real por el edge, no antes de 2031 (Mesa, pregunta 4) [CÁLCULO].
12. **El playbook se decide antes, no después.** Cada día el sistema etiqueta la sesión con reglas objetivas. Hoy la
    etiqueta solo decide operar, no operar o mitad de riesgo (Mesa, pregunta 2). Los vetos van primero.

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
- **IC95**: intervalo de confianza del 95 %: bootstrap por sesión para medias y Wilson para proporciones. Si incluye
  el 0, el efecto no está demostrado. Toda cifra que decide algo lleva su IC95 y su n.
- **t**: media dividida por su error estándar. t ≥ 3 es el listón para un efecto nuevo con muchas pruebas (Harvey,
  Liu y Zhu 2016) [EVIDENCIA]. Para una prueba preregistrada basta t ≈ 2.
- **p de Holm**: p corregido por el número de pruebas. En cripto intradía la familia tiene hoy 126 ensayos (las 78
  pruebas de la investigación 09 más las nuevas del log). Los informes publican además 2 781 estadísticos t: los
  cortes por tipo de día (terciles, SMA50, inside day, gap) quedaron **fuera** de la corrección y no tienen p
  corregido [CÁLCULO, verif. B; 11 §2].
- **N del log**: número de ensayos registrados en `data/trials/daytrade/*.jsonl`. Hoy **N = 259** en day trading
  (§7.2). El Deflated Sharpe (DSR) lo usa para descontar la suerte de haber probado tanto.
- **Coste de equilibrio**: coste de ida y vuelta (pb) con el que el neto medio se queda en 0.

El glosario (§8) tiene el resto.

### 1.3 Los cuatro niveles de evidencia

| Nivel | Nombre | Criterio objetivo | Qué se puede hacer con la pieza |
|---|---|---|---|
| ✅ | **Candidato con evidencia** | Para una señal, todo a la vez: efecto bruto con IC95 que excluye el 0; sobrevive a la corrección por pruebas múltiples (Holm) o tiene t ≥ 3; mismo signo en los subperiodos; supera los placebos; algún escenario de coste realista de la plataforma lo deja positivo; y un verificador independiente lo reprodujo. Para una pieza de riesgo u operativa: respaldo documental o mecánico claro. | Preregistrarla y llevarla al backtest walk-forward y a demo. **No** es permiso para operar dinero. |
| ⚠️ | **Débil o degradado** | Cumple solo una parte: n pequeño, no supera el placebo de filtro, se debilita en el subperiodo reciente, neto ≈ 0, solo hay evidencia de terceros sin réplica, o la literatura es plausible pero no hay prueba propia. | Solo como hipótesis preregistrada aparte, o como reductor de riesgo. |
| 🗑️ | **Basura o folklore** | Se probó y pierde, o no se distingue del azar ni del placebo. O es popular, no tiene ningún estudio, y la evidencia disponible la contradice. | No se usa. No se vuelve a probar sin una razón nueva, porque cada prueba consume presupuesto de ensayos. |
| 🔒 | **No comprobable hoy** | Faltan los datos (libro de órdenes, liquidaciones, OI largo, spread del broker, calendario de los datos de las 10:00, monedas sin
datos intradía locales) o la pieza solo existe en tiempo real. | Grabar los datos hacia delante y revisarla en 6-12 meses. No opera. |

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
   Este proyecto lleva N = 259 ensayos de day trading en su log (126 de ellos en cripto intradía) y 21 en cripto
   diario, y la multiplicidad real es mayor (§1.2) [CÁLCULO, `trials_daytrade.py`].
3. **El edge publicado es del tamaño del coste.** Las estrategias intradía publicadas con resultado positivo, y las
   réplicas propias, dan de 0.3 a 4 pb brutos por operación [EVIDENCIA y CÁLCULO, verif. A]. El coste de ida y vuelta
   va de 0.35-0.64 pb (CFD de índice, cota optimista) a 9-14 pb (futuros de Binance) y 19-24 pb (spot de Binance)
   [CÁLCULO, `catalog_arithmetic.py`].
4. **Las réplicas independientes debilitan el neto:**
   - CFD de 5 índices (NQ, SPX, Dow, DAX, FTSE; 2015-2026): bruto de +0.04 a +0.15 R; neto de NQ +0.002 R y negativo
     en los otros cuatro [EVIDENCIA secundaria: blog de un solo autor en mql5.com];
   - el ORB de QQQ deja de ganar con ~2.2 centavos de slippage; ORB-15 en NQ −0.014 R neto; noise area de SPY con Sharpe 0.39 después de publicarse (réplica de Paz Serpa 2026 [EVIDENCIA secundaria]; aquí,
     +0.56 pb [−2.71; +3.99] por sesión en 2024-05 a 2026-04, E11); momentum de la última media hora (Gao) ≈0 desde
     2014 (aquí, −0.23 pb [−1.30; +0.85], E12) [CÁLCULO, 13 §2];
   - en BTC no hay predictibilidad fuera de muestra con 14 919 reglas técnicas; otras criptos sí la conservan (Hudson
     y Urquhart 2021) [EVIDENCIA].
5. **Los niveles "clásicos" no se distinguen de niveles placebo.** Máximo y mínimo del día previo, SPY 2001-26
   (n 3 608): fade −0.0067 ATR a 30 min, 49.1 % [47.5; 50.7] de reversiones, p(placebo ≥ real) = 1.00. Pre-market:
   p 0.99 (SPY) y 0.85 (QQQ) [CÁLCULO, verif. A]. Pivotes, Camarilla y bandas de VWAP, re-probados en SPY 2001-26,
   tampoco: placebo p 0.95, 0.08 y 0.99 [CÁLCULO, 13 §3]. Lo mismo Fibonacci y las figuras chartistas (§4.7).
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

Las fechas de sesiones, eventos y vencimientos salen de `config/calendars/` (D1), válido hasta el 2027-12-31.

| ID | Tipo de día | Regla objetiva | Se conoce | Frecuencia | Qué dice la evidencia | Nivel |
|---|---|---|---|---|---|---|
| U1 | **Con gap / sin gap** | gap = (apertura regular de D − cierre regular de D−1) / ATR14 de D−1. "Con gap" si \|gap\| ≥ 0.25. ATR14 de Wilder sobre la sesión regular (09:30-16:00 ET) con las velas M1 del broker; en el CFD, la apertura es la de la vela M1 de las 16:30 de servidor y el cierre, el de la de las 22:59 (H15; esquema: `atr14_rth_wilder`, `cfd_rth_open_m1`, `cfd_rth_prev_close_m1`). Nunca con velas D1 del CFD, que son de 24 h | 09:30 (primer precio) | 48.7 % [47.5; 50.0] de las sesiones de SPY (2001-26); 52.9 % [48.4; 57.3] en QQQ (2024-26); 49.8 % [47.9; 51.8] en el CFD (2013-23) | Con gap: SPY ORB-5 de ruptura +0.127 R [+0.044; +0.211] (n 3 045) y de dirección +0.191 R [+0.085; +0.303]; CFD ORB-15 de ruptura +0.153 R [+0.065; +0.243] (n 1 234). Sin gap: SPY −0.103 R [−0.176; −0.026] y −0.055 R [−0.153; +0.043]; CFD −0.024 R [−0.103; +0.059]. Placebo de filtro p < 0.001 (SPY) y 0.0025 (CFD). En QQQ 2024-26 (257 días con gap), +0.114 R [−0.098; +0.333] y el filtro no se distingue del azar [CÁLCULO, verif. A; 13 §5] | ✅ |
| U2 | **Inside day** | Máximo de D−1 ≤ máximo de D−2 y mínimo de D−1 ≥ mínimo de D−2 (sesión regular) | Antes de la apertura | 10.7 % [10.0; 11.5] en SPY (≈25 al año); 10.3 % [9.2; 11.6] en el CFD | SPY, ruptura: +0.252 R [+0.064; +0.444] (n 669). Pero el inside day **sin gap** da +0.069 R [−0.207; +0.374] (n 290) en SPY y −0.029 R [−0.258; +0.208] (n 120) en el CFD: el efecto es el del gap [CÁLCULO, verif. A; 13 §5] | ⚠️ (sin gap: 🗑️) |
| U3 | **Open drive** | De 09:30 a 10:00 no retrocede más de 0.05 ATR, y a las 10:00 está ≥ 0.20 ATR a favor | 10:00 | 16.1 % [15.2; 17.0] en SPY; 25.5 % [21.8; 29.6] en QQQ | SPY: +0.178 R [+0.093; +0.265] (n 1 018), pero en 2020-26 +0.046 R [−0.103; +0.199]. En días sin gap ni inside day, que es su único uso: +0.104 R [−0.026; +0.242] y ≈0 desde 2020 [CÁLCULO, verif. A; 13 §5] | ⚠️ |
| U4 | **Día de FOMC** | Decisión de la Fed a las 14:00 ET | Calendario | 8 al año | SPY 2020-26 (45 FOMC): rango ×4.34 [3.49; 5.31] de 14:00 a 14:05. ORB-5 de dirección −0.61 R frente a +0.105 R. Plano a las 13:55, todavía −0.53 R [−0.84; −0.11] en dirección y −0.34 R [−0.63; −0.01] en ruptura [CÁLCULO, verif. C] | ✅ veto de día completo |
| U5 | **Día de IPC o de empleo (NFP)** | Dato a las 08:30 ET, una hora antes de la apertura | Calendario | IPC y NFP, ~12 al año cada uno (en 2025 se canceló el IPC de octubre) | US100 2013-23. IPC (n 48): la vela de las 08:30 es ×5.3 [4.2; 6.5] la normal y el \|gap\| ×1.55 [1.21; 1.93]; el 75 % [61; 85] de esos días pasa el filtro de gap, frente al 49 %. NFP (n 104): vela ×4.1 [3.6; 4.6]. El ORB-15 con gap no cambia de forma detectable frente a los días sin tipo de día: −0.14 R [−0.63; +0.47] (IPC, n 36) y −0.10 R [−0.47; +0.29] (NFP, n 63). Los IC son anchos: un daño de −0.5 R no se descarta. Sin veto; se publican aparte como subgrupo vigilado (§6.12) [CÁLCULO, 13 §4] | ⚠️ medido, sin veto y vigilado |
| U6 | **Datos de las 10:00 o discurso de la Fed** | Dato programado a las 10:00 ET, o discurso del presidente de la Fed | Calendario | — | ×1.57 durante 5-7 min; discursos ×2 [CÁLCULO†]. `config/calendars/` no los incluye: no hay un calendario automatizable | 🔒 |
| U7 | **Tercil de volatilidad** | ATR14/precio de D−1 frente a las 252 sesiones previas (cortes 33 y 67 %) [OPINIÓN: ventana] | Antes de la apertura | 1/3 cada uno | No medido en US100 [VERIFICAR]. Medirlo cuesta un ensayo | ⚠️ |
| U8 | **Tendencia diaria** | Cierre de D−1 por encima o por debajo de su SMA50 | Antes de la apertura | — | No medido en US100 [VERIFICAR] | ⚠️ |
| U9 | **Media jornada** | Cierre a las 13:00 ET según XNYS | Calendario | 1-3 al año; próximas: 2026-12-24 y 2027-11-26 | Regla operativa [CÁLCULO, verif. A, `exchange_calendars` 4.11.1; `config/calendars/xnys_sessions.csv`] | ✅ operativo (no operar) |
| U10 | **Festivo o cierre extraordinario** | XNYS (por ejemplo, el 2025-01-09) | Calendario | — | No se opera [CÁLCULO, verif. A] | ✅ operativo |
| U11 | **Opex mensual** (vencimiento de opciones sobre acciones e índices) | Tercer viernes del mes (`config/calendars/expiries.csv`) | Calendario | 12 al año | US100 2013-23 (n 120): rango del día ×0.91 [0.84; 0.99]. ORB-15 con gap, −0.04 R [−0.40; +0.36] (n 58) frente a la base. Sin detector en el esquema [CÁLCULO, 13 §4] | ⚠️ descriptivo, sin uso |
| U12 | **Cuádruple hechicería** (vencimiento trimestral de futuros y opciones) | Tercer viernes de marzo, junio, septiembre y diciembre | Calendario | 4 al año | US100 (n 40): rango ×0.96 [0.85; 1.07]; gaps más pequeños, \|gap\| ×0.76 [0.58; 0.95]. ORB-15 con gap −0.01 R [−0.74; +0.80] (n 16) [CÁLCULO, 13 §4] | ⚠️ descriptivo, sin uso |
| U13 | **Cambio de mes** | Última y primera sesión del mes | Calendario | 24 al año | US100: fin de mes (n 114) rango ×0.93 [0.86; 1.01] y ORB-15 con gap −0.23 R [−0.60; +0.19] (n 48); inicio de mes (n 112) rango ×1.11 [1.01; 1.21] y +0.14 R [−0.29; +0.58] (n 64) [CÁLCULO, 13 §4] | ⚠️ descriptivo, sin uso |
| U14 | **Víspera de festivo** | Sesión anterior a un festivo de NYSE (`pre_holiday` en `xnys_sessions.csv`) | Calendario | ≈8 al año | US100 (n 81): rango ×0.83 [0.74; 0.94]. ORB-15 con gap −0.29 R [−0.65; +0.09] (n 34) [CÁLCULO, 13 §4] | ⚠️ descriptivo, sin uso |

**Cómo leer U11-U14.** Ninguno cambia el ORB-15 con gap de forma detectable: todas las diferencias tienen un IC95 que
incluye el 0. Los IC son anchos (±0.4-0.8 R), así que tampoco se descarta un efecto de ese tamaño. Son medidas
descriptivas, no ensayos; convertir cualquiera en regla exige su propio preregistro [CÁLCULO y OPINIÓN, 13 §4].

**No evaluados en US100:** el día posterior a un festivo (`post_holiday` en `xnys_sessions.csv`); la revisión de la
estrategia de la Fed (FOMC_ESTRATEGIA, una fecha: 2027-10-27, sin decisión de tipos); y U6 (datos de las 10:00,
discursos de la Fed y resultados empresariales), que no tiene calendario.

### 2.4 Tipos de día en Binance (BTC y ETH, perpetuos USDT-M)

La "apertura" en cripto es una convención: el mercado no cierra. Se usa la apertura de NYSE porque concentra el flujo
de EE. UU. Frecuencias sobre 1 509 sesiones de NYSE de 2020-09 a 2026-09 [CÁLCULO, 09; reproducido por el verif. B].
Los IC95 son por bootstrap de sesiones [CÁLCULO, 11 §7, `results/p4_h32_ic.md`].

| ID | Tipo de día | Regla objetiva | Frecuencia | Qué dice la evidencia [CÁLCULO salvo indicación] | Nivel |
|---|---|---|---|---|---|
| B1 | **Día hábil de NYSE** frente a fin de semana o festivo | Calendario XNYS. La apertura cae a las 13:30 UTC con horario de verano de EE. UU. y a las 14:30 UTC en horario estándar | — | Placebo de hora: la apertura de NY queda en el percentil 93-100 de 96 franjas posibles; las 00:00 UTC, en el 3-10. Para el ORB solo equivale a p ≈ 0.03-0.07 por setup (en el ORB-DIR de BTC, 5 franjas arbitrarias la superan); el apoyo fuerte es M1 de ETH (percentil 100) y el placebo de dirección | ✅ |
| B2 | **FOMC** | Calendario (14:00 ET) | 3.2 % | La vela del dato es ×3.73 [2.96; 4.68] en BTC. Con n = 48, ningún efecto en los setups es significativo: ETH BRK −0.145 R [−0.720; +0.561], pero BTC DIR +0.331 R [−0.795; +1.918] | ✅ veto de día completo, por riesgo |
| B3 | **IPC** | Calendario (08:30 ET) | 4.7 % | Vela ×2.89 [2.32; 3.49] (n 70). M1 −23.2 pb [−75.2; +25.4] (BTC, n 71) y −43.0 pb [−103.9; +16.7] (ETH). El ORB no empeora (BTC DIR +0.366 R [−0.170; +0.966]). Además, C13 se midió con este veto: sin los vetos de FOMC e IPC su neto incluye el 0 (+9.1 pb [−1.2; +20.2]) [CÁLCULO, 11 §3] | ✅ veto por riesgo, no por edge |
| B4 | **Tercil de volatilidad** | ATR14/precio de D−1 frente a los 365 días previos | Bajo 36-38 %, medio 27-28 %, alto 28-31 % | Ninguna diferencia entre terciles es significativa y todas quedan fuera de Holm. ORB-DIR de BTC: bajo +0.420 R [+0.150; +0.709] (n 571), alto +0.183 R [−0.093; +0.466] (n 423). En M1 de ETH el tercil alto supera al bajo: +19.1 pb [−4.2; +43.2] (n 465) frente a +16.6 pb [+0.6; +32.6] (n 540) | ⚠️ reductor |
| B5 | **Tendencia diaria** | Cierre de D−1 frente a su SMA50 | Alcista 52-54 % | En el ORB no separa: la diferencia cambia de signo entre BTC y ETH. En M1, los días bajistas dan más: ETH +36.9 pb [+18.8; +55.2] (n 686) frente a +8.9 pb [−5.2; +23.5] en los alcistas; BTC +19.2 [+4.4; +34.8] frente a +6.1 [−5.2; +16.9]. Es uno de ~2 800 t publicados sin corrección | ⚠️ *post hoc* |
| B6 | **Inside day** | Vela diaria UTC de D−1 dentro de la de D−2 | 14.6-15.3 % | ORB-DIR +0.546 R [+0.036; +1.117] (BTC, n 221) y +0.618 R [+0.184; +1.096] (ETH, n 231), pero no se distingue de días al azar (p de filtro 0.126 y 0.106) | ⚠️ |
| B7 | **Gap de NY** | Movimiento desde el último cierre de NYSE hasta la apertura, en ATR | \|gap\| ≥ 0.25: 59-60 % | Con gap, el ORB rinde **peor** que en días al azar (p de filtro 0.78-0.98). Sin gap, ORB-DIR de BTC +0.505 R [+0.238; +0.813] (n 596; p de filtro 0.021); también BTC BRK (0.019) y SOL BRK (0.025), todo sin corrección | 🗑️ como filtro positivo; ⚠️ *post hoc* la versión inversa |
| B8 | **Fin de semana** | Sábado y domingo UTC | 2/7 | Volatilidad del 70 % (BTC; 61-84 % según subperiodo), 76 % (ETH) y 80 % (SOL) de la de entre semana; sin efecto lunes (BTC +22.6 pb [−17.7; +63.1]). El ORB UTC del fin de semana pierde con fuerza: BTC DIR −0.342 R [−0.542; −0.111], ETH DIR −0.492 R [−0.661; −0.291] | ✅ (para no operar) |
| B9 | **Funding extremo** | Funding de la liquidación anterior ≥ 0.03 %, o percentil de F̄_3d ≥ 95, o APR > 50 % | — | Tras F ≥ 0.03 % la hora siguiente **sube**: BTC +8.1 pb [−1.1; +16.7] (n 473), ETH +13.9 [+3.3; +25.5] (n 570), SOL +22.7 [+7.2; +38.3] (n 498). Es lo contrario de "crowding → caída" a 1 h. Descriptivo y fuera de Holm. El funding local coincide con el oficial en el 100 % de los eventos (H14), así que ya se puede usar | ⚠️ |
| B10 | **Tras un shock ≥ 4σ** | Retorno de 15 min ≥ 4σ (σ de 30 días desplazada) en las últimas 4-24 h | 1 233 shocks en BTC en 6 años (629 al alza, 604 a la baja) | Tras una subida extrema, continuación a 24 h (hacerle fade: BTC −53.3 pb, Holm 0.068; ETH −73.8 pb, Holm 0.039), concentrada en 2020-21 (BTC −127.0 pb [−205.1; −44.3]; en 2022-23, −21.1 [−81.8; +37.3]). Tras una caída, rebote a 4 h solo en SOL (+86.1 pb, Holm 0.023; en 2024-26, +51.2 pb [+5.0; +96.8], n 202), con sesgo de supervivencia | ⚠️ |
| B11 | **Ventana de liquidación de funding** | 00/08/16 UTC, o según `fundingIntervalHours` | 3 al día | No se distingue de otras horas: +0.14 pb frente a +0.39 pb (BTC) | 🗑️ como señal |
| B12 | **Vencimiento de derivados de cripto** (CME y Deribit) | CME (futuro de BTC): último viernes del mes, liquidación a las 16:00 de Londres. Deribit: cada viernes a las 08:00 UTC; mensual el último viernes; trimestral el de marzo, junio, septiembre y diciembre (`config/calendars/expiries.csv`) | Mensual 72 sesiones (4.8 %); trimestral 24 | Sesión de NY más tranquila (×0.81 [0.61; 1.04] en BTC y ×0.69 [0.54; 0.88] en ETH frente al resto), pero frente a otros viernes ×0.94 [0.69; 1.26] y ×0.78 [0.58; 1.05]: parece efecto viernes. Ningún setup cambia: ORB-DIR +0.25 R [−0.38; +1.05] (BTC) y −0.14 R [−0.62; +0.37] (ETH); M1 −7.3 pb [−46.7; +35.3] y +0.2 pb [−44.4; +46.1]. Solo la ventana de Deribit de los trimestrales (07:30-08:00 UTC, fuera de la sesión) se mueve más: ×2.01 [1.09; 3.25] y ×1.74 [1.06; 2.60]. Sin detector en el esquema [11 §6] | ⚠️ descriptivo, sin uso |
| B13 | **NFP** (informe de empleo de EE. UU.) | Calendario (08:30 ET) | 69 sesiones con datos (≈4.6 %) | La media hora del dato se mueve más: ×2.24 [1.43; 3.32] (BTC) y ×1.70 [1.07; 2.56] (ETH). La sesión de NY no: ×0.97 [0.76; 1.21] y ×0.86 [0.66; 1.11]. Ningún setup cambia de forma significativa: M1 −22.0 pb [−67.1; +24.3] (BTC) y +2.5 pb [−55.6; +61.5] (ETH); ORB-BRK de BTC −0.41 R [−0.82; +0.09]. No se veta: el riesgo de la vela del dato es menor que el del IPC y queda fuera de la sesión [11 §6] | ⚠️ medido, sin veto |

**No evaluados en cripto:** el vencimiento semanal de Deribit, el opex y la cuádruple hechicería de acciones, el
cambio de mes y las vísperas y días posteriores a un festivo de NYSE. No se usan.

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
| **Velas intradía** | Investigación: SPY 1m de 2000-01-03 a 2026-04-09 (falta agosto de 2016; se quitan 15 318 duplicados exactos); QQQ 1m SIP de 2024-08-22 a 2026-08-21 (501 sesiones, 100 % de los minutos RTH); CFD Dukascopy US100 15m de 2013-09 a 2023-09 (2 514 sesiones RTH; el archivo tiene exactamente 200 000 filas, quizá un tope de exportación). Operativa: exportar las velas del broker desde la demo | Perpetuos 15m de 2020-09-01 a 2026-09-09, sin velas de relleno ni duplicados. La fuente es un repositorio de terceros (su parquet no coincide con el sha256 de su propio manifiesto), pero el contraste con data.binance.vision (H14) da OHLC idéntico en las 1 054 663 velas de BTC, ETH, SOL, BNB y XRP; el volumen difiere en milésimas en el 4-18 % de las velas [CÁLCULO, `CONTRASTE_DATOS_OFICIALES.md`]. Bloqueados sin mirar: spot de BTC y ETH de 2017-08 a 2020-08 y perpetuos desde el 2026-09-11 (`HOLDOUT_LOCK.md`) | Las barras de MT5 son de **Bid**: en los cortos hay que sumar el spread [EVIDENCIA, sin probar en un terminal]. El CFD no es el índice (base, horario). Cripto: universo superviviente | Señal y backtest, con los precios **del broker donde se opera** |
| **Volumen** | QQQ: volumen real. CFD: `tick_volume` cuenta cambios de precio, no volumen. Dukascopy: columna sin auditar | Volumen en moneda base. El volumen comprador taker y el número de operaciones no están en los CSV locales | En el CFD no hay volumen real | Señales de volumen en US100: 🔒 |
| **Niveles** (máximo/mínimo previo, pre-market, VWAP) | Se calculan con M1 de RTH | Se calculan | El cálculo es fiable; como señal son 🗑️ | Solo como referencia o diagnóstico |
| **Calendario de sesión** | `config/calendars/xnys_sessions.csv`: 2 010 sesiones de 2020-01-02 a 2027-12-31, con medias jornadas y vísperas (`exchange_calendars` 4.11.1) | El mismo, para la apertura de NY | Válido hasta el 2027-12-31, con revisión antes del 2027-01-02. Si caduca o un sha256 no coincide, `scripts/build_calendars.py check` devuelve 1 y no se opera (D1) [CÁLCULO, `config/calendars/meta.json`] | Obligatorio |
| **Calendario macro** | `config/calendars/us_events.csv`: FOMC, IPC y NFP de 2020-09 a 2027-12 (233 filas); vencimientos en `expiries.csv` | El mismo | FOMC: 58 fechas verificadas con la Fed. IPC y NFP: 66 verificadas y 21 en estado "verificar" cada uno, porque bls.gov devolvió 403; una fila "verificar" cuenta como evento real para los vetos. Coincide con las 48 FOMC y 71 IPC que usó la investigación [CÁLCULO, `config/calendars/README.md`] | Vetos y subgrupos vigilados |
| **Datos de las 10:00, discursos de la Fed, resultados** | Sin fuente en el repo | — | — | 🔒 hasta tener un calendario automatizable |
| **Spread y bid/ask** | Sin histórico: se mide en los logs de la demo. El spread del NAS100 se ensancha en la apertura, de 0.7 a 4.2 puntos (≈1.5-1.7 pb) [EVIDENCIA secundaria] | Solo en vivo (`bookTicker`) | Sin histórico, la puerta de spread y la versión del ORB se calibran en la demo | Puertas de coste |
| **Funding** | — | Muestreado a las 00/08/16 UTC. Coincide con el oficial de data.binance.vision en el 100 % de los eventos de BTC, ETH, SOL, BNB y XRP (H14); faltan 6 eventos de SOL de 2022-11 (intervalos de 2 h durante la quiebra de FTX). El 49.9 % de ceros de BNB también está en el dato oficial | Verificado de 2020-09 a 2026-08 [CÁLCULO, `CONTRASTE_DATOS_OFICIALES.md`] | Coste en el backtest; filtro de crowding ⚠️ |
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
  - sesiones, medias jornadas, vísperas y cierres extraordinarios de XNYS desde `config/calendars/xnys_sessions.csv`,
    generado con `exchange_calendars` 4.11.1; nunca con horas escritas a mano;
  - eventos FOMC (14:00 ET), IPC y NFP (08:30 ET) desde `config/calendars/us_events.csv`; vencimientos desde
    `expiries.csv`. Una fila en estado "verificar" cuenta como evento real para los vetos;
  - cada día, antes de operar, `python3 -I scripts/build_calendars.py check`. Si devuelve 1 (hoy es posterior a
    `valid_until`, o un sha256 no coincide), **no se opera**.
- **Vigencia:** válido hasta el **2027-12-31**, con revisión antes del **2027-01-02** (`config/calendars/meta.json`).
  Se regenera cada mes, y el año 2028 se añade antes del 2027-12-31 [CÁLCULO, `config/calendars/README.md`].
- **Datos y plataforma:** `config/calendars/` (único que lee el motor; las copias de `09_cripto/` caducaron).
  Ambas plataformas.
- **Sirve en:** todos los días; es la base de todos los tipos de día. **Falla en:** los eventos no programados. En
  SPY 2020-26, el 80 % de los 100 mayores movimientos de 5 minutos cae fuera de las ventanas de FOMC e IPC (85 de los
  100 son de 2022 y de 2025), coherente con el 75 % que daba la investigación original [CÁLCULO, verif. C;
  CÁLCULO†]. Por eso además hace falta el stop en el servidor (S1).
- **Evidencia:** las medias jornadas (15 en el periodo; próximas el 2026-12-24 y el 2027-11-26) y el cierre
  extraordinario del 2025-01-09 están confirmados [CÁLCULO, verif. A]. FOMC: 58 fechas verificadas con la Fed. IPC y
  NFP: 66 verificadas y 21 en estado "verificar" cada uno, porque bls.gov devolvió 403; en 132 de las 142 fechas
  pasadas se ve el pico de las 08:30 en SPY. Las fechas de 2020-26 coinciden con las 48 de FOMC y las 71 de IPC que
  usó la investigación [CÁLCULO, `config/calendars/README.md`].
- **Costes:** ninguno. **Automatizable:** sí. Que el motor llame a `check` cada día es trabajo de la spec 011
  [VERIFICAR número].

**D2 · Gap de apertura medido en ATR** · ✅ en US100 · 🗑️ en cripto
- **Lógica:** en acciones, un gap grande es información de la noche que la subasta incorpora de golpe, y la apertura
  de esos días sigue con inercia. En cripto no hay subasta: el "gap" es precio ya negociado durante 17 horas.
- **Reglas:** gap = (apertura regular de D − cierre regular de D−1) / ATR14 de D−1. "Con gap" si |gap| ≥ 0.25. En
  US100 se calcula como en U1 (H15): ATR14 de Wilder sobre la sesión regular, con las velas M1 del broker. Nunca con las
  velas D1 del CFD, que son de 24 h.
- **Datos:** velas M1 del CFD del broker, no de Yahoo.
- **Sirve en:** días de tendencia tras noticias nocturnas (US100). **Falla en:** días sin gap; en cualquier día en
  cripto.
- **Evidencia en US100** [CÁLCULO, verif. A, `verify_open_setups.py` y `verify_cfd_megacaps.py`; IC95 de 13 §5]:

  | Serie | Versión del ORB | Con gap [IC95] | Sin gap [IC95] | Placebo de filtro | Subperiodos con gap [IC95] |
  |---|---|---|---|---|---|
  | SPY 2001-26, rango de 5 min | Ruptura | +0.127 R [+0.044; +0.211] (n 3 045, +3.6 pb) | −0.103 R [−0.176; −0.026] | p < 0.001 | +0.107 [−0.051; +0.271] / +0.092 [−0.025; +0.211] / +0.202 [+0.046; +0.361] |
  | SPY 2001-26, rango de 5 min | Dirección | +0.191 R [+0.085; +0.303] (n 2 987, +4.1 pb) | −0.055 R [−0.153; +0.043] | p < 0.001 | +0.204 [−0.009; +0.429] / +0.193 [+0.040; +0.351] / +0.175 [−0.013; +0.374] |
  | CFD US100 2013-23, rango de 15 min | Ruptura | +0.153 R [+0.065; +0.243] (n 1 234) | −0.024 R [−0.103; +0.059] | p 0.0025 | +0.166 [+0.005; +0.335] / +0.174 [+0.011; +0.343] / +0.125 [−0.012; +0.266] |
  | CFD US100 2013-23, rango de 15 min | Dirección | +0.115 R [+0.008; +0.227] | −0.026 R [−0.131; +0.086] | p 0.042 | +0.212 [−0.004; +0.440] / +0.082 [−0.107; +0.280] / +0.069 [−0.094; +0.236] |
  | QQQ 2024-26, rango de 5 min | Ruptura / dirección | +0.114 R [−0.098; +0.333] / +0.143 R [−0.111; +0.407] (n 257) | +0.039 [−0.213; +0.313] / +0.314 [−0.144; +0.845] | p 0.31 / 0.72 | — |

  - Las cifras del borrador (+0.172 R con t 3.92 en SPY y +0.241 R con t 3.89 en el CFD) no se reproducen y se
    sustituyen por estas. El patrón sí se reproduce.
  - Ningún subperiodo cambia de signo, pero varios IC incluyen el 0: con ≈1 000 operaciones por tercio, el efecto es
    del tamaño del ruido.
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
- **Reglas:** máximo de D−1 ≤ máximo de D−2 y mínimo de D−1 ≥ mínimo de D−2 (sesión regular en US100; vela diaria
  UTC en cripto).
- **Evidencia en US100** [CÁLCULO, verif. A; IC95 de 13 §5]:
  - SPY, ruptura: +0.252 R [+0.064; +0.444] (n 669), frente a −0.02 R el resto de días. La versión de dirección
    (+0.327 R), los subperiodos y el neto con 2 pb (+0.115 R) solo tienen t (de 1.1 a 2.6): sin IC95 por bootstrap
    [VERIFICAR].
  - CFD US100 (rango de 15 min): +0.160 R y +0.133 R, con t 1.65 y 1.06 y p de filtro 0.13 y 0.22: no se distinguen
    del 0.
  - **Clave:** el inside day **sin gap** da +0.069 R [−0.207; +0.374] (n 290) en SPY y −0.029 R [−0.258; +0.208]
    (n 120) en el CFD. Lo que funciona son los inside days que además tienen gap; por sí solo no añade nada.
  - El +0.361 R (t 3.37) del borrador no se reproduce. US500 no se comprobó.
- **Evidencia en cripto:** ORB-DIR de NY +0.546 R [+0.036; +1.117] en BTC (n 221) y +0.618 R [+0.184; +1.096] en ETH
  (n 231), pero no se distingue de un subconjunto al azar del mismo tamaño (p de filtro 0.126 y 0.106) [CÁLCULO, 11 §7].
- **Uso:** ninguno en las combinaciones por defecto. Como sub-filtro del gap sería un ensayo nuevo con ≈25 días al
  año. **Automatizable:** sí.

**D4 · Detector de open drive (US100)** · ⚠️
- **Lógica:** si la primera media hora va en una dirección sin retroceder, es un día de tendencia.
- **Reglas:** de 09:30 a 10:00 no retrocede más de 0.05 ATR, y a las 10:00 está ≥ 0.20 ATR a favor.
- **Evidencia** [CÁLCULO, verif. A; IC95 de 13 §5]: SPY 2001-26 +0.178 R [+0.093; +0.265] (n 1 018), pero en 2020-26
  +0.046 R [−0.103; +0.199]. En días sin gap ni inside day, que es donde se usaría, +0.104 R [−0.026; +0.242] y ≈0
  desde 2020. QQQ 2024-26: +0.147 R (n 124, t 1.23: el IC incluye el 0), con una frecuencia del 25.5 % [21.8; 29.6] y
  no del 16 %.
- **Automatizable:** sí, pero la entrada de las 10:00 coincide con los datos de las 10:00 (U6, 🔒).

**D5 · Tercil de volatilidad** · ⚠️ como reductor
- **Lógica:** cuando todo se mueve mucho, la apertura informaría menos.
- **Reglas:** x = ATR14/precio de D−1; tercil según los cortes 33 y 67 de x en los 365 días previos.
- **Evidencia (cripto, descriptiva)** [CÁLCULO, 09; verif. B; IC95 de 11 §7]: ORB-DIR de BTC +0.420 R [+0.150; +0.709]
  (n 571) en el tercil bajo frente a +0.183 R [−0.093; +0.466] (n 423) en el alto. Pero los ejemplos se eligieron: en
  M1 de ETH el tercil alto supera al bajo (+19.1 pb [−4.2; +43.2] frente a +16.6 pb [+0.6; +32.6]), en ETH DIR y BTC
  BRK el mejor tercil es el medio, ninguna diferencia es significativa y todo queda fuera de Holm. En neto, el tercil
  alto penaliza menos porque su stop es más ancho. En US100 no se midió [VERIFICAR].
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

**D7 · Sesión de cripto: apertura de NY frente a 00:00 UTC** · ✅ BTC y ETH · ⚠️ BNB · 🗑️ SOL y XRP · 🔒 otras
- **Lógica:** el flujo de EE. UU. (ETF, CME, mesas) llega con la apertura de NYSE. La medianoche UTC es solo el
  corte de la vela diaria de Binance.
- **Reglas:** la sesión empieza en la apertura de NYSE según XNYS, y solo en días hábiles.
- **Evidencia:**
  - placebo de hora (B1) [CÁLCULO, reproducido byte a byte por el verif. B];
  - la hora de las 14 UTC tiene ×1.38 (BTC), ×1.30 (ETH) y ×1.23 (SOL) la volatilidad media [CÁLCULO];
  - Kaiko (2024) documenta que el **volumen** y la liquidez se concentran en la apertura y el cierre de EE. UU. tras los
    ETF; Eross, McGroarty, Urquhart y Wolfe (RIBAF 2019) sitúan picos de volatilidad en las aperturas de las bolsas
    [EVIDENCIA];
  - **por moneda** [CÁLCULO, 09 y 11 §4]: en BTC y ETH sobreviven a Holm el ORB bruto y M1 de ETH. En BNB, M1 da
    +13.8 pb [+4.4; +23.8] bruto (placebo de hora en el percentil 100), pero no pasa Holm (0.404) y su neto mixto
    incluye el 0 (+4.8 pb [−4.6; +14.8]): ⚠️. En SOL y XRP el ORB de NY no se distingue del azar y M1 de XRP da
    −2.9 pb [−18.5; +11.9]: 🗑️. Las otras 5 monedas del top 10 (ADA, DOGE, AVAX, LINK y DOT) no tienen datos intradía
    locales: 🔒.
- **Automatizable:** sí.

**D8 · Funding y crowding** · ⚠️
- **Lógica:** cuando muchos están largos con apalancamiento, el funding sube y aumentaría el riesgo de caída brusca.
- **Reglas:** crowding si el percentil de F̄_3d en 365 días es ≥ 95, o si su APR es > 50 %. El intervalo se lee
  por símbolo (`fundingIntervalHours`); nunca se asumen 3 pagos al día.
- **Evidencia:**
  - el funding local coincide con el oficial de data.binance.vision en el 100 % de los eventos de BTC, ETH, SOL, BNB y
    XRP (H14). Faltan 6 eventos de SOL de 2022-11, y el 49.9 % de ceros de BNB también está en el dato oficial
    [CÁLCULO, `CONTRASTE_DATOS_OFICIALES.md`];
  - una carry alta predice caídas (BIS WP 1087) [EVIDENCIA];
  - BitMEX no encuentra poder predictivo sobre las 8 h siguientes [EVIDENCIA];
  - "el funding se queda en el 0.01 % el ~78 % del tiempo" (fuente secundaria) lo contradicen los datos: el de BTC está
    exactamente en 0.0100 % en el 32.4 % [31.3; 33.5] de las liquidaciones, ningún trimestre llega al 70 % y el 54 %
    está por debajo [CÁLCULO, verif. B; 11 §7];
  - tras un funding alto, la hora siguiente **sube** (B9);
  - el overlay FVETO no se llegó a probar: el panel lo cerró (1/5). En BRK4H, el filtro de funding dio p 0.030, que tras
    Holm queda en 0.091 [CÁLCULO].
- **Uso:** veto de largos nuevos o reducción, nunca señal. Ya se puede calcular con datos verificados; sigue en ⚠️
  porque ninguna prueba propia muestra que mejore algo. **Automatizable:** sí.

**D9 · Shock de 15 minutos ≥ 4σ** · ⚠️ como filtro
- **Reglas:** retorno de 15 min de al menos 4σ (σ de los 30 días previos, desplazada), separado al menos 4 h del
  anterior del mismo signo. Entrada en la apertura de la vela siguiente.
- **Evidencia** [CÁLCULO, 09; verif. B; IC95 de 11 §7]: ver B10. Tras una subida extrema hay continuación (hacerle fade
  pierde), pero solo ETH pasa Holm (0.039; BTC 0.068), y se concentra en 2020-21: fade a 24 h de BTC −127.0 pb
  [−205.1; −44.3] y de ETH −242.8 pb [−365.2; −124.9], frente a −21.1 [−81.8; +37.3] y −21.7 [−96.0; +56.5] en 2022-23.
  Incluye la deriva (+8.6 pb a 24 h). Tras una caída, solo el rebote de SOL a 4 h sobrevive a Holm.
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
- **Versiones.** Se preregistra **una**; cada versión extra es un ensayo [CÁLCULO, verif. A,
  `arith_post_verificacion.py`; IC95 de 13 §5]:

  | Versión | Rango | Entrada | Bruto [IC95] | Stop mediano [IC95] | Coste de equilibrio [IC95] | Neto con 0.64 pb [IC95] | Neto con 1.6 pb [IC95] |
  |---|---|---|---|---|---|---|---|
  | **E1-15R** (C11) | 09:30-09:45 | Órdenes stop en el máximo y en el mínimo; solo el primer disparo | CFD US100 2013-23: +0.153 R [+0.065; +0.243] (n 1 234) | 43.7 pb [42.6; 44.8] | **5.8 pb [2.5; 9.3]** | +0.136 R [+0.048; +0.226] | +0.111 R [+0.023; +0.201] |
  | E1-5R (C2) | 09:30-09:35 | Igual | SPY 2001-26: +0.127 R [+0.044; +0.211] | 18.3 pb [17.9; 18.8] | 2.1 pb [0.7; 3.5] | +0.088 R [+0.005; +0.172] | +0.030 R [−0.053; +0.115] |
  | E1-5D (C12) | 09:30-09:35 | A mercado a las 09:35, en el color de la primera vela | SPY 2001-26: +0.191 R [+0.085; +0.303]. En el CFD (15 min): +0.115 R [+0.008; +0.227], y decae | 13.5 pb [13.2; 13.8] | 2.0 pb [0.9; 3.2] | +0.131 R [+0.025; +0.243] | +0.041 R [−0.065; +0.153] |

- **Reglas comunes:**
  - solo si |gap| ≥ 0.25 ATR (D2, con el ATR de U1). Ni FOMC, ni media jornada, ni festivo. Los días de IPC y NFP se
    operan y se publican aparte (U5);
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
- **Rentabilidad al tamaño prescrito** (0.20 % de riesgo; Mesa, pregunta 3): C11 +3.37 % del capital al año
  [+1.34; +5.45]; C2 +2.16 % [+0.23; +4.16]; C12 +2.85 % [+0.75; +5.04] [CÁLCULO, `rentabilidad_y_potencia.md`].
- **Puntuación de decisión:** el 80.5 % del borrador no es reproducible (se perdieron el script y la regla) y ya no se
  usa (§7.4).
- **Automatizable:** sí (`03_metatrader5.md`, R4). El conector que envía órdenes es la spec 005.

**E2 · Open drive a las 10:00 (US100)** · ⚠️
- **Reglas:** si a las 10:00 se cumple D4 y ese día no hubo ORB, se entra a las 10:00 a favor del movimiento, con
  stop en el extremo de los primeros 30 minutos, sin objetivo y con cierre a las 15:55.
- **Evidencia:** D4. En los días sin gap, que son los únicos en que se usaría, no tiene respaldo (+0.104 R
  [−0.026; +0.242]; ≈0 desde 2020).
- **Costes:** su stop mediano es más ancho (38.6 pb en SPY frente a 12.7-17.1 pb del ORB-5; 57.3 pb en QQQ), así que
  el coste en R es 2-3 veces menor [CÁLCULO, verif. A]. Pero entra justo cuando salen los datos de las 10:00, con más
  volatilidad y spread.
- **Automatizable:** sí. No está en ninguna combinación preregistrada.

**E3 · ORB de la apertura de NY en BTC y ETH (velas de 15 min)** · ⚠️ (bruto ✅ en BTC y ETH; ruptura con entrada maker 🗑️; SOL, BNB y XRP 🗑️)
- **Lógica:** la misma idea que E1, aplicada a la llegada del flujo de EE. UU. a cripto.
- **Reglas:**
  - **ORB-DIR**: dirección = color de la vela de 09:30-09:45 ET; entrada en la apertura de la siguiente; stop en el
    extremo opuesto.
  - **ORB-BRK**: stop de compra en el máximo y de venta en el mínimo; solo el primer disparo; stop en el otro lado.
  - En los dos: sin objetivo y cierre al cierre de NYSE (en vivo, 1 vela antes).
- **Evidencia** [CÁLCULO, 09 §4.2, reproducido byte a byte; entrada maker simulada por el verif. B; Holm de la familia
  ampliada de 126 ensayos e IC95 de 11 §7]:

  | Setup | Bruto R [IC95] | p de Holm (126) | Neto mixto (9 pb) si todas las entradas fueran maker | Neto taker (14 pb) [IC95] | Con la orden límite simulada (llenado [IC95]; neto por sesión [IC95]) |
  |---|---|---|---|---|---|
  | ORB-DIR BTC | +0.300 [+0.146; +0.461] | 0.027 | +0.043 | −0.101 [−0.252; +0.063] | Límite al cierre del rango: se llena el 97.3 % [96.3; 98.0]; −0.002 R [−0.144; +0.145] |
  | ORB-DIR ETH | +0.357 [+0.172; +0.534] | 0.010 | +0.141 | +0.021 [−0.161; +0.194] | 98.1 % [97.3; 98.7]; **+0.119 R [−0.062; +0.291]** |
  | ORB-BRK BTC | +0.231 [+0.117; +0.357] | 0.017 | +0.073 | −0.015 [−0.130; +0.108] | Límite en el nivel roto: se llena el 27.2 % [25.0; 29.5]; +0.001 R [−0.051; +0.056] |
  | ORB-BRK ETH | +0.248 [+0.137; +0.367] | 0.006 | +0.117 [+0.008; +0.235] | +0.044 [−0.065; +0.162] | 26.8 % [24.6; 29.1]; −0.027 R [−0.083; +0.038] |

  - **En las condiciones de C13** (sin FOMC ni IPC, salida a las 15:45, modelo de llenado), el ORB-DIR de ETH con
    límite (C4b) da +0.157 R por sesión [−0.017; +0.341]; con costes ×2, −0.055 R; con una vela de retraso,
    −0.035 R [−0.152; +0.082] [CÁLCULO, 11 §3.3].
  - **Por qué falla el maker en la ruptura:** la orden límite en el nivel roto solo se llena si el precio vuelve a él,
    y eso pasa sobre todo en las rupturas que fallan: de las llenadas, salen por stop el 66.2 % [61.4; 70.6] en ETH y
    el 60.5 % [55.7; 65.1] en BTC. Es la selección adversa documentada en el BTCUSDT de Binance: 232 897 órdenes maker
    con correlación negativa entre la probabilidad de llenado y el retorno posterior (Albers, Cucuringu, Howison y
    Shestopaloff, arXiv 2502.18625) [EVIDENCIA]. En la versión de dirección, las órdenes que no se llenan son las
    mejores: +1.43 R [+0.06; +3.10] en ETH (n 29) y +2.03 R [+0.28; +4.17] en BTC (n 41).
  - **Depende de la cola:** la operación mediana pierde −1 R y sale por stop el 62-72 % de las operaciones. Sin el 1 %
    mejor (unas 15 operaciones), la media cae a +0.095-0.133 R (ORB-DIR de BTC +0.097 [−0.016; +0.223]); sin el 5 %
    mejor, es negativa en los cuatro (de −0.166 a −0.271 R). Sí sobrevive a la winsorización 1-99 (de +0.180
    [+0.089; +0.287] a +0.273 [+0.144; +0.430]).
  - **El edge está en los primeros 15 minutos:** con una vela de retraso, el ORB-DIR de BTC da −0.165 R neto taker
    [−0.327; −0.008] (n 1 190) y el de ETH −0.005 R mixto [−0.155; +0.161].
  - **Se debilita:** mismo signo en 2020-21, 2022-23 y 2024-26, pero por año: BTC BRK 2025 +0.075 R [−0.142; +0.294],
    BTC DIR 2025 +0.165 R [−0.173; +0.584], ETH BRK 2024 +0.084 R [−0.159; +0.342]. En 2024-26 el ORB-DIR de BTC baja a
    +0.197 R [−0.002; +0.416] y a −0.139 R neto taker [−0.336; +0.077]. Placebo de dirección: p 0.0065 (BTC) y 0.002
    (ETH).
  - **Otras monedas: 🗑️** [CÁLCULO, 09 y 11 §4]. SOL: dirección +0.078 R [−0.060; +0.228], placebo de dirección
    p 0.650; ruptura +0.139 R [+0.020; +0.249] bruto, Holm 0.871. BNB y XRP: el bruto no se distingue del azar
    (+0.082 a +0.118 R, con IC que incluyen el 0) y el neto taker pierde con IC que excluye el 0 (BNB DIR −0.333 R
    [−0.483; −0.175]; XRP BRK −0.122 R [−0.227; −0.015]).
- **Costes** [CÁLCULO, 09 y verif. C]:
  - stop mediano: BTC 47 pb (DIR) y 65 pb (BRK); ETH 56 y 81 pb. Al stop mediano el coste es de 0.049-0.085 R con
    maker y de 0.17-0.30 R con taker; **de media por operación**, de 0.058-0.115 R y de 0.20-0.40 R;
  - en un año, el ORB-DIR de BTC suma 75.5 R de bruto frente a 101.0 R de coste taker y 64.8 R mixto. El escenario
    "maker" (28.5 R) es inalcanzable, porque los stops y las salidas por tiempo son órdenes a mercado;
  - la puerta F1 (coste/R ≤ 0.10) con coste mixto solo deja pasar el 15.8 % [14.0; 17.7] de las sesiones de BTC DIR y
    el 25.7 % [23.6; 28.0] de las de ETH, y son las de stop más ancho, cuyo bruto es ≈0. **F1 elimina justo las
    sesiones con edge.**
- **Apalancamiento:** con riesgo de 0.20-0.25 % y sin tope, el nocional pasa de 1x en el 11.9-19.5 % de las sesiones
  de BTC DIR (máximo 8-10x) y en el 7.9-13.5 % de las de ETH DIR [CÁLCULO, verif. C; IC95 de 11 §7]. Hace falta el
  tope P3.
- **Rentabilidad al tamaño prescrito** (C4b, 0.10 % de riesgo): +3.27 % del capital al año [−0.80; +7.70]
  [CÁLCULO, `rentabilidad_y_potencia.md`].
- **Automatizable:** sí: límite post-only (GTX) con caducidad de 1 vela y stop `STOP_MARKET` con `reduceOnly` por
  `POST /fapi/v1/algoOrder`.

**E4 · M1: momentum de la primera hora de EE. UU. (cripto)** · ✅ el bruto en ETH · ⚠️ la versión con stop (C13) · ⚠️ BTC y BNB · 🗑️ XRP
- **Reglas:** el signo del retorno de la primera hora de la sesión de NY (09:30-10:30 ET) fija la posición desde las
  10:30 hasta el cierre de NYSE (en vivo, 1 vela antes). En la investigación de 09, sin stop.
- **Evidencia del bruto** [CÁLCULO, 09 §4.4; verif. B; IC95 de 11 §7]:
  - **ETH:** +21.8 pb [+10.6; +33.0] (n 1 498), Holm 0.019 en la familia de 126 ensayos, permutación p 0.000, placebo
    de hora en el percentil 100. Robusto: con una vela de retraso, +20.2 pb [+9.5; +31.1]; saliendo una vela antes,
    +20.5 [+9.4; +31.8]; winsorizado, +22.3 [+12.0; +33.2]; sin el 1 % mejor, +13.3 [+3.0; +24.3]; mediana +6.2 pb
    [−3.0; +14.7].
  - **Por año, ETH** (el borrador decía "positivo todos los años"): 2020 +1.8 [−32.3; +36.3]; 2021 +26.3 [−5.7; +60.7];
    2022 +46.1 [+14.0; +78.3]; 2023 +5.3 [−15.1; +26.1]; 2024 +16.0 [−8.2; +41.5]; 2025 +33.0 [+1.4; +65.5]; 2026
    +5.4 [−18.2; +29.8]. La media es positiva cada año, pero solo 2022 y 2025 excluyen el 0.
  - **BTC:** +12.0 pb (Holm 0.726). Frágil: sin el 1 % mejor, +4.8 [−3.8; +13.5]; en 2025, 0.0 [−19.5; +19.7]; neto
    mixto +3.0 [−6.0; +12.4].
  - **BNB:** +13.8 pb [+4.4; +23.8] (placebo de hora en el percentil 100), pero Holm 0.404 y neto mixto +4.8
    [−4.6; +14.8]. **XRP:** −2.9 pb [−18.5; +11.9] [CÁLCULO, 11 §4].
  - Shen, Urquhart y Wang (Financial Review 2022): la primera media hora predice la última, sobre todo en caídas
    [EVIDENCIA]. Ellos definen el día por volumen, y su análogo a las 00:00 UTC aquí no da nada: la coincidencia es
    cualitativa.
- **La versión operable, con stop de catástrofe (C13; ensayo M1_OPER-01)** [CÁLCULO, 11 §3]:
  - reglas: solo días completos de NYSE sin FOMC ni IPC; señal = signo de cierre(10:15-10:30) / apertura(09:30) − 1;
    entrada con límite post-only al cierre de la primera hora, válida una vela; stop a 1 ATR14 diario de D−1 desde la
    entrada (ATR de Wilder sobre las velas diarias UTC del perpetuo); salida a las 15:45 ET;
  - bruto +22.5 pb [+11.6; +34.8] y **neto mixto +13.8 pb [+3.0; +26.1]** por sesión (n 1 371); Holm 0.010. Con
    entrada taker en todas las sesiones, +10.6 [−0.4; +22.8];
  - el stop pasa su criterio: cuesta −1.6 pb [−4.4; +0.9], salta en el 1.9 % [1.3; 2.7] de las operaciones y su
    mediana está a 545 pb. Corta solo colas raras;
  - el llenado simulado es del 98.0 % [97.1; 98.6]. Las no llenadas son las que salen disparadas a favor (+98.1 pb
    [+45.9; +157.3], n 27): la selección adversa cuesta ≈1.8 pb por sesión;
  - robustez: una vela de retraso +12.4 [+1.8; +23.8]; costes ×2 +5.0 [−5.8; +17.3]; sin el 1 % mejor +5.6
    [−4.6; +16.2];
  - subperiodos (bruto): 2020-21 +27.5 [−1.1; +55.5]; 2022-23 +23.9 [+5.5; +41.4]; 2024-26 +19.2 [+3.6; +35.8]. Mismo
    signo; el neto de cada subperiodo, por separado, incluye el 0.
- **Tres avisos de C13** [CÁLCULO y OPINIÓN, 11 §3]:
  1. **Los vetos ayudan dentro de muestra.** Sin los vetos de FOMC e IPC, +9.1 pb [−1.2; +20.2]; en los 117 días con
     evento, −46.4 pb [−96.6; −1.6]. Esta comprobación no estaba preregistrada, y ya se sabía que M1 perdía esos días
     (B3): la mejora no es evidencia de edge.
  2. **DSR bajo.** Con N = 259 el Sharpe mínimo por sesión es 0.24 (0.16 con la varianza nula); C13 tiene 0.065.
     El nivel A del gate es inalcanzable (`GATE_INTRADIA.md`).
  3. **Muy poco dinero.** Con 0.10 % de riesgo y un stop de ≈5.4 % del precio, el nocional medio es 0.019 veces el
     capital: +0.40 % del capital al año [−0.04; +0.85].
- **Nivel:** el bruto de ETH ✅. La versión con stop (C13) cumple sus cuatro criterios preregistrados, pero queda ⚠️
  hasta que un verificador independiente la reproduzca; después, siempre en nivel C hasta la prueba con datos nuevos.
- **Costes:** stop ancho, así que el coste en R es pequeño. El neto mixto ya incluye la selección adversa simulada; la
  real se mide en la demo.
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

**E7 · Carry delta-neutral condicional** · ⚠️ sin ventaja (no es day trading)
- **Reglas:** comprar spot y vender el perpetuo por el mismo nocional cuando la APR de F̄_3d supera un umbral;
  salir si baja de otro umbral o si el basis cae por debajo de −0.2 %.
- **Evidencia:**
  - el funding ya está verificado: coincide con el oficial de data.binance.vision en el 100 % de los eventos (H14).
    Lo que antes era 🔒 ya se puede juzgar [CÁLCULO, `CONTRASTE_DATOS_OFICIALES.md`];
  - familia K1-K3: Sharpe fuera de muestra 0.145 [−0.534; +3.600], DSR 0.221 (N = 21) y PBO 1.000; su A_k positivo
    (+1.647) sale de solo 3 celdas. Con el funding ×0.5, el Sharpe pasa a −0.274. Nivel C del gate: solo paper
    [CÁLCULO, FINAL_REPORT];
  - una carry alta predice caídas (BIS WP 1087) [EVIDENCIA]. El survey según el cual el Sharpe del carry fue negativo
    en 2025 (Borri et al., arXiv 2510.14435) no se verificó [EVIDENCIA secundaria];
  - ida y vuelta de 0.30 % con taker en las cuatro patas (0.24 % con maker): con un funding de 0.03 % al día hacen
    falta 10 días solo para cubrir el coste [CÁLCULO, `04_futuros.md`].
- **Uso:** ninguno con dinero; como mucho, paper (C8).
- **Automatizable:** sí. Hoy no está implementado en el executor.

**E8 · Rebote tras un shock bajista** · ⚠️ no operable hoy
- **Evidencia** [CÁLCULO, 09 §4.7; verif. B]: a 4 h, BTC +19.1 pb y ETH +5.1 pb, no significativos. SOL +86.1 pb, que
  **sobrevive a Holm (0.023)**: +51.2 pb [+5.0; +96.8] en 2024-26 (n 202), +18.3 pb [−64.7; +105.0] en 2022-23 y
  −115.8 pb [−330.0; +70.2] a 24 h en 2022-23 [CÁLCULO, 11 §7].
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
  - estas cifras solo tienen t: el script de acciones no publica IC95 por bootstrap [VERIFICAR]. El veredicto no
    depende de ello: ninguna acción tiene un neto positivo significativo;
  - el universo se eligió con la lista de hoy, un sesgo de supervivencia a favor, y aun así no hay edge.
- **Uso:** registrar señales (NVDA, AAPL, MSFT, GOOGL, AMZN, AVGO, TSLA, META, AMD) sin enviar órdenes, si se quiere.
  ESMA limita el apalancamiento minorista en acciones a 5:1 [EVIDENCIA].

**E11 · Noise area de índices (Zarattini, Aziz y Barbon 2024)** · ⚠️ (pendiente de reproducción independiente)
- **Lógica:** si a media mañana el precio ya salió de la zona por la que suele moverse a esa hora, el día es de
  tendencia y se sigue. Es tendencia intradía, como E1, pero decidida cada media hora.
- **Reglas** (ensayo preregistrado, 13 §2.2):
  - cada 30 minutos desde las 10:00 se compara el precio con una banda alrededor de la apertura del día. El ancho es
    la media de 14 días del movimiento absoluto desde la apertura hasta esa misma hora;
  - largo si está por encima de la banda y del VWAP (precio medio ponderado por volumen del día); corto si está por
    debajo de los dos; si no, plano. Plano al cierre;
  - en US100 se usa el TWAP (precio medio por tiempo) en lugar del VWAP, porque el CFD no tiene volumen real;
  - se ejecuta en la apertura de la vela siguiente a la señal, sin apalancamiento (posición ±1).
- **Datos y plataforma:** SPY 1 min 2001-26, QQQ 2024-26 y CFD US100 2014-23. MT5; no probada en cripto.
- **Sirve en:** días de tendencia. **Falla en:** días de rango, en los que entra y sale; acierta solo el 43 % de los
  días que opera (el 63 %).
- **Evidencia** [CÁLCULO, 13 §2.3; pb por sesión, IC95 por bootstrap de sesiones]:
  - **SPY 2001-26:** bruto +3.63 pb [+2.46; +4.80] (n 6 160); Holm < 0.001 entre los 8 ensayos de H29; placebo
    p 0.0005; los 3 subperiodos con IC > 0. Neto +3.03 pb [+1.86; +4.20] con 0.64 pb y +2.13 [+0.96; +3.30] con 1.6 pb.
  - **CFD US100 2014-23 (con TWAP):** bruto +4.50 pb [+2.39; +6.57] (n 2 306); neto +3.94 [+1.83; +6.02] con 0.64 pb y
    +3.11 [+0.99; +5.18] con 1.6 pb. Coste de equilibrio 5.2 pb. Positivo los 10 años.
  - **QQQ 2024-26:** +4.06 pb [−0.66; +9.61] (n 482): mismo signo, sin potencia.
  - **Fuera de la muestra del paper:** antes (2001-07), +2.90 pb [+0.57; +5.34]; **después (2024-05 a 2026-04), +0.56 pb
    [−2.71; +3.99]** (n 480), igual que la réplica independiente de Paz Serpa (2026), con Sharpe 0.39 [EVIDENCIA
    secundaria]. Se debilita justo después de publicarse.
  - **Robustez** (no son ensayos): una vela de retraso, SPY +2.35 [+1.16; +3.54] y US100 +3.53 [+1.58; +5.45] netos
    con 0.64 pb; costes del CFD ×2, +2.43; con el coste de un ETF ×2 (4 pb), −0.12 [−1.30; +1.06].
  - **Depende de la cola:** el 5 % de las mejores sesiones aporta el 199 % del bruto en SPY y el 171 % en US100.
  - **DSR** (dentro de muestra, N = 242): 0.19 con la varianza empírica y 0.9997 con la nula. No llega al 0.95 del
    gate con la empírica.
- **Relación con C11:** las dos son tendencia intradía. Su resultado diario tiene una correlación de Spearman de 0.32
    [0.25; 0.38], y en los días de C11 la noise area gana más (+6.2 pb [+3.3; +9.2], frente a +2.8 [−0.1; +5.7]).
    Si se combinan, cuentan en parte como la misma apuesta en el presupuesto de la apertura (P7). No es un segundo
    setup para los días en que C11 pierde (Mesa, pregunta 2).
- **Nivel:** cumple todos los criterios de §1.3 salvo la reproducción independiente: ⚠️ hasta entonces. Cuatro
  salvedades [OPINIÓN]: el periodo posterior al paper es débil; en US100 se probó con TWAP; depende de pocas sesiones;
  y decide desde las 10:00, cuando salen datos sin calendario (U6, F6 🔒).
- **Costes:** coste de equilibrio 3.9 pb (SPY) y 5.2 pb (CFD), por encima del coste optimista del CFD.
- **Automatizable:** sí, con velas M1 del broker. No está en ninguna combinación: añadirla sería un preregistro nuevo.

**E12 · Momentum de la última media hora en índices (Gao, Han, Li y Zhou 2018)** · 🗑️
- **Reglas:** r1 = precio de las 10:00 / cierre de ayer − 1. Si r1 > 0, largo de 15:30 a 16:00; si r1 < 0, corto.
- **Evidencia** [CÁLCULO, 13 §2.3]: SPY 2001-26 +1.20 pb [+0.33; +2.08] (Holm 0.034), pero todo sale de antes de 2014:
  2001-13 +2.55 pb [+1.25; +3.89] y 2014-26 −0.23 pb [−1.30; +0.85]. QQQ 2024-26 +0.32 pb [−2.08; +2.73] y CFD US100
  +0.08 pb [−1.27; +1.47]. Coste de equilibrio 1.2 pb en SPY, por debajo del coste del CFD con el spread de la
  apertura. En cripto tampoco funciona (±1 pb; §4.7).
- **Uso:** ninguno.

**E13 · Tendencia con VWAP (Zarattini y Aziz 2023)** · 🗑️
- **Reglas:** velas de 1 min desde las 09:31: largo si la vela cerró por encima del VWAP, corto si por debajo. Plano a
  las 15:59.
- **Evidencia** [CÁLCULO, 13 §2.3]: bruto +5.38 pb [+3.15; +7.62] en SPY, pero cambia de lado 15-17 veces al día. Su
  coste de equilibrio es de 0.26-0.29 pb por ida y vuelta, menos que el coste más optimista del CFD (0.35 pb): neto con
  0.64 pb, −6.37 pb [−8.70; −4.01] en SPY y −6.12 pb en QQQ. En QQQ 2024-26, todo posterior al paper, el bruto no se
  distingue de 0 (+4.26 [−5.15; +13.12]). En US100 no se puede probar (sin volumen ni velas de 1 minuto en el CFD).
- **Uso:** ninguno. Es el caso típico de §1.4: un edge del tamaño del coste.

### 4.3 Filtros de NO entrar (F)

Cada filtro tapa un riesgo concreto. Son reglas deterministas en código, no avisos, y quedan en el journal con su
motivo.

| ID | No entrar si… | Riesgo que cubre | Evidencia | Plataforma | Nivel |
|---|---|---|---|---|---|
| F1 | **coste estimado / R > 0.10** | Operar donde el coste se come el edge | US100: con el stop del ORB-15 (≈44 pb), el coste es de 0.01-0.04 R y casi siempre pasa. En QQQ con 1.6 pb no pasa el 7 % de los días (ruptura) ni el 29 % (dirección). Cripto: con coste mixto solo pasa el 16-43 % de las sesiones (BTC DIR 15.8 % [14.0; 17.7]; ETH DIR 25.7 % [23.6; 28.0]), las de stop más ancho y bruto ≈0, así que **elimina las sesiones con edge** [CÁLCULO, verif. C; 11 §7]. Stop mínimo para pasar: 90 pb mixto, 140 taker, 190-240 spot | Ambas | ✅ US100 · ⚠️ cripto (no usar en el ORB) |
| F2 | **spread > 2 × la mediana de ese minuto**, o ida y vuelta de US100 > 1.5 pb | Spread de apertura o de noticias | Decisión del panel de 5 perspectivas, no un cálculo. El umbral se calibra con los logs de la demo [OPINIÓN] | MT5 | ✅ operativo |
| F3 | **calendario caducado** | Operar a ciegas en un festivo o en un evento | D1 | Ambas | ✅ |
| F4 | **día de FOMC: no se abre el setup de apertura en todo el día** | La vela del dato y una apertura que ya pierde antes | US100: plano a las 13:55, el ORB de los días de FOMC aún pierde (−0.53 R [−0.84; −0.11] en dirección y −0.34 R [−0.63; −0.01] en ruptura, n 45). Cripto: vela ×3.73; el veto es de riesgo [CÁLCULO, verif. B y C] | Ambas | ✅ (muestra pequeña: se preregistra) |
| F5 | **IPC (cripto): no se abre el setup de apertura de NY.** Con una operación al día equivale a no operar el día, y así lo declaran las plantillas de C13 y C4b (veto de día completo) | Vela del dato ×2.89 [2.32; 3.49] | Prudencia: M1 da −23.2 pb [−75.2; +25.4] (BTC) y −43.0 pb [−103.9; +16.7] (ETH), pero el ORB no empeora. C13 se midió con este veto (B3). `config/daytrade_risk.yml` exige como mínimo no abrir el setup de apertura (`opening_setup`); el día completo es más estricto y, con un solo setup al día, da lo mismo. El NFP no se veta (B13); en US100 no se veta ni el IPC ni el NFP (U5, §6.12) [CÁLCULO, verif. B; 11 §3] | Binance | ✅ por riesgo, no por edge |
| F6 | **ventana del dato de las 10:00 o de un discurso de la Fed** | Pico corto de volatilidad | ×1.57 y ×2 [CÁLCULO†]; no hay un calendario automatizable | MT5 | 🔒 |
| F7 | **día de resultados de la acción** | Gap de resultados | No hay fuente de resultados en el repo | MT5 (acciones) | 🔒 |
| F8 | **volatilidad no programada, halt, incidencia del exchange o spread anómalo** | Colas que el calendario no ve | Del 75 al 80 % de los mayores movimientos de 5 min no estaba programado [CÁLCULO, verif. C] | Ambas | ✅ operativo |
| F9 | **tercil alto de volatilidad** (cripto): mitad de riesgo o no operar | Colas | D5: sin diferencias significativas entre terciles | Binance | ⚠️ |
| F10 | **US100 sin gap: no hay ORB** | Día sin edge | Sin gap: −0.103 R [−0.176; −0.026] en SPY (ruptura) y −0.024 R [−0.103; +0.059] en el CFD [CÁLCULO, verif. A; 13 §5] | MT5 | ✅ |
| F11 | **fin de semana o festivo de NYSE** (cripto): no hacer day trading | No hay apertura de NY | B8 | Binance | ✅ |
| F12 | **funding extremo en contra justo antes de una liquidación** | Coste conocido de antemano | [OPINIÓN] | Perpetuos | ⚠️ |
| F13 | **en contra de la continuación tras un shock ≥ 4σ**, o fade a una subida extrema | Continuación tras subidas extremas | D9 | Binance | ⚠️ |
| F14 | **datos incompletos o viejos**: rango con velas que faltan, tick de más de 5 s, reconciliación pendiente | Señal falsa u orden duplicada | `03_metatrader5.md` R2 y R7 | Ambas | ✅ operativo |
| F15 | **tamaño por debajo del mínimo** (`volume_min`, `MIN_NOTIONAL`): nunca se redondea hacia arriba | Riesgo mayor del previsto | `03_metatrader5.md` R6. En ETH con 100 USD y 0.25 % de riesgo, un stop > 125 pb deja el nocional por debajo de 20 USDT [CÁLCULO, verif. C] | Ambas | ✅ |
| F16 | **kill-switch activo**: −2 % en el día, FLATTEN del día (S7), drawdown ≥ 20 %, ya hay posición o se llegó al máximo de operaciones | Racha de pérdidas, bug | Constitución III; decisiones del usuario (2026-10-15 y 2026-12-02) | Ambas | ✅ |

**Costes:** los filtros no añaden coste; solo reducen el número de operaciones.

### 4.4 Salidas y gestión de pérdidas (S)

**Cómo se reparte el trabajo.** "Cortar pérdidas" lo hace el stop en el servidor (S1-S2). "Dejar correr" lo hace no
poner techo a las ganancias: sin objetivo fijo, con salida por tiempo en intradía (S3) y con trailing en los motores
de varios días (S4). La evidencia:
- Bajo un paseo aleatorio, un stop **siempre reduce** el retorno esperado; solo añade valor si hay momentum, es decir,
  autocorrelación positiva (Kaminski y Lo, Journal of Financial Markets 2014) [EVIDENCIA]. Los stops encajan con la
  tendencia y no con la reversión.
- En el ORB, el edge vive en la cola: la operación mediana pierde −1 R, con una asimetría de 3 a 6. El 5 % mejor de
  las operaciones aporta el 163-186 % del bruto, y sin ese 5 % la media es de −0.166 R [−0.234; −0.090] a −0.271 R
  [−0.345; −0.190] [CÁLCULO, verif. C; 11 §7].
  Cualquier techo a las ganancias corta justo lo que paga.

| ID | Pieza | Regla | Evidencia | Nivel |
|---|---|---|---|---|
| S1 | **Stop en el servidor o exchange desde la entrada** | MT5: `sl` en la propia orden. Futuros USDT-M: `STOP_MARKET` con `reduceOnly` por `POST /fapi/v1/algoOrder` (desde ~2025-12; por `/fapi/v1/order` devuelve −4120), con `workingType=MARK_PRICE` en los motores diarios. Spot: `STOP_LOSS`, tras confirmar en `exchangeInfo` que el símbolo lo admite. Si no se puede colocar, se cierra la posición | Constitución, principio III; documentación de Binance [EVIDENCIA]. El código y el PLAN ya usan `algoOrder` | ✅ obligatorio |
| S2 | **Stop en el extremo opuesto del rango** | Define R en los ORB | Stop mediano: US100 ORB-15 43.7 pb; SPY ORB-5 13.5-18.3 pb; QQQ ORB-5 23.4-29.8 pb; BTC 47 pb (DIR) y 65 pb (BRK); ETH 56 y 81 pb [CÁLCULO] | ✅ parte del setup |
| S3 | **Sin objetivo + salida por tiempo** | US100: plano a las 15:55 ET. Cripto: 1 vela antes del cierre de NYSE | Zarattini y Aziz (SSRN 4416622) usan 10R o el cierre [EVIDENCIA]. Salir antes baja el bruto en los 4 ORB de cripto: BTC DIR +0.089 R [−0.003; +0.192] a 1 h, +0.146 [+0.037; +0.260] a 2 h, +0.243 [+0.104; +0.389] a 4 h y +0.300 [+0.146; +0.461] al cierre. Salir 1 vela antes cuesta 0.001-0.011 R. Mantener las ganadoras de M1 después del cierre no añade nada medible (S12) [CÁLCULO, verif. C; 11 §5 y §7] | ✅ |
| S4 | **Trailing** | Diario: Donchian, con el stop en el punto medio del canal (Zarattini 2025). 4 h: chandelier de 3·ATR | Fuentes: `01_trend_momentum.md` y PLAN [EVIDENCIA]. En intradía no se ha probado | ✅ en diario · ⚠️ en intradía |
| S5 | **Breakeven** (subir el stop a la entrada) | Al tocar +1R | Baja el bruto en los 4 ORB de cripto (BTC DIR de +0.300 a +0.257 R [+0.117; +0.406]; ETH BRK de +0.248 a +0.207 R [+0.110; +0.316]) y sube las salidas por stop 10-12 puntos (de 71.8 % [69.5; 74.0] a ≈82 % en BTC DIR) [CÁLCULO, verif. C; 11 §7] | ⚠️ desaconsejado |
| S6 | **Objetivo fijo** | — | Baja el bruto, y más cuanto más cerca: BTC DIR +0.300 R sin objetivo; +0.244 [+0.114; +0.379] con 10R, +0.159 [+0.058; +0.265] con 5R, +0.085 [+0.003; +0.165] con 3R, +0.055 [−0.014; +0.125] con 2R y −0.014 [−0.064; +0.035] con 1R. ETH BRK: de +0.248 a +0.127 [+0.048; +0.207] con 3R. Con 3R y taker, neto de −0.08 a −0.32 R. Un objetivo de 10R casi no cambia nada: se toca en el 2-4 % de las operaciones [CÁLCULO, verif. C; 11 §7] | 🗑️ en setups de apertura |
| S7 | **Kill-switch diario** (uno por plataforma y modo, y otro sobre el capital consolidado) | −2 % en el día: no más entradas, y se cancelan las órdenes de entrada pendientes (BLOCK_ENTRIES). −5 % (FLATTEN): se cierran lo apalancado (L > 1), los cortos y **todas** las posiciones intradía, y se bloquean las órdenes nuevas, salvo las de solo reducir (reduce-only), hasta el día UTC siguiente. Los largos de spot 1x del motor diario siguen abiertos con su stop en el exchange | Decisión del usuario del 2026-12-02 (`DECISIONES_USUARIO.md`, rama develop), que precisa la del 2026-10-15. El código actual (`apps/live/kill_switch.py`) solo cierra lo apalancado y los cortos: cerrar todo lo intradía es requisito de la spec 006 (`config/daytrade_risk.yml`: `flatten_closes_all_intraday: true`; `DE_LA_MESA_AL_MOTOR.md` §2). Con una operación al día a 0.20 % solo salta en una catástrofe. Sin tope de apalancamiento, la peor operación neta taker de BTC DIR fue de −6.6 R (stop de ≈2 pb): un 1.6 % del capital con 0.25 % de riesgo [CÁLCULO, verif. C] | ✅ |
| S8 | **Kill-switch por drawdown** | 10 %: mitad de riesgo; 20 %: parada y revisión humana | Decisión del usuario | ✅ |
| S9 | **Stop de catástrofe diario** | Largos: max(stop previo, cierre − 3·ATR14), una vez al día tras el cierre | PLAN §2.0 | ✅ |
| S10 | **Cierre forzado** | Medias jornadas: no se opera el setup de apertura. Plano antes de swaps y del gap nocturno | `03_metatrader5.md` §10 | ✅ |
| S11 | **Nunca promediar a la baja ni piramidar** | Una posición por instrumento | PLAN §7 | ✅ |
| S12 | **Mantener las ganadoras de M1 después del cierre de NY** | Si al cierre de NYSE la operación de M1 gana en bruto, no se cierra: chandelier de 3 × ATR14 de 1 h desde el máximo, recalculado cada hora y solo a favor; salida al saltar o a las 120 h. Mientras dura, no se abre otro M1 en esa moneda | Un ensayo preregistrado (M1_OPER-02, ETH + BTC, n 1 498): diferencia neta mixta frente a S3 de +5.7 pb por sesión [−10.7; +22.4]; sin el 1 % mejor, −12.5 [−25.4; +1.0]; Holm 1.000. S3 sigue siendo la regla, y no se prueba otro multiplicador sin una razón nueva [CÁLCULO, 11 §5] | ⚠️ sin efecto |

**Coste de las salidas.** Toda salida por stop o por tiempo es una orden a mercado (taker). En un ORB el "maker
puro" no existe: los netos maker son inalcanzables, no solo optimistas. En futuros, el escenario realista es el mixto
(9 pb: entrada maker, salida taker), y solo cuando la entrada se llena. En US100 el coste es el spread, que se paga
al entrar y al salir. **Automatizables:** todas; el stop va en la propia orden o se coloca justo después del fill.

### 4.5 Tamaño de posición (P)

| ID | Pieza | Regla | Evidencia | Nivel |
|---|---|---|---|---|
| P1 | **Riesgo fijo por operación** | cantidad = riesgo × capital / pérdida por unidad al precio del stop. MT5: contrastar con `order_calc_profit`. US100: 0.20 % (tope 0.25 %). Cripto intradía: ≤ 0.10 %, por P4 [OPINIÓN] | El nocional es riesgo/stop y cambia cada día. Al stop mediano: BTC 0.43-0.53× el capital; US100 (QQQ 2024-26, 0.20 %) 0.67× en ruptura y 0.85× en dirección. Pero pasa de 1x en el 18-35 % de los días de US100 en ruptura y en el 41-55 % en dirección, y en el 11.9 % [10.4; 13.7] (0.20 %) o el 19.5 % [17.6; 21.6] (0.25 %) de las sesiones de BTC DIR, con máximos de 8-10x [CÁLCULO, verif. C; 11 §7]. "No hace falta apalancamiento" era falso | ✅ siempre con P3 y P4 |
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
| N1 | **Calendario macro** (FOMC, IPC, NFP) | Veto (FOMC en las dos plataformas; IPC en cripto) y subgrupo vigilado (IPC y NFP en US100) | F4, F5, U5 y B13. Fechas de `config/calendars/us_events.csv`: FOMC verificado con la Fed; IPC y NFP con 21 fechas cada uno en estado "verificar", que cuentan como evento real. Válido hasta el 2027-12-31 (D1) | ✅ |
| N2 | **Discursos de la Fed y datos de las 10:00** | Ventana sin entradas | ×2 y ×1.57 [CÁLCULO†]; no hay fuente de calendario automatizable | 🔒 |
| N3 | **Resultados empresariales** | Bloqueo en acciones | No hay fuente en el repo | 🔒 |
| N4 | **Dirección de la sorpresa macro** | No se usa | Correlación entre la sorpresa de empleo y el gap de +0.51 (2015-19) y −0.37 (2022-23), y ≈0 con el movimiento de apertura a cierre [CÁLCULO†: necesita datos de consenso que no están en el repo]. BTC solo reacciona al IPC, con una muestra pequeña (Benigno y Rosa 2023, NY Fed SR 1052) [EVIDENCIA] | 🗑️ como señal |
| N5 | **Funding o basis extremo** | Veto o reducción de largos nuevos | D8. El funding ya está verificado (H14); falta una prueba propia de que mejore algo | ⚠️ |
| N6 | **Fear & Greed > 80** | Multiplicador de 0.5 a 0.75 en largos nuevos | Entre el 50 y el 60 % de sus pesos sale del precio de BTC; el multiplicador no se ha probado [EVIDENCIA] | ⚠️ |
| N7 | **Fear & Greed < 20 como compra** | No se usa | Un análisis del 3 de julio de 2026 dice que "comprar el miedo" rinde peor que comprar al azar; su método no está verificado [EVIDENCIA secundaria] | 🗑️ |
| N8 | **Noticia de evento** (hack, delisting, regulador) | Kill-switch de evento | Sin backtest auditable [OPINIÓN] | ⚠️ / 🔒 |
| N9 | **Sentimiento social como señal** | No se usa | Literatura contradictoria; parte de la causalidad va del precio al sentimiento; el plan gratis de Santiment excluye los últimos 30 días [EVIDENCIA] | 🗑️ |
| N10 | **Long/short ratio** | Solo grabar | No hay estudios independientes y la API solo da los últimos 30 días [EVIDENCIA] | 🔒 |
| N11 | **Open interest** | Contexto; grabar | En 7 cascadas de BTCUSDT, ninguna métrica de precio, apalancamiento o flujo avisó (Garcia Seuma, arXiv 2607.27070, preprint de julio de 2026) [EVIDENCIA] | 🔒 |

### 4.7 Lo que no se usa: basura (🗑️) y no comprobable (🔒)

Cada línea tiene una cifra o una ausencia de evidencia documentada detrás. No se vuelve a probar sin una razón nueva.
Dentro de 🗑️, **medida** quiere decir que se probó aquí y pierde o no se distingue del placebo; **por evidencia
externa**, que no se probó, pero la literatura o la aritmética la descartan. Las pruebas de la basura minorista están
preregistradas y suman 17 ensayos en el log (`12_basura_minorista.md`).

**Niveles, figuras e indicadores**

| Idea popular | Qué pasó al medirla | Fuente | Nivel |
|---|---|---|---|
| Máximo/mínimo del día previo y del pre-market como soporte o resistencia | Fade del primer toque tras las 09:35 frente a 300 conjuntos de niveles placebo: 49.1 % [47.5; 50.7] de reversiones (n 3 608) y p(placebo ≥ real) = 1.00 y 0.99 en SPY; 0.14 y 0.85 en QQQ. Si acaso, en SPY los niveles se rompen algo más que al azar (≈1 pb a 30 min) | verif. A [CÁLCULO] | 🗑️ medida |
| Pivotes clásicos, Camarilla, fade de bandas de VWAP | Re-probados en SPY 2001-26 con el mismo método: reversión del 50.4 %, 53.3 % y 50.5 %; placebo p 0.95, 0.08 y 0.99; Holm 1.0, 0.25 y 1.0. Camarilla rebota ≈0.8 pb a 30 min, del orden del coste | 13 §3 [CÁLCULO] | 🗑️ medida |
| Retrocesos y extensiones de Fibonacci | Reaccionan igual que fracciones cercanas al azar: p 0.651 (798 toques) y 0.824 (238), BTC 1 h | 12 §2.2-2.3 [CÁLCULO]; Tsinaslanidis y otros 2022 | 🗑️ medida |
| Ondas de Elliott | El recuento es discrecional y se rehace a posteriori; las proporciones de Fibonacci no aparecen en el Dow 1914-2002 | 12 §2.4 [EVIDENCIA secundaria] | 🔒 como método · 🗑️ lo que se puede medir |
| Hombro-cabeza-hombro y doble techo o suelo | Igual que entradas al azar: −23 pb a 24 h (78 figuras, p 0.754) y +5 pb (216, p 0.395), BTC 1 h. Poca muestra: solo descarta efectos grandes | 12 §2.5 [CÁLCULO]; Lo, Mamaysky y Wang 2000 | 🗑️ medida |
| Triángulos y banderas | Sin prueba propia; la literatura no muestra beneficio neto | 12 §2.5 [EVIDENCIA] | ⚠️ sin evidencia propia |
| Heikin-Ashi | Pierde neto (Sharpe −0.81, BTC 4 h); el backtest ingenuo a precios Heikin-Ashi inventa un Sharpe de +18 | 12 §3.1 [CÁLCULO] | 🗑️ medida |
| Ichimoku (ruptura de la nube) | Supera al placebo sin corregir (p 0.040; Holm 0.52) e iguala a comprar y mantener BTC: es tendencia con otro nombre | 12 §3.2 [CÁLCULO] | ⚠️ |
| Keltner (ruptura del canal) | No se distingue del placebo (p 0.203); neto ≈0 o negativo | 12 §3.3 [CÁLCULO] | 🗑️ medida |
| Reversión con Bollinger en 1 h (y MR-Range, su versión con filtros) | Acierta el 64.8 % y pierde −19.6 pb netos por operación (2 118 operaciones); MR-Range, 19 operaciones en 6 años (p 0.691) | 12 §3.4 [CÁLCULO] | 🗑️ medida |
| Bollinger y RSI en velas de 1 minuto | Bruto real pero diminuto: +0.59 pb [+0.38; +0.78] en SPY y +0.97 pb [+0.55; +1.38] en BTC (placebo p 0.003). Neto −1.41 pb [−1.62; −1.22] (SPY, 2 pb) y −13.03 pb [−13.45; −12.62] (BTC, taker). En SPY 2020-26 el bruto ya es +0.02 [−0.41; +0.45] | 12 §3.5 [CÁLCULO] | 🗑️ medida |
| "First-candle rule" (el color de la primera vela marca el día) | Acierta el signo del resto del día el 52.1 % [50.8; 53.4] en SPY (n 6 114) y el 57.3 % [52.9; 61.6] en QQQ (n 499). Como operación: +0.065 R bruto (t 1.74: el IC95 incluye el 0), −0.047 R con 0.01 USD por acción y lado, +0.002 R con 0.64 pb de CFD. No es puro ruido, pero solo sirve con el gap (E1) | verif. A [CÁLCULO] | 🗑️ como disparador |
| Patrones de velas con nombre como disparador | 68 patrones en las 23 criptos principales, con datos diarios: "of little use" (Ho, Chan, Pan y Li, IEEE BigData 2021; en la versión de autor, el Harami sale algo útil) | `03_velas_chart.md` [EVIDENCIA] | 🗑️ |
| Supertrend, MACD y ADX "porque sí" | Sin estudios con costes; el único preprint (MACD+ADX) no usa costes ni stops | `01_trend_momentum.md` [EVIDENCIA de ausencia] | 🗑️ |
| Estructura HH/HL, "smart money concepts", order blocks | Ningún estudio; redundante con Donchian y con riesgo de mirar el futuro | `03_velas_chart.md` [EVIDENCIA de ausencia] | 🗑️ |
| OBV, VWAP y volume profile como señal | Ningún estudio con test estadístico en cripto | `03_velas_chart.md` [EVIDENCIA de ausencia] | 🗑️ |
| Números redondos como señal | Más del 10 % de los precios de BTC acaban en .00, sin retornos anómalos después (Urquhart, Economics Letters 2017) | `03_velas_chart.md` [EVIDENCIA] | 🗑️ (sí sirven para no poner el stop en ellos) |

**Setups de apertura, contextos y estrategias intradía publicadas**

| Idea popular | Qué pasó al medirla | Fuente | Nivel |
|---|---|---|---|
| "Los gaps siempre se llenan" | Con \|gap\| ≥ 1 ATR solo se llena el 14 % el mismo día | D2 [CÁLCULO] | 🗑️ |
| Inside day sin gap como contexto (US100) | +0.069 R [−0.207; +0.374] en SPY y −0.029 R [−0.258; +0.208] en el CFD | D3 [CÁLCULO] | 🗑️ |
| ORB-5 por acción individual | Ninguna de 9 es significativamente positiva en neto; cartera −0.058 R al día (t −2.11; sin IC95 por bootstrap publicado [VERIFICAR]) | E10 [CÁLCULO] | 🗑️ |
| Momentum de la última media hora en índices (Gao) | +2.55 pb en SPY 2001-13 y −0.23 pb [−1.30; +0.85] desde 2014; nada en QQQ ni en el CFD | E12; 13 §2 [CÁLCULO] | 🗑️ medida |
| Tendencia con VWAP en velas de 1 minuto | Coste de equilibrio 0.26-0.29 pb con 15-17 giros al día: neto −6.37 pb [−8.70; −4.01] en SPY | E13; 13 §2 [CÁLCULO] | 🗑️ medida |
| ORB de las 00:00 UTC en cripto | Percentil 3-10 entre horas; neto taker de −0.43 a −0.94 R. Entre semana el bruto es ≈0: la pérdida viene del fin de semana y de stops estrechos (26-48 pb) frente al coste | 09 §4.2; verif. B [CÁLCULO] | 🗑️ |
| Filtro "gap ≥ 0.25 ATR" en cripto | Peor que días al azar (p de filtro 0.78-0.98) | 09 §4.3 [CÁLCULO] | 🗑️ |
| ORB de ruptura en cripto con entrada maker | La orden límite se llena en el 27.2 % [25.0; 29.5] de las sesiones de BTC; ETH −0.027 R por sesión [−0.083; +0.038] | E3; verif. B [CÁLCULO] | 🗑️ |
| ORB de NY en SOL, BNB y XRP; M1 en XRP | SOL: dirección +0.078 R [−0.060; +0.228], placebo de dirección p 0.65. BNB y XRP: bruto que no se distingue del azar y neto taker con IC que excluye el 0 (−0.122 a −0.333 R). M1 de XRP −2.9 pb [−18.5; +11.9] | E3, E4; 11 §4 [CÁLCULO] | 🗑️ medida |
| Objetivo fijo de 1-5R en setups de apertura | Corta la cola que paga (S6) | verif. C [CÁLCULO] | 🗑️ |
| Momentum de la última media hora (Gao) y de la primera media hora UTC (Shen) en cripto | ±1 pb bruto, nada significativo. La versión de Shen es un análogo: ellos definen el día por volumen | 09 §4.4 [CÁLCULO] | 🗑️ |
| Operar las ventanas de liquidación del funding | Bruto de −0.4 a +6.9 pb; neto taker de −7 a −14 pb; nada sobrevive a Holm | 09 §4.5 [CÁLCULO] | 🗑️ |
| "El hueco del CME se rellena", y hacerle fade | Los huecos pequeños se rellenan igual que un placebo (94.9 % [90.3; 97.4] frente a 94.9 % [87.7; 98.0]); los grandes, más, pero después de extenderse: un stop simétrico salta antes en el 59-66 %. El fade pierde −0.269 R en BTC (Holm 0.043) | 09 §4.6; verif. B; 11 §7 [CÁLCULO] | 🗑️ |
| Estacionalidad por horas, "dump de las 10:00", efecto lunes | Ninguna hora sobrevive a Holm (p mínimo 0.33 en BTC, 0.23 en ETH); los signos cambian entre subperiodos; lunes BTC +22.6 pb [−17.7; +63.1] | 09 §4.1; 11 §7 [CÁLCULO] | 🗑️ |
| Fade de subidas extremas | Continuación de −53 a −78 pb a 24 h (solo ETH pasa Holm) | D9 [CÁLCULO] | 🗑️ |
| Cualquier day trading en spot de Binance | 15-20 pb de comisión de ida y vuelta (19-24 pb con slippage) frente a stops de 47-81 pb: 0.23-0.51 R de coste. Lo más cercano a 0, ETH BRK con BNB (≈−0.03 R). Además, en spot no hay cortos | 09 §5; verif. B [CÁLCULO] | 🗑️ |

**Selección de monedas, bots, copy trading y señales**

| Idea popular | Qué pasó al medirla | Fuente | Nivel |
|---|---|---|---|
| Rotación top-k por momentum y reversión transversal semanal | No mejora a elegir 3 monedas al azar (p 0.074) / pierde −140 pb por semana neto | 12 §4 [CÁLCULO] | 🗑️ medida |
| Largo/corto transversal por momentum | +127 pb por semana bruto (p 0.012), pero Holm 0.168, ≈0 en 2024-26 y universo superviviente | 12 §4 [CÁLCULO] | ⚠️ (fuera del day trading) |
| Ranking de monedas por funding a 8 h | IC ≈ 0 y Sharpe neto negativo según SSRN 6701738, que no apareció en dos búsquedas [VERIFICAR] | `04_futuros.md` | 🗑️ |
| Bot de grid de spot | −210 pb por ventana de 30 días frente a no tocar nada (71 ventanas); la app enseña "beneficio de grid" positivo el 100 % de las veces, porque ignora lo que tienes dentro | 12 §5.1 [CÁLCULO] | 🗑️ medida |
| Bot DCA de promediado con multiplicador | Gana el 100 % de 921 rondas, no mejora a una exposición pasiva igual y pasa el 65 % del tiempo atascado | 12 §5.2 [CÁLCULO] | 🗑️ medida |
| Martingala (doblar para recuperar) | Esperanza 0 o negativa y ruina casi segura con el tiempo | 12 §7.1 [aritmética] | 🗑️ por evidencia externa |
| Copy trading y canales de señales | Riesgo excesivo, supervivencia y front-running documentados. Placebo con precios reales: el ranking lo encabezan traders sin habilidad, y copiar al top 10 pierde −54 % al mes | 12 §6 [EVIDENCIA y CÁLCULO] | 🗑️ por evidencia externa · 🔒 prueba directa |
| DCA simple (comprar una cantidad fija cada semana) | No es basura ni un ensayo: es C0, con el tope de exposición de C0 | 12 §0 | — |
| Selectores HMM, Hurst o ADX | D10 | — | 🗑️ |
| Dirección de la sorpresa macro; Fear & Greed < 20 como compra; sentimiento social | N4, N7 y N9 | — | 🗑️ |
| Comprar y mantener BTC o ETH con todo el capital, bajo el kill-switch | BTC cae ≥ 5 % unos 14.6 días al año (ETH, 27); su peor día fue −15.4 %; todas las ventanas de 1 año rompen el 20 % de drawdown (mediana de 72 días en BTC y 52 en ETH). Solo cabe con ≤ 26 % del capital en BTC o ≤ 18 % en ETH, comprando una vez y sin rebalancear (Mesa, pregunta 3) | verif. C; `rentabilidad_y_potencia.md` [CÁLCULO] | 🗑️ tal cual |
| Pairs trading cointegrado | Retorno neto negativo tras costes (Pindza y Mba 2026); muy sensible a costes (Fil y Kristoufek 2020) | `02_mean_reversion.md` [EVIDENCIA, no re-verificada] | ⚠️ (fuera del alcance de este bot) |
| Rebote tras una cascada de liquidaciones | Sin datos de liquidaciones y sin estudio revisado por pares del retorno posterior | `04_futuros.md` | 🔒 |
| ORB y M1 en ADA, DOGE, AVAX, LINK y DOT | Sin datos intradía locales. Cada moneda costaría 3 ensayos, y la muestra de 5 monedas no apoya ampliar el universo | 11 §4 [CÁLCULO y OPINIÓN] | 🔒 |

**Diez señales de alarma de un bot o un método que vacía la cuenta** [OPINIÓN, apoyada en `12_basura_minorista.md`
§7]:
1. **Acierto alto y nada más.** Un 65 % o un 100 % de rondas ganadoras puede perder dinero. Pide el neto, la peor caída
   y cuánto tiempo estuvo atascado.
2. **"Beneficio" que no incluye lo que tienes dentro**, como el "beneficio de grid".
3. **Promediar a la baja sin stop**, o con multiplicador: es una martingala.
4. **Backtests en gráficos Heikin-Ashi, Renko o similares**, o sin comisiones.
5. **Rankings de rentabilidad a 7 o 30 días**: los encabeza la suerte con apalancamiento.
6. **Señales de pago o grupos con "acierto" anunciado**: quien las vende puede comprar antes que tú.
7. **Niveles mágicos** (Fibonacci, ondas, figuras) sin comparación con niveles al azar.
8. **Velas de 1 minuto con comisión de taker**: el coste es 10 veces el movimiento que se intenta capturar.
9. **"Funciona en cualquier mercado"**: ninguna regla probada aquí funciona igual en rango que en tendencia.
10. **Promesas de rentabilidad alta o garantizada**: la CFTC la considera la señal de fraude más común [EVIDENCIA].

---

## 5. Matrices

### 5.1 Pieza × movimiento de mercado

Leyenda: ✔✔ es donde gana; ✔ ayuda; ≈ neutral; ✖ falla o pierde; · no aplica. [OPINIÓN sobre la mecánica, con las
cifras de las fichas.] La matriz usa movimientos que solo se reconocen a posteriori: explica por qué gana o pierde
cada pieza, pero no sirve para elegir un setup de antemano (Mesa, pregunta 2). Todos los setups con evidencia son de
tendencia intradía.

| Pieza | Tendencia intradía | Rango o rotación | Ruptura fallida | Shock o evento | Tendencia de varios días | Lateral de varios días | Calma |
|---|---|---|---|---|---|---|---|
| E1 ORB de US100 con gap | ✔✔ | ✖ | ✖ (sale por stop) | ✖ (veto F4) | ✔ (el gap suele venir de ahí) | ≈ | · (sin gap no opera) |
| E3 ORB de NY en cripto | ✔✔ | ✖ | ✖ | ✖ (vetos F4-F5) | ≈ | ≈ | ≈ |
| E4 M1 en cripto | ✔✔ | ✖ | ✖ | ✖ | ≈ | ≈ | ≈ |
| E11 Noise area de índices | ✔✔ | ✖ (entra y sale) | ✖ | ✖ (decide desde las 10:00) | ≈ | ≈ | ≈ |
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
| D2 Gap ≥ 0.25 ATR | ✅ (CFD +0.153 R [+0.065; +0.243]) | 🗑️ (al revés) | · |
| D3 Inside day | ⚠️ (sin gap: 🗑️) | ⚠️ (p de filtro 0.11-0.13) | · |
| D4 Open drive | ⚠️ (≈0 desde 2020 sin gap) | no probado | · |
| D5 Tercil de volatilidad | ⚠️ [VERIFICAR] | ⚠️ (reductor) | ⚠️ (REGIME, sin probar) |
| D6 Tendencia diaria | ⚠️ [VERIFICAR] | ⚠️ | ⚠️ (T3) |
| D7 Apertura de NY | ✅ | ✅ BTC/ETH · ⚠️ BNB · 🗑️ SOL y XRP · 🔒 otras | · |
| D8 Funding y crowding | · | ⚠️ | ⚠️ (dato del perpetuo) |
| D9 Shock ≥ 4σ | no probado | ⚠️ filtro | ⚠️ filtro |
| E1 ORB con gap | ✅ (ORB-15 de ruptura, la mejor réplica) | · | · |
| E2 Open drive 10:00 | ⚠️ | · | · |
| E3 ORB de NY de 15 min | · | ⚠️ solo dirección con límite al cierre del rango (BTC y ETH) · 🗑️ ruptura con maker · 🗑️ SOL, BNB y XRP | 🗑️ (coste) |
| E4 M1 primera hora | no probado | ✅ bruto en ETH · ⚠️ con stop · ⚠️ BTC y BNB · 🗑️ XRP | 🗑️ (coste) |
| E5 T3 tendencia diaria | · (swaps y gap del CFD) | ⚠️ (paga funding) | ⚠️ validación de la ejecución |
| E6 BRK4H | · | ⚠️ (costes ×2: −0.129) | ⚠️ (costes ×2: −0.061) |
| E7 Carry | · | ⚠️ sin ventaja (pata corta) | ⚠️ sin ventaja (pata larga) |
| E10 ORB-5 por acción | 🗑️ (solo sombra) | · | · |
| E11 Noise area de índices | ⚠️ pendiente de reproducción independiente | no probado | · |
| F1 Puerta de coste | ✅ pasa casi siempre con el ORB-15 | ⚠️ no usar en el ORB: deja solo sesiones sin edge | 🗑️ (stop mínimo de 190-240 pb) |
| S1 Stop en el servidor | ✅ (`sl` en la orden) | ✅ (`STOP_MARKET` reduceOnly por `algoOrder`) | ✅ (`STOP_LOSS`) |
| S3 Salida por tiempo | ✅ 15:55 ET | ✅ 1 vela antes del cierre | · |
| S4 Trailing | ⚠️ no probado | ⚠️ no probado en intradía | ✅ en T3 |
| S5 Breakeven / S6 objetivo fijo | ⚠️ / 🗑️ | ⚠️ / 🗑️ | · |
| P1 Riesgo fijo | ✅ 0.20 % (`order_calc_profit`) | ✅ ≤ 0.10 % (`exchangeInfo`) | ✅ |
| P2 Volatilidad objetivo | · | ✅ en motores diarios | ✅ en T3 |
| P3 Techo de apalancamiento | ✅ ≤ 3x | ✅ ≤ 1.5x en BTC/ETH, ≤ 1x en altcoins | ✅ 1x |
| P7 Presupuesto conjunto | ✅ | ✅ | · |
| N1 Calendario FOMC/IPC/NFP | ✅ | ✅ | ✅ |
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

**La plantilla es un documento de preregistro** (`catalogo/combination.schema.json`, versión 2, con tipos). Ningún
motor la ejecuta hasta que exista el motor de sesión (spec 006). Lo que sí hace hoy el repo
[EVIDENCIA: el repo]:
- `catalogo/validar_combinaciones.py` comprueba cada plantilla contra `catalogo/niveles.yml` (los niveles de este
  catálogo) y `config/daytrade_risk.yml` (los límites del day trading, aún sin confirmar por el usuario). Rechaza la
  basura, las piezas no comprobables, las variantes sin catalogar y lo que supera los techos de riesgo;
- `tests/daytrade/` comprueba que `niveles.yml` y las tablas de este catálogo dicen lo mismo, nivel a nivel;
- la guía paso a paso está en `catalogo/COMO_DISENAR_COMBINACIONES.md`.

Cada combinación lleva dos niveles: el de sus piezas en este catálogo (✅/⚠️/🗑️/🔒) y el del gate (hoy, C en todas).
La rentabilidad de cada una al tamaño prescrito está en la Mesa (pregunta 3).

### C0 · No operar (efectivo) o exposición acotada a BTC · la combinación por defecto

- **Plataformas:** las dos.
- **Cuándo:** siempre que ninguna combinación esté en el nivel A o B, en los días con veto y con el kill-switch
  activo. Hoy, siempre: es la única opción con dinero real, junto con C10.
- **Por qué:** es el benchmark nulo. Cuando nada pasa el gate, el plan recomienda efectivo, o comprar y mantener BTC
  (o DCA) con tamaño acotado; la elección es del usuario (FINAL_REPORT §0).
- **El tope de exposición:** con todo el capital en BTC, el −5 % diario saltaría unas 15 veces al año y el 20 % de
  drawdown pararía el bot en 2-3 meses. Para que quepa en los límites, la exposición debe ser **≤ 26 % del capital en
  BTC o ≤ 18 % en ETH** [CÁLCULO, verif. C]. Ese tope vale **comprando una vez y sin rebalancear**: con un 26 % fijo y
  rebalanceo mensual, el MaxDD histórico fue del 28.2 %, y con DCA hasta el 26 %, del 27.7 %, los dos por encima del
  20 % de parada [CÁLCULO, `rentabilidad_y_potencia.md` §3.3].
- **Rentabilidad:** efectivo, 0 (la letra del Tesoro a 3 meses daba un 4.21 % anual el 2026-11-30, fuera del bot
  [EVIDENCIA: Fed, H.15]). BTC al 26 % fijo, +13.07 % del capital al año [+0.01; +26.76] en 2020-09 a 2026-09, con un
  MaxDD de un año de 22.6 % en el percentil 95. El rendimiento pasado de BTC no es una previsión (constitución,
  principio VIII) [CÁLCULO].
- **Nivel:** ✅ como benchmark y como estado por defecto.

### Para preregistrar en MT5 (US100, demo)

Las tres son versiones de E1. Se preregistra **una**: la versión por defecto, C11. C2 o C12 solo entran si la demo
dice que C11 no se puede ejecutar y la alternativa cumple su propia condición, con un preregistro nuevo
(`DE_LA_MESA_AL_MOTOR.md` §8). La elección se hace con datos de ejecución (el coste medido en la demo), nunca con el
resultado. MT5 es solo demo por decisión del usuario: hoy ninguna de las tres tiene camino a dinero real.

#### C11 · US100 "ORB-15 de ruptura solo con gap" · ✅ / C · versión por defecto

- **Plataforma:** MT5 demo, CFD US100.
- **Piezas:** D1 + D2 → E1-15R. Filtros F1, F2, F3, F4 (día completo), F8, F10, F14, F15 y F16. Salidas S1, S2, S3
  (15:55 ET), S7, S8 y S10. Tamaño P1 (0.20 %), P3 (≤ 3x, recortando), P4, P5 y P7.
- **Por qué encajan:**
  - es la única versión que se replica en el propio instrumento con costes: +0.153 R bruto [+0.065; +0.243]
    (n 1 234), +0.136 R neto con 0.64 pb [+0.048; +0.226] y +0.111 R con 1.6 pb [+0.023; +0.201]; placebo de filtro
    p 0.0025; mismo signo en los tres subperiodos [CÁLCULO, verif. A; 13 §5];
  - su stop es más ancho (mediana 43.7 pb), así que tolera hasta ≈5.8 pb [2.5; 9.3] de coste de ida y vuelta, frente a
    ≈2 pb del ORB-5;
  - entra a las 09:45, después de los minutos de spread más ancho [OPINIÓN];
  - sin objetivo y plano a las 15:55: deja correr dentro del día sin quedarse de noche.
- **Riesgo que cubre cada filtro:**

  | Filtro | Riesgo |
  |---|---|
  | F1/F2 coste y spread | Aperturas con spread anómalo |
  | F3 calendario | Festivos, medias jornadas, cierres extraordinarios |
  | F4 FOMC | Un día en que la apertura pierde y la vela de las 14:00 es ×4.3 |
  | F8 pausa | Eventos no programados (75-80 % de las colas) |
  | F10 sin gap | Días en que el ORB pierde (−0.024 R [−0.103; +0.059] en el CFD) |
  | F14-F16 | Datos rotos, tamaño menor que el mínimo, kill-switch |

- **IPC y NFP (§6.12):** no se vetan. Se publican aparte como subgrupo vigilado; en torno al 8 % de las operaciones
  caen en días de IPC [CÁLCULO, 13 §4].
- **Debilidades:**
  - los datos del CFD son de Dukascopy, terminan en 2023-09 y el archivo parece truncado en 200 000 filas; no hay
    datos de US100 posteriores a 2023-09 para una prueba hacia delante [VERIFICAR la ruta];
  - el ORB-15 solo se probó en el CFD (10 años), no en SPY; en QQQ 2024-26 el ORB-5 con gap da +0.114 R
    [−0.098; +0.333];
  - el 5.3 % de los días es ambiguo dentro de la vela de 15 min (se contó el peor caso);
  - el CFD no es el índice, la demo no garantiza la ejecución real y no hay broker elegido;
  - las órdenes stop pendientes pueden ejecutarse en el pico de un dato de las 10:00, y no hay calendario para vetarlo
    (F6, 🔒).
- **Costes:** 0.35-0.64 pb de ida y vuelta, que es 0.008-0.015 R al stop mediano; con 1.6 pb, ≈0.04 R. Por año, ≈19 R
  de bruto frente a 2.1-5.3 R de coste [CÁLCULO].
- **Rentabilidad al tamaño prescrito:** +3.37 % del capital al año [+1.34; +5.45]; con costes ×2, +2.95 % [+0.90;
  +5.03]. MaxDD de un año: 4.8 % en el percentil 95; histórico, 4.4 %. Con 1 000 USD, +34 USD al año, y el 18 % de
  las operaciones no llega al lote mínimo de 0.01 [CÁLCULO, `rentabilidad_y_potencia.md`].
- **Potencia y fechas:** con 1 año de datos nuevos, P(t ≥ 2) = 15 %; el 80 % de potencia exige 9.0 años. La primera
  mirada del gate llega con 542 operaciones (≈4.3 años) y la final con 1 084 (≈8.6 años) [CÁLCULO,
  `GATE_INTRADIA.md` §7].
- **Tamaño:** 0.20 % de riesgo cabe en P4 incluso en el límite inferior del IC (0.23 %). Al stop mediano, el
  nocional es ≈0.46× el capital [CÁLCULO: 0.20 % / 0.437 %].
- **Tipo de día:** día hábil de NYSE con |gap| ≥ 0.25 ATR, sin FOMC ni media jornada.
- **Plantilla:** `catalogo/ejemplos/mt5_us100_orb15_brk_gap.yaml`.

#### C2 · US100 "ORB-5 de ruptura solo con gap" · ✅ / C · alternativa si C11 no se puede ejecutar

- **Plataforma:** MT5 demo.
- **Piezas:** las de C11 con E1-5R: rango de 09:30 a 09:35 y órdenes stop desde las 09:35 (16:35 de servidor; nunca
  antes de las 16:31).
- **Por qué:** es la versión del veredicto de 5 perspectivas, con la muestra más larga: SPY 2001-26 +0.127 R
  [+0.044; +0.211] (n 3 045), placebo de filtro p < 0.001, y el subperiodo más reciente es el más fuerte (+0.202 R
  [+0.046; +0.361]).
- **Condición para elegirla:** que C11 no cumpla la suya y que la demo mida un coste de ida y vuelta ≤ 0.64 pb entre
  las 09:35 y las 09:40. Con ese coste su neto es +0.088 R [+0.005; +0.172]; con 1.6 pb cae a +0.030 R [−0.053; +0.115]
  [CÁLCULO].
- **Debilidades:**
  - dos de sus tres subperiodos tienen un IC que incluye el 0;
  - su coste de equilibrio es ≈2.1 pb [0.7; 3.5] y su stop mediano de 18.3 pb, así que el coste en R es alto;
  - su primera mirada del gate llegaría a los 22.6 años: no se puede validar en un tiempo razonable;
  - con 0.20 % de riesgo, el nocional pasa de 1x en ≈18 % de los días (QQQ, ruptura).
- **Rentabilidad al tamaño prescrito:** +2.16 % del capital al año [+0.23; +4.16]; con costes ×2, +1.23 %
  [−0.68; +3.24]; MaxDD histórico (SPY, 25 años) 16.8 % [CÁLCULO].
- **Plantilla:** `catalogo/ejemplos/mt5_us100_orb5_brk_gap.yaml`.

#### C12 · US100 "ORB-5 de dirección solo con gap" · ⚠️ / C · solo en lugar de C2

- **Plataforma:** MT5 demo.
- **Piezas:** las de C2 con E1-5D: entrada a mercado a las 09:35 en el color de la vela de 09:30-09:35 y stop en el
  extremo opuesto.
- **Por qué:** es la versión más estable en SPY: +0.191 R [+0.085; +0.303], con subperiodos +0.204, +0.193 y +0.175.
  Es la de Zarattini y Aziz.
- **Debilidades:**
  - en el CFD (rango de 15 min) da +0.115 R [+0.008; +0.227] y decae (+0.21, +0.08, +0.07);
  - su stop mediano es de 13.5 pb y su coste de equilibrio ≈2.0 pb [0.9; 3.2];
  - entra a mercado justo cuando el spread es más ancho;
  - con 0.20 % de riesgo, el nocional pasa de 1x en el 41 % de los días y de 3x en el 2.6 % (QQQ);
  - su primera mirada del gate llegaría a los 17.0 años.
- **Rentabilidad al tamaño prescrito:** +2.85 % del capital al año [+0.75; +5.04] en SPY; en el CFD, +2.01 %
  [−0.25; +4.39] [CÁLCULO].
- **Condición para elegirla:** la misma que C2, y que el usuario la prefiera antes de ver resultados.
- **Plantilla:** `catalogo/ejemplos/mt5_us100_orb5_dir_gap.yaml`.

### Para preregistrar en Binance

C13 y C4b capturan el mismo fenómeno: se preregistra **una**, la versión por defecto (C13). C4b solo entra si C13 no
cumple su condición de ejecución en la demo y C4b sí (`DE_LA_MESA_AL_MOTOR.md` §8.2). C6 no busca edge.

#### C13 · ETH "M1 con stop de catástrofe" · ✅ bruto · ⚠️ operable / C · versión por defecto

- **Plataforma:** Binance futuros USDT-M, en Binance Demo Trading. Solo ETHUSDT.
- **Piezas:**
  - D1 + D7 → E4: a las 10:30 ET, el signo del retorno de la primera hora fija la dirección; entrada con límite
    post-only al cierre de la primera hora, con caducidad de 1 vela (si no se llena, no se opera y se registra);
  - stop de catástrofe en el exchange a 1.0 × ATR14 diario de D−1 desde la entrada (Wilder sobre las velas diarias UTC
    del perpetuo), con `STOP_MARKET` `reduceOnly`;
  - salida por tiempo 1 vela antes del cierre de NYSE (15:45 ET); sin objetivo y sin breakeven;
  - tipos de día B1, B2, B3 y B8; vetos de FOMC (F4) e IPC (F5) de día completo; filtros F3, F8, F11, F14, F15 y F16;
  - tamaño P1 (0.10 %), P3 (≤ 1.5x, recortando), P4, P5 y P7.
- **Prueba completa** (ensayo M1_OPER-01, preregistrado) [CÁLCULO, 11 §3]:
  - bruto +22.5 pb [+11.6; +34.8] y **neto mixto +13.8 pb [+3.0; +26.1]** por sesión (n 1 371); Holm 0.010 en la
    familia de 126 ensayos;
  - con una vela de retraso, +12.4 pb [+1.8; +23.8];
  - el stop cuesta −1.6 pb [−4.4; +0.9] y salta en el 1.9 % [1.3; 2.7] de las operaciones;
  - el llenado simulado es del 98.0 % [97.1; 98.6], y la selección adversa cuesta ≈1.8 pb por sesión;
  - mismo signo en los tres subperiodos del bruto.
- **Por qué es la versión por defecto:** por un argumento **de ejecución**, no de rentabilidad. Aguanta una vela de
  retraso y C4b no; su primera mirada llega antes (4.0 años frente a 8.4). La diferencia de Sharpe entre las dos
  incluye el 0 (+0.06 [−0.76; +0.94]) [CÁLCULO, 11 §3.4; OPINIÓN].
- **Riesgo que cubre cada pieza:** F4/F5, las velas de FOMC (×3.7) e IPC (×2.9); B8 y F11, los días sin apertura de
  NY; F8, las incidencias del exchange; el stop de catástrofe, la cola de una sesión sin stop.
- **Debilidades** (los tres avisos de E4):
  - sin los vetos de FOMC e IPC, el neto incluye el 0 (+9.1 pb [−1.2; +20.2]), y esa comprobación no estaba
    preregistrada;
  - DSR bajo: Sharpe 0.065 por sesión frente al 0.24 que exige el DSR con N = 259; el nivel A es inalcanzable;
  - con entrada taker, +10.6 pb [−0.4; +22.8]; con costes ×2, +5.0 [−5.8; +17.3]; sin el 1 % mejor de las sesiones,
    +5.6 [−4.6; +16.2]: los tres IC incluyen el 0;
  - el neto de cada subperiodo, por separado, incluye el 0;
  - falta la reproducción independiente;
  - BTC queda fuera: es frágil (Holm 0.726; 0.0 pb en 2025).
- **Costes:** 9 pb de ida y vuelta en el escenario mixto y 14 pb en el taker, más el funding de las liquidaciones que
  cruce (incluido en las cifras).
- **Rentabilidad al tamaño prescrito:** +0.40 % del capital al año [−0.04; +0.85]; con costes ×2, +0.02 %
  [−0.43; +0.46]. MaxDD de un año: 0.9 % en el percentil 95. Con 1 000 USD, +4 USD al año, y solo el 41 % de las
  sesiones llega al mínimo de 20 USDT: hacen falta ≈1 090 USDT para operar más de la mitad de los días [CÁLCULO,
  `rentabilidad_y_potencia.md`; `DE_LA_MESA_AL_MOTOR.md` §7].
- **Potencia y fechas:** con 1 año de datos nuevos, P(t ≥ 2) = 16 %; el 80 % de potencia exige 8.2 años. Primera mirada
  con 923 sesiones (≈4.0 años con K = 1; ≈4.9 con K = 2) [CÁLCULO, `GATE_INTRADIA.md` §7].
- **Tipo de día:** día hábil de NYSE sin FOMC ni IPC.
- **Plantilla:** `catalogo/ejemplos/binance_futures_eth_m1_catstop.yaml`.

#### C4b · ETH "ORB de dirección con límite maker al cierre del rango" · ⚠️ / C · alternativa si C13 no se puede ejecutar

- **Plataforma:** Binance futuros USDT-M, en Demo Trading. Solo ETHUSDT.
- **Piezas:** D1 + D7 → E3 (versión DIR): al cierre de la vela de 09:30-09:45 ET, límite post-only al precio de cierre
  en la dirección de su color, con caducidad de 1 vela; stop en el extremo opuesto del rango (S2) con `STOP_MARKET`
  `reduceOnly`; salida 1 vela antes del cierre de NYSE. Vetos de FOMC e IPC de día completo; filtros F3, F8, F11, F14,
  F15 y F16; **sin F1**, porque eliminaría las sesiones con edge. Tamaño P1 (0.10 %, por debajo del techo P4 de
  0.14 %), P3 (≤ 1.5x, recortando), P5 y P7.
- **Por qué:** es la única versión del ORB de cripto que conserva algo con un modelo de llenado realista: se llena el
  98 % [97.1; 98.6] y, en las condiciones de C13, deja +0.157 R por sesión [−0.017; +0.341]. El bruto tiene Holm 0.010
  y placebo de dirección p 0.002 [CÁLCULO, verif. B; 11 §3.3].
- **Debilidades:** el neto incluye el 0; la operación mediana pierde −1 R y el edge vive en la cola; muy sensible a la
  latencia (con una vela de retraso, −0.035 R [−0.152; +0.082]); con costes ×2, −0.055 R; se debilita en 2024-26; el
  tope de apalancamiento recorta los días de rango estrecho; en BTC la misma versión da −0.002 R [−0.144; +0.145].
- **Rentabilidad al tamaño prescrito:** +3.27 % del capital al año [−0.80; +7.70], con 12 veces más nocional que C13;
  con costes ×2, −1.50 % [−5.71; +2.91]; MaxDD de un año de 7.5 % en el percentil 95 [CÁLCULO].
- **Plantilla:** `catalogo/ejemplos/binance_futures_eth_orbdir_maker.yaml`.

#### C6 · Motor diario de tendencia T3 · ⚠️ / C · validación de la ejecución en spot

- **Plataforma:** Binance spot (el perpetuo, solo como comparación).
- **Piezas:** R0 → E5 en 10 monedas; salidas S4 (salida de la señal) y S9 (stop de catástrofe); tamaño P2 (15 %) y P3;
  kill-switch S7/S8.
- **Por qué:** es la familia con mejor literatura, el motor ya está programado y opera una vez al día, así que es la
  forma más barata de validar la ejecución en spot (órdenes, stops `STOP_LOSS`, reconciliación).
- **Debilidades:**
  - no tiene ventaja ajustada por riesgo: Sharpe 0.411 [−0.876; +1.673] frente a 0.441 [−0.47; +1.41] de comprar y
    mantener BTC, y DSR 0.372;
  - su menor drawdown se debe a la menor exposición: BTC con volatilidad objetivo da Sharpe 0.521 [−0.44; +1.52] y
    MaxDD 23.5 % [13.1; 44.4] [CÁLCULO, 11 §7];
  - decae en 2024-26 y tiene sesgo de supervivencia;
  - con 10 monedas necesita ≈650 USD para que un paso de 0.25 supere el mínimo de 5 USD [CÁLCULO aproximado;
    VERIFICAR el mínimo].
- **Rentabilidad al tamaño prescrito:** +4.05 % del capital al año [−7.94; +18.42]; MaxDD histórico 18.2 %, cerca del
  20 % de parada [CÁLCULO].
- **Riesgo que cubre cada pieza:** S9, el hueco o el crash entre dos cierres diarios; P2, las colas; P3, la
  concentración en altcoins, que en estrés se mueven como una sola apuesta; S7/S8, las rachas y los bugs.
- **Votos del panel:** 0/5 como finalista; recomendado solo para validar la ejecución.
- **Plantilla:** `catalogo/ejemplos/binance_spot_t3_trend.yaml`.

### Otras combinaciones (no se preregistran ahora)

**C1 · US100 "apertura con contexto" (gap o inside day; open drive si no hubo ORB)** · ⚠️ sustituida por C11/C2
- De sus tres entradas solo se replica el ORB con gap. El inside day sin gap da +0.069 R [−0.207; +0.374] en SPY y es
  negativo en el CFD; el open drive en días sin contexto da +0.104 R [−0.026; +0.242] y ≈0 desde 2020, y su entrada de
  las 10:00 choca con los datos de las 10:00. Añade grados de libertad sin evidencia [CÁLCULO, verif. A; 13 §5].

**C3 · Acciones megacap en modo sombra** · 🗑️ para operar
- MT5 demo, CFD de acciones. **No envía órdenes.** E10 con D2 y F7 (🔒: sin fuente de resultados). Solo merece la pena
  si de todos modos se programa el soporte de acciones. ESMA: apalancamiento minorista de 5:1 en acciones.

**C4 · ORB de ruptura en ETH/BTC con entrada maker (versión original)** · 🗑️
- La orden límite en el nivel roto se llena en el 27 % de las sesiones y esas pierden (ETH −0.027 R por sesión
  [−0.083; +0.038]). Además, "apalancamiento ≤ 1x" sin F1 ni P3 no estaba garantizado: el nocional llegaba a 8-10x. La
  sustituye C4b.

**C5 · M1 en días bajistas** · ⚠️ hipótesis *post hoc*
- Binance futuros. D6 (cierre de D−1 por debajo de la SMA50) → E4 con stop de catástrofe.
- M1 en días bajistas: BTC +19.2 pb [+4.4; +34.8] y ETH +36.9 pb [+18.8; +55.2], frente a +6.1 [−5.2; +16.9] y +8.9
  [−5.2; +23.5] pb en días alcistas. Es uno de ~2 800 t publicados sin corrección. Shen et al. encuentran las
  ganancias sobre todo en caídas [EVIDENCIA].
- Necesita su propio preregistro (la cuota de ensayos de M1 guarda 1 para él) y datos posteriores a 2026-09, que están
  bloqueados como muestra intacta (`HOLDOUT_LOCK.md`).

**C7 · T3 + capa de riesgo** · ⚠️ hipótesis para un ciclo nuevo
- C6 más multiplicadores ≤ 1: REGIME (exposición ×0.5 si BTC cierra por debajo de su SMA200), FVETO (sin largos nuevos
  con crowding de funding) y N6 (Fear & Greed > 80).
- REGIME y FVETO quedaron cerrados por el panel (2/5 y 1/5); en BRK4H el filtro de funding dio p 0.030, 0.091 tras Holm
  [CÁLCULO]. Un overlay solo se acepta si reduce el CVaR95 o el MaxDD con p < 0.05.

**C8 · Carry delta-neutral** · ⚠️ solo paper, sin ventaja
- Binance spot + perpetuo; E7, P3 (≤ 20 % del capital por símbolo y ≤ 70 % en total) y S1.
- El funding ya está verificado (H14), y la familia no tiene ventaja: Sharpe fuera de muestra 0.145 [−0.534; +3.600],
  PBO 1.000 y −0.274 con el funding a la mitad [CÁLCULO, FINAL_REPORT]. Nivel C: solo paper.

**C9 · Módulo multiplataforma "apertura de NY"** · propuesta de arquitectura [OPINIÓN]
- Un solo motor de sesión con XNYS y adaptadores por instrumento: US100 con la versión preregistrada (C11, o C2/C12 si
  C11 no se puede ejecutar) y ETH con C13 (o C4b); vetos de calendario compartidos; contexto distinto por instrumento.
  Es lo que pide la spec 006.
- P7: presupuesto de riesgo conjunto ≤ 0.5 % en la apertura, repartido por prioridad ex ante a las 09:30 ET, y
  kill-switch sobre el capital consolidado, porque los límites del usuario (20 % de drawdown total, 5 % diario) son de
  la cuenta total. La correlación medida (Spearman 0.45-0.46 entre el retorno de QQQ y el de BTC/ETH desde las 09:45)
  justifica tratarlas como una sola apuesta.
- US100 es el instrumento natural: su coste en R es de 4 a 27 veces menor que el de BTC [CÁLCULO, con cifras de US100
  que son cotas optimistas]. MT5 solo corre en el PC Windows del usuario, y hay dos relojes (servidor NY+7 y UTC).

**C10 · Validación de la ejecución con 100 USD reales** · excepción de la constitución
- Binance, después de 4 semanas de demo sin incidencias; como mucho 100 USD por mercado, **sin apalancamiento**; es
  coste de ingeniería y **nunca cuenta como evidencia**.
- Opciones (elige el usuario):
  1. exposición a BTC de como mucho el 25 % de los 100 USD, a través del propio bot (spot). Con todo el capital no
     cabe en el kill-switch (C0);
  2. T3 restringida a BTC/ETH en spot, si los pasos de 0.25 superan el mínimo de spot [VERIFICAR].
- Por qué no el ORB de cripto, M1 ni US100: con 100 USD, C11 y C13 no ejecutan ninguna operación (Mesa, pregunta 3), y
  la aritmética de §7.7.
- Límites: −5 % diario ≈ 5 USD y drawdown del 20 % ≈ 20 USD, con parada y revisión humana.

### 6.12 Playbook "tipo de día → combinación"

Las reglas se evalúan en orden y **la primera que se cumple decide**. Todas usan solo información anterior a la
decisión (§2.1). Las filas marcadas con ⚠️ solo se aplican si se preregistraron.

**Lo que el playbook puede decidir hoy** [OPINIÓN, Mesa, pregunta 2]: operar la versión preregistrada, no operar o
operar con mitad de riesgo. No elige entre setups distintos según el tipo de día, porque no hay un detector ex ante de
rango o de ruptura fallida, ni un segundo setup con evidencia que gane cuando el primero pierde.

**US100 (MT5).** Se evalúa a las 09:00 ET con los datos de D−1, y el gap se confirma a las 09:30.

| Orden | Si se cumple… | Entonces | Motivo |
|---|---|---|---|
| 1 | Calendario caducado (`check` devuelve 1), datos incompletos, kill-switch activo, festivo o cierre extraordinario | C0: no operar | Fallo seguro |
| 2 | Día de FOMC | C0 todo el día | El ORB pierde ya antes de las 14:00 (plano a las 13:55, −0.53 R [−0.84; −0.11]) |
| 3 | Media jornada | C0 [OPINIÓN: son 1-3 días al año y no merecen un parámetro] | No medido |
| 4 | \|gap\| ≥ 0.25 ATR | La versión preregistrada: C11, o C2/C12 si C11 no cumplió su condición de ejecución. Los días de IPC y NFP se operan igual y se publican aparte | CFD +0.153 R [+0.065; +0.243]; SPY +0.127/+0.191 R |
| 5 | Sin gap | C0 | SPY −0.103 R [−0.176; −0.026]; CFD −0.024 R [−0.103; +0.059] |

**Binance (ETH).** Se evalúa antes de la apertura de NY con los datos de D−1. El motor diario C6 va aparte, a las
00:05 UTC.

| Orden | Si se cumple… | Entonces | Motivo |
|---|---|---|---|
| 1 | Calendario caducado, kill-switch activo, fin de semana o festivo de NYSE, media jornada | Sin intradía (C0) | Fallo seguro; no hay apertura de NY o es corta |
| 2 | Día de FOMC | Sin intradía en todo el día (F4) | Vela ×3.73; veto por riesgo |
| 3 | Día de IPC | Sin intradía en todo el día: no se abre el setup de apertura, que es el único (F5) | Vela ×2.89; veto por riesgo. C13 se midió con este veto |
| 4 | ⚠️ Shock ≥ 4σ en las últimas 24 h | No abrir en contra de la continuación | D9 |
| 5 | ⚠️ Tercil alto de volatilidad | Mitad de riesgo | Sin diferencias significativas: solo como reductor |
| 6 | ⚠️ Tendencia bajista (cierre de D−1 por debajo de la SMA50) | C5, solo como hipótesis aparte | *Post hoc* |
| 7 | Resto: día hábil de NYSE, con o sin NFP o vencimientos | La versión preregistrada: C13, o C4b si C13 no cumplió su condición de ejecución; 1 operación al día | Edge bruto de la apertura de NY; el NFP y los vencimientos no cambian ningún setup (B12, B13) |
| 8 | Cualquier día a las 00:00 UTC | Nunca un ORB UTC | Percentil 3-10; neto taker negativo |

**Por qué el IPC se veta en cripto y no en US100 (H28)** [OPINIÓN, apoyada en 13 §4, 11 §3 y 11 §6]:
- **No es por la hora.** En los dos mercados el dato sale a las 08:30 ET, antes de cualquier entrada: C11 entra a las
  09:45, C4b a las 09:45 y C13 a las 10:30.
- **Es por lo que usa cada setup.** El edge de C11 depende del gap, y el IPC y el NFP fabrican justo ese gap: el 75 %
  [61; 85] de los días de IPC pasa el filtro de gap, frente al 49 %. Además, C11 no tiene ninguna posición abierta a
  las 08:30, y su ORB con gap no empeora de forma detectable esos días (−0.14 R [−0.63; +0.47] en IPC; −0.10 R
  [−0.47; +0.29] en NFP). Vetarlos sin pruebas de daño quitaría 8-10 operaciones al año y bajaría la potencia.
- **En cripto no hay subasta ni gap**, y el filtro de gap funciona al revés (D2). M1 da menos en días de IPC (−23.2 y
  −43.0 pb, con IC que incluyen el 0) y la vela del dato es ×2.89. El veto F5 es de prudencia, y C13 se midió con él:
  quitarlo ahora sería otra combinación.
- **El NFP no se veta en ningún mercado.** En cripto la sesión de NY no es más volátil esos días (×0.97 [0.76; 1.21] en
  BTC) y ningún setup cambia (B13). En US100 se vigila con el IPC (U5).
- **Qué cambiaría la regla.** Si un test preregistrado con datos nuevos muestra daño en los días de IPC o NFP de US100,
  se añade el veto. El subgrupo vigilado se publica aparte en la demo y en el gate.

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

El detalle, con fechas y criterios de hecho, está en `catalogo/DE_LA_MESA_AL_MOTOR.md` §3 y en
`catalogo/GATE_INTRADIA.md`.

1. **Ficha** de este catálogo y **plantilla** llena (`catalogo/combination.schema.json`), validada con
   `validar_combinaciones.py`. Para una combinación nueva, antes, **backtest walk-forward con costes** ×1 y ×2 (§7.3);
   las seis plantillas de ejemplo ya lo tienen, dentro de muestra.
2. **Revisión de 5 perspectivas** de las plantillas y de este catálogo (pendiente).
3. **Preregistro** de la versión por defecto (§7.2): C13 y, si el usuario elige K = 2, C11. El reloj del gate empieza
   con ese commit.
4. **Construir el motor:** calendarios (spec 011), conector de MT5 (005) y motor de sesión (006) en paralelo, y log y
   gate intradía (012) [VERIFICAR la numeración de 011 y 012]. Hasta entonces, nada ejecuta las plantillas.
5. **El usuario confirma** `config/daytrade_risk.yml`, el capital de referencia y el broker de la demo de MT5.
6. **Demo automática:** 1 semana en sombra y al menos 4 semanas con límites duros (§7.6). Mide la ejecución: C11
   necesita ≈8 semanas para sus 20 fills, y C13 ≈16 semanas para sus 69 sesiones.
7. Opcional: **100 USD reales** solo para validar la ejecución (§7.7).
8. **Prueba con datos nuevos** en dos miradas (gate intradía, §7.5). La primera llega hacia 2030-2032.
9. **Dinero real escalado**, solo con nivel A, o con nivel B y ≥ 3 meses de demo prolongada si el usuario acepta que
   el nivel B baste (Mesa, pregunta 4). La constitución exige como mínimo 4 semanas de demo o paper.
10. **Porcentaje de decisión**, solo cuando exista un método calibrado (§7.4).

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
- el número acumulado de ensayos según el log append-only, encadenado por hash: **N = 259** en day trading a
  2026-12-02, suma de `data/trials/daytrade/*.jsonl` (cripto intradía 126; US100 y acciones 105, con el peso aproximado
  de la investigación perdida; índices 11; basura minorista 17). Con la cota alta, 294; con el log de cripto diario
  (`data/trials/trials.jsonl`), 280. La plantilla lo guarda en `trials_n` [CÁLCULO, `trials_daytrade.py`];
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
- cripto: los perpetuos de BTC y ETH desde el 2026-09-11 y el spot de 2017-08 a 2020-08 ya están descargados de
  data.binance.vision y **bloqueados** sin mirar (`catalogo/HOLDOUT_LOCK.md`). Se abren una sola vez, con una
  especificación preregistrada. Lo que llegue después se captura hacia delante (spec 012);
- US100: velas del CFD del broker exportadas desde la demo. Los datos de Dukascopy terminan en 2023-09 y no hay una
  ruta para los posteriores [VERIFICAR].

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
  SOL NY DIR [−0.313; −0.022] y los ORB de las 00:00 UTC). C13, con entrada maker y salida taker, sí: +13.8 pb
  [+3.0; +26.1], dentro de muestra y con los vetos.

El gate **no se relaja** a posteriori.

**Gate intradía** (`catalogo/GATE_INTRADIA.md`, H05). Concreta este gate para el day trading [CÁLCULO; OPINIÓN]:
- decide solo la muestra posterior al commit del preregistro, con dos miradas (O'Brien-Fleming): una a mitad del n y
  otra al final. Con K combinaciones a la vez, el error se reparte entre ellas: con K = 1, z ≥ 2.797 en la primera
  mirada y z ≥ 1.977 en la final; con K = 2, z ≥ 3.183 y z ≥ 2.250;
- n de las miradas: C11, 542 y 1 084 operaciones (≈4.3 y 8.6 años); C13, 923 y 1 846 sesiones (≈4.0 y 8.1 años). Con
  K = 2, la primera llega hacia los 5 años;
- **el nivel A es inalcanzable** con estos edges: con N = 259, el DSR exige un Sharpe por operación o sesión de 0.24
  (0.16 con la varianza nula), y C11 tiene 0.085 y C13 0.065. Solo cabe el nivel B, que además exige neto > 0 con
  costes ×2, PBO ≤ 0.30, superar los placebos de dirección y de hora, ningún subperiodo catastrófico y el DSR
  publicado;
- el nivel B lleva a una demo de ≥ 3 meses y, después, a dinero real **solo si el usuario acepta** que el nivel B baste
  (`GATE_INTRADIA.md` §3.2). Sin esa decisión, el day trading no tiene camino a dinero real.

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
  techo de la cuenta en margen aislado. El equivalente de day trading es `config/daytrade_risk.yml` (riesgo por operación, presupuesto conjunto, horas,
  vetos, pisos de coste y retirada), aún sin confirmar por el usuario (`user_confirmed: false`). El kill-switch de S7
  cierra todo lo intradía con −5 %.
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

**Criterio de éxito:** 4 semanas sin incidencias de ejecución y fills dentro de 2σ del modelo. El plan cerrado, con
la lista de incidencias, el n mínimo de cada métrica y lo que la demo puede no medir, está en
`DE_LA_MESA_AL_MOTOR.md` §4-§5. **El P&L de la demo no
es criterio**, por pura aritmética (cuatro semanas son unas 20 sesiones; en US100 solo opera la mitad con gap)
[CÁLCULO, `catalog_arithmetic.py` y `arith_post_verificacion.py`]:

| Setup | Edge por operación | t esperado tras 4 semanas | Operaciones para t = 3 | Años a su frecuencia |
|---|---|---|---|---|
| C11 · US100 ORB-15 de ruptura con gap, bruto | +0.153 R (desviación 1.59 R) | 0.30 | 980 | 7.8 |
| C2 · SPY ORB-5 de ruptura con gap, bruto | +0.127 R (desviación 2.33 R) | 0.17 | 3 051 | 24.8 |
| C12 · SPY ORB-5 de dirección con gap, bruto | +0.191 R (desviación 3.01 R) | 0.20 | 2 234 | 18.2 |
| M1 ETH (09, sin stop), bruto | +21.8 pb (desviación 224 pb) | 0.43 | 952 | 3.8 |
| M1 ETH (09, sin stop), neto mixto | +12.8 pb | 0.26 | 2 765 | 11.0 |
| C4b · ORB-DIR ETH con límite, neto mixto | +0.121 R por operación llenada (desviación 3.49 R) | 0.16 | 7 464 | 29.6 |
| ORB-DIR BTC, bruto | +0.300 R (desviación 3.17 R) | 0.42 | 1 007 | 4.0 |
| ORB-BRK ETH, bruto | +0.248 R (desviación 2.37 R) | 0.47 | 825 | 3.3 |

t = 3 es el listón de descubrimiento. Para una prueba preregistrada basta t ≈ 2, que exige unas 4/9 partes de esas
operaciones. La conclusión no cambia: la demo valida la ejecución, y el edge solo se valida con datos nuevos y años
de muestra. Para C11 y C13 completas, con 1 año de datos nuevos, P(t ≥ 2) es del 15 % y del 16 % (Mesa, pregunta 4)
[CÁLCULO, `rentabilidad_y_potencia.md`].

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
| C13 (M1 ETH) con 100 USD | Con 0.10 % de riesgo y el stop mediano de 545 pb, el nocional es de ≈1.8 USDT: ninguna sesión llega a los 20 USDT | No |
| US100 con 0.01 lotes (≈282 USD de nocional) y 100 USD | 2.82x. Muchos brokers tienen un lote mínimo de 0.1 en índices (≈28x). Con un stop de ~32 pb, 0.01 lotes arriesgan ≈0.9 USD, el 0.9 % del capital | **No**: exige apalancamiento y supera el techo de 0.5 %. Tampoco hay broker |
| Spot BTC/ETH (mínimo de ~5 USD [VERIFICAR]) | Cabe | Sí, pero el day trading en spot es 🗑️ por coste: se usa C10 |

### 7.8 Lo que nunca se hace

- Cambiar parámetros por el P&L del mes. Una variante nueva es una familia preregistrada nueva.
- Elegir entre versiones (C11, C2, C12; C13, C4b) por su resultado. Se elige antes, con datos de ejecución.
- Relajar el gate, mirar una muestra intacta sin su preregistro o abrirla más de una vez (`catalogo/HOLDOUT_LOCK.md`).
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
- **ATR14**: media de Wilder de 14 periodos del rango verdadero, max(H−L, |H−C₋₁|, |L−C₋₁|). En US100 se calcula
  sobre la sesión regular con las velas M1 del broker (U1); en cripto, sobre las velas diarias UTC.
- **B&H**: *buy and hold*, comprar y mantener.
- **Basis**: diferencia relativa entre el precio del futuro y el del contado.
- **Bootstrap**: remuestreo de los datos para estimar un IC sin suponer normalidad.
- **Brier score**: error cuadrático medio de una probabilidad. Sirve para comprobar si está calibrada.
- **Carry**: rendimiento por mantener una posición (aquí, cobrar el funding con spot largo y perpetuo corto).
- **Chandelier**: trailing stop a k veces el ATR por debajo del máximo desde la entrada (en cortos, por encima del
  mínimo).
- **Coste de equilibrio**: coste de ida y vuelta con el que el neto medio se queda en 0.
- **CVaR95**: pérdida media del 5 % de los peores días.
- **Data snooping**: encontrar patrones por haber probado muchas cosas sobre los mismos datos.
- **DCA**: comprar una cantidad fija a intervalos regulares.
- **Donchian**: canal formado por el máximo y el mínimo de n periodos (aquí, de cierres).
- **Drawdown (DD), MaxDD**: caída desde el máximo previo del capital; MaxDD es la mayor.
- **DSR (Deflated Sharpe Ratio)**: probabilidad de que el Sharpe sea real tras descontar el número de pruebas y la
  no normalidad.
- **Ensayo**: cada configuración distinta que llega a calcular métricas. Consume presupuesto (N ≤ 40 en cripto
  diario) y queda en el log; en day trading, hoy N = 259 (§7.2).
- **Fade**: operar en contra de un movimiento.
- **FLATTEN / BLOCK_ENTRIES**: estados del kill-switch: cerrar posiciones y bloquear hasta el día siguiente / no abrir
  entradas nuevas (S7).
- **FOMC / IPC / NFP**: decisión de tipos de la Fed / índice de precios al consumo / informe de empleo de EE. UU.
- **Funding**: pago periódico entre largos y cortos de un perpetuo. Si es positivo, pagan los largos.
- **Gap**: diferencia entre la apertura y el cierre anterior, medida aquí en ATR.
- **Holdout (muestra intacta)**: datos que nadie ha mirado y que se abren una sola vez, con una especificación
  preregistrada (`catalogo/HOLDOUT_LOCK.md`).
- **Holm**: corrección de p por pruebas múltiples, menos conservadora que la de Bonferroni.
- **IC95**: intervalo de confianza del 95 %.
- **Inside day**: día cuyo rango cabe dentro del día anterior.
- **K**: número de combinaciones que se prueban a la vez en el gate intradía; el error admitido se reparte entre
  ellas.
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
- **Noise area**: zona alrededor de la apertura por la que el precio suele moverse a cada hora del día (E11).
- **Open drive**: apertura que avanza en una dirección sin retroceder.
- **O'Brien-Fleming**: regla para mirar los datos antes del final sin inflar el error: exige mucho en las miradas
  tempranas y casi lo normal en la final.
- **OI (open interest)**: número de contratos abiertos.
- **Opex / cuádruple hechicería**: vencimiento mensual de opciones (tercer viernes) / vencimiento trimestral de
  futuros y opciones.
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
- **Spec**: especificación de Spec Kit; define qué se construye y su criterio de hecho.
- **Spread**: diferencia entre el precio de compra y el de venta.
- **Tercil de volatilidad**: en cuál de los tres tercios de su historia está la volatilidad de hoy.
- **Trailing stop**: stop que se mueve a favor y nunca en contra.
- **TWAP / VWAP**: precio medio del día ponderado por tiempo / por volumen.
- **TSMOM**: momentum de serie temporal; comprar lo que ha subido en los últimos n días.
- **Vela cerrada**: vela cuyo periodo ya terminó. Las señales solo usan velas cerradas.
- **Volatilidad objetivo**: tamaño ajustado para que la volatilidad de la posición o cartera sea constante.
- **Walk-forward**: optimizar con el pasado, probar en el tramo siguiente y avanzar.
- **Wilson**: intervalo de confianza para una proporción (por ejemplo, una tasa de llenado).
- **XNYS**: código del calendario de la Bolsa de Nueva York en `exchange_calendars`.

---

## 9. Pendientes de verificar

El estado de cada hueco de la crítica de la v0.2 (H01-H35), con su evidencia, está en `catalogo/VERIFICACION.md`,
sección v0.3. Lo que sigue abierto:

1. **Coste real de US100 en la apertura** (spread por minuto de 09:30 a 09:50 ET y slippage de las órdenes stop),
   medido en la demo. Decide si C11 se puede ejecutar y calibra F2. Hasta entonces, 0.35-0.64 pb es una cota
   optimista.
2. **Datos de US100 fuera de muestra:** los de Dukascopy terminan en 2023-09 y el archivo parece truncado en 200 000
   filas. No hay una ruta para los posteriores; la vía prevista es exportar las velas M1 del CFD del broker desde la
   demo (H16, parcial).
3. **Reproducción independiente de C13 y de la noise area (E11).** Las dos cumplen sus criterios preregistrados y les
   falta solo esto para pasar de ⚠️ a ✅ (siempre en nivel C hasta la prueba con datos nuevos).
4. **Revisión de 5 perspectivas** de las seis plantillas y de este catálogo antes del preregistro (H19, parcial).
5. **Calendarios** (H01, parcial): 21 fechas de IPC y 21 de NFP siguen en estado "verificar" porque bls.gov devolvió
   403; la fecha del IPC de septiembre de 2027 (14 o 19 de octubre) [VERIFICAR]; que el motor llame a `check` cada día
   y avise antes de `review_by` (spec 011); y una fuente automatizable para los datos de las 10:00, los discursos de la
   Fed y los resultados (hoy 🔒).
6. **Binance:** comisiones reales (`/fapi/v1/commissionRate`), descuento de BNB en futuros (≈10 %), `MIN_NOTIONAL`
   vigentes de BTCUSDT (100) y ETHUSDT (20), mínimo de spot (~5 USD), soporte de `STOP_LOSS` por símbolo en spot y el
   host vigente de la demo de futuros (`demo-fapi.binance.com` frente a `testnet.binancefuture.com`). Las órdenes
   `algoOrder` y post-only (GTX) en la demo se comprueban con la prueba de humo del primer día (`DE_LA_MESA_AL_MOTOR.md`
   §4).
7. **MT5:** broker de la demo, especificación del contrato US100 (USD por punto, lote mínimo), desfase del servidor
   (NY+7 es evidencia secundaria), `trade_mode` y retcode 10027 en un terminal real.
8. **Tasa de llenado maker y selección adversa** reales en la demo de Binance, frente al modelo de velas de 15 min.
9. **Textos fuera de este catálogo que aún dicen otra cosa:**
   - el aviso del validador y el comentario de `config/daytrade_risk.yml` piden unificar el texto de F5; ya está hecho
     aquí (§4.3), y `source_catalog` de la config sigue citando la v0.2;
   - `config/research.yml` excluye BNB por los ceros de su funding, pero esos ceros también están en el dato oficial
     (H14): la exclusión ya no se justifica por la calidad del dato;
   - la constitución, principio III, dice "−5 % cierra y bloquea"; la decisión del usuario del 2026-12-02 manda, y
     alinear el texto (PATCH 1.1.1) es decisión suya.
10. **Réplicas citadas sin fuente localizada:** el ORB de QQQ con 2.2 centavos, el ORB-15 de NQ con −0.014 R, los
    "avisos de 2026" de ESMA y SSRN 6701738. (La noise area con Sharpe 0.39 y Gao después de 2014 ya tienen fuente y
    prueba propia: E11 y E12.)
11. **Porcentaje de decisión:** reconstruir el método y calibrarlo fuera de muestra antes de usar ninguna cifra.
12. **Sin prueba propia:** triángulos y banderas (⚠️); copy trading y canales de señales (🔒 la prueba directa); la
    redacción de la regla de vencimiento del CME, que solo cambiaría 2025-12 [VERIFICAR].
13. **Numeración de las specs 011 y 012** [VERIFICAR]: no existe todavía el directorio `specs/`.
