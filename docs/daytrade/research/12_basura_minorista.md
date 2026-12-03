# La basura minorista, medida: Fibonacci, Elliott, Ichimoku, figuras, Keltner, Heikin-Ashi, bots, copy trading, señales y el scalping de 1 minuto

**Fecha:** 2026-12-02. **Agente:** basura-minorista. **Rama:** `feature/catalogo-estrategias`.
**Cubre:** el hueco **H30** de `catalogo/CRITICA_v02.md` y la parte de **Bollinger y RSI en 1 minuto** del hueco **H31**.
La parte de H31 sobre pivotes, Camarilla y bandas de VWAP está en `13_indices_intradia.md` (agente indices-intradia).

> **Para qué sirve este documento.** El usuario pidió que el catálogo filtre la basura y ponga todo sobre la mesa. Esto
> es lo que va a encontrar en YouTube, en Telegram y en la propia app de Binance. Cada elemento tiene: qué promete, qué
> dice la evidencia publicada, una prueba propia con datos reales cuando se puede, y un nivel con el criterio del §1.3
> del catálogo. **Nada de esto opera.** Ningún elemento llega a ✅.

> **Revisión v0.3 (2026-12-03).** Corregidos: R10 (filtro de funding de MR-Range, §1.4 y §3.4), R14 (re-ejecutar
> `s0_resumen.py` ya no añade registros repetidos al log, §1.4) y R26 (qué muestras de reserva usaron estas pruebas,
> §1.3). Ningún nivel cambia.

**Etiquetas.** [EVIDENCIA] = dato publicado, con su fuente (§8). [CÁLCULO] = sale de un script de
`docs/daytrade/research/12_basura/`. [OPINIÓN] = juicio razonado. [VERIFICAR] = no se pudo confirmar.

---

## 0. Veredicto en una tabla

Los niveles son los del §1.3 del catálogo: ✅ candidato · ⚠️ débil o sin evidencia propia · 🗑️ basura · 🔒 no
comprobable. Dentro de 🗑️ se distingue **basura medida** (la probamos aquí y pierde o no se distingue del placebo) de
**basura por evidencia externa** (no la probamos, pero la literatura o la aritmética la descartan).

| Elemento | Qué promete | Prueba propia (resumen) [CÁLCULO] | Nivel |
|---|---|---|---|
| Retrocesos de Fibonacci (38.2/50/61.8 %) | El precio rebota en esos niveles | BTC 1h, 798 toques: reacción igual que en fracciones cercanas al azar (p del placebo 0.651) | 🗑️ basura medida |
| Extensiones de Fibonacci (127.2/161.8 %) | Son objetivos donde el precio gira | BTC 1h, 238 toques: igual que el azar (p 0.824) | 🗑️ basura medida |
| Ondas de Elliott | Cuentan "en qué onda estamos" y dónde acaba | Sin prueba: el recuento es discrecional y se rehace a posteriori | 🔒 no comprobable como método; 🗑️ por evidencia externa lo que sí se puede medir |
| Hombro-cabeza-hombro | Al romper el cuello, el precio cae (o sube, el inverso) | BTC 1h, 78 figuras: −23 pb a 24 h, igual que entradas al azar (p 0.754) | 🗑️ basura medida (poca muestra: solo descarta efectos grandes) |
| Doble techo y doble suelo | Lo mismo con dos picos | BTC 1h, 216 figuras: +5 pb, igual que el azar (p 0.395) | 🗑️ basura medida |
| Triángulos y banderas | Rupturas con objetivo medido | Sin prueba propia | ⚠️ sin evidencia propia (la literatura no muestra beneficio neto) |
| Heikin-Ashi | Velas "limpias" que muestran la tendencia | BTC 4h: pierde neto (Sharpe −0.81); su backtest ingenuo inventa un Sharpe de +18 | 🗑️ basura medida |
| Ichimoku (ruptura de la nube) | Sistema completo de tendencia | BTC diario: supera por poco al placebo (p 0.040; Holm 0.52) y no mejora a comprar y mantener | ⚠️ débil (es seguimiento de tendencia con otro nombre) |
| Keltner (ruptura del canal) | Rupturas de volatilidad | BTC 1h: no se distingue del placebo (p 0.203); neto ≈ 0 o negativo | 🗑️ basura medida |
| Reversión con Bollinger en 1 h | "Compra en la banda de abajo, vende en la media" | BTC 1h, 2 118 operaciones: acierta el 64.8 % y pierde −19.6 pb netos por operación | 🗑️ basura medida |
| MR-Range (Bollinger 1 h con filtros; el PLAN la descartó) | La versión "seria" de lo anterior | 18 operaciones en 6 años; igual que el azar (p 0.525; corregido en la revisión v0.3, R10) | 🗑️ basura medida |
| **Bollinger + RSI en 1 minuto (H31)** | Scalping de reversión | SPY 2001-26 y BTC 2023-26: hay un efecto bruto real pero de 0.6-1.0 pb, y el coste es de 2-14 pb | 🗑️ basura medida: pierde neto |
| Rotación top-k por momentum | Comprar las que más suben | 18 perpetuos: no mejora a elegir 3 monedas al azar (p 0.074); lo que gana es el mercado | 🗑️ basura medida |
| Largo/corto transversal por momentum | Largo las fuertes, corto las débiles | +127 pb/semana bruto (p 0.012), pero Holm 0.168, ≈ 0 en 2024-26 y universo superviviente | ⚠️ débil (fuera del day trading) |
| Reversión transversal semanal | Comprar las que más caen | Pierde: −140 pb/semana neto | 🗑️ basura medida |
| Bot de grid (spot) | "Gana con la volatilidad en cualquier mercado" | 71 ventanas de 30 días: −210 pb frente a no tocar nada; la app enseña "beneficio de grid" positivo el 100 % de las veces | 🗑️ basura medida |
| Bot DCA de promediado con multiplicador (martingala) | Gana casi todas las rondas | Gana el 100 % de 921 rondas, pero no mejora a una exposición pasiva igual y pasa el 65 % del tiempo atascado | 🗑️ basura medida |
| Martingala en general | Recuperar las pérdidas doblando | Aritmética: esperanza 0 o negativa y ruina casi segura con el tiempo | 🗑️ basura por evidencia externa (aritmética) |
| DCA de inversión simple (comprar una cantidad fija cada semana) | Promediar la entrada en el tiempo | No es un ensayo. Es la opción C0 del catálogo, con tamaño acotado | No es basura: es el benchmark C0, con el tope de exposición de C0 |
| Copy trading | Copiar a los que más ganan | Placebo con precios reales: el ranking lo encabezan traders sin habilidad; copiarlos pierde | 🗑️ basura por evidencia externa · 🔒 prueba directa (sin datos de los líderes) |
| Canales de señales (Telegram, Discord, X) | "Señales con un 80 % de acierto" | Aritmética del front-running; sin datos de canales | 🗑️ basura por evidencia externa · 🔒 prueba directa |

**Lo que sobrevive, y por qué no cambia nada.** Solo dos piezas superan a su placebo sin corrección: Ichimoku y el
largo/corto transversal. Ninguna pasa Holm. Ichimoku iguala a comprar y mantener BTC, que es más simple. El largo/corto
se apaga en 2024-26 y usa monedas que sobrevivieron. Ninguna es day trading. Ninguna cambia la Mesa de trabajo
[CÁLCULO, `s0_resumen.py`; OPINIÓN sobre el uso].

---

## 1. Cómo se probó

### 1.1 Términos que se usan

- **Placebo**: la misma prueba con niveles, momentos o monedas elegidos al azar. Si la regla real no gana a su
  placebo, la regla no aporta nada. El **p del placebo** es la proporción de placebos que igualan o superan a la regla
  real (0.651 quiere decir que el 65 % de los placebos lo hace igual o mejor).
- **IC95**: intervalo de confianza del 95 %, calculado con *bootstrap* (remuestreo de los datos 2 000 veces), por
  operación o por sesión (día). Si incluye el 0, el efecto no está demostrado. En proporciones se usa el intervalo de
  Wilson.
- **Holm**: corrección por haber hecho muchas pruebas. Con 17 pruebas, el azar da un p < 0.05 cada tanto; Holm lo
  descuenta.
- **pb** (punto básico) = 0.01 %. **Bruto** = antes de costes; **neto** = después de comisión, deslizamiento y funding.
- **Taker** = orden a mercado (paga más). **Maker** = orden límite que espera en el libro (paga menos). En los
  perpetuos de Binance la ida y vuelta cuesta 14 pb con taker, 9 con entrada maker y salida taker, y 4 con maker puro
  (catálogo §0, cifra de `09_cripto/common.py`).
