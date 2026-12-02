# Rentabilidad al tamaño prescrito y potencia (H06 y H10)

Fecha: 2026-12-02. Agente: rentabilidad-potencia. Rama `feature/catalogo-estrategias`, commit de partida `909241d`. Generado por `docs/daytrade/catalogo/rentabilidad_y_potencia.py`; las cifras completas están en `results/rentabilidad_y_potencia.json`. Cierra H06 y H10 de `CRITICA_v02.md`.

**Etiquetas.** [EVIDENCIA]: dato con fuente. [CÁLCULO]: sale de este script (o del script que se cita). [OPINIÓN]: juicio razonado. [VERIFICAR]: sin confirmar.

> **No es un ensayo.** Este informe no prueba ninguna regla nueva. Toma las series de ensayos que ya están en el log (`data/trials/daytrade/` y, para C6, `data/trials/trials.jsonl`) y les aplica el tamaño de cada plantilla, el bootstrap y la potencia. El README del log (§4) lo clasifica como aritmética sobre ensayos registrados, benchmark nulo y robustez. No se registra nada en el log. **No recomienda operar nada:** todas las combinaciones siguen en el nivel C del gate.

> **Plan de análisis fijado antes de ejecutar.** El plan de este informe (`ANALYSIS_PLAN` del script) está en git desde el commit `1560443`, sin cambios, y ningún resultado se publicó antes [CÁLCULO, `plan_check`]. El primer commit del archivo (`85e7cca`) era el borrador de un agente interrumpido, con un plan anterior (claves distintas: comparacion_C0, dinero, drawdown, no_es_ensayo, potencia, reduccion_del_edge, series, tamano); ese borrador no publicó resultados.

## 0. Resumen

1. **Al tamaño de las plantillas, las combinaciones rinden poco** [CÁLCULO]. Rentabilidad esperada en % del capital al año, con su IC95: C11 +3.37 % [+1.34; +5.45]; C13 +0.40 % [-0.04; +0.85]; C4b +3.27 % [-0.80; +7.70]. El IC95 excluye el 0 solo en C11, C2, C12. Son cifras de la historia en la que se eligieron, así que son optimistas [OPINIÓN].
2. **C13, la recomendada en Binance, rinde +0.40 % al año** aunque su edge fuera real. Su stop de catástrofe es ancho (mediana 545 pb). Arriesgar el 0.10 % con ese stop da un nocional medio de 0.019 veces el capital, 12 veces menos que C4b [CÁLCULO].
3. **Frente a C0.** El efectivo rinde 0 % (la letra del Tesoro a 3 meses daba 4.21 % anual el 2026-11-30 [EVIDENCIA: Fed, H.15]). BTC con un 26 % fijo del capital dio +13.07 % al año [+0.01; +26.76] en 2020-09 a 2026-09, con un MaxDD histórico del 28.2 % y un MaxDD de un año p95 del 22.6 % [CÁLCULO]. Da más rentabilidad media que la mejor combinación intradía (C11, +3.37 % [+1.34; +5.45]), con mucho más riesgo y un IC 7 veces más ancho [CÁLCULO].
4. **Potencia con 1 año de datos nuevos** (probabilidad de llegar a t ≥ 2 si el edge histórico es real) [CÁLCULO]: C11 15 %, C13 16 %. Hasta E[t] = 2 hacen falta 4.4 años (C11) y 4.1 (C13); hasta el 80 % de potencia, 9.0 y 8.2.
5. **Con el edge reducido por la maldición del ganador, la espera se dispara** [CÁLCULO]. Con la mitad del edge, 35.9 años (C11) y 32.9 (C13) hasta el 80 %; con el recorte de Harvey y Liu para N = 259 ensayos, 95.2 y 76.5.
6. **Dinero real basado en el edge: no antes de 2031-03 en el mejor caso, y solo en Binance** (primera mirada del gate y después 3 meses de demo). Si C13 se preregistra hoy, la primera mirada llega hacia 2030-12 si se prueba sola (K = 1) y hacia 2031-10 si se prueba a la vez que C11 (K = 2, el plan por defecto del gate); la final, hacia 2034-12 o 2036-08. Con K = 2 aprueba con un 80 % de probabilidad si el edge histórico es real, con un 24 % si es la mitad y con un 11 % con el recorte de Harvey y Liu [CÁLCULO]. En MT5 no hay dinero real: es solo demo por ahora (DECISIONES, 2026-11-13 y 2026-11-30).
7. **Mientras tanto** (constitución, principio I): con dinero real, solo C0 (efectivo, o BTC con un máximo del 26 %, a elección del usuario) y, tras 4 semanas de demo sin incidencias, la excepción de 100 USD por mercado, sin apalancamiento y solo para validar la ejecución. Y preregistrar ya C13 (y C11, si el usuario acepta K = 2; §6.2), para que empiece a contar el reloj de los datos nuevos (§6).

## 1. Términos