- **Funding**: pago cada 8 horas entre largos y cortos en los **perpetuos** (futuros sin vencimiento). Si es positivo,
  pagan los largos.
- **ATR14**: rango verdadero medio de 14 velas; mide cuánto se mueve una vela típica.
- **Sharpe**: rentabilidad media dividida por su variabilidad, anualizada. Por encima de 1 es bueno; cerca de 0, nada.
- **Drawdown**: la mayor caída desde un máximo.

### 1.2 Preregistro y log de ensayos

- Las 17 configuraciones, con sus reglas, parámetros, datos, métrica, placebo y criterio de nivel, se escribieron en
  `12_basura/prereg.py` y se subieron a git (commit `b9ce72c`) **antes** de calcular nada sobre datos de mercado.
- Cada script registra sus ensayos en `data/trials/daytrade/ta_minorista.jsonl` antes de cargar los datos (formato de
  `apps/research/validation/trials_log.py`, cadena de hash verificada). Familias y cuotas: FIB 2, FIGURAS 2, VELAS 2,
  CANALES 2, BB_1H 2, UN_MINUTO 2, TRANSVERSAL 3, BOTS 2. Total 17, sin reserva.
- Los parámetros son los valores por defecto de la plataforma o del libro (Bollinger 20 y 2, RSI 14 con 30/70,
  Ichimoku 9/26/52, Keltner EMA20 ± 2 ATR10). No se ajustó ninguno.
- Robustez (no cuenta como ensayo nuevo): costes ×2, una vela de retraso, subperiodos y, en el transversal, el
  universo con monedas muertas.
- Con estos 17, el **N de day trading** para el Deflated Sharpe pasa a 259 (cota alta 294; proyecto 280)
  [CÁLCULO, `11_cripto_pendientes/trials_daytrade.py`, 2026-12-02].

### 1.3 Datos y procedencia

| Datos | Fuente | Comprobación |
|---|---|---|
| BTCUSDT perpetuo 15m, 1h, 4h y 1d, y su funding (2020-09 a 2026-09-09) | github.com/kbsingh1399/Backtesting_Data @ `735eb87` | sha256 contra `DATOS_REGENERADOS.md` en cada ejecución |
| SPY 1m (2001-2026; 6 317 sesiones usadas) | github.com/prsdro/spy @ `36c18e5` | sha256 contra `verificacion/A/results/inputs_provenance.json` |
| BTCUSDT perpetuo 1m (2023-09 a 2026-08) y velas diarias y funding de 21 perpetuos (2020-01 a 2026-08) | data.binance.vision (archivo oficial de Binance) | cada zip contra su `.CHECKSUM`; lista de sha256 en `12_basura/results/fetch_sha256.txt` (2 776 archivos) |

Nada se tomó después del 2026-08-31 ni del spot de 2017-2020: las muestras bloqueadas de `HOLDOUT_LOCK.md` quedan
intactas. **Pero no todas las reservas del repo** (corrección R26 de la revisión v0.3) [CÁLCULO, fechas de
`t5_un_minuto.py` y `t6_transversal.py`]: t6 usó velas diarias y funding de los 18 perpetuos del universo diario de
2020-01 a 2026-08, y t5, velas de 1 minuto de BTC de 2023-09 a 2026-08. Las dos incluyen del 2026-03-10 al 2026-08-31,
que es parte del holdout diario de futuros del motor diario (`config/research.yml`, `splits.holdout.futures`,
2026-03-10 → 2026-09-10). t6 lo usó, además, con estrategias diarias sobre el universo diario: para el motor diario ese
holdout ya está **usado**, no solo "contaminado en parte". Detalle en `HOLDOUT_LOCK.md`.

### 1.4 Errores encontrados y corregidos (transparencia)

1. `t4_bollinger.py` falló al ejecutarse (pandas 3 devuelve arrays de solo lectura). Se corrigió con una copia. No
   cambió ninguna regla.
2. En `t6_transversal.py`, el funding salía 0 porque se comparaban fechas en milisegundos con fechas en microsegundos.
   Se corrigió y se volvió a ejecutar. Solo cambian las cifras netas; el bruto, el placebo y su IC no cambian. El log es
   de solo añadir: el registro de métricas erróneo sigue ahí y el nuevo lo sustituye y lo dice.
3. La primera versión de `s0_resumen.py` trataba el p bilateral del grid como si fuera una mejora, aunque el efecto es
   negativo. Se corrigió la etiqueta; los p, el Holm y el criterio no cambian. Las etiquetas nuevas se añadieron al log
   con una nota.
4. **Revisión v0.3, R10.** En `t4_bollinger.py`, MR-Range comparaba la hora de cierre de cada vela (en
   microsegundos) con el índice del funding (en milisegundos). Todas las velas usaban el funding del 2026-09-09 16:00,
   un dato del final de la muestra, y el filtro preregistrado del corto ("funding vigente ≥ 0", `prereg.py`) nunca
   actuaba. Con una sola unidad, 7 376 de 52 790 velas tienen funding negativo y las velas con señal de corto pasan de
   18 a 15. Desaparece el corto del 2024-09-13 17:00 UTC (funding −0.0024 %, −155.2 pb, salió por stop). Es el mismo
   ensayo (`BB_1H-02`) y N no cambia; las métricas corregidas se añadieron al log con una nota. Antes → después:
   19 → 18 operaciones; bruto −11.3 pb [−62.3; +36.7] → **−3.3 pb [−54.8; +47.3]**; p del placebo 0.691 → **0.525**;
   neto taker −24.5 → −16.5 pb [−68.2; +34.5]; neto mixto −19.5 → −11.5 pb [−63.2; +39.5]; acierto 42.1 % → 44.4 %
   [24.6; 66.3]; stops 10 → 9; con una vela de retraso, neto taker −3.8 → +5.5 pb [−55.2; +67.1]; 2024-26, bruto
   −21.3 pb (13 operaciones) → −10.1 pb [−69.0; +50.9] (12). El Holm (1.000) y el nivel no cambian. BB-SIMPLE-1H no usa
   ese filtro y no cambia.
5. **Revisión v0.3, R14.** `s0_resumen.py` decía ser idempotente, pero su primera re-ejecución añadía al log 5
   registros que solo se diferenciaban de los anteriores en la "nota". Ahora compara sin la nota. `test_basura12.py` lo
   ejecuta dos veces sobre una copia del log y exige 0 líneas nuevas. El log subido a git nunca tuvo esas copias.

---

## 2. Niveles y figuras

### 2.1 Soportes y resistencias: lo que sí dice la literatura

- **Osler (2000)** comparó los soportes y resistencias que publicaban seis firmas de divisas con 10 000 conjuntos de
  niveles al azar, en datos de 1 minuto. Los niveles publicados predecían algo mejor dónde **se interrumpía** una
  tendencia intradía, con un efecto pequeño que variaba según la firma y la divisa [EVIDENCIA; leído a través del
  resumen del buscador, las cifras exactas sin confirmar: VERIFICAR].
- **Osler (2003)** explica el porqué con datos de órdenes reales de un banco: las órdenes de toma de beneficio se
  amontonan **en** los números redondos (el precio frena ahí) y las de stop **justo detrás** de ellos (el precio
  acelera al cruzarlos) [EVIDENCIA].
- La lección [OPINIÓN]: un nivel solo "funciona" si mucha gente tiene órdenes en él. Eso pasa con los números
  redondos en divisas. En nuestras pruebas propias no aparece ni con el máximo y mínimo del día previo (verificador A,
  p 1.00 en SPY) ni con los pivotes y Camarilla (informe 13, p 0.95 y 0.08). En BTC, los números redondos no dan
  retornos anómalos (Urquhart 2017, ya en §4.7) [EVIDENCIA y CÁLCULO].

### 2.2 Retrocesos de Fibonacci · 🗑️ basura medida

- **Qué promete.** Tras un tramo fuerte, el precio retrocede hasta el 38.2 %, el 50 % o el 61.8 % del tramo y rebota
  ahí ("la zona dorada").
- **Evidencia externa.** Tsinaslanidis, Guijarro y Voukelatos (2022) automatizaron el trazado en tres mercados de
  acciones: el precio no rebota más en las zonas de Fibonacci que en zonas no Fibonacci; lo que cuenta es el ancho de
  la zona [EVIDENCIA].
- **Prueba propia** [CÁLCULO, `t1_fibonacci.py`, ensayo FIB-01]. BTCUSDT 1h, 2020-09 a 2026-09:
  - Los tramos salen de un **zigzag** causal (marca máximos y mínimos sin mirar el futuro: un pivote se confirma
    cuando el precio retrocede 2 ATR desde él). Se usan los tramos de al menos 6 ATR: 731 tramos.
  - Para cada nivel no tocado todavía, se mide la **reacción** a las 6 velas del primer toque, en ATR y a favor del
    rebote. El placebo mueve cada nivel a una fracción cercana no Fibonacci (±0.04-0.10) del mismo tramo, 300 veces.

  | Medida | Fibonacci | Placebo |
  |---|---|---|
  | Reacción a 6 h (ATR), 798 toques | +0.134 [−0.051; +0.325] | +0.155 de media; p(placebo ≥ real) = 0.651 |
  | Aguante: se aleja 1 ATR a favor antes que 1 ATR en contra | 47.3 % [43.8; 50.8] (372/787) | — |
  | Por nivel: 38.2 / 50 / 61.8 % | +0.174 / +0.111 / +0.121 ATR, todos con IC95 que incluye el 0 | Según la profundidad, de +0.02 a +0.51 |

  En el placebo, la reacción baja cuanto más profundo es el retroceso, sin ningún pico en 0.382, 0.5 ni 0.618: los
  niveles de Fibonacci quedan dentro de lo que dan sus fracciones vecinas. Por subperiodo: +0.33 (2020-21), −0.09
  (2022-23) y +0.19 ATR (2024-26), con IC95 que incluyen el 0.
- **Nivel: 🗑️ basura medida.** Los números de Fibonacci reaccionan igual que cualquier fracción cercana. Si el usuario
  ve un "rebote en el 61.8 %", habría pasado lo mismo en el 58 % o en el 66 %.

### 2.3 Extensiones de Fibonacci · 🗑️ basura medida

- **Qué promete.** Tras un tramo A-B y un retroceso C, el precio llega al 127.2 % o al 161.8 % de A-B y gira ahí: es
  "el objetivo".
- **Prueba propia** [CÁLCULO, FIB-02]: 678 patrones A-B-C, 238 toques. Reacción (giro) a 6 h: −0.076 ATR [−0.445;
  +0.282]; el placebo con múltiplos cercanos da −0.005 (p 0.824). Aguante 44.1 % [37.9; 50.4] (104/236).
- **Nivel: 🗑️ basura medida.** Además, usar un objetivo fijo corta las ganancias que pagan el edge (S6 del catálogo,
  ya 🗑️).

### 2.4 Ondas de Elliott · 🔒 no comprobable como método; 🗑️ por evidencia externa

- **Qué promete.** El mercado se mueve en 5 ondas a favor y 3 en contra, con proporciones de Fibonacci entre ellas; si
  sabes en qué onda estás, sabes qué viene.
- **Por qué no se puede probar.** El recuento es discrecional: dos analistas cuentan distinto y el recuento "correcto"
  se rehace después de ver el precio. Una regla que siempre se puede reescribir no se puede falsar [OPINIÓN].
- **Lo que sí se puede medir ya se midió.** Batchelor y Ramyar estudiaron el Dow Jones de 1914 a 2002 y no
  encontraron que las proporciones entre tendencias sucesivas se agrupen en números de Fibonacci (documento de trabajo
  de Cass Business School, no revisado por pares) [EVIDENCIA secundaria]. Nuestra prueba de Fibonacci (§2.2-2.3) da lo
  mismo en BTC [CÁLCULO].
- **Historial de su principal divulgador.** CXO Advisory le da a Robert Prechter un 21 % de aciertos en 2005-2012,
  frente al 47 % de media de los gurús que evalúa, con muestra pequeña [EVIDENCIA secundaria]. Hulbert lo situó último
  en asesoramiento de *timing* para traders a 20 años [EVIDENCIA secundaria, VERIFICAR].
- **Nivel: 🔒 no comprobable como método** (no hay reglas fijas) **y 🗑️ por evidencia externa** en lo que sí se
  puede medir (las proporciones de Fibonacci).

### 2.5 Figuras chartistas

- **Evidencia externa.**
  - Lo, Mamaysky y Wang (2000) automatizaron 10 figuras con regresión kernel en acciones de EE. UU. de 1962 a 1996.
    Varias figuras cambian la distribución del retorno del día siguiente: aportan **algo** de información. No miden
    beneficio con costes [EVIDENCIA].
  - Chang y Osler (1999): el hombro-cabeza-hombro gana dinero en el dólar frente al yen y al marco de 1973 a 1994, pero
    reglas más simples (medias móviles) ganan más. Usarlo es "locura metódica" [EVIDENCIA].
  - Savin, Weller y Zvingelis (2007): en el S&P 500 y el Russell 2000 de 1990 a 1999, el hombro-cabeza-hombro **no**
    sirve como estrategia aislada, aunque predice algo del exceso de retorno a 1-3 meses [EVIDENCIA; la cifra de 5-7 %
    anual combinada con el mercado: VERIFICAR].
- **Prueba propia** [CÁLCULO, `t2_figuras.py`]. BTCUSDT 1h con los pivotes del mismo zigzag, definiciones de Lo,
  Mamaysky y Wang con tolerancias en ATR; entrada en la apertura tras el cierre que rompe el cuello o el valle.
  Métrica: retorno a 24 h a favor de la figura. Placebo: entradas al azar con la misma dirección.

  | Figura | n | Bruto a 24 h (pb) | Placebo | Neto taker (pb) | Plan del minorista (stop en el hombro, objetivo medido) |
  |---|---|---|---|---|---|
  | Hombro-cabeza-hombro y su inverso (FIGURAS-01) | 78 (39 + 39) | −23.2 [−76.5; +31.7] | +1.7; p 0.754 | −38.1 [−91.0; +16.8] | −0.180 R [−0.399; +0.047] |
  | Doble techo y doble suelo (FIGURAS-02) | 216 (111 + 105) | +5.3 [−40.5; +54.2] | −0.5; p 0.395 | −9.2 [−55.3; +39.8] | +0.090 R [−0.021; +0.197] |

  Con una vela de retraso, −35.8 y −6.2 pb. Los subperiodos cambian de signo.
- **Nivel.**
  - Hombro-cabeza-hombro: **🗑️ basura medida**. Con 78 figuras en 6 años, el IC95 es de ±54 pb: la prueba solo
    descarta efectos grandes. Que la figura salga tan pocas veces también es un problema: no se podría validar en un
    plazo razonable [OPINIÓN].
  - Doble techo y doble suelo: **🗑️ basura medida**.
  - Triángulos, banderas, cuñas: **⚠️ sin evidencia propia**. No se probaron. Lo, Mamaysky y Wang encuentran
    información en algunas, pero nadie muestra beneficio neto con costes; la "enciclopedia" de figuras más citada
    (Bulkowski) no es revisión por pares [EVIDENCIA de ausencia; OPINIÓN].

---

## 3. Indicadores y velas

### 3.1 Heikin-Ashi · 🗑️ basura medida

- **Qué promete.** Velas "suavizadas" que muestran la tendencia sin ruido: compra cuando se ponen verdes, vende cuando
  se ponen rojas.
- **Evidencia externa.** No hay ningún estudio revisado por pares de su rentabilidad; el único trabajo localizado mide
  ruido (entropía), no beneficio [EVIDENCIA de ausencia]. TradingView avisa de que una estrategia calculada en un
  gráfico Heikin-Ashi da resultados irreales, porque sus precios son sintéticos: la vela HA no es un precio al que se
  pueda comprar [EVIDENCIA, documentación de TradingView].
- **Prueba propia** [CÁLCULO, `t3_velas_canales.py`, VELAS-01 y VELAS-02]. BTCUSDT 4h, siempre dentro (largo o corto),
  ejecución en la apertura **real** siguiente. Placebo: las mismas operaciones en otro orden.

  | Regla | Operaciones | Sharpe bruto | p del placebo | Sharpe neto taker | Neto por operación |
  |---|---|---|---|---|---|
  | Color Heikin-Ashi | 3 294 | +0.51 [−0.29; +1.28] | 0.126 | **−0.81 [−1.63; −0.06]** | −8.9 pb [−17.4; −0.6] |
  | Color de la vela normal (control) | 7 181 | −0.99 [−1.82; −0.18] | 0.990 | −3.75 [−4.57; −2.95] | −18.9 pb [−22.7; −15.2] |
  | **Heikin-Ashi con el backtest ingenuo** (llenado a precios HA) | 3 294 | **+18.10** [+17.35; +18.86] | — | +15.46 | +120.3 pb [+112.0; +128.6] |

  (Sharpe con IC95 por día, n 2 200 días.) Heikin-Ashi pierde menos que la vela normal (+48 pb al día de diferencia,
  [+33; +63]) porque opera la mitad de veces, no porque acierte.