- **Rentabilidad esperada al año**: lo que ganaría de media la cuenta en un año, en % del capital total, si el edge histórico fuera real. Es la media por sesión × sesiones por año, sin capitalizar (sin reinvertir).
- **Edge**: la ganancia media por operación o por sesión después de costes ("neto"). El "bruto" es antes de costes.
- **R**: el resultado de una operación medido en unidades de su riesgo. +1 R es ganar lo que se arriesgaba; −1 R, perderlo (salta el stop). **pb** (puntos básicos): centésimas de 1 %; 100 pb = 1 %.
- **Tamaño prescrito**: el riesgo por operación y el tope de apalancamiento de cada plantilla (`catalogo/ejemplos/`). El riesgo es lo que se pierde si salta el stop. El **nocional** es el valor de la posición; nocional / capital = riesgo / distancia al stop, con un tope.
- **IC95**: intervalo de confianza del 95 %. Si incluye el 0, el efecto no está demostrado.
- **Bootstrap por bloques de sesiones**: se rehace la historia 10 000 veces juntando trozos de 20 sesiones seguidas, elegidos al azar. Los trozos conservan las rachas. La dispersión de las medias rehechas da el IC95.
- **MaxDD (máximo drawdown)**: la mayor caída de la cuenta desde un máximo hasta el mínimo siguiente.
- **t**: media dividida por su error típico. Las plantillas piden t ≥ 2 con datos nuevos. **E[t]** es el t que cabe esperar con n operaciones nuevas: (μ/σ)·√n, donde μ es el edge medio por unidad y σ su desviación.
- **Potencia**: probabilidad de que la prueba con datos nuevos salga positiva si el edge es real.
- **Maldición del ganador**: cuando se elige la mejor de muchas pruebas, su cifra suele ser optimista; fuera de muestra el edge real suele ser menor.
- **Recorte de Harvey y Liu (2015)**: se convierte el t bruto en una probabilidad p, se multiplica por el número de ensayos del log (N = 259; es la corrección de Bonferroni) y se vuelve a convertir en t. El bruto se reduce en la misma proporción y después se resta el coste. El recorte no es lineal: es pequeño para los efectos muy fuertes y grande para los marginales. Los autores lo proponen frente a la regla práctica de recortar el 50 % [EVIDENCIA: Harvey y Liu, "Backtesting", *The Journal of Portfolio Management*, otoño de 2015, https://people.duke.edu/~charvey/Research/Published_Papers/P120_Backtesting.PDF, según el resumen del buscador; el paper admite Bonferroni, Holm y BHY, y aquí se usa Bonferroni, el más estricto]. El script lo aplica al t de la media bruta por unidad, que es el mismo t que el del Sharpe.
- **Gate de dos miradas**: la regla de `GATE_INTRADIA.md`. Mira los datos nuevos dos veces (a la mitad y al final) con umbrales de O'Brien-Fleming, y retira la combinación si en la primera mirada el neto es ≤ 0 ("parada por inutilidad").

## 2. Método

| Combinación | Serie (ensayo del log) | Datos | Tamaño de la plantilla | Coste de ida y vuelta |
|---|---|---|---|---|
| C11 | ORB_INDICE-22 | 2013-09-04 a 2023-09-08 | 0.20 % por operación, tope 3x | 0.64 pb |
| C2 | ORB_INDICE-02 | 2001-01-02 a 2026-04-09 | 0.20 % por operación, tope 3x | 0.64 pb |
| C12 | ORB_INDICE-07 | 2001-01-02 a 2026-04-09 | 0.18 % por operación, tope 3x | 0.64 pb |
| C12_CFD | ORB_INDICE-26 | 2013-09-04 a 2023-09-08 | 0.18 % por operación, tope 3x | 0.64 pb |
| C13 | M1_OPER-01 | 2020-09-15 a 2026-09-09 | 0.10 % por operación, tope 1.5x | 9.0 pb |
| C4b | ORB_NY_EJEC-02 (en las condiciones de M1_OPER-01) | 2020-09-15 a 2026-09-09 | 0.10 % por operación, tope 1.5x | 9.0 pb |
| C6 | TREND-03 (log diario) | 2022-01-01 a 2026-03-09 | volatilidad objetivo 15 %, tope 1x | 24.0 pb |

- **US100 se recalcula con los datos locales.** Las operaciones salen del código del verificador A sin cambios (`verify_open_setups.py` y `verify_cfd_megacaps.py`) sobre el CFD de Dukascopy y SPY. Antes de seguir, el script comprueba que cada media y cada n coinciden con el JSON publicado del verificador A [CÁLCULO].
- **C2 y C12 usan SPY, no el CFD** [VERIFICAR en la demo]. El ORB-5 necesita un rango de 5 minutos: el CFD de 15 min no lo permite y el código del verificador A exige velas de 1 min. En la misma fuente hay un CFD de 5 min (sha256 en §9), pero correr el ORB-5 sobre él sería otro instrumento, es decir, un ensayo nuevo (README del log, §4) en una familia cerrada (`ORB_INDICE`). Este agente no tiene log asignado, así que no lo corre. La serie de SPY es la de los ensayos registrados y la que cita el catálogo. La réplica de C12 en el CFD (ORB-15 de dirección, ORB_INDICE-26) sale como C12_CFD.
- Las series del verificador A no aplican tres reglas de las plantillas: el veto de FOMC (8 reuniones programadas al año; con la mitad de los días con gap, unas 4 operaciones de ~120 [OPINIÓN: estimación]), la salida a las 15:55 en el CFD (sale a las 16:00) y el filtro F1. Aplicarlas sería una configuración sin registrar; se dejan como están [OPINIÓN: su efecto en la rentabilidad anual es pequeño frente al IC].
- **Cripto:** las series de operaciones de pruebas-cripto (`11_cripto_pendientes/results/`). El script comprueba que el nocional y el coste coinciden con la plantilla y que la serie de capital cuadra con `p1_c13_c4b.json`.
- **Variantes nuevas sin plantilla:** M1 y H35 usan el tamaño de C13 (0.10 % a 1 ATR14 de D−1) y el ORB, el de C4b (0.10 % al extremo del rango), con el tope de `config/daytrade_risk.yml` (1x en altcoins, 1.5x en ETH y BTC). El ATR se mide sobre el cierre de D−1, no sobre el precio de entrada: en las operaciones de C13, ese nocional aproximado es de media 1.001 veces el real (p5-p95 0.95-1.05) [CÁLCULO]. Sus series son las de las reglas de 09: sin stop de catástrofe ni modelo de llenado.
- **C6** usa la serie diaria fuera de muestra de T3 (2022-2026), que ya incluye su tamaño (volatilidad objetivo del 15 %) y sus costes de spot.
- **C0-BTC** usa el cierre diario del perpetuo BTCUSDT como precio de BTC. El spot diario solo existe en la muestra bloqueada de `HOLDOUT_LOCK.md`, que no se lee [OPINIÓN: la diferencia con el spot es pequeña; quien compra en spot no paga funding].
- **Reducción del edge** (maldición del ganador): (a) histórico; (b) la mitad del neto, el mismo recorte que ya usan P4 (`config/daytrade_risk.yml`, `edge_haircut` 0.5) y el gate ("con la mitad del edge, cada n se multiplica por 4"); es la regla práctica que Harvey y Liu critican por lineal; (c) Harvey y Liu con el N del log sobre el t bruto, restando después el coste entero, porque el coste se mide y no se elige. En C6 no hay bruto separable: se recorta el neto con el N del log diario (21). Sensibilidades en el JSON: la mitad del bruto menos el coste, y Harvey y Liu con N alto (294).

## 3. Rentabilidad al tamaño prescrito (H10)

### 3.1 Tabla principal

Bootstrap de bloques de 20 sesiones (30 días en C6 y C0), 10 000 remuestras. "Año malo" = percentil 5 de un año simulado. MaxDD de un año: percentiles 50 y 95 de 10 000 años simulados [CÁLCULO].

| Combinación | Nivel | Operaciones por año | % del capital al año [IC95] | Sharpe anual [IC95] | Año malo (p5) | P(año < 0) | MaxDD de un año p50 / p95 | MaxDD histórico | n sesiones (años) |
|---|---|---|---|---|---|---|---|---|---|
| **C11** · US100 · ORB-15 de ruptura solo con gap | ✅ / C | 124 | +3.37 [+1.34; +5.45] | +0.95 [+0.39; +1.47] | -2.07 % | 16 % | 2.40 / 4.77 % | 4.44 % | 2 514 (10.0) |
| **C2** · US100 · ORB-5 de ruptura solo con gap (serie de SPY) | ✅ / C | 121 | +2.16 [+0.23; +4.16] | +0.42 [+0.05; +0.78] | -5.77 % | 36 % | 4.26 / 8.15 % | 16.79 % | 6 331 (25.1) |
| **C12** · US100 · ORB-5 de dirección solo con gap (serie de SPY) | ⚠️ / C | 119 | +2.85 [+0.75; +5.04] | +0.51 [+0.14; +0.86] | -5.65 % | 32 % | 4.23 / 8.12 % | 13.76 % | 6 331 (25.1) |
| **C12_CFD** · C12, réplica en el CFD (ORB-15 de dirección con gap) | ⚠️ / C | 124 | +2.01 [-0.25; +4.39] | +0.51 [-0.07; +1.04] | -3.96 % | 32 % | 3.02 / 5.88 % | 7.62 % | 2 514 (10.0) |
| **C13** · ETH · M1 con stop de catástrofe y entrada post-only | ⚠️ / C | 224 | +0.40 [-0.04; +0.85] | +0.72 [-0.07; +1.52] | -0.47 % | 23 % | 0.45 / 0.90 % | 0.76 % | 1 371 (6.0) |
| **C4b** · ETH · ORB de dirección con límite maker al cierre del rango | ⚠️ / C | 224 | +3.27 [-0.80; +7.70] | +0.67 [-0.18; +1.41] | -4.85 % | 28 % | 3.82 / 7.52 % | 8.86 % | 1 371 (6.0) |
| **C6** · Spot · motor diario T3 (validación de la ejecución) | ⚠️ / C | — | +4.05 [-7.94; +18.42] | +0.41 [-0.89; +1.68] | -14.56 % | 43 % | 10.18 / 18.62 % | 18.22 % | 1 529 (4.2) |
| **C0** · efectivo | ✅ referencia | — | 0.00 [0.00; 0.00] | — | 0.00 % | 0 % | 0.00 / 0.00 % | 0.00 % | — |
| **C0** · BTC 26 % fijo | ✅ referencia | 12 rebalanceos | +13.07 [+0.01; +26.76] | +0.86 [+0.00; +1.75] | -13.15 % | 23 % | 11.9 / 22.6 % | 28.2 % | 2 193 días (6.0) |
| **C0** · DCA a BTC hasta el 26 %, primer año | ✅ referencia | 12 compras | +7.99 [-0.08; +14.66] (aprox.) | — | -8.73 % | 30 % | 8.1 / 14.8 % | 27.7 % (desde 2020-09) | — |

Lectura:
- El IC95 de la rentabilidad anual incluye el 0 en C12_CFD, C13, C4b, C6. Ninguna cifra está corregida por la maldición del ganador (§4) [CÁLCULO].
- Con costes ×2 (robustez, no es ensayo): C11 +2.95 % [+0.90; +5.03]; C2 +1.23 % [-0.68; +3.24]; C12 +1.70 % [-0.42; +3.84]; C13 +0.02 % [-0.43; +0.46]; C4b -1.50 % [-5.71; +2.91] [CÁLCULO].
- Con entrada taker en todas las sesiones: C13 +0.26 % [-0.19; +0.72]; C4b +0.85 % [-3.30; +5.35] [CÁLCULO]. Con una vela de retraso: C13 +0.31 % [-0.09; +0.75] y C4b -0.46 % [-2.96; +2.10] al año [CÁLCULO, pruebas-cripto, `p1_c13_c4b.json`, pasado a % del capital].
- Periodo reciente (QQQ 2024-26, sensibilidad): C2 +2.38 % [-2.31; +7.21] y C12 +2.68 % [-2.50; +8.13], con n = 257 y 256 operaciones [CÁLCULO].
- Tamaño del bloque: el IC95 de C11 es [+1.34; +5.45] con bloques de 20 sesiones, [+1.24; +5.65] con bloques de 1 y [+1.55; +5.20] con bloques de 60; el de las demás está en el JSON (`ic95_pct_ano_sensibilidad`) [CÁLCULO].

### 3.2 Por qué rinden lo que rinden

Rentabilidad al año = operaciones al año × riesgo por operación × R neto medio × factor del tope. El factor del tope es 1 si el tope de apalancamiento no recorta el tamaño [CÁLCULO].

| Combinación | Operaciones por año | Riesgo | R neto medio por operación | Stop p10 / p50 / p90 (pb) | Operaciones con tope | Nocional medio | % al año reconstruido |
|---|---|---|---|---|---|---|---|
| C11 | 124 | 0.20 % | +0.1358 R | 22 / 44 / 87 | 0.1 % | 0.524x | +3.37 % |
| C2 | 121 | 0.20 % | +0.0880 R | 10 / 18 / 39 | 1.2 % | 1.198x | +2.16 % |
| C12 | 119 | 0.18 % | +0.1312 R | 6 / 14 / 31 | 10.0 % | 1.508x | +2.85 % |
| C13 | 224 | 0.10 % | +0.0180 R | 357 / 545 / 892 | 0.0 % | 0.019x | +0.40 % |
| C4b | 224 | 0.10 % | +0.1604 R | 22 / 57 / 136 | 0.5 % | 0.236x | +3.27 % |

- **C13.** Su R se mide contra un stop de 1 ATR (mediana 545 pb), mientras que su edge es de unos 14 pb por operación: el R neto medio es solo +0.018 R. El crítico estimó ≈0.8 %/año suponiendo un stop del 4 % [CRITICA_v02, H10]; con la distribución real del stop sale +0.40 %. Si el tamaño y el resultado fueran independientes darían +0.61 %/año; la covarianza entre los dos resta 0.20 puntos: el resultado en pb es mayor en los días de mucha volatilidad, cuando el stop es ancho y el nocional pequeño [CÁLCULO].
- **C4b.** Su stop es el rango de 15 minutos (mediana 57 pb): con el mismo 0.10 % de riesgo, su nocional medio es 0.236x y el tope de 1.5x recorta el 0.5 % de las operaciones. Rinde +3.27 % al año frente al +0.40 % de C13, con un edge menos sólido: +0.157 R por sesión [-0.017; +0.341], frente a +13.8 pb [+3.0; +26.1] en C13 [EVIDENCIA: pruebas-cripto, `p1_c13_c4b.json`]. El crítico pensaba que "0.10 % de riesgo" en C13 suponía unas 7 veces menos exposición que en C4b; la cifra medida es 12 veces [CÁLCULO].
- **C11.** El tope de 3x actúa en el 0.1 % de las operaciones y el coste de 0.64 pb resta 0.017 R por operación con un stop mediano de 44 pb. En C2 y C12 (SPY, rango de 5 minutos) el stop mediano es de 18 y 14 pb, el tope actúa en el 1.2 % y el 10.0 % de las operaciones, y el coste resta 0.039 y 0.060 R [CÁLCULO]. [OPINIÓN: el Nasdaq-100 es más volátil que el S&P 500, así que en US100 sus stops serían algo más anchos y el coste pesaría menos.]

### 3.3 Comparación con C0

- **Efectivo:** 0 %. Como referencia del coste de oportunidad del dinero en USD, la letra del Tesoro a 3 meses rendía un 4.21 % anual (base de descuento) el 2026-11-30 [EVIDENCIA: Fed, H.15, publicación del 2026-12-01]. El USDT parado en el exchange no rinde nada, y sigue vigente la recomendación (no la decisión) de mantener allí solo el capital necesario (DECISIONES, 2026-12-02).
- **BTC con un 26 % fijo** (el tope de la verificación C: 0.20 / 76.7 % de MaxDD de BTC [EVIDENCIA: `verificacion/C/results/verify_c_risk_exits.json`]): +13.07 % al año [+0.01; +26.76], CAGR +12.65 %, en 2020-09 a 2026-09; +6.28 % [-7.00; +19.71] en la ventana de C6 (2022-01 a 2026-03). Por año natural: 2021 +19.7 %, 2022 -20.3 %, 2023 +31.3 %, 2024 +27.6 %, 2025 -0.5 % [CÁLCULO]. Con BTC al 100 %, el MaxDD histórico fue del 76.7 %.
- **Riesgo de BTC 26 % fijo:** MaxDD histórico del 28.2 %, por encima del 20 % de parada de la cuenta [CÁLCULO]. [OPINIÓN: el rebalanceo mensual vuelve a comprar en las caídas y las alarga; el 26 % de la verificación supone comprar una vez y no rebalancear.] En un año simulado, P(MaxDD ≥ 10 %) = 67 % (mitad de riesgo) y P(MaxDD ≥ 20 %) = 10 % [CÁLCULO].
- **DCA hasta el 26 %** (12 compras mensuales y tope después): histórico desde 2020-09, CAGR +9.14 %, media +9.70 % al año [-1.93; +21.70], MaxDD 27.7 %, exposición media 24.1 % [CÁLCULO]. Primer año simulado: media +7.99 % (IC95 aproximado [-0.08; +14.66]), p5 -8.73 %, p95 +31.98 %, P(MaxDD ≥ 20 %) = 0 %.
- **Diferencia con BTC 26 % fijo en los mismos meses** (media mensual × 12, bootstrap de bloques de 3 meses):

| Combinación | Meses comunes | Combinación (% al año) | BTC 26 % (% al año) | Diferencia [IC95] |
|---|---|---|---|---|
| C11 | 37 (2020-09 a 2023-09) | +3.27 | +13.71 | -10.44 [-37.46; +15.44] |
| C2 | 68 (2020-09 a 2026-04) | +5.47 | +13.75 | -8.28 [-25.32; +7.79] |
| C12 | 68 (2020-09 a 2026-04) | +3.69 | +13.75 | -10.06 [-28.15; +6.17] |
| C13 | 73 (2020-09 a 2026-09) | +0.40 | +13.13 | -12.73 [-27.93; +1.50] |
| C4b | 73 (2020-09 a 2026-09) | +3.23 | +13.13 | -9.89 [-26.10; +5.18] |
| C6 | 51 (2022-01 a 2026-03) | +4.38 | +6.25 | -1.87 [-12.04; +8.46] |

Diferencias con IC95 que excluye el 0: ninguna [CÁLCULO]. La varianza de BTC domina la comparación. MaxDD de un año p95: C11 4.8 %, C13 0.9 %, C4b 7.5 %, frente al 22.6 % de BTC 26 % fijo [CÁLCULO]. Elegir entre ellas no es una cuestión de evidencia, sino de cuánto riesgo acepta el usuario [OPINIÓN].

### 3.4 Variantes nuevas de pruebas-cripto

Tamaño de la plantilla hermana y tope de `config/daytrade_risk.yml`. Series de las reglas de 09 (sin stop de catástrofe ni modelo de llenado) [CÁLCULO].

| Variante | Ensayo | Nivel | Tamaño | Métrica neta media | % del capital al año [IC95] | Costes ×2 (% al año) | MaxDD de un año p95 | n sesiones |
|---|---|---|---|---|---|---|---|---|
| BNB · M1 (reglas de 09) | MOM-16 | ⚠️, Holm 0.40 | 0.10 % a 1 ATR14 de D−1 (el de C13), tope 1x | +4.794 pb | +0.150 [-0.261; +0.565] | -0.353 | 0.98 % | 1 498 |
| XRP · M1 (reglas de 09) | MOM-17 | 🗑️ | 0.10 % a 1 ATR14 de D−1 (el de C13), tope 1x | -11.924 pb | -0.439 [-1.081; +0.138] | -0.807 | 2.14 % | 1 498 |
| BNB · ORB-DIR de NY (reglas de 09) | ORB_NY-19 | 🗑️ | 0.10 % al extremo del rango (el de C4b), tope 1x | -0.176 R | -3.957 [-7.693; +0.201] | -10.539 | 11.73 % | 1 504 |
| BNB · ORB-BRK de NY (reglas de 09) | ORB_NY-20 | 🗑️ | 0.10 % al extremo del rango (el de C4b), tope 1x | -0.082 R | -2.050 [-4.840; +0.831] | -6.340 | 8.49 % | 1 510 |
| XRP · ORB-DIR de NY (reglas de 09) | ORB_NY-21 | 🗑️ | 0.10 % al extremo del rango (el de C4b), tope 1x | -0.097 R | -2.181 [-5.941; +1.692] | -7.441 | 10.57 % | 1 486 |
| XRP · ORB-BRK de NY (reglas de 09) | ORB_NY-22 | 🗑️ | 0.10 % al extremo del rango (el de C4b), tope 1x | -0.048 R | -1.201 [-4.078; +1.724] | -4.533 | 7.91 % | 1 509 |
| ETH + BTC · mantener las ganadoras de M1 (diferencia frente a cerrar) | M1_OPER-02 | ⚠️, sin efecto | 0.10 % a 1 ATR14 de D−1 por moneda (el de C13), tope 1.5x | +5.725 pb | +0.443 [-0.168; +1.082] | +0.533 | 1.33 % | 1 498 |

- **M1 en BNB** (⚠️, Holm 0.40): +0.150 % al año [-0.261; +0.565] [CÁLCULO]. 80 % de potencia en 49.6 años con el edge histórico [CÁLCULO]. [OPINIÓN: no merece una plantilla.]
- **H35 (mantener ganadoras):** la diferencia es de +5.7 pb por sesión [-10.7; +22.4] [EVIDENCIA: pruebas-cripto, `p3_h35_hold_winners.json`]; al tamaño de C13, +0.443 % al año [-0.168; +1.082] [CÁLCULO]. S3 (salida por tiempo al cierre de NY) sigue siendo la regla [EVIDENCIA: `11_cripto_pendientes.md`].
- **M1 en XRP (MOM-17), ORB-DIR en BNB (ORB_NY-19), ORB-BRK en BNB (ORB_NY-20), ORB-DIR en XRP (ORB_NY-21), ORB-BRK en XRP (ORB_NY-22):** neto ≤ 0 al tamaño prescrito; no se prueban [CÁLCULO].

## 4. Potencia: cuánto tarda en verse el edge (H06)

### 4.1 Regla de las plantillas: t ≥ 2 con datos nuevos

P(t ≥ 2) = Φ(E[t] − 2), con E[t] = (μ/σ)·√n y n = unidades por año × años. Entre paréntesis, la comprobación por bootstrap de bloques desplazado al edge supuesto (4 000 simulaciones). "Años" = años de datos nuevos desde el preregistro. N del log de day trading = 259 (N alto 294) [CÁLCULO].

| Combinación | Edge supuesto | Edge por unidad | μ/σ | P(t ≥ 2) 1 año | 2 años | 3 años | 5 años | Años a E[t] = 2 | Años al 80 % |
|---|---|---|---|---|---|---|---|---|---|
| C11 | histórico | +0.1358 R por operación | +0.0853 | 15 % (10 %) | 26 % (22 %) | 36 % (34 %) | 55 % (55 %) | 4.4 | 9.0 |
|  | mitad del edge | +0.0679 R por operación | +0.0427 | 6 % (3 %) | 9 % (6 %) | 12 % (9 %) | 17 % (14 %) | 17.8 | 35.9 |
|  | Harvey-Liu (N 259) | +0.0417 R por operación | +0.0262 | 4 % (2 %) | 6 % (3 %) | 7 % (4 %) | 9 % (6 %) | 47.1 | 95.2 |
| C2 | histórico | +0.0880 R por operación | +0.0378 | 6 % (3 %) | 8 % (5 %) | 10 % (8 %) | 14 % (13 %) | 23.1 | 46.7 |
|  | mitad del edge | +0.0440 R por operación | +0.0189 | 4 % (2 %) | 4 % (3 %) | 5 % (3 %) | 6 % (5 %) | 92.6 | > 100 |
|  | Harvey-Liu (N 259) | -0.0226 R por operación | -0.0097 | 2 % (1 %) | 2 % (1 %) | 1 % (1 %) | 1 % (1 %) | nunca | nunca |
| C12 | histórico | +0.1312 R por operación | +0.0435 | 6 % (3 %) | 9 % (6 %) | 12 % (7 %) | 17 % (14 %) | 17.7 | 35.8 |
|  | mitad del edge | +0.0656 R por operación | +0.0218 | 4 % (2 %) | 5 % (3 %) | 6 % (3 %) | 7 % (5 %) | 71.0 | > 100 |
|  | Harvey-Liu (N 259) | +0.0224 R por operación | +0.0074 | 3 % (1 %) | 3 % (2 %) | 3 % (2 %) | 3 % (2 %) | > 100 | > 100 |
| C12_CFD | histórico | +0.0869 R por operación | +0.0440 | 7 % (3 %) | 10 % (6 %) | 12 % (9 %) | 18 % (15 %) | 16.7 | 33.7 |
|  | mitad del edge | +0.0435 R por operación | +0.0220 | 4 % (1 %) | 5 % (3 %) | 6 % (3 %) | 7 % (5 %) | 66.9 | > 100 |
|  | Harvey-Liu (N 259) | -0.0279 R por operación | -0.0141 | 2 % (0 %) | 1 % (0 %) | 1 % (0 %) | 1 % (1 %) | nunca | nunca |
| C13 | histórico | +13.8 pb por sesión | +0.0655 | 16 % (14 %) | 27 % (27 %) | 39 % (38 %) | 59 % (59 %) | 4.1 | 8.2 |
|  | mitad del edge | +6.9 pb por sesión | +0.0327 | 7 % (5 %) | 10 % (9 %) | 13 % (12 %) | 19 % (18 %) | 16.3 | 32.9 |
|  | Harvey-Liu (N 259) | +4.5 pb por sesión | +0.0215 | 5 % (4 %) | 6 % (6 %) | 8 % (6 %) | 10 % (9 %) | 37.9 | 76.5 |
| C4b | histórico | +0.1571 R por sesión | +0.0454 | 9 % (5 %) | 15 % (11 %) | 21 % (17 %) | 32 % (30 %) | 8.5 | 17.1 |
|  | mitad del edge | +0.0786 R por sesión | +0.0227 | 5 % (2 %) | 6 % (4 %) | 8 % (5 %) | 11 % (8 %) | 33.9 | 68.4 |
|  | Harvey-Liu (N 259) | +0.0028 R por sesión | +0.0008 | 2 % (1 %) | 2 % (1 %) | 2 % (1 %) | 2 % (1 %) | > 100 | > 100 |
| C6 | histórico | +0.0111 % diario | +0.0215 | 6 % (8 %) | 8 % (10 %) | 10 % (13 %) | 14 % (18 %) | 23.7 | 47.9 |
|  | mitad del edge | +0.0055 % diario | +0.0107 | 4 % (6 %) | 4 % (7 %) | 5 % (8 %) | 6 % (9 %) | 94.9 | > 100 |
|  | Harvey-Liu (N 21, log diario) | +0.0000 % diario | +0.0000 | 2 % (4 %) | 2 % (4 %) | 2 % (4 %) | 2 % (5 %) | nunca | nunca |
| M1 en BNB | histórico | +4.8 pb por sesión | +0.0256 | 6 % (4 %) | 8 % (5 %) | 10 % (8 %) | 14 % (11 %) | 24.6 | 49.6 |
|  | mitad del edge | +2.4 pb por sesión | +0.0128 | 4 % (2 %) | 4 % (3 %) | 5 % (4 %) | 6 % (5 %) | 98.2 | > 100 |
|  | Harvey-Liu (N 259) | -9.0 pb por sesión | -0.0480 | 0 % (0 %) | 0 % (0 %) | 0 % (0 %) | 0 % (0 %) | nunca | nunca |
| H35 | histórico | +5.7 pb por sesión | +0.0178 | 4 % (1 %) | 5 % (2 %) | 6 % (3 %) | 8 % (5 %) | 50.8 | > 100 |
|  | mitad del edge | +2.9 pb por sesión | +0.0089 | 3 % (1 %) | 4 % (1 %) | 4 % (2 %) | 5 % (2 %) | > 100 | > 100 |
|  | Harvey-Liu (N 259) | +1.6 pb por sesión | +0.0049 | 3 % (1 %) | 3 % (1 %) | 3 % (1 %) | 3 % (1 %) | > 100 | > 100 |

Lectura:
- Con 1 año de datos nuevos, incluso un edge real del tamaño histórico tiene un 15 % (C11) o un 16 % (C13) de probabilidad de pasar t ≥ 2. Un año de datos no decide nada [CÁLCULO].
- **Frente a las cifras del crítico (H06).** Con las cifras del catálogo (C11: 0.136 R, σ 1.59, ~125 operaciones al año; C13: 12.8 pb, σ 224, ~250 sesiones al año) estimó ≈15 % y ≈14 % con 1 año, ≈4.4 y ≈4.9 años hasta E[t] = 2 y ≈8.8 y ≈9.9 años hasta el 80 % [CRITICA_v02, H06]. Con las series recalculadas salen 15 % y 16 %, 4.4 y 4.1 años, y 9.0 y 8.2 años. Cambian el ritmo (C11: 123.7 operaciones al año; C13: 229.2 sesiones operables al año) y el edge de C13 (+13.8 pb y σ 211, con el stop y el modelo de llenado) [CÁLCULO].
- El recorte de Harvey y Liu baja el t bruto de C11 de 3.37 a 1.29 y el de C13 de 3.95 a 2.32. Después de restar el coste quedan +0.042 R por operación en C11 y +4.5 pb por sesión en C13 [CÁLCULO].
- Sensibilidad más dura (mitad del bruto menos el coste entero): C13 se queda en +2.6 pb por sesión (> 100 años al 80 %) y C4b en -0.027 R (nunca) [CÁLCULO]. En cripto el coste pesa mucho frente al bruto (C13: coste medio 8.7 pb por sesión frente a un bruto de 22.5), así que recortar el bruto se come casi todo el neto.
- Más de 15 años hasta el 80 % incluso con el edge histórico: C2, C12, C12_CFD, C4b, M1 en BNB, H35. C6 no busca edge [CÁLCULO].
- La comprobación por bootstrap se separa de la fórmula normal 5 puntos como mucho, con una diferencia media de +1.5 puntos (la fórmula normal es algo optimista) [CÁLCULO].

### 4.2 Gate intradía de dos miradas (GATE_INTRADIA.md §6.3 y §7)

El gate mira dos veces: a mitad de muestra (z ≥ 2.797) y al final (z ≥ 1.977). Si hay dos combinaciones a la vez en prueba (K = 2), los umbrales suben a 3.183 y 2.250. Si en la primera mirada el neto es ≤ 0, la combinación se retira. El n final es el que da un 80 % de probabilidad de aprobar si el edge histórico es real; se calcula con las funciones de `tests/daytrade/aritmetica_daytrade.py`. Las fechas suponen que la plantilla se preregistra hoy, que es el mejor caso [CÁLCULO].

| Combinación | K | n final | Primera mirada (años, fecha) | Final (años, fecha) | P(aprobar) histórico | mitad del edge | Harvey-Liu |
|---|---|---|---|---|---|---|---|
| C11 | 1 | 1 086 | 4.4 (2031-04) | 8.8 (2035-09) | 80 % (21 % en la primera) | 28 % | 13 % |
|  | 2 | 1 311 | 5.3 (2032-03) | 10.6 (2037-07) | 80 % (16 % en la primera) | 24 % | 10 % |
| C2 | 1 | 5 547 | 22.9 (2049-10) | 45.8 (2072-09) | 80 % (21 % en la primera) | 28 % | 0 % |
|  | 2 | 6 691 | 27.6 (2054-07) | 55.2 (2082-02) | 80 % (16 % en la primera) | 24 % | 0 % |
| C12 | 1 | 4 171 | 17.5 (2044-06) | 35.1 (2061-12) | 80 % (21 % en la primera) | 28 % | 7 % |
|  | 2 | 5 031 | 21.2 (2048-01) | 42.3 (2069-03) | 80 % (16 % en la primera) | 24 % | 4 % |
| C13 | 1 | 1 846 | 4.0 (2030-12) | 8.1 (2034-12) | 80 % (21 % en la primera) | 28 % | 15 % |
|  | 2 | 2 227 | 4.9 (2031-10) | 9.7 (2036-08) | 80 % (16 % en la primera) | 24 % | 11 % |
| C4b | 1 | 3 837 | 8.4 (2035-04) | 16.7 (2043-08) | 80 % (21 % en la primera) | 28 % | 3 % |
|  | 2 | 4 628 | 10.1 (2037-01) | 20.2 (2047-02) | 80 % (16 % en la primera) | 24 % | 1 % |

- P(aprobar) incluye la parada por inutilidad (retirar si el neto es ≤ 0 en la primera mirada). Sin ella, la probabilidad cambia como mucho 0.3 puntos (JSON, `total_sin_inutilidad`) [CÁLCULO].
- Con el edge reducido, la probabilidad de aprobar cae: en C13 con K = 1, del 80 % con el edge histórico al 28 % con la mitad y al 15 % con Harvey-Liu. El gate está dimensionado para el edge histórico, que es el escenario optimista [CÁLCULO].
- El DSR con el N del log deja el nivel A fuera de alcance en cualquier plazo; lo único posible es el nivel B, y el usuario decide si el nivel B puede llevar a dinero real [EVIDENCIA: GATE_INTRADIA.md §6.4 y §3.2].

### 4.3 Por qué mis años no coinciden con los publicados en el gate

`GATE_INTRADIA.md` §7 y `tests/daytrade/aritmetica_daytrade.py` publican, para el 80 % de potencia, un n final de 1 084 operaciones de C11 y 1 846 sesiones de C13 con K = 1, y de 1 308 y 2 227 con K = 2. Esta tabla pone mis cifras al lado [CÁLCULO]:

| Combinación | μ/σ aquí (publicado) | Ritmo aquí (publicado) | Años a E[t] = 2 | Años al 80 %, t ≥ 2 fijo | Gate K = 1: n final aquí (publicado) | Gate K = 2: n final aquí (publicado) |
|---|---|---|---|---|---|---|
| C11 | 0.0853 (0.0854) | 123.7 (125.5) | 4.4 | 9.0 | 1 086 (1 084) | 1 311 (1 308) |
| C2 | 0.0378 (0.0378) | 121.2 (122.8) | 23.1 | 46.7 | 5 547 (5 545) | 6 691 |
| C12 | 0.0435 (0.0435) | 118.9 (122.8) | 17.7 | 35.8 | 4 171 (4 176) | 5 031 |
| C13 | 0.0655 (0.0655) | 229.2 (229.2) | 4.1 | 8.2 | 1 846 (1 846) | 2 227 (2 227) |
| C4b | 0.0454 (0.0454) | 229.2 (229.2) | 8.5 | 17.1 | 3 837 (3 837) | 4 628 |

Las diferencias tienen tres causas, y ninguna es un error de uno de los dos cálculos:
1. **Prueba fija frente a diseño secuencial.** H06 y las plantillas usan una sola mirada con t ≥ 2: el 80 % pide E[t] = 2 + 0.84 = 2.84. El gate usa dos miradas de O'Brien-Fleming; su umbral final es más bajo (1.977 con K = 1) y la primera mirada añade algo de potencia, así que con K = 1 necesita menos muestra que la prueba fija. Con K = 2 cada combinación usa la mitad del error (umbral final 2.250) y necesita más.
2. **"E[t] = 2" frente a "E[t] = 1.96".** Mis años a E[t] = 2 usan el 2 de las plantillas; la columna `n_expected_t2` del script publicado usa 1.96. Las dos marcan el punto del 50 % de potencia, no el del 80 %.
3. **Edge y ritmo.** El script publicado usa cifras fijas de los archivos de resultados; aquí se recalculan desde la serie. En C13, C4b coinciden (diferencia < 1 %). En C11, C2, C12 difieren: por ejemplo, en C11 el publicado usa 125.5 operaciones al año (la fracción de días con gap × 252) y aquí sale 123.7 (operaciones reales / sesiones de la muestra × 252) [CÁLCULO; OPINIÓN: la diferencia son sobre todo días con gap en que no llega a romperse el rango].

### 4.4 Muestras intactas: confirmar o vetar pronto

- **Spot de ETH de 15 min, 2017-08 a 2020-08** (bloqueado por `HOLDOUT_LOCK.md`): 765 sesiones [EVIDENCIA: GATE_INTRADIA.md §5.3], unas 700 operables con las reglas de C13 [CÁLCULO aproximado: la fracción operable de los perpetuos, 1 371 de 1 498 sesiones]. Según el gate, solo puede confirmar o vetar la **señal bruta** de C13 o C4b (veto si el IC95 del bruto queda entero por debajo de 0); no sirve para el neto, porque es spot y otro régimen. Con el bruto histórico de C13 (μ/σ 0.107 por sesión), E[z] ≈ 2.8 y la probabilidad de confirmarlo (z ≥ 1.96) es ≈81 %; con la mitad del bruto, E[z] ≈ 1.4 y ≈29 % [CÁLCULO].
- **Perpetuo de ETH desde el 2026-09-11 hasta el preregistro** (bloqueado): confirma o veta con el neto, pero no forma parte de la muestra que decide [EVIDENCIA: GATE_INTRADIA.md §5.3]. Crece mientras no se preregistre, pero ese retraso también retrasa la muestra que decide.
- **C11:** la vía equivalente es exportar ya las velas M1 del broker de la demo posteriores al 2026-08-21 y bloquearlas sin mirarlas (GATE_INTRADIA.md §5.3). Su profundidad depende del broker [VERIFICAR].
- Estas muestras no acortan el calendario de §4.2: solo pueden adelantar un veto o dar una confirmación parcial [EVIDENCIA: GATE_INTRADIA.md §5.3].

## 5. Qué supone en dinero: 100, 1 000 y 10 000 USD

Ejemplo didáctico con el edge histórico (optimista). La media y su IC escalan con el capital. "Ejecutable" = fracción de operaciones cuyo nocional supera el mínimo del mercado: 20 USDT en ETHUSDT [EVIDENCIA: VERIFICACION C20] y 0.01 lotes ≈ 282 USD en US100 [EVIDENCIA: VERIFICACION C21; VERIFICAR: depende del broker] [CÁLCULO].

| Combinación | Capital (USD) | Esperado al año (USD) [IC95] | Año malo, p5 (USD) | MaxDD de un año, p95 (USD) | Ejecutable |
|---|---|---|---|---|---|
| C11 | 100 | +3.4 [+1.3; +5.4] | -2.1 | -4.8 | 0 % |
|  | 1 000 | +33.7 [+13.4; +54.5] | -20.7 | -47.7 | 82 % |
|  | 10 000 | +337 [+134; +545] | -207 | -477 | 100 % |
| C2 | 100 | +2.2 [+0.23; +4.2] | -5.8 | -8.1 | 2 % |
|  | 1 000 | +21.6 [+2.3; +41.6] | -57.7 | -81.5 | 98 % |
|  | 10 000 | +216 [+23.0; +416] | -577 | -815 | 100 % |
| C12 | 100 | +2.8 [+0.75; +5.0] | -5.6 | -8.1 | 12 % |
|  | 1 000 | +28.5 [+7.5; +50.4] | -56.5 | -81.2 | 99 % |
|  | 10 000 | +285 [+75.2; +504] | -565 | -812 | 100 % |
| C13 | 100 | +0.40 [-0.04; +0.85] | -0.47 | -0.90 | 0 % |
|  | 1 000 | +4.0 [-0.36; +8.5] | -4.7 | -9.0 | 41 % |
|  | 10 000 | +40.3 [-3.6; +84.6] | -47.5 | -89.5 | 100 % |
| C4b | 100 | +3.3 [-0.80; +7.7] | -4.9 | -7.5 | 42 % |
|  | 1 000 | +32.7 [-8.0; +77.0] | -48.5 | -75.2 | 100 % |
|  | 10 000 | +327 [-80.0; +770] | -485 | -752 | 100 % |
| C6 | 100 | +4.0 [-7.9; +18.4] | -14.6 | -18.6 | no (≈650 USD para 10 monedas) [VERIFICAR] |
|  | 1 000 | +40.5 [-79.4; +184] | -146 | -186 | sí |
|  | 10 000 | +405 [-794; +1 842] | -1 456 | -1 862 | sí |
| C0 · BTC 26 % | 100 | +13.1 [+0.01; +26.8] | -13.1 | -22.6 | compra mensual del DCA: 2.17 USD (por debajo del mínimo de ~5 USD [VERIFICAR]: agrupar compras) |
|  | 1 000 | +131 [+0.09; +268] | -131 | -226 | compra mensual del DCA: 21.67 USD |
|  | 10 000 | +1 307 [+0.90; +2 676] | -1 315 | -2 263 | compra mensual del DCA: 216.67 USD |

- Con 100 USD, C13 es ejecutable en el 0 % de las sesiones y C11 en el 0 %: el nocional medio de C13 sería de unos 1.9 USDT y el de C11 de unos 52 USD, por debajo de los mínimos. Redondear al alza rompería el riesgo prescrito, que es un límite duro (constitución, principio III): la plantilla salta la operación (`min_size: skip_below_minimum`) [CÁLCULO; EVIDENCIA: plantillas].
- Con 1 000 USD, C13 es ejecutable en el 41 % de las sesiones. Con 10 000 USD, C13 daría de media +40.3 USD al año, con un IC95 que incluye perder dinero; C11, +337 USD, pero MT5 es solo demo por ahora [CÁLCULO]. El usuario declaró menos de 10 000 USD de capital total (DECISIONES, 2026-10-15).
- Al redondear el volumen hacia abajo (F15), las cuentas pequeñas ejecutan algo menos que el tamaño prescrito y rinden algo menos que la tabla [OPINIÓN; el paso de volumen depende del broker y del exchange, VERIFICAR].

## 6. Conclusión operativa

### 6.1 Tabla por combinación

| Combinación | % al año [IC95] | P(t ≥ 2) a 1 / 2 / 3 / 5 años (histórico) | Años al 80 %: histórico · mitad · Harvey-Liu | Conclusión |
|---|---|---|---|---|
| C11 | +3.366 [+1.337; +5.449] | 15 % / 26 % / 36 % / 55 % | 9.0 · 35.9 · 95.2 | MT5 es solo demo por ahora: sin dinero real. 80 % de potencia en 9.0 años con el edge histórico, 35.9 con la mitad y 95.2 con Harvey-Liu. Primera mirada del gate (K = 1) hacia 2031-04. |
| C2 | +2.161 [+0.230; +4.160] | 6 % / 8 % / 10 % / 14 % | 46.7 · > 100 · nunca | MT5 es solo demo por ahora: sin dinero real. Más de 15 años al 80 % incluso con el edge histórico (46.7). Primera mirada del gate (K = 1) hacia 2049-10. |
| C12 | +2.848 [+0.752; +5.037] | 6 % / 9 % / 12 % / 17 % | 35.8 · > 100 · > 100 | MT5 es solo demo por ahora: sin dinero real. Más de 15 años al 80 % incluso con el edge histórico (35.8). Primera mirada del gate (K = 1) hacia 2044-06. |
| C13 | +0.403 [-0.036; +0.846] | 16 % / 27 % / 39 % / 59 % | 8.2 · 32.9 · 76.5 | 80 % de potencia en 8.2 años con el edge histórico, 32.9 con la mitad y 76.5 con Harvey-Liu. Primera mirada del gate (K = 1) hacia 2030-12. |
| C4b | +3.272 [-0.800; +7.702] | 9 % / 15 % / 21 % / 32 % | 17.1 · 68.4 · > 100 | Más de 15 años al 80 % incluso con el edge histórico (17.1). Primera mirada del gate (K = 1) hacia 2035-04. |
| C6 | +4.046 [-7.943; +18.416] | 6 % / 8 % / 10 % / 14 % | 47.9 · > 100 · nunca | No busca edge: solo valida la ejecución en spot. Su potencia no decide nada. |
| M1 en BNB (MOM-16) | +0.150 [-0.261; +0.565] | 6 % / 8 % / 10 % / 14 % | 49.6 · > 100 · nunca | Más de 15 años al 80 % incluso con el edge histórico (49.6). |
| M1 en XRP (MOM-17) | -0.439 [-1.081; +0.138] | — | nunca (neto ≤ 0) | 🗑️: neto ≤ 0 al tamaño prescrito. No se prueba. |
| ORB-DIR en BNB (ORB_NY-19) | -3.957 [-7.693; +0.201] | — | nunca (neto ≤ 0) | 🗑️: neto ≤ 0 al tamaño prescrito. No se prueba. |
| ORB-BRK en BNB (ORB_NY-20) | -2.050 [-4.840; +0.831] | — | nunca (neto ≤ 0) | 🗑️: neto ≤ 0 al tamaño prescrito. No se prueba. |
| ORB-DIR en XRP (ORB_NY-21) | -2.181 [-5.941; +1.692] | — | nunca (neto ≤ 0) | 🗑️: neto ≤ 0 al tamaño prescrito. No se prueba. |
| ORB-BRK en XRP (ORB_NY-22) | -1.201 [-4.078; +1.724] | — | nunca (neto ≤ 0) | 🗑️: neto ≤ 0 al tamaño prescrito. No se prueba. |
| H35 (M1_OPER-02) | +0.443 [-0.168; +1.082] | 4 % / 5 % / 6 % / 8 % | > 100 · > 100 · > 100 | Más de 15 años al 80 % incluso con el edge histórico (> 100). |
| C0 | efectivo 0; BTC 26 % fijo +13.07 [+0.01; +26.76] | — | — | Estado por defecto y única opción con dinero real hoy. Efectivo o BTC ≤ 26 %: elige el usuario. Con rebalanceo mensual o recompras, el 26 % tuvo un MaxDD histórico del 28.2 % (§3.3). |

### 6.2 ¿Cuándo podría haber dinero real basado en el edge?

- **Binance, C13 con K = 1** (probada sola): primera mirada hacia 2030-12 y final hacia 2034-12, si se preregistra hoy. P(aprobar) = 80 % con el edge histórico, 28 % con la mitad y 15 % con Harvey-Liu [CÁLCULO].
- **Binance, C13 con K = 2** (probada a la vez que C11 en la demo de MT5, el plan por defecto del gate): primera mirada hacia 2031-10 y final hacia 2036-08, si se preregistra hoy. P(aprobar) = 80 % con el edge histórico, 24 % con la mitad y 11 % con Harvey-Liu [CÁLCULO].
- Si aprueba, sería nivel B, no A: después vendría una demo de al menos 3 meses y, solo si el usuario lo decide, dinero real escalado desde poco [EVIDENCIA: GATE_INTRADIA.md §8.2 y §3.2]. **Dinero real basado en el edge: no antes de 2031-03 en el mejor caso (C13 sola) ni de 2032-01 con el plan por defecto (primera mirada más 3 meses de demo); lo más probable es que más tarde o nunca** [CÁLCULO y OPINIÓN].
- **MT5 (C11, C2 o C12):** con las decisiones actuales, no: MT5 es solo demo por ahora y no hay broker real (DECISIONES, 2026-11-13 y 2026-11-30). Aunque eso cambiara, C11 no llegaría a su primera mirada antes de 2031-04 (K = 1) o de 2032-03 (K = 2).
- [OPINIÓN] Preregistrar C11 a la vez que C13 retrasa la primera mirada de C13 unos 0.8 años (K = 2 en vez de 1), aunque C11 no puede llevar a dinero real mientras MT5 sea solo demo. Es una decisión del usuario: probar C11 dentro del mismo presupuesto de error (lo que dice hoy el gate) o fuera de él, solo como prueba de ejecución sin valor de evidencia.
- **Aunque apruebe, el dinero es poco.** C13 al tamaño prescrito rinde de media +0.40 % al año: con 10 000 USD, unos +40.3 USD. El valor del proyecto intradía hoy es de investigación e ingeniería, no de ingresos [OPINIÓN].
- Cada día sin preregistrar retrasa todas estas fechas: el reloj de los datos nuevos empieza en el commit de preregistro [EVIDENCIA: GATE_INTRADIA.md §5.2].

### 6.3 Qué hacer mientras tanto (constitución)

1. **Dinero real:** solo C0: efectivo, o BTC con un máximo del 26 % del capital. La elección es del usuario, y el rendimiento pasado de BTC no es una previsión (constitución, principio VIII). En la historia de §3.3, el MaxDD fue del 28.2 % con el 26 % fijo y rebalanceo mensual y del 27.7 % por DCA [CÁLCULO]; ninguna quedó por debajo del 20 % de parada [CÁLCULO]. [OPINIÓN: si el usuario elige BTC, mejor sin rebalancear hacia arriba en las caídas.]
2. **Excepción de 100 USD** (constitución, principio I; catálogo, C10): tras 4 semanas de demo sin incidencias, hasta 100 USD por mercado, sin apalancamiento y solo para validar la ejecución (fills, slippage, stops en el broker, kill-switch y reconciliación) [EVIDENCIA: constitución 1.1.0, principio I]. Es coste de ingeniería: nunca cuenta como evidencia ni justifica ampliar el capital. Al tamaño prescrito, C13 no cabe en 100 USD (§5). Lo compatible es la exposición acotada a BTC en spot (C10, opción 1) o, si la demo no admite algún tipo de orden, una posición de 1x por encima del mínimo de 20 USDT para probarlo (`DE_LA_MESA_AL_MOTOR.md`, tabla de riesgos de la demo); nunca la estrategia.
3. **Preregistrar ya** la versión por defecto de cada plataforma (C13 en Binance Demo Trading y, si el usuario lo decide así tras §6.2, C11 en la demo de MT5), con `status: preregistered`, para que empiece a contar el tiempo de los datos nuevos [EVIDENCIA: GATE_INTRADIA.md §5.2].
4. **Grabar y bloquear los datos hacia delante** con su sha256 (`HOLDOUT_LOCK.md`): perpetuos de data.binance.vision y velas M1 del broker exportadas de la demo.
5. **Demo automática** de al menos 4 semanas: mide la ejecución (coste real, llenado post-only, slippage, stops), no el edge. El coste medido decide entre C11 y C2/C12, y la condición de ejecución entre C13 y C4b [EVIDENCIA: `DE_LA_MESA_AL_MOTOR.md` §8; plantillas].
6. **No añadir ensayos.** Cada ensayo nuevo sube N y endurece el DSR y el recorte de Harvey y Liu de todas las combinaciones [CÁLCULO: los dos crecen con N].
7. **Abrir una sola vez las muestras intactas**, justo después del preregistro, para un posible veto temprano (§4.4) [EVIDENCIA: GATE_INTRADIA.md §5.3].

## 7. Limitaciones

- Todas las cifras son de la historia en la que se descubrieron las combinaciones: son optimistas por construcción [OPINIÓN]. Los edges reducidos de §4 intentan acotar cuánto.
- US100: el CFD de Dukascopy termina en 2023-09 y el archivo parece truncado en 200 000 filas [EVIDENCIA: plantilla de C11, `counter_arguments`]; C2 y C12 se miden en SPY. El coste de 0.64 pb es una cota optimista sin slippage [VERIFICAR en la demo].
- C13 y C4b: el modelo de llenado post-only se simula con velas de 15 min; la demo debe medir el llenado real.
- Variantes: tamaño aproximado (ATR sobre el cierre de D−1) y reglas de 09 sin stop ni modelo de llenado.
- El bootstrap supone que el futuro se parece a la historia remuestreada. Los años simulados no capturan cambios de régimen.
- Los mínimos de tamaño vienen de la verificación del catálogo, no de `exchangeInfo` ni del broker [VERIFICAR].
- N del log (259) se leyó al ejecutar y cambia cuando se registran ensayos; con N alto (294) el recorte es algo mayor (JSON, `harvey_liu_N_alto`).

## 8. Estado de H06 y H10

- **H10: cerrado.** Cada combinación tiene su rentabilidad al tamaño prescrito con IC95, la distribución del MaxDD, la comparación con C0 y el dinero para 100, 1 000 y 10 000 USD. C2 y C12 se miden en SPY, no en el CFD (§2); recalcularlas en el CFD de 5 min necesita un ensayo nuevo preregistrado por el dueño de `us100_acciones.jsonl`.
- **H06: cerrado.** La pregunta "¿cuándo se opera?" tiene respuesta temporal (§4 y §6), con el edge histórico y con dos reducciones, y con lo que se hace mientras tanto.

## 9. Reproducción y procedencia

```bash
python3 -I docs/daytrade/catalogo/rentabilidad_y_potencia.py
```

| Datos | Ruta (bajo /home/user/harness/data) | sha256 | Fuente | Uso |
|---|---|---|---|---|
| cfd_m15 | `raw/cfd/indices/nasdaq100/USATECHIDXUSD_M15.csv` | `d6ba6a7ba074555213697f4077994325a1420ad6e069772b46ddf019791e2db3` | github.com/TheSnowGuru/Financial-Time-Series-Data-Features@5fa48d39fd20858d6591db25e6eeee5de45ce6fd indices/nasdaq100/USATECHIDXUSD_M15.csv (CFD US100 de Dukascopy) | C11 y C12_CFD |
| cfd_m5 | `raw/cfd/indices/nasdaq100/USATECHIDXUSD_M5.csv` | `5335d8bfd9fce47d7fae8333919ca42def497435a6c7b840a0824388d5a04e18` | github.com/TheSnowGuru/Financial-Time-Series-Data-Features@5fa48d39fd20858d6591db25e6eeee5de45ce6fd indices/nasdaq100/USATECHIDXUSD_M5.csv | NO SE LEE: el ORB-5 sobre el CFD sería un ensayo nuevo (solo se anota que existe) |
| spy_1m | `raw/spy/data/candles_1m.csv.gz` | `371ed38b698322bd0119f2de34a984da524145b356c4dc8578dedc4db9406dc8` | github.com/prsdro/spy@36c18e584a32cd3b4f119a15ef786e3a023fdcb7 data/candles_1m.csv.gz | C2 y C12 |
| qqq_1m | `intraday/QQQ_1m.csv` | `4a2931526ea75c6f44eb3bc7939ed0d6106f0bf7dda0075390c0c3439d0422e0` | github.com/ramires666/rtharb@3c95880f5b9977f84e042a4076b96669f2f8f895 data_cache/QQQ_1m.parquet, normalizado (DATOS_REGENERADOS.md) | C2_QQQ y C12_QQQ (sensibilidad) |
| btc_1d | `futures/BTCUSDT_1d.csv` | `c268e7bca56fd228b669f64b414a193e252d306c07dd285d558f15b0274e2283` | github.com/kbsingh1399/Backtesting_Data@735eb87ffafb5c431162d7fec0d9bb3bf88d6d47 (DATOS_REGENERADOS.md) | C0 (precio de BTC) y tamaño de H35 en BTC |
| eth_1d | `futures/ETHUSDT_1d.csv` | `d763bd0e3936c36ce0eed0e94101e3be42ca4d6096848771488f03502c571ba8` | github.com/kbsingh1399/Backtesting_Data@735eb87ffafb5c431162d7fec0d9bb3bf88d6d47 (DATOS_REGENERADOS.md) | tamaño de H35 en ETH y comprobación del tamaño aproximado |
| bnb_1d | `futures/BNBUSDT_1d.csv` | `54cf3758e06ddb456bf977c822ec63e2fa62852afabe24581b770e7260e1c27e` | github.com/kbsingh1399/Backtesting_Data@735eb87ffafb5c431162d7fec0d9bb3bf88d6d47 (DATOS_REGENERADOS.md) | tamaño de M1 en BNB |
| xrp_1d | `futures/XRPUSDT_1d.csv` | `ae225536282e4bbdba63c8a71cb4279c101397d94a25ca52d33f0ed4387acd46` | github.com/kbsingh1399/Backtesting_Data@735eb87ffafb5c431162d7fec0d9bb3bf88d6d47 (DATOS_REGENERADOS.md) | tamaño de M1 en XRP |

| Entrada del repo | sha256 | Último commit |
|---|---|---|
| `docs/daytrade/research/11_cripto_pendientes/results/sessions_C13_C4b_ETHUSDT.csv` | `b86647b55f572fc8…` | `8d6d2f9` |
| `docs/daytrade/research/11_cripto_pendientes/results/trades_C13_ETHUSDT.csv` | `da966c2f969fd3d5…` | `8d6d2f9` |
| `docs/daytrade/research/11_cripto_pendientes/results/trades_C4b_ETHUSDT.csv` | `4b88dc87aaed2fbf…` | `8d6d2f9` |
| `docs/daytrade/research/11_cripto_pendientes/results/trades_C13taker_ETHUSDT.csv` | `194b0ec6186d2165…` | `8d6d2f9` |
| `docs/daytrade/research/11_cripto_pendientes/results/trades_C4btaker_ETHUSDT.csv` | `a31aa873327b5b3d…` | `8d6d2f9` |
| `docs/daytrade/research/11_cripto_pendientes/results/trades_M1_ETHUSDT.csv` | `5459fd2fcdcd7aa6…` | `19739e9` |
| `docs/daytrade/research/11_cripto_pendientes/results/trades_M1_BTCUSDT.csv` | `c47f08523ff54733…` | `19739e9` |
| `docs/daytrade/research/11_cripto_pendientes/results/trades_M1_BNBUSDT.csv` | `53186a02bd3ad012…` | `19739e9` |
| `docs/daytrade/research/11_cripto_pendientes/results/trades_M1_XRPUSDT.csv` | `69b1b33a8670b78f…` | `19739e9` |
| `docs/daytrade/research/11_cripto_pendientes/results/trades_ORB-DIR_BNBUSDT.csv` | `ed8826f125a10358…` | `19739e9` |
| `docs/daytrade/research/11_cripto_pendientes/results/trades_ORB-BRK_BNBUSDT.csv` | `63c7e97aebf1efbb…` | `19739e9` |
| `docs/daytrade/research/11_cripto_pendientes/results/trades_ORB-DIR_XRPUSDT.csv` | `eb546b1f808ab20f…` | `19739e9` |
| `docs/daytrade/research/11_cripto_pendientes/results/trades_ORB-BRK_XRPUSDT.csv` | `081f060c330ebe8f…` | `19739e9` |
| `docs/daytrade/research/11_cripto_pendientes/results/trades_H35_hold_ETHUSDT.csv` | `86a39bdc542c4619…` | `7847f30` |
| `docs/daytrade/research/11_cripto_pendientes/results/trades_H35_hold_BTCUSDT.csv` | `19e7f1993c962ac4…` | `7847f30` |
| `docs/daytrade/research/11_cripto_pendientes/results/p1_c13_c4b.json` | `eff69f551c46a7b7…` | `8d6d2f9` |
| `docs/daytrade/research/11_cripto_pendientes/results/p3_h35_hold_winners.json` | `e9f17e526bb3dd9c…` | `7847f30` |
| `docs/research/results/diagnostics/t3_spot_oos.csv` | `de499a31c32c047e…` | `0068f85` |
| `docs/daytrade/catalogo/verificacion/A/results/cfd_megacaps.json` | `b8834da5b5519647…` | `dae7632` |
| `docs/daytrade/catalogo/verificacion/A/results/open_setups.json` | `08ec1792ee27eda6…` | `83991fc` |
| `docs/daytrade/catalogo/verificacion/A/verify_open_setups.py` | `de215ac031e6d7b1…` | `83991fc` |
| `docs/daytrade/catalogo/verificacion/A/verify_cfd_megacaps.py` | `c8ce0ab2624c5225…` | `dae7632` |
| `tests/daytrade/aritmetica_daytrade.py` | `22baca2acaae1eb7…` | `67f5a5e` |
| `config/daytrade_risk.yml` | `3f1aa206ba05ff87…` | `316edae` |

Referencia externa: H.15 Selected Interest Rates (Daily), release date 2026-12-01, https://www.federalreserve.gov/releases/h15/ (descarga del 2026-12-02, sha256 `2c6059ad41046567…`; la página cambia cada día). N del log: docs/daytrade/research/11_cripto_pendientes/trials_daytrade.py::n_for_dsr (cadenas de hash verificadas). Umbrales y n del gate: `tests/daytrade/aritmetica_daytrade.py`.