- **La trampa.** Un backtest en un gráfico Heikin-Ashi, como el que hace TradingView por defecto, enseña un Sharpe de
  +18: una máquina de dinero que no existe. La misma regla con precios reales pierde. Es el ejemplo más claro de
  resultado de YouTube imposible de repetir [CÁLCULO].
- **Nivel: 🗑️ basura medida** (pierde neto; IC95 entero por debajo de 0).

### 3.2 Ichimoku · ⚠️ débil (es seguimiento de tendencia)

- **Qué promete.** Un sistema completo: comprar cuando el precio sale por encima de la nube y vender por debajo.
- **Evidencia externa.** Deng y otros (2021) encuentran reglas Ichimoku rentables en índices de acciones en un primer
  periodo, pero los parámetros por defecto no aguantan en los siguientes, y en divisas no encuentran ninguna
  [EVIDENCIA]. En cripto solo hay trabajos de estudiantes sin costes [EVIDENCIA de ausencia].
- **Prueba propia** [CÁLCULO, CANALES-01]. BTCUSDT diario, 9/26/52; +1 por encima de la nube, −1 por debajo, 0 dentro.

  | Medida | Ichimoku | Comprar y mantener BTC |
  |---|---|---|
  | Sharpe bruto (n 2 194 días) | +0.83 [+0.09; +1.62] | +0.84 [+0.04; +1.63] |
  | p del placebo (mismas operaciones en sitios al azar) | 0.040 (Holm con 17 pruebas: 0.518) | — |
  | Sharpe neto taker y funding | +0.65 [−0.11; +1.43] | +0.65 [−0.15; +1.45] |
  | Operaciones | 102 (17 días de media; 80 % del tiempo dentro) | 1 |

  Por subperiodo, el Sharpe bruto baja de +1.76 (2020-21) a +0.55 (2022-23) y +0.40 (2024-26). La pata larga sola da
  +0.94 [+0.18; +1.71], pero es una descomposición mirada después: no se puede elegir [CÁLCULO; OPINIÓN].
- **Nivel: ⚠️ débil.** Supera al placebo sin corrección, pero no pasa Holm y no mejora a comprar y mantener. Lo que
  tiene de bueno es lo que tiene cualquier regla de tendencia diaria en BTC (familia TREND y T3 del catálogo, también
  ⚠️). No añade nada que T3 no tenga [OPINIÓN].

### 3.3 Keltner · 🗑️ basura medida

- **Qué promete.** Comprar cuando el precio rompe la banda de arriba (EMA20 + 2 ATR10) y vender al volver a la media.
- **Evidencia externa.** Ningún estudio revisado por pares sobre Keltner [EVIDENCIA de ausencia]. Sobre las reglas
  técnicas en general: Bajgrowicz y Scaillet (2012) muestran que, tras corregir por buscar muchas reglas y con costes,
  ninguna regla pública del Dow Jones bate su coste [EVIDENCIA].
- **Prueba propia** [CÁLCULO, CANALES-02]. BTCUSDT 1h, 994 operaciones (36 % del tiempo dentro). Sharpe bruto +0.45
  [−0.35; +1.23], p del placebo 0.203. Neto taker −0.20 [−1.03; +0.61]; por operación, −4.7 pb [−21.5; +13.3].
- **Nivel: 🗑️ basura medida** (no se distingue del placebo).

### 3.4 Reversión con Bollinger en 1 hora · 🗑️ basura medida

- **Qué promete.** "Compra cuando el precio cierra bajo la banda inferior y vende en la media."
- **Evidencia externa.** El informe `docs/research/02_mean_reversion.md` no encontró ninguna validación fuera de
  muestra con costes en cripto; casi todo son tesis de grado y scripts de TradingView [EVIDENCIA de ausencia]. El PLAN
  la descartó sin probarla (MR-Range, puntuación 1.9).
- **Prueba propia** [CÁLCULO, `t4_bollinger.py`]. BTCUSDT 1h.

  | Regla | Operaciones | Bruto por operación | p del placebo | Neto taker | Acierto |
  |---|---|---|---|---|---|
  | Versión de YouTube (BB-SIMPLE-1H): banda 20/2, salida en la media o a las 24 velas | 2 118 | −5.9 pb [−15.9; +4.0] | 0.850 | **−19.6 pb [−29.5; −9.6]** | **64.8 % [62.8; 66.8]** |
  | MR-Range C1 del informe 02 (con filtros de rango, stop y confirmación) | 18 en 6 años | −3.3 pb [−54.8; +47.3] | 0.525 | −16.5 pb [−68.2; +34.5] | 44.4 % [24.6; 66.3] |

  La versión de YouTube pierde incluso con entrada maker (−9.6 pb [−19.5; +0.4]) y con una vela de retraso (−16.5 pb).
  MR-Range cumple el filtro de régimen en el 11.3 % de las velas y, de sus 18 operaciones, 9 salen por stop. Sus
  cifras son las corregidas en la revisión v0.3 (R10; antes, 19 operaciones, −11.3 pb y p 0.691: §1.4).
- **La trampa.** Acertar el 65 % de las veces y perder dinero es lo normal en la reversión: muchas ganancias pequeñas y
  pocas pérdidas grandes. El porcentaje de acierto que anuncian los vídeos no dice nada [CÁLCULO; OPINIÓN].
- **Nivel: 🗑️ basura medida** las dos (la primera pierde neto; la segunda no se distingue del azar y opera tan poco
  que nunca se podría validar).

### 3.5 Bollinger y RSI en velas de 1 minuto (H31) · 🗑️ basura medida: pierde neto

- **Qué promete.** Scalping: comprar cuando el precio cierra bajo la banda de Bollinger con el RSI por debajo de 30, y
  vender al revés. El bot original del proyecto usaba una variante (`apps/executor/strategies/mean_reversion_strategy.py`,
  con umbrales relajados; el PLAN lo apagó).
- **Antes.** El catálogo la tenía como 🗑️ con una [OPINIÓN fundada]. H31 pedía medirla o bajarla a "sin evidencia
  propia".
- **Evidencia externa.** Marshall, Cahan y Cahan (2008) probaron 7 846 reglas técnicas intradía en el SPDR del S&P 500
  con velas de 5 minutos: ninguna da beneficio significativo tras corregir por haber buscado tantas [EVIDENCIA].
  Duvinage, Mazza y Petitjean (2013) no encuentran beneficio tras costes en velas japonesas de 5 minutos del Dow Jones
  [EVIDENCIA].
- **Prueba propia** [CÁLCULO, `t5_un_minuto.py`]. Reglas: banda (20, 2) y RSI14 de Wilder; largo si cierra bajo la
  banda con RSI < 30, corto si cierra sobre la banda con RSI > 70; entrada en la apertura siguiente; salida al cruzar la
  media, a los 30 minutos o, en SPY, a las 15:55. Placebo: cada operación a un minuto al azar de su misma sesión, con la
  misma duración y dirección. IC95 por sesión.

  | Mercado | Operaciones | Bruto por operación | p del placebo | Neto al coste realista | Neto con coste ×2 | Acierto |
  |---|---|---|---|---|---|---|
  | SPY 2001-26 (UN_MINUTO-01) | 28 920 (4.6 por sesión, 6 317 sesiones) | +0.59 pb [+0.38; +0.78] | 0.003 | −1.41 pb [−1.62; −1.22] (2 pb) | −3.41 pb [−3.62; −3.22] | 62.8 % [62.2; 63.3] |
  | BTCUSDT 2023-09 a 2026-08 (UN_MINUTO-02) | 21 073 (19 al día) | +0.97 pb [+0.55; +1.38] | 0.003 | −13.03 pb [−13.45; −12.62] (taker) | −27.03 pb [−27.45; −26.62] | 66.7 % [66.1; 67.3] |

  - En SPY, con 0.01 USD por acción y lado: −0.61 pb [−0.81; −0.41]. Con el coste optimista del CFD de US100 (0.64
    pb): −0.05 pb [−0.26; +0.14], es decir, cero. Por subperiodo, el bruto pasa de +0.81 (2001-09) y +0.72 (2010-19) a
    **+0.02 [−0.41; +0.45] en 2020-26**: el efecto ya desapareció.
  - En BTC, ni el coste maker puro lo salva: −3.03 pb [−3.45; −2.62]. El bruto es positivo todos los años (+0.8 a +1.1
    pb).
  - Con una vela de retraso, el bruto se mantiene (+0.67 y +0.70 pb): no es un artefacto de la vela de señal.
- **Lectura.** Hay una reversión real a 1 minuto (supera al placebo con p 0.003 en los dos mercados), pero es de 0.6 a
  1 pb, de 2 a 14 veces menos que el coste. Holm con 17 pruebas da 0.053 [CÁLCULO]. [OPINIÓN] Parte de esa reversión
  puede ser el rebote entre comprador y vendedor del último precio de la vela, que no se puede capturar.
- **Nivel: 🗑️ basura medida: pierde neto.** Sustituye a la [OPINIÓN fundada] del catálogo.

---

## 4. Momentum transversal (el PLAN lo descartó con 1.9)

- **Qué promete.** Rotar cada semana hacia las monedas que más han subido (top-k), ponerse largo de las fuertes y corto
  de las débiles, o lo contrario (reversión).
- **Evidencia externa.** Liu, Tsyvinski y Wu (2022) encuentran un factor de momentum en cripto [EVIDENCIA]. Grobys y
  Sapkota (2019) no encuentran beneficio del momentum transversal de 1 a 12 meses en 2014-2018 [EVIDENCIA]. Han, Kang y
  Ryu concluyen que, con costes realistas, el momentum de serie temporal es fuerte y el transversal, débil (documento
  de trabajo) [EVIDENCIA]. La reversión semanal se concentra en monedas pequeñas e ilíquidas (Zaremba y otros 2021)
  [EVIDENCIA].
- **Prueba propia** [CÁLCULO, `t6_transversal.py`]. 18 perpetuos del universo diario del proyecto (`docs/research/DATA.md`,
  fijado el 2026-10-15), velas diarias y funding oficiales de 2020-01 a 2026-08; rebalanceo los lunes; 3 monedas por
  pata; de media 15.6 elegibles. Placebo: 3 monedas al azar por pata, 500 veces.

  | Regla | Semanas | Bruto (pb/semana) | Placebo (media; p) | Neto (pb/semana) | Sharpe neto anual | 2024-26, bruto |
  |---|---|---|---|---|---|---|
  | Top-3 por momentum de 28 días (XS-TOPK) | 341 | +186 [+51; +314] | +135; p 0.074 | +165 [+31; +293] | +0.96 | +8 [−162; +187] |
  | Largo/corto 3 contra 3 (XS-LS) | 341 | +127 [+25; +226] | +0.4; p 0.012 | +118 [+16; +218] | +0.88 | +17 [−104; +140] |
  | Reversión semanal 3 contra 3 (XS-REV) | 344 | −118 [−237; −5] | +0.4; p 0.992 | −140 [−257; −27] | −0.92 | +7 [−135; +149] |

  - La cesta de todas las monedas con peso igual da +134 pb/semana [+14; +247]: casi todo lo que gana el top-3 es
    mercado, no selección.
  - Con LUNA, FTT y SRM (monedas que se hundieron), el largo/corto sube a +161 pb [+49; +269]: el corto de las
    perdedoras gana con sus caídas.
  - Robustez del largo/corto: costes ×2, +107 [+6; +207]; un día de retraso, +127 [+29; +233].
- **Nivel.**
  - Rotación top-k: **🗑️ basura medida** (no mejora a elegir al azar).
  - Reversión transversal: **🗑️ basura medida** (pierde).
  - Largo/corto por momentum: **⚠️ débil**. Supera al placebo (p 0.012) pero no pasa Holm (0.168), se apaga en
    2024-26 y el universo es de supervivientes. Además es una estrategia semanal, fuera del day trading. Si alguien
    quisiera seguirla, sería una hipótesis aparte del motor diario, con un universo fijado fecha a fecha y su propio
    preregistro [OPINIÓN].

---

## 5. Los bots de la app de Binance

### 5.1 Bot de grid de spot · 🗑️ basura medida

- **Qué promete.** "Gana con la volatilidad": pone órdenes de compra escalonadas por debajo del precio y de venta por
  encima, y cobra cada pequeño vaivén.
- **Cómo funciona de verdad.** Compra cuando el precio baja y vende cuando sube. En un rango gana un poco en cada ida y
  vuelta. Si el precio sale del rango por abajo, acaba con todo en BTC comprado más caro; si sale por arriba, lo ha
  vendido todo y se pierde la subida [EVIDENCIA: Binance describe el beneficio por rejilla; KuCoin avisa de que el grid
  solo asegura el "beneficio de grid" y de que, si el precio sigue cayendo, aparecen pérdidas flotantes].
- **Prueba propia** [CÁLCULO, `t7_bots.py`, BOTS-01]. Grid geométrico de ±15 % y 50 rejillas (separación 0.606 %),
  comisión 0.10 % por lado, ruta real de BTC en velas de 15 minutos, 71 ventanas de 30 días (2020-10 a 2026-08).

  | Medida | Resultado |
  |---|---|
  | Valor añadido frente a mantener la misma asignación inicial sin tocarla | **−210 pb por ventana [−345; −90]** (n 71) |
  | "Beneficio de grid" realizado, el número que la app destaca | +381 pb [+340; +424]; **positivo en el 100 % de las ventanas** [94.9; 100] (71/71) |
  | Ventanas con resultado total negativo | 33.8 % [23.9; 45.4] (24/71); la peor, −32.2 % |
  | Ventanas que acaban fuera del rango | 35.2 % [25.1; 46.8] (25/71) |
  | Mitad tranquila (BTC se mueve poco) / mitad con tendencia | +142 pb [+95; +194] / **−553 pb [−749; −373]** |
  | Comisión ×2 | −311 pb [−443; −197] |

  La correlación entre el valor añadido y el tamaño del movimiento de BTC en la ventana es −0.96.
- **La trampa.** La app enseña el "beneficio de grid", que sale positivo siempre. El resultado total, que incluye lo que
  vale el BTC acumulado, es negativo una de cada tres veces. El grid es una apuesta a que el precio no se mueva: gana
  poco en calma y pierde mucho en tendencia [CÁLCULO; OPINIÓN].
- **Nivel: 🗑️ basura medida** (pierde frente al benchmark pasivo; IC95 entero por debajo de 0). Los grids de futuros
  añaden apalancamiento y liquidación: peor aún [EVIDENCIA: las FAQ de los exchanges avisan de que el bot puede ser
  liquidado y la pérdida superar el margen inicial].

### 5.2 Bot DCA de promediado con multiplicador (martingala en el precio) · 🗑️ basura medida

- **Qué promete.** "Compra más barato si baja, vende con beneficio cuando rebota." Binance lo llama Spot DCA: órdenes
  de compra a cada desviación de precio, con un multiplicador de tamaño, y toma de beneficio sobre el precio medio
  [EVIDENCIA, FAQ de Binance]. Binance recomienda "encarecidamente" poner órdenes de stop [EVIDENCIA].
- **No confundir** con el DCA de inversión simple: comprar una cantidad fija cada semana o cada mes, sin mirar el
  precio (producto Auto-Invest). Eso es la opción **C0** del catálogo, con su tope de exposición (≤ 26 % del capital en
  BTC para caber en el kill-switch). No es basura: es el benchmark [catálogo, C0].
- **Prueba propia** [CÁLCULO, BOTS-02]. Orden base de 1 y órdenes DCA de 1, 2, 4, 8 y 16 a −2, −4, −6, −8 y −10 % (32
  unidades en total); venta de todo a +1.5 % sobre el precio medio; sin stop; comisión 0.10 %; BTC de 2020-09 a
  2026-09 sin parar.

  | Medida | Bot DCA | BTC con la misma exposición media (28.7 %), sin costes |
  |---|---|---|
  | Rondas cerradas y ganadoras | 921, **100 % ganadoras** [99.6; 100] | — |
  | Retorno total en 6 años | +106 % | +110 % |
  | Drawdown máximo | −39.6 % | −31.0 % |
  | Sharpe (n 2 199 días) | +0.68 [−0.12; +1.52] | +0.83 [+0.01; +1.65] |
  | Diferencia de Sharpe | −0.15 [−0.62; +0.35], p 0.570 | — |
  | Peor pérdida latente | **−71.2 % del capital** | — |
  | Tiempo atascado con todas las DCA llenas | **1 433 días (65 % del tiempo)**; la ronda más larga duró 818 días | — |

  Con comisión ×2, +84.5 %. Por año: −34.5 % en 2022 y +43.4 % en 2023.
- **La trampa.** Gana el 100 % de las rondas que cierra, y eso es lo que se ve. Lo que no se ve: dos tercios del
  tiempo está atascado con todo el capital dentro esperando el rebote, y si el rebote no llega (LUNA, FTT), la pérdida
  es total. Rinde lo mismo que tener un 29 % del capital en BTC, con más caída y una cola mucho peor [CÁLCULO].
- **Nivel: 🗑️ basura medida** (no mejora al benchmark pasivo; peor drawdown y cola).

---

## 6. Copy trading y canales de señales

### 6.1 Copy trading · 🗑️ por evidencia externa · 🔒 prueba directa

- **Qué promete.** Copiar automáticamente a los "líderes" del ranking de Binance, que muestran +300 % en 30 días.
- **Evidencia externa.**
  - Apesteguia, Oechssler y Weidenholzer (2020): en un experimento, ver el éxito de otros aumenta el riesgo que se
    toma, y poder copiarlos lo aumenta más: **el copy trading lleva a asumir un riesgo excesivo** [EVIDENCIA].
  - Oehler, Horn y Wendt (2016): 1 084 carteras de *social trading* (wikifolios) no baten al mercado de media
    [EVIDENCIA].
  - Brown, Goetzmann, Ibbotson y Ross (1992): si los gestores tienen riesgos distintos y solo se ven los que
    sobreviven, aparece una persistencia falsa: los que más arriesgan copan el ranking por suerte [EVIDENCIA].
  - Kakhbod y otros ("Finfluencers", documento de trabajo): el 56 % de los 29 000 influencers financieros de StockTwits
    son "antihábiles" (seguirlos da −2.3 % al mes) y tienen **más** seguidores que los hábiles [EVIDENCIA, sin revisión
    por pares].
  - ESMA (2023) publicó una guía de supervisión del copy trading por sus riesgos para el minorista [EVIDENCIA].
  - En Binance, el líder cobra por defecto un 10 % de los beneficios de quien le copia (hasta un 30 % en carteras
    privadas) [EVIDENCIA, FAQ de Binance].
- **Por qué no hay prueba directa.** No tenemos el historial de los líderes de Binance, ni de los que desaparecieron
  del ranking: 🔒.
- **Placebo con precios reales** [CÁLCULO, `d1_didactica.py`; no es un ensayo]. 10 000 "traders" **sin ninguna
  habilidad** (dirección al azar, apalancamiento de 2x a 50x) operan el BTC diario real. Se hace un ranking de 30 días y
  se copia a los 10 primeros los 30 días siguientes. 70 ventanas (2020-09 a 2026-07):

  | Medida | Sin comisiones | Con comisiones y 10 % de reparto |
  |---|---|---|
  | Liquidados en 30 días (todos) | 46.0 % [43.4; 48.7] | 46.0 % [43.5; 48.7] |
  | Liquidados por apalancamiento | 2x 0 %; 5x 5 %; 10x 36 %; 20x 89 %; 50x 100 % | igual |
  | ROI del top 10 en el ranking | **+7 451 %** [+5 317; +9 943] | +5 961 % [+4 371; +7 795] |
  | Apalancamiento medio del top 10 | 15x | 15x |
  | Copiar al top 10 los 30 días siguientes (seguidor) | −6.3 % [−56.0; +58.2] | **−54.0 % [−67.1; −39.4]** |
  | Del top 10, liquidados en los 30 días siguientes | 60.7 % [52.3; 69.0] | 61.6 % [52.6; 70.3] |

- **Lectura.** Sin ninguna habilidad, el azar llena el ranking de rentabilidades de miles por cien. Arriba quedan los
  más apalancados que tuvieron suerte. Copiarlos no da nada antes de costes y, con comisiones, se pierde más de la
  mitad en un mes. Seis de cada diez "líderes" copiados se liquidan al mes siguiente. Las cuentas liquidadas desaparecen
  del ranking: es el **sesgo de supervivencia** [CÁLCULO; OPINIÓN].
- **Nivel: 🗑️ basura por evidencia externa** (y 🔒 una prueba directa con datos de Binance).

### 6.2 Canales de señales · 🗑️ por evidencia externa · 🔒 prueba directa

- **Qué prometen.** "Señales VIP con un 80 % de acierto", por Telegram, Discord o X.
- **Evidencia externa.**
  - Dhawan y Putniņš (2023): al menos 355 *pump-and-dump* (inflar el precio y vender) en 7 meses, organizados en 72
    canales de Telegram, en Binance y Yobit [EVIDENCIA].
  - Li, Shin y Wang (JFQA, 2025): los *pump-and-dump* provocan subidas cortas de precio, volumen y volatilidad que se
    revierten enseguida; los miembros "premium" reciben la señal antes [EVIDENCIA].
  - Xu y Livshits (2019): en 412 bombeos de Telegram, los organizadores tienen información previa y son los que
    ganan; quien compra tras el anuncio, a un precio ya inflado, es la víctima [EVIDENCIA].
  - SEC (2022): acusó a 8 *influencers* de un esquema de unos 100 millones de dólares: compraban, recomendaban a sus
    seguidores y vendían. Es una acusación, no una condena; en 2025 un tribunal de apelación reactivó la causa penal
    [EVIDENCIA].
  - CFTC (2024): aviso al público de que ni los bots con "IA" ni los vendedores de señales pueden predecir el mercado;
    las promesas de rentabilidad alta o garantizada son una señal de fraude [EVIDENCIA].
  - No hay ningún estudio revisado por pares que mida el acierto de los canales de pago [EVIDENCIA de ausencia]. Sus
    "80 %" son cifras que ellos mismos publican [OPINIÓN].
- **Aritmética del front-running** (comprar antes que tus seguidores para venderles después) [CÁLCULO,
  `d1_didactica.py`; hipótesis declaradas: el administrador compra a P0, publica la señal, 1 000 seguidores compran en
  orden y empujan el precio de forma lineal hasta P0 × (1 + x), él vende arriba y el precio vuelve a P0 × (1 + r);
  comisión 0.10 % por lado]:

  | Empuje x | Residuo r | Seguidor medio | Seguidores que pierden | Primer 10 % | Último 10 % | Administrador |
  |---|---|---|---|---|---|---|
  | 10 % | 0 | −4.9 % | 100 % | −0.7 % | −8.9 % | +9.8 % |
  | 20 % | 0 | −9.0 % | 100 % | −1.2 % | −16.2 % | +19.8 % |
  | 20 % | 5 % | −4.5 % | 76 % | +3.8 % | −12.0 % | +19.8 % |
  | 50 % | 12.5 % | −9.0 % | 76 % | +9.6 % | −23.9 % | +49.8 % |

  La "señal" acierta (el precio sube tras publicarla) y aun así el seguidor medio pierde: le compra al administrador.
- **Nivel: 🗑️ basura por evidencia externa** (🔒 sin datos para una prueba directa).

---

## 7. Cómo reconocer un bot o un método que te vacía la cuenta

### 7.1 La aritmética de la martingala

La **martingala** es doblar la apuesta después de cada pérdida para recuperarlo todo con la primera ganancia. Con una
apuesta base de 1 y capital para n dobles (2ⁿ − 1 unidades), cada ciclo gana 1 unidad, salvo que se pierdan n veces
seguidas: entonces se pierde todo el capital [CÁLCULO exacto, `d1_didactica.py`]:

| P(ganar cada apuesta) | Dobles | Capital | Ganancia esperada por ciclo | P(ruina) en 100 ciclos | P(ruina) en 1 000 ciclos |
|---|---|---|---|---|---|
| 0.50 | 5 | 31 | 0 | 95.8 % | 100 % |
| 0.50 | 10 | 1 023 | 0 | 9.3 % | 62.4 % |
| 0.49 (comisiones) | 10 | 1 023 | −0.22 | 11.2 % | 69.6 % |

- La esperanza es **cero** en un juego justo y **negativa** con comisiones: 1 − (2q)ⁿ por ciclo, con q = probabilidad de
  perder.
- Se gana casi siempre una unidad y, de vez en cuando, se pierde todo el capital. Con 1 023 unidades para ganar 1 por
  ciclo, la ruina llega en 1 000 ciclos con un 62-70 % de probabilidad.

El **bot DCA con multiplicador** es una martingala en el precio. Con el de la prueba (§5.2) [CÁLCULO]:

| Órdenes llenas | Caída desde la 1.ª compra | Capital dentro | Precio medio | Precio para salir con beneficio | Pérdida si BTC cae un 50 % |
|---|---|---|---|---|---|
| 1 | 0 % | 1 de 32 (3 %) | 0 % | +1.50 % | −1.6 % del capital |
| 4 | −6 % | 8 (25 %) | −4.30 % | −2.86 % | −11.9 % |
| 6 | −10 % | 32 (100 %) | −8.13 % | −6.75 % | **−45.6 %** |

A partir del −10 %, el bot ya no compra más: espera. En BTC eso pasó el 65 % del tiempo entre 2020 y 2026 (§5.2).

### 7.2 El grid en tendencia

Con el grid de la prueba (±15 %, 50 rejillas, 43 % en BTC al empezar) [CÁLCULO exacto]:

| Si el precio… | Grid | BTC | Asignación inicial sin tocar | Qué tiene el grid al final |
|---|---|---|---|---|
| baja un 30 % | −25.9 % | −30.0 % | −13.0 % | 100 % en BTC |
| baja un 50 % | −46.2 % | −50.0 % | −21.6 % | 100 % en BTC |
| sube un 30 % | +3.1 % | +30.0 % | +12.9 % | 0 % en BTC |
| sube un 50 % | +3.1 % | +50.0 % | +21.5 % | 0 % en BTC |

- En una caída, el grid pierde casi como BTC y el doble que no hacer nada. En una subida, se queda con un +3.1 % fijo.
- Cada ida y vuelta de una rejilla gana un 0.406 % de esa rejilla. Para recuperar la pérdida de bajar al suelo del
  rango (−10.6 %) hacen falta unas **1 300 idas y vueltas completas**.

### 7.3 El sesgo de supervivencia del copy trading

- Un ranking solo enseña a los que siguen vivos. Los liquidados se borran (en el placebo, el 46 % en 30 días).
- Entre miles de traders sin habilidad, siempre hay alguno con +1 000 %. Cuanto más apalancado, más probable que esté
  arriba… y que se liquide después (6 de cada 10 del top 10, al mes siguiente).
- El seguidor paga comisiones y un 10 % de sus beneficios al líder. Con traders sin habilidad, eso basta para perder la
  mitad en un mes (§6.1) [CÁLCULO; EVIDENCIA: Brown y otros 1992; Apesteguia y otros 2020].

### 7.4 El front-running de los canales de señales

- Quien publica la señal compra antes. Los seguidores compran después, más caro, y le dan la salida.
- La señal puede "acertar" (el precio sube) y el seguidor medio perder igual; los últimos en entrar son los que más
  pierden (§6.2) [CÁLCULO; EVIDENCIA: Xu y Livshits 2019; Li, Shin y Wang 2025; SEC 2022].

### 7.5 Lista de señales de alarma [OPINIÓN, apoyada en lo anterior]

1. **Porcentaje de acierto alto y nada más.** Un 65 % o un 100 % de rondas ganadoras puede perder dinero (§3.4 y §5.2).
   Pide el resultado neto, la peor caída y cuánto tiempo estuvo atascado.
2. **"Beneficio" que no incluye lo que tienes dentro.** El "beneficio de grid" o el de las rondas cerradas ignora la
   pérdida flotante (§5.1).
3. **Promediar a la baja sin stop**, o con multiplicador. Es una martingala: gana casi siempre y, de vez en cuando, lo
   pierde todo (§7.1).
4. **Backtests en gráficos Heikin-Ashi, Renko o similares**, o sin comisiones. Pueden inventar un Sharpe de +18
   (§3.1).
5. **Rankings de rentabilidad a 7 o 30 días.** Los encabeza la suerte con apalancamiento (§6.1).
6. **Señales de pago o grupos con "acierto" anunciado.** Quien las vende puede comprar antes que tú (§6.2).
7. **Niveles mágicos** (Fibonacci, ondas, figuras) presentados sin comparación con niveles al azar (§2).
8. **Velas de 1 minuto con comisión de taker.** El coste es 10 veces el movimiento que se intenta capturar (§3.5).
9. **"Funciona en cualquier mercado".** Ninguna regla probada aquí funciona igual en rango que en tendencia.
10. **Promesas de rentabilidad alta o garantizada**: la CFTC la considera la señal de fraude más común.

---

## 8. Qué cambia en el catálogo (propuesta para quien lo mantiene)

Este agente no edita el catálogo. Propuesta de líneas para §4.7 y para la Mesa de trabajo [OPINIÓN, con las cifras de
arriba]:

| Idea popular | Qué pasó al medirla | Fuente | Nivel |
|---|---|---|---|
| Fibonacci (retrocesos y extensiones) | Reacciona igual que fracciones cercanas al azar: p 0.651 y 0.824 (BTC 1h) | 12 §2.2-2.3 [CÁLCULO]; Tsinaslanidis y otros 2022 | 🗑️ |
| Ondas de Elliott | Recuento discrecional; las proporciones de Fibonacci no aparecen en el Dow 1914-2002 | 12 §2.4 [EVIDENCIA secundaria] | 🔒 / 🗑️ |
| Figuras (hombro-cabeza-hombro, doble techo) | Igual que entradas al azar (p 0.754 y 0.395); poca muestra | 12 §2.5 [CÁLCULO]; Lo, Mamaysky y Wang 2000 | 🗑️ (triángulos y banderas: ⚠️ sin evidencia propia) |
| Heikin-Ashi | Pierde neto (Sharpe −0.81); el backtest a precios HA da +18 | 12 §3.1 [CÁLCULO] | 🗑️ |
| Ichimoku | Supera al placebo sin corregir (p 0.040; Holm 0.52); igual que comprar y mantener | 12 §3.2 [CÁLCULO] | ⚠️ (tendencia con otro nombre) |
| Keltner | No se distingue del placebo (p 0.203) | 12 §3.3 [CÁLCULO] | 🗑️ |
| Reversión con Bollinger en 1 h (y MR-Range) | Acierta el 65 % y pierde −19.6 pb netos; MR-Range, 18 operaciones en 6 años | 12 §3.4 [CÁLCULO] | 🗑️ |
| Bollinger/RSI en velas de 1 minuto | Bruto +0.6/+1.0 pb (supera al placebo), neto −1.4 pb (SPY) y −13.0 pb (BTC) | 12 §3.5 [CÁLCULO] (sustituye a la OPINIÓN) | 🗑️ |
| Rotación top-k y reversión transversal | No mejora al azar (p 0.074) / pierde −140 pb/semana | 12 §4 [CÁLCULO] | 🗑️ |
| Largo/corto transversal por momentum | p 0.012, Holm 0.168, ≈ 0 en 2024-26, supervivientes | 12 §4 [CÁLCULO] | ⚠️ (fuera del day trading) |
| Bots de grid | −210 pb por ventana frente a no tocar; la app enseña beneficio el 100 % de las veces | 12 §5.1 [CÁLCULO] | 🗑️ |
| Bots DCA con multiplicador (martingala) | 100 % de rondas ganadoras, igual que una exposición pasiva, atascado el 65 % del tiempo | 12 §5.2 [CÁLCULO] | 🗑️ |
| Copy trading y canales de señales | Riesgo excesivo, supervivencia y front-running documentados; placebo: copiar al top 10 pierde −54 % al mes | 12 §6 [EVIDENCIA y CÁLCULO] | 🗑️ (🔒 prueba directa) |

Nada de esto cambia la Mesa de trabajo ni las combinaciones recomendadas.

---

## 9. Estado de los huecos

- **H30: cerrado.** Todos los elementos de la lista tienen veredicto, evidencia y nivel; 17 ensayos preregistrados y
  registrados. Queda abierto, y dicho: triángulos y banderas sin prueba propia (⚠️), y copy trading y canales sin datos
  para una prueba directa (🔒).
- **H31, parte de Bollinger y RSI en 1 minuto: cerrado.** Ya no es una [OPINIÓN]: es 🗑️ basura medida, en SPY y en
  BTC, con placebo. La parte de pivotes, Camarilla y VWAP está en `13_indices_intradia.md`.

## 10. Limitaciones

- Casi todo se probó en **un solo mercado** (BTC). Probar más monedas costaría un ensayo cada una. Para declarar algo
  basura basta con que falle donde más liquidez hay; para declararlo útil haría falta mucho más [OPINIÓN].
- Las figuras dependen de cómo se definen. Se usó la definición de Lo, Mamaysky y Wang con pivotes de un zigzag de 2
  ATR; otra definición daría otras figuras. Ninguna se ajustó después de ver datos.
- Con 78 hombro-cabeza-hombro y 18 operaciones de MR-Range, la potencia es baja: solo se descartan efectos grandes.
- El universo transversal es de supervivientes; los bots usan el perpetuo como aproximación del spot y una ruta dentro
  de la vela de 15 minutos supuesta (O-L-H-C o O-H-L-C).
- Las velas de 1 minuto pueden contener rebote entre comprador y vendedor; eso hace el bruto, si acaso, optimista.
- Los datos de terceros (perpetuos, SPY) se comprobaron por sha256 contra su procedencia documentada; el contraste de
  los perpetuos con el archivo oficial de Binance es el de H14 (`CONTRASTE_DATOS_OFICIALES.md`).
- Varias fuentes externas se leyeron a través del resumen del buscador; las cifras sin confirmar llevan [VERIFICAR].

## 11. Reproducción

```bash
python3 -I docs/daytrade/research/12_basura/fetch_vision.py      # descarga oficial con .CHECKSUM (datos fuera de git)
python3 -I docs/daytrade/research/12_basura/t1_fibonacci.py
python3 -I docs/daytrade/research/12_basura/t2_figuras.py
python3 -I docs/daytrade/research/12_basura/t3_velas_canales.py
python3 -I docs/daytrade/research/12_basura/t4_bollinger.py
python3 -I docs/daytrade/research/12_basura/t5_un_minuto.py
python3 -I docs/daytrade/research/12_basura/t6_transversal.py
python3 -I docs/daytrade/research/12_basura/t7_bots.py
python3 -I docs/daytrade/research/12_basura/d1_didactica.py
python3 -I docs/daytrade/research/12_basura/s0_resumen.py
python3 -m pytest -q docs/daytrade/research/12_basura/test_basura12.py   # idempotencia de s0 y unidades del funding
```

Resultados en `docs/daytrade/research/12_basura/results/` (un `.json` y un `.md` por script). Volver a ejecutar no
gasta cuota: el log devuelve el mismo id para la misma configuración y no repite métricas idénticas.

## 12. Fuentes

- Apesteguia, J., Oechssler, J. y Weidenholzer, S. (2020). "Copy Trading". *Management Science* 66(12): 5608-5622.
  <https://econpapers.repec.org/RePEc:inm:ormnsc:v:66:y:12:i:2020:p:5608-5622>
- Bajgrowicz, P. y Scaillet, O. (2012). "Technical trading revisited: False discoveries, persistence tests, and
  transaction costs". *Journal of Financial Economics* 106(3): 473-491.
  <https://econpapers.repec.org/RePEc:eee:jfinec:v:106:y:2012:i:3:p:473-491>
- Batchelor, R. y Ramyar, R. (2006). "Magic numbers in the Dow". Documento de trabajo, Cass Business School.
  <https://openaccess.city.ac.uk/16276/>
- Binance. FAQ de Spot DCA, Spot Grid y Futures Copy Trading (leídas a través del buscador; el dominio está bloqueado
  en este entorno). <https://www.binance.com/en/support/faq/797f6e465186474fac2add2f7ce0474a> ·
  <https://www.binance.com/en/support/faq/detail/688ff6ff08734848915de76a07b953dd> ·
  <https://www.binance.com/en-IN/support/faq/detail/6ed0995daf0b42d5816beaf1e31ca09d>
- Brown, S., Goetzmann, W., Ibbotson, R. y Ross, S. (1992). "Survivorship bias in performance studies". *Review of
  Financial Studies* 5(4): 553-580. <https://ideas.repec.org/a/oup/rfinst/v5y1992i4p553-80.html>
- CFTC (2024). "Customer Advisory: AI Won't Turn Trading Bots into Money Machines".
  <https://www.cftc.gov/LearnandProtect/AdvisoriesAndArticles/AITradingBots.html>
- Chang, K. y Osler, C. (1999). "Methodical madness: technical analysis and the irrationality of exchange-rate
  forecasts". *Economic Journal* 109(458): 636-661. <https://ideas.repec.org/a/ecj/econjl/v109y1999i458p636-61.html>
- CXO Advisory. Evaluación de Robert Prechter. <https://www.cxoadvisory.com/individual-gurus/robert-prechter/>
- Deng, S. y otros (2021). Reglas Ichimoku en acciones y divisas. *International Journal of Finance & Economics*
  26(4): 5321-5336. <https://ideas.repec.org/a/wly/ijfiec/v26y2021i4p5321-5336.html>
- Dhawan, A. y Putniņš, T. (2023). "A New Wolf in Town? Pump-and-Dump Manipulation in Cryptocurrency Markets".
  *Review of Finance* 27(3): 935-975. <https://econpapers.repec.org/RePEc:oup:revfin:v:27:y:2023:i:3:p:935-975.>
- Duvinage, M., Mazza, P. y Petitjean, M. (2013). Velas japonesas intradía de 5 minutos en el Dow Jones,
  *Quantitative Finance* (leído a través del buscador) [VERIFICAR la referencia exacta].
- ESMA (2023). Supervisory Briefing on Copy Trading (ESMA35-42-1428).
  <https://www.esma.europa.eu/sites/default/files/2023-03/ESMA35-42-1428_Supervisory_Briefing_on_Copy_Trading.pdf>
- Grobys, K. y Sapkota, N. (2019). "Cryptocurrencies and momentum". *Economics Letters* (resumen en el buscador).
- Han, Kang y Ryu. "Time-series and cross-sectional momentum in the cryptocurrency market" (documento de trabajo).
  <https://acfr.aut.ac.nz/__data/assets/pdf_file/0009/918729/Time_Series_and_Cross_Sectional_Momentum_in_the_Cryptocurrency_Market_with_IA.pdf>
- Kakhbod, A., Kazempour, S., Livdan, D. y Schürhoff, N. "Finfluencers". Documento de trabajo (SFI 23-30; CEPR).
  <https://ideas.repec.org/p/chf/rpseri/rp2330.html>
- KuCoin. FAQ del grid (beneficio de grid frente a pérdidas flotantes). <https://www.kucoin.com/support/5108829047193>
- Li, T., Shin, D. y Wang, B. (2025). "Cryptocurrency Pump-and-Dump Schemes". *Journal of Financial and Quantitative
  Analysis*. <https://www.cambridge.org/core/journals/journal-of-financial-and-quantitative-analysis/article/cryptocurrency-pumpanddump-schemes/97149DCD519BAF838F269F98DC76D682>
- Liu, Y., Tsyvinski, A. y Wu, X. (2022). "Common Risk Factors in Cryptocurrency". *Journal of Finance* 77(2):
  1133-1177. <https://econpapers.repec.org/RePEc:bla:jfinan:v:77:y:2022:i:2:p:1133-1177>
- Lo, A., Mamaysky, H. y Wang, J. (2000). "Foundations of Technical Analysis". *Journal of Finance* 55(4): 1705-1765.
  <https://www.nber.org/papers/w7613>
- Marshall, B., Cahan, R. y Cahan, J. (2008). "Does intraday technical analysis in the U.S. equity market have
  value?". *Journal of Empirical Finance* 15(2): 199-210. <https://ideas.repec.org/a/eee/empfin/v15y2008i2p199-210.html>
- Oehler, A., Horn, M. y Wendt, S. (2016). "Benefits from social trading? Empirical evidence for certificates on
  wikifolios". *International Review of Financial Analysis* 46: 202-210.
  <https://ideas.repec.org/a/eee/finana/v46y2016icp202-210.html>
- Osler, C. (2000). "Support for Resistance: Technical Analysis and Intraday Exchange Rates". *FRBNY Economic Policy
  Review* 6(2): 53-68. <https://www.newyorkfed.org/research/epr/00v06n2/0007osle>
- Osler, C. (2003). "Currency Orders and Exchange Rate Dynamics: An Explanation for the Predictive Success of Technical
  Analysis". *Journal of Finance* 58(5): 1791-1819. <https://ideas.repec.org/a/bla/jfinan/v58y2003i5p1791-1819.html>
- Savin, G., Weller, P. y Zvingelis, J. (2007). "The Predictive Power of 'Head-and-Shoulders' Price Patterns in the
  U.S. Stock Market". *Journal of Financial Econometrics* 5(2): 243-265.
  <https://ideas.repec.org/a/oup/jfinec/v5yi2p243-265.html>
- SEC (2022). Press release 2022-221 (8 influencers, esquema de unos 100 millones de dólares).
  <https://www.sec.gov/news/press-release/2022-221>. Quinto Circuito de EE. UU. (2025), *United States v. Constantinescu*,
  reactiva la acusación penal. <https://www.ca5.uscourts.gov/opinions/pub/24/24-20143-CV0.pdf>
- TradingView. "Strategy produces unrealistic results on non-standard chart types (Heikin Ashi, Renko, etc.)".
  <https://www.tradingview.com/support/solutions/43000481029-strategy-produces-unrealistic-results-on-non-standard-chart-types-heikin-ashi-renko-etc/>
- Tsinaslanidis, P., Guijarro, F. y Voukelatos, N. (2022). "Automatic identification and evaluation of Fibonacci
  retracements: Empirical evidence from three equity markets". *Expert Systems with Applications* 187: 115893.
  <https://www.sciencedirect.com/science/article/abs/pii/S0957417421012495>
- Xu, J. y Livshits, B. (2019). "The Anatomy of a Cryptocurrency Pump-and-Dump Scheme". *USENIX Security Symposium*.
  <https://www.usenix.org/conference/usenixsecurity19/presentation/xu-jiahua>
- Zaremba, A. y otros (2021). "Up or down? Short-term reversal, momentum, and liquidity effects in cryptocurrency
  markets". *International Review of Financial Analysis*. <https://www.sciencedirect.com/science/article/pii/S1057521921002349>
