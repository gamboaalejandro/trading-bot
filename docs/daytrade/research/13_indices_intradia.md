# Índices intradía: estrategias citadas, niveles clásicos, días de calendario e IC95 (H27, H28, H29, H31 y H32)

Fecha: 2026-12-02. Agente: indices-intradia. Rama: `feature/catalogo-estrategias`. Cubre, de
`docs/daytrade/catalogo/CRITICA_v02.md`: **H29**, **H31**, la parte de renta variable de **H27**, **H28** y la de
**H32**. Scripts y resultados: `docs/daytrade/research/13_indices/`. Log de ensayos:
`data/trials/daytrade/indices_intradia.jsonl`.

Etiquetas: **[EVIDENCIA]** dato de una fuente citada; **[EVIDENCIA secundaria]** una sola fuente no revisada (blog,
réplica en GitHub, foro); **[CÁLCULO]** sale de un script de `13_indices/`; **[OPINIÓN]** juicio propio;
**[VERIFICAR]** no confirmado. Niveles del catálogo (§1.3): ✅ candidato, ⚠️ débil o sin evidencia propia, 🗑️ basura,
🔒 no comprobable.

## Resumen

1. **Noise area (Zarattini, Aziz y Barbon) es el hallazgo nuevo.** En SPY 2001-2026 gana +3.6 pb por sesión en bruto
   [IC95 +2.5; +4.8], supera a Holm y al placebo, y es positiva en los tres subperiodos. Con el coste del CFD (0.64 pb
   ida y vuelta) deja +3.0 pb [+1.9; +4.2]. Se replica en el CFD US100 2014-2023: +3.9 pb neto [+1.8; +6.0]. Pero en
   SPY después del paper (2024-05 a 2026-04) se queda en +0.6 pb [−2.7; +4.0], y depende de la cola (el 5 % de las
   mejores sesiones aporta el 199 % del bruto). Su DSR ilustrativo, dentro de muestra, no llega a 0.95 con la varianza
   empírica de los ensayos. **Nivel propuesto: ✅ pendiente de reproducción independiente; ⚠️ hasta entonces**
   [CÁLCULO; OPINIÓN].
2. **Momentum de la última media hora (Gao, Han, Li y Zhou): 🗑️.** Existió en SPY hasta 2013 (+2.5 pb/día) y
   desapareció después (−0.2 pb [−1.3; +0.9] en 2014-2026). En QQQ y en el CFD US100 es ≈0. Su coste de equilibrio,
   1.2 pb, no cubre el coste real [CÁLCULO].
3. **Tendencia con VWAP en QQQ (Zarattini y Aziz): 🗑️.** En SPY hay señal bruta (+5.4 pb/día), pero cambia de lado
   15-17 veces al día. Solo sería rentable con menos de 0.3 pb de coste por ida y vuelta. Con 0.64 pb pierde −6.4 pb
   al día [−8.7; −4.0]. En QQQ, después del paper, ni siquiera el bruto se distingue de 0 [CÁLCULO].
4. **Pivotes, Camarilla y bandas de VWAP: 🗑️, ahora con evidencia propia.** Re-probados en SPY 2001-2026 con el
   placebo del verificador A: no se distinguen de niveles al azar (p 0.95, 0.08 y 0.99; Holm 1.0, 0.25 y 1.0)
   [CÁLCULO].
5. **IPC y NFP en US100 (H28): no hay motivo medible para vetarlos.** El dato sale a las 08:30 y se ve en la vela de
   las 08:30 (×4-6) y en el gap (más grande y más frecuente). El ORB-15 con gap no empeora de forma detectable esos
   días, aunque la muestra es pequeña (diferencia −0.14 R [−0.63; +0.47] en IPC). Propuesta: no vetar y vigilar
   [CÁLCULO; OPINIÓN].
6. **Días de calendario (H27): ninguno cambia el ORB-15 de forma detectable.** Hay diferencias de rango: vísperas de
   festivo ×0.83 [0.74; 0.94] y vencimiento mensual ×0.91 [0.84; 0.99] (más tranquilos), inicio de mes ×1.11 [1.01;
   1.21]. Son descriptivos: no justifican ninguna regla [CÁLCULO].
7. **H32: las tablas E1, D2 y U1-U3 ya tienen IC95 por bootstrap de sesiones**, con 0 discrepancias frente al
   verificador A. Lo que cambia la lectura: en ORB-5 de ruptura (C2) con 1.6 pb el neto es +0.030 R [−0.053; +0.115], y
   el coste de equilibrio de C11 va de 2.5 a 9.3 pb (no es un número fijo de 5.8) [CÁLCULO].
8. **Ensayos:** 11 preregistrados (8 de H29 y 3 de H31), de `GAO_MIM-01` a `NIVELES_H31-03`. H27, H28 y H32 son
   descriptivos y no cuentan como ensayo (README del log, §4). N de day trading con estos 11: 242.

## Glosario mínimo

- **pb** (punto básico): 0.01 %. **R**: resultado medido en múltiplos del riesgo inicial (distancia entre la entrada
  y el stop).
- **ATR14**: rango verdadero medio de 14 días (Wilder). Sirve para medir movimientos "en volatilidades".
- **Gap**: salto entre el cierre de ayer (16:00, hora de Nueva York) y la apertura de hoy (09:30), medido en ATR.
- **ORB-15** (*opening range breakout*): se toma el máximo y el mínimo de 09:30-09:45 y se entra si el precio los rompe.
  Es la base de C11.
- **VWAP**: precio medio del día ponderado por volumen. **TWAP**: lo mismo sin ponderar por volumen.
- **IC95**: intervalo de confianza del 95 %. Aquí sale de un **bootstrap por sesiones**: se remuestrean días completos
  10 000 veces. Si incluye el 0, el efecto no está demostrado.
- **Holm**: corrección de los p cuando se hacen varias pruebas a la vez.
- **Placebo**: la misma prueba con señales o niveles al azar. Si la real no gana al placebo, no hay señal.
- **Sharpe**: media / desviación. **DSR** (*Deflated Sharpe Ratio*): el Sharpe corregido por el número de pruebas
  hechas (N).
- **Opex**: vencimiento mensual de opciones (3.er viernes). **Cuádruple hechicería**: el opex de marzo, junio,
  septiembre y diciembre. **IPC** (CPI): inflación. **NFP**: informe de empleo. **FOMC**: decisión de tipos de la Fed.
- **CFD US100**: contrato por diferencias sobre el Nasdaq-100 (lo que se operaría en MT5). **ETF**: fondo cotizado
  (SPY, QQQ).

## 1. Cómo se hizo

**Datos** (fuera de git, en `/home/user/harness/data`; el sha256 se comprueba al cargar, `common13.provenance`):

| Serie | Procedencia | sha256 | Uso |
|---|---|---|---|
| SPY 1 min, 2000-2026-04 | github.com/prsdro/spy@36c18e5 `data/candles_1m.csv.gz` | `371ed38b…6dc8` | Periodo largo (2001-01-02 a 2026-04-09). Falta agosto de 2016 |
| QQQ 1 min, 2024-08 a 2026-08 | github.com/ramires666/rtharb@3c95880 `QQQ_1m.parquet`, normalizado (`DATOS_REGENERADOS.md`) | `4a293152…22e0` | Réplica y H27/H28 |
| CFD US100 15 min, 2013-09 a 2023-09 | github.com/TheSnowGuru/Financial-Time-Series-Data-Features@5fa48d3 (Dukascopy) | `d6ba6a7b…2db3` | Réplica y H27/H28 |

- El CFD no tiene volumen: su columna `Volume` cuenta las velas de 1 minuto agregadas (15 en casi todas)
  [CÁLCULO]. Por eso en US100 el VWAP se sustituyó por un TWAP, y la tendencia con VWAP no se pudo probar.
- El CFD no tiene las velas de las 14:15 y las 15:15 de 2013-10 a 2014-04 [CÁLCULO]. La noise area, que las necesita,
  empieza en US100 el 2014-05-22.
- Fechas: `config/calendars/` (2020-09 en adelante). Para el CFD antes de 2020-09: FOMC de las páginas históricas de
  federalreserve.gov (sha256 en el script), IPC desde los nombres de archivo del archivo de bls.gov vistos con el
  buscador y NFP por regla. bls.gov respondió 403 al único intento con Chromium (2026-12-02) [CÁLCULO].

**Costes.** CFD US100: 0.35, 0.64 y 1.6 pb ida y vuelta (catálogo; 0.64 es la cota optimista y el escenario de
decisión). ETF: 2 pb y 0.01 USD por acción y lado (verificador A). Se cobran por lado: cada cambio de posición paga
la mitad del coste de ida y vuelta.

**Preregistro.** Las reglas, los datos y los criterios de los 11 ensayos están en el bloque `PREREG` de
`13_indices/h29_h31_ensayos.py` (sha256 `fb33abf6…5152`). Se subió a git (commit `c205519`) y se registró en el log
(commit `6db9667`) **antes** de calcular nada. El script se niega a correr si el bloque cambia. Las pruebas de
robustez (costes ×2, una vela de retraso, volatilidad objetivo) no son ensayos nuevos y van en el mismo registro.

**Estadística.** Una observación por sesión. Media, t, p bilateral, IC95 por bootstrap de sesiones (10 000
remuestras, semilla 20261202), Holm sobre cada familia (8 ensayos en H29, 3 en H31), Wilson para proporciones.
Placebo de H29: **permutación de días** (2 000): la trayectoria de posiciones de un día al azar se aplica a los precios
de otro día. Conserva el perfil horario y de largos/cortos y rompe el vínculo con la información del día.

## 2. H29: las tres estrategias intradía de índices más citadas

### 2.1 Qué dicen las fuentes

- **Gao, Han, Li y Zhou (2018), JFE 129(2):394-414.** El retorno de la primera media hora, medido desde el cierre del
  día anterior, predice el de la última media hora en SPY 1993-2013 (R² 1.6 %). El timing con su signo da 6.67 % al
  año con desviación 6.19 % [EVIDENCIA, resumen vía buscador]. Que el timing sea largo y corto, y los precios exactos
  de entrada y salida: [VERIFICAR, texto completo no leído; www3.nd.edu y sciencedirect no están permitidos]. Baltussen
  et al. (2021, JFE 142) lo ven en 1974-2020 [EVIDENCIA vía buscador]. Una réplica de blog lo ve en SPY 2000-2012 y
  plano en 2013-2019 [EVIDENCIA secundaria: temperancecapital.substack.com].
- **Zarattini, Aziz y Barbon (2024-2025), "Beat the Market", SSRN 4824172.** SPY 1 min de 2007-05 a 2024-04: 19.6 %
  anual neto y Sharpe 1.33 [EVIDENCIA, resumen vía buscador]. Las reglas se tomaron de la réplica independiente de
  Paz Serpa (2026) [EVIDENCIA secundaria: github.com/PazSheimy/spy-intraday-momentum-oos@32fd5a3, `paper/*.tex`
  sha256 `6e7e1a77…3f82`]. Esa réplica es la fuente del "Sharpe 0.39 fuera de muestra" que el catálogo marcaba como
  [VERIFICAR]: 1.34 en 2015-2024 y 0.39 en 2024-05 a 2026-03 (media diaria con t 0.54).
- **Zarattini y Aziz (2023), "VWAP: The Holy Grail for Day Trading Systems", SSRN 4631351.** QQQ en velas de 1 min,
  2018-01-02 a 2023-09-28: largo mientras la vela cierra por encima del VWAP y corto mientras cierra por debajo, todo
  cerrado al final del día; 671 % neto de comisiones [EVIDENCIA, resumen vía buscador]. Sharpe 2.1 y drawdown 9.4 %:
  [VERIFICAR, fuente secundaria]. Réplicas públicas en QuantConnect dan cifras mucho peores [EVIDENCIA secundaria].
  Los autores venden formación [EVIDENCIA secundaria].

### 2.2 Reglas probadas (resumen del `PREREG`)

| Ensayo | Regla |
|---|---|
| **Gao** | r1 = precio de las 10:00 / cierre de ayer − 1. Si r1 > 0, largo de 15:30 a 16:00; si r1 < 0, corto |
| **Noise area** | Cada 30 min desde las 10:00 se compara el precio con una banda alrededor de la apertura. Ancho = media de 14 días del movimiento absoluto desde la apertura a esa hora. Largo si está por encima de la banda y del VWAP; corto si está por debajo de los dos; si no, plano. Plano al cierre. En US100, TWAP en lugar de VWAP |
| **Tendencia con VWAP** | Velas de 1 min desde las 09:31: largo si la vela cerró por encima del VWAP, corto si por debajo. Plano a las 15:59 |

Todas ejecutan en la apertura de la vela siguiente a la señal, sin apalancamiento (posición ±1) y sin medias jornadas.

### 2.3 Resultados [CÁLCULO, `results/h29_h31_resultados.md` y `h29_complementos.json`]

pb por sesión (0 los días sin posición); IC95 por bootstrap de sesiones; p de Holm sobre los 8 ensayos.

| Ensayo | n | Bruto | p Holm | Placebo p | Neto 0.64 pb | Neto 1.6 pb | Equilibrio | Subperiodos (bruto) |
|---|---|---|---|---|---|---|---|---|
| Gao SPY 2001-26 | 6 236 | +1.20 [+0.33; +2.08] | 0.034 | 0.005 | +0.56 [−0.31; +1.44] | −0.40 [−1.27; +0.48] | 1.2 pb | +2.99 / +0.52 / −0.27 |
| Gao QQQ 2024-26 | 495 | +0.32 [−2.08; +2.73] | 1.0 | 0.42 | −0.32 [−2.72; +2.09] | −1.28 [−3.68; +1.13] | 0.3 pb | (por año) +1.3 / −1.4 / +2.4 |
| Gao US100 2013-23 | 2 462 | +0.08 [−1.27; +1.47] | 1.0 | 0.45 | −0.56 [−1.91; +0.83] | −1.52 [−2.87; −0.13] | 0.1 pb | +0.50 / +0.58 / −0.70 |
| **Noise SPY 2001-26** | 6 160 | **+3.63 [+2.46; +4.80]** | <0.001 | 0.0005 | **+3.03 [+1.86; +4.20]** | +2.13 [+0.96; +3.30] | 3.9 pb | +5.40 / +2.32 / +3.29 |
| Noise QQQ 2024-26 | 482 | +4.06 [−0.66; +9.61] | 0.50 | 0.032 | +3.53 [−1.20; +9.09] | +2.75 [−1.98; +8.31] | 5.0 pb | (por año) +5.4 / +3.8 / +3.8 |
| **Noise US100 2014-23** | 2 306 | **+4.50 [+2.39; +6.57]** | <0.001 | 0.0005 | **+3.94 [+1.83; +6.02]** | +3.11 [+0.99; +5.18] | 5.2 pb | +1.45 / +5.83 / +5.55 |
| VWAP QQQ 2024-26 | 496 | +4.26 [−5.15; +13.12] | 1.0 | 0.17 | −6.12 [−15.84; +3.14] | −21.69 [−31.95; −11.80] | 0.26 pb | (por año) +11.8 / +3.3 / +1.5 |
| VWAP SPY 2001-26 | 6 189 | +5.38 [+3.15; +7.62] | <0.001 | 0.0005 | −6.37 [−8.70; −4.01] | −23.99 [−26.49; −21.46] | 0.29 pb | +9.60 / +1.80 / +5.22 |

Subperiodos: SPY 2001-09 / 2010-19 / 2020-26; US100 2013-16 / 2017-19 / 2020-23. Equilibrio = coste de ida y vuelta
con el que el neto medio se queda en 0.

**Gao.**
- En SPY, la señal es real en 2001-2013: +2.55 pb [+1.25; +3.89] (n 3 210), dentro de la muestra del paper. En
  2014-2026 desaparece: −0.23 pb [−1.30; +0.85] (n 3 026) [CÁLCULO].
- La pendiente de la última media hora sobre r1 es 0.048 [0.017; 0.078], con R² del 1.0 % (el paper da 1.6 %)
  [CÁLCULO].
- No se replica en QQQ ni en el CFD. El coste de equilibrio en SPY (1.2 pb) es del orden del coste del CFD con spread
  de apertura (1.6 pb).
- **Veredicto: 🗑️.** En el periodo y los instrumentos que importan (después de 2013; QQQ y US100) no se distingue de 0
  ni del placebo. Que pase Holm en la muestra completa se debe a 2001-2009 [CÁLCULO; OPINIÓN].

**Noise area.**
- **Señal.** En SPY cumple todo el criterio preregistrado: bruto con IC95 > 0, Holm < 0.001, placebo 0.0005 (ninguna de
  las 2 000 permutaciones llega) y mismo signo en los 3 subperiodos, todos con IC95 > 0 [CÁLCULO].
- **Fuera de la muestra del paper.**
  - Antes (2001-01 a 2007-04): +2.90 pb [+0.57; +5.34] (n 1 463). Es una prueba hacia atrás que el paper no vio.
  - Dentro (2007-05 a 2024-04): +4.23 pb [+2.77; +5.71].
  - Después (2024-05 a 2026-04): +0.56 pb [−2.71; +3.99] (n 480). Coincide con la réplica de Paz Serpa (Sharpe 0.39).
    Por año: 2024 +2.2, 2025 +0.8 y 2026 (hasta abril) −1.7 pb [CÁLCULO].
- **Réplicas.**
  - US100 2014-2023 (con TWAP): positivo los 10 años; +4.72 pb [+2.56; +6.90] sin días de FOMC.
  - QQQ 2024-2026: +4.1 pb con el mismo signo los tres años, pero no significativo con 482 sesiones [CÁLCULO].
- **Robustez** (no son ensayos).
  - Una vela de retraso: SPY +2.35 pb neto con 0.64 pb [+1.16; +3.54]; US100 +3.53 [+1.58; +5.45].
  - Costes ×2 del CFD (1.28 pb): SPY +2.43 [+1.26; +3.60].
  - Con el coste de ETF ×2 (4 pb), SPY se queda en −0.12 [−1.30; +1.06] [CÁLCULO].
- **Sizing del paper** (volatilidad objetivo del 2 % diario, tope 4x; apalancamiento medio 2.5x en SPY): Sharpe anual
  bruto 1.30 [0.92; 1.65] en SPY 2001-2026, frente a 1.33 en el paper. Neto con 0.64 pb: 1.03 [0.65; 1.39]. Ese tope
  de 4x supera el límite de 3x de la constitución: es solo para comparar con el paper [CÁLCULO].
- **Forma del resultado.**
  - Gana con largos y con cortos (SPY +2.09 y +1.54 pb).
  - Opera el 63 % de los días y acierta el 43 %.
  - Depende de la cola: el 5 % de las mejores sesiones aporta el 199 % del bruto en SPY y el 171 % en US100. Sin ellas
    la media es −3.8 pb. Sin su mejor año (2008 en SPY, 2018 en US100) sigue positiva: +2.95 y +3.34 pb [CÁLCULO].
- **Relación con C11** (US100, mismas sesiones). Las dos son "tendencia intradía".
  - Correlación de Spearman de su resultado diario: 0.32 [0.25; 0.38].
  - En los días de C11 la noise area gana +6.2 pb [+3.3; +9.2]; en los demás, +2.8 [−0.1; +5.7].
  - Si se combinan, cuentan en parte como la misma apuesta para P7 (presupuesto conjunto de la apertura) [CÁLCULO;
    OPINIÓN].
- **DSR ilustrativo** (dentro de muestra, con N = 242; no es el gate, que pide Sharpe fuera de muestra). Depende de la
  varianza V de los Sharpe de la búsqueda:
  - SPY bruto: 0.19 con la V de los 8 ensayos de H29 y 0.9997 con la V nula (1/T); neto con 0.64 pb, 0.03 y 0.99;
  - US100 bruto: 0.50 y 0.92.
  - Con la V empírica no pasa el listón de 0.95 [CÁLCULO].
- **Veredicto: ✅ pendiente de reproducción independiente; ⚠️ hasta entonces.** Cumple todos los criterios del §1.3
  salvo uno: que la reproduzca un verificador independiente. Cuatro salvedades:
  - el periodo posterior al paper es débil en SPY;
  - en US100 se probó con TWAP;
  - depende de pocas sesiones muy buenas;
  - decide a las 10:00, cuando salen datos sin calendario automatizable (F6, 🔒).
  [OPINIÓN]

**Tendencia con VWAP.**
- **Señal bruta.** En SPY la hay: +5.38 pb, placebo 0.0005. Pero cambia de lado 17.4 veces al día en SPY y 15.2 en
  QQQ, unas 33-37 mitades de ida y vuelta [CÁLCULO].
- **Coste.** Su coste de equilibrio es de 0.26-0.29 pb por ida y vuelta, menos que el coste más optimista del CFD
  (0.35 pb). Con un minuto de retraso el bruto de SPY cae a la mitad (+2.81 pb) [CÁLCULO].
- **Fuera de muestra.** En QQQ 2024-2026, todo posterior al paper, el bruto no se distingue de 0 [CÁLCULO].
- **Veredicto: 🗑️.** Es el caso típico del catálogo (§1.4): un edge del tamaño del coste. En US100 no se puede probar,
  porque el CFD no tiene volumen ni velas de 1 minuto. No se calculó ni se registró [CÁLCULO; OPINIÓN].

## 3. H31: pivotes, Camarilla y bandas de VWAP, re-probados

**Diseño.** Igual que el máximo/mínimo del día previo del verificador A (función `level_test` de
`verify_open_setups.py`):
- se hace fade (operar a la contra) del primer toque del nivel desde las 09:35;
- el resultado se mide a 30 minutos, en ATR;
- se compara con 300 juegos de niveles placebo, desplazados entre 0.1 y 0.5 ATR con signo al azar.

**Niveles.**
- Pivotes: el más cercano por encima de la apertura entre P, R1 y R2, y por debajo entre P, S1 y S2.
- Camarilla: H3/L3, los niveles "de fade".
- Bandas: VWAP ± 2 desviaciones típicas, calculadas hasta el minuto anterior; desde las 10:00 y entrando desde dentro
  de la banda.

SPY 2001-2026 [CÁLCULO, `results/h29_h31_resultados.md`]:

| Nivel | Eventos (sesiones) | Fade medio a 30 min (ATR) | Reversión | Placebo p | p Holm (3) |
|---|---|---|---|---|---|
| Pivotes clásicos | 6 936 (5 416) | −0.0012 [−0.0064; +0.0041] | 50.4 % [49.2; 51.5] | 0.95 | 1.0 |
| Camarilla H3/L3 | 4 478 (3 675) | +0.0071 [+0.0009; +0.0135] | 53.3 % [51.8; 54.7] | 0.08 | 0.25 |
| Bandas de VWAP ±2σ | 9 539 (6 271) | +0.0008 [−0.0028; +0.0044] | 50.5 % [49.5; 51.5] | 0.99 | 1.0 |

- **Ninguno se distingue de niveles al azar.** Camarilla es el único con IC95 > 0, pero no supera al placebo: los
  niveles placebo también "rebotan" algo [CÁLCULO].
- Su tamaño, 0.0071 ATR, son ≈0.8 pb a 30 min con un ATR mediano de 115 pb. Es del orden del coste del CFD (0.64-1.6 pb)
  antes de cualquier stop [CÁLCULO].
- **Veredicto: los tres siguen en 🗑️, ahora medidos.** La línea de §4.7 puede decir "re-probados" en lugar de "sin
  evidencia; la prueba original se perdió" [OPINIÓN].
- Bollinger y RSI en 1 min, también citados en H31, quedan para el agente basura-minorista.

## 4. H27 y H28 en renta variable: días de calendario, IPC y NFP

**Diseño** (descriptivo, sin reglas ni ensayos; `13_indices/h27_h28_calendario.py`, subido antes de correrlo):
- **Tipos de día.**
  - Las reglas reproducen `config/calendars/` sin diferencias de 2020 a 2023: opex, cuádruple, fin de mes y vísperas
    (1 006 días) [CÁLCULO].
  - Los días de FOMC se excluyen de todo. La base son los días completos sin ningún tipo de día.
- **Métricas.**
  - Rango RTH / ATR (RTH = sesión regular, de 09:30 a 16:00).
  - |gap| / ATR y porcentaje de días con gap.
  - Rango de 09:30-09:45 / ATR, y rango de la vela de las 08:30.
  - ORB-15 de C11 con gap, en R.
- **Ampliación del CFD antes de 2020-09** [VERIFICAR]. Una fecha cuenta solo si el CFD muestra un pico a las 08:30
  (vela de las 08:30 ≥ 3 veces la mediana de 06:00-08:15).
  - NFP: lo pasan 69 de 84 meses.
  - IPC: solo 16 de 72 fechas. Antes de 2020 el IPC casi no movía el mercado [CÁLCULO]. Por eso se añadió una
    sensibilidad con las 98 fechas de IPC sin el filtro (posterior a ver el dato; se marca como tal).

**Resultados.** Ratio = media en el tipo de día / media en la base, con IC95 [CÁLCULO, `results/h27_h28_calendario.md`].

| Tipo de día | Instrumento (sesiones) | Rango RTH | \|gap\| | Días con gap | Vela de las 08:30 | ORB-15 con gap: diferencia con la base (R) |
|---|---|---|---|---|---|---|
| Opex | US100 2013-23 (120) | 0.91 [0.84; 0.99] | 0.92 [0.78; 1.06] | 49 % vs 49 % | — | −0.04 [−0.40; +0.36] (n 58) |
| Opex | QQQ (24) | 1.04 [0.83; 1.27] | 1.23 [0.88; 1.62] | 62 % vs 51 % | — | +0.29 [−0.32; +0.93] (n 15) |
| Cuádruple hechicería | US100 (40) | 0.96 [0.85; 1.07] | 0.76 [0.58; 0.95] | 41 % vs 49 % | — | −0.01 [−0.74; +0.80] (n 16) |
| Fin de mes | US100 (114) | 0.93 [0.86; 1.01] | 0.89 [0.74; 1.05] | 43 % vs 49 % | — | −0.23 [−0.60; +0.19] (n 48) |
| Inicio de mes | US100 (112) | 1.11 [1.01; 1.21] | 1.11 [0.93; 1.31] | 57 % vs 49 % | — | +0.14 [−0.29; +0.58] (n 64) |
| Cambio de mes | QQQ (46) | 1.19 [1.06; 1.34] | 1.26 [0.97; 1.60] | 64 % vs 51 % | — | −0.01 [−0.47; +0.47] (n 28) |
| Víspera de festivo | US100 (81) | 0.83 [0.74; 0.94] | 0.78 [0.65; 0.94] | 42 % vs 49 % | — | −0.29 [−0.65; +0.09] (n 34) |
| **IPC** | US100 2013-23 (48) | 1.03 [0.91; 1.16] | 1.55 [1.21; 1.93] | 75 % vs 49 % | ×5.3 [4.2; 6.5] | −0.14 [−0.63; +0.47] (n 36) |
| IPC | US100 2020-09 a 2023 (36) | 1.14 [1.01; 1.29] | 1.77 [1.35; 2.25] | 83 % vs 49 % | ×5.6 [4.4; 7.0] | +0.01 [−0.59; +0.73] (n 30) |
| IPC sin filtro de pico | US100 2013-23 (98) | 1.00 [0.92; 1.10] | 1.17 [0.97; 1.39] | 58 % vs 49 % | ×3.2 [2.5; 4.0] | −0.15 [−0.55; +0.32] (n 56) |
| IPC | QQQ (23) | 0.92 [0.78; 1.07] | 1.27 [0.93; 1.65] | 68 % vs 51 % | ×4.2 [3.3; 5.4] | −0.16 [−0.67; +0.40] (n 15) |
| **NFP** | US100 2013-23 (104) | 1.07 [0.98; 1.18] | 1.10 [0.96; 1.25] | 61 % vs 49 % | ×4.1 [3.6; 4.6] | −0.10 [−0.47; +0.29] (n 63) |
| NFP | QQQ (21) | 1.34 [1.03; 1.70] | 1.49 [1.03; 2.01] | 65 % vs 51 % | ×3.1 [2.4; 3.8] | +0.35 [−0.52; +1.37] (n 13) |

**Lectura de H27.**
- Ningún tipo de día de calendario cambia el ORB-15 con gap de forma detectable. Todas las diferencias tienen IC95 que
  incluyen el 0 [CÁLCULO].
- Ojo: los IC son anchos (±0.4-0.8 R), así que tampoco se descarta un efecto de ese tamaño [OPINIÓN].
- En rango, las vísperas de festivo y el opex son algo más tranquilos y el inicio de mes algo más movido. La
  cuádruple hechicería tiene gaps más pequeños [CÁLCULO].
- Nada de esto pide una regla. Quedan como tipos de día ⚠️ descriptivos, medidos y sin uso [OPINIÓN].
- Multiplicidad: 24 cortes × 7 métricas, que no son ensayos (README §7) [CÁLCULO].

**Lectura de H28: ¿vetar el IPC y el NFP en US100?**
- **Qué pasa esos días** [CÁLCULO].
  - El dato sale a las 08:30, una hora antes de la apertura. La vela de las 08:30 del CFD es 4-6 veces la normal.
  - El gap es mayor (×1.1-1.8) y más frecuente: en US100, el 75-83 % de los días de IPC pasa el filtro de gap, frente
    al 49 %.
  - Después de la apertura, el rango del día apenas cambia en IPC (×0.92-1.14) y sube algo más en NFP (×1.07-1.34). El
    rango de 09:30-09:45 va de ×1.0 a ×1.3. Como el stop de C11 está en ese rango, R ya lo normaliza.
- **Lo que no se ve.** El ORB-15 con gap no empeora de forma detectable en días de IPC ni de NFP [CÁLCULO]. La muestra
  es pequeña (15-63 operaciones por celda): un daño de −0.5 R no se puede descartar [OPINIÓN].
- **La asimetría con Binance** [OPINIÓN, apoyada en las cifras].
  - No está en la hora. En los dos mercados el dato sale antes de las entradas: C11 entra a las 09:45, y C13 y C4b a
    las 10:30 y a las 09:45.
  - Está en lo que usa cada setup.
    - El edge de C11 es condicional al gap. El IPC y el NFP fabrican justo ese tipo de gap: en torno al 8 % de las
      operaciones de C11 caen en días de IPC.
    - En cripto no hay subasta de apertura ni gap, y el filtro de gap funciona al revés (catálogo, D2).
    - Además, el veto F5 de cripto es de prudencia: M1 da −23/−43 pb en IPC (t −0.9/−1.4) y la vela del dato es ×2.89.
  - En US100, C11 no tiene posición abierta a las 08:30.
- **Propuesta** [OPINIÓN].
  - No vetar el IPC ni el NFP en el playbook de US100 (es lo que hace hoy).
  - Preregistrarlos como **subgrupo vigilado**: su resultado se publica aparte en la demo y en los datos nuevos.
  - Vetarlos sin pruebas de daño quitaría ~8-10 operaciones de C11 al año sin motivo y bajaría la potencia.
  - Si un test preregistrado con datos nuevos muestra daño, se añade el veto.
  - U5 pasa de "no medido" a ⚠️ medido, sin veto y vigilado.

## 5. H32 en renta variable: IC95 de E1, D2 y U1-U3

Se reconstruyeron las operaciones con el código del verificador A sin cambios. Las 79 cifras coinciden con su JSON (0
discrepancias). IC95 por bootstrap de sesiones; proporciones con Wilson. Tabla completa:
`13_indices/results/h32_ic_renta_variable.md` [CÁLCULO].

**Tabla de versiones de E1**:

| Versión | Bruto (R) | Neto 0.64 pb | Neto 1.6 pb | Stop mediano (pb) | Coste de equilibrio (pb) |
|---|---|---|---|---|---|
| E1-15R (C11), CFD 2013-23, n 1 234 | +0.153 [+0.065; +0.243] | +0.136 [+0.048; +0.226] | +0.111 [+0.023; +0.201] | 43.7 [42.6; 44.8] | 5.8 [2.5; 9.3] |
| E1-5R (C2), SPY 2001-26, n 3 045 | +0.127 [+0.044; +0.211] | +0.088 [+0.005; +0.172] | +0.030 [−0.053; +0.115] | 18.3 [17.9; 18.8] | 2.1 [0.7; 3.5] |
| E1-5D (C12), SPY 2001-26, n 2 987 | +0.191 [+0.085; +0.303] | +0.131 [+0.025; +0.243] | +0.041 [−0.065; +0.153] | 13.5 [13.2; 13.8] | 2.0 [0.9; 3.2] |
| E1-5D en el CFD (ORB-15 DIR), n 1 234 | +0.115 [+0.008; +0.227] | — | — | — | — |

**D2 (gap).** Subperiodos con gap, en R:

| Serie | 1.er subperiodo | 2.º | 3.º | Sin gap |
|---|---|---|---|---|
| SPY ORB-5 ruptura | +0.107 [−0.051; +0.271] | +0.092 [−0.025; +0.211] | +0.202 [+0.046; +0.361] | −0.103 [−0.176; −0.026] |
| SPY ORB-5 dirección | +0.204 [−0.009; +0.429] | +0.193 [+0.040; +0.351] | +0.175 [−0.013; +0.374] | −0.055 [−0.153; +0.043] |
| CFD ORB-15 ruptura | +0.166 [+0.005; +0.335] | +0.174 [+0.011; +0.343] | +0.125 [−0.012; +0.266] | −0.024 [−0.103; +0.059] |
| CFD ORB-15 dirección | +0.212 [−0.004; +0.440] | +0.082 [−0.107; +0.280] | +0.069 [−0.094; +0.236] | −0.026 [−0.131; +0.086] |
| QQQ ORB-5 ruptura / dirección (con gap) | +0.114 [−0.098; +0.333] / +0.143 [−0.111; +0.407] | | | +0.039 [−0.213; +0.313] / +0.314 [−0.144; +0.845] |

**U1-U3.**

| Cifra | Valor e IC95 |
|---|---|
| Sesiones con gap | SPY 48.7 % [47.5; 50.0]; QQQ 52.9 % [48.4; 57.3]; CFD 49.8 % [47.9; 51.8] |
| Inside day (frecuencia) | SPY 10.7 % [10.0; 11.5]; CFD 10.3 % [9.2; 11.6] |
| Inside day, ORB-5 de ruptura en SPY | +0.252 R [+0.064; +0.444] (n 669); sin gap +0.069 [−0.207; +0.374] (n 290) |
| Inside day sin gap en el CFD (ruptura) | −0.029 R [−0.258; +0.208] (n 120) |
| Open drive SPY | +0.178 R [+0.093; +0.265] (n 1 018); 2020-26 +0.046 [−0.103; +0.199]; sin gap ni inside +0.104 [−0.026; +0.242] |
| Open drive (frecuencia) | SPY 16.1 % [15.2; 17.0]; QQQ 25.5 % [21.8; 29.6] |

Lo que añaden los IC95 [CÁLCULO; OPINIÓN]:
- Con el spread de apertura (1.6 pb), C2 y C12 tienen un neto que incluye el 0. Es la misma conclusión de antes, ahora
  con intervalo.
- El coste de equilibrio de C11 tiene un IC95 de 2.5 a 9.3 pb. La frase "aguanta hasta ≈5.8 pb" debería decir "≈5.8
  pb (IC95 2.5-9.3)".
- En dos de los tres subperiodos de SPY (ruptura con gap) el IC95 incluye el 0. "Mismo signo en los subperiodos" no
  es lo mismo que "significativo en cada subperiodo".

## 6. Cambios propuestos al catálogo (para quien lo edite)

Este agente no edita el catálogo. Propuestas [OPINIÓN, con las cifras de arriba]:

| Pieza | Hoy en el catálogo | Propuesta |
|---|---|---|
| Noise area de índices (nueva ficha, p. ej. E11) | Solo en §1.4, como réplica [VERIFICAR] | Ficha nueva: **✅ pendiente de reproducción independiente; ⚠️ hasta entonces**. En US100, TWAP (o el `tick_volume` del broker) en lugar del VWAP. Decide cada 30 min desde las 10:00, plano al cierre. Correlación 0.32 con C11: P7 las cuenta juntas. Neto +3.9 pb/sesión en el CFD; equilibrio 5.2 pb |
| Momentum de la última media hora (Gao) en índices | Solo en §1.4 y como 🗑️ en cripto | **🗑️** también en índices: ≈0 desde 2014 en SPY, QQQ y US100 |
| Tendencia con VWAP (QQQ) | No aparece | **🗑️**: equilibrio 0.26-0.29 pb con 15-17 giros al día |
| §1.4, punto 4 | "noise area con Sharpe 0.39 fuera de muestra; Gao ausente en 2015-26 [VERIFICAR]" | Fuente encontrada: Paz Serpa (2026) [EVIDENCIA secundaria]. Confirmado con datos propios: noise area +0.56 pb [−2.71; +3.99] y Gao −0.23 pb [−1.30; +0.85] después del paper |
| Pivotes, Camarilla, bandas de VWAP (§4.7 y Mesa) | 🗑️ "sin evidencia; la prueba original se perdió" | **🗑️ medido**: placebo p 0.95 / 0.08 / 0.99 en SPY 2001-26 |
| U5 IPC o empleo en US100 | ⚠️, efecto en el ORB sin medir | **⚠️ medido, sin veto y vigilado**: gap ×1.2-1.8 y más frecuente; ORB-15 con gap sin cambio detectable |
| Tipos de día de calendario (H27) | No evaluados | Fila nueva en §2.3: opex, cuádruple, cambio de mes y víspera, **⚠️ descriptivos sin uso** |
| Tablas E1, D2 y U1-U3 | Solo con t | Añadir los IC95 de §5 |

## 7. Límites y lo que no se pudo hacer

- **Papers.** No se leyó ningún texto completo: los dominios de los papers no están permitidos. Las reglas de la noise
  area salen de una réplica independiente, y las de Gao y VWAP, de resúmenes. Lo no confirmado lleva [VERIFICAR] en el
  `PREREG`. Si el original de Gao no fuera largo/corto, el ensayo probaría una variante.
- **Datos de US100.** El CFD acaba en 2023-09, el archivo parece truncado (200 000 filas) y le faltan dos velas de la
  tarde de 2013-10 a 2014-04. El CFD no es el índice. El dato correcto para operar es el del broker de MT5, que habrá
  que exportar y bloquear como muestra intacta (`HOLDOUT_LOCK.md`).
- **Tendencia con VWAP en US100.** No se probó: el CFD no tiene volumen ni velas de 1 minuto.
- **Dividendos.** No se ajustó el cierre previo por dividendos en la noise area (el paper sí lo hace). Afecta a ~4 días
  al año en SPY [OPINIÓN].
- **Calendarios antiguos.** bls.gov dio 403 (un intento con Chromium). Por eso las fechas de IPC de 2013-2020 salen del
  buscador [VERIFICAR] y faltan 11 meses. El NFP de 2013-2020 sale por regla, con el pico de las 08:30 como
  comprobación [VERIFICAR].
- **Muestra de QQQ.** Solo hay 2 años: QQQ casi nunca puede confirmar ni refutar nada por sí solo.
- **El gate.** Nada de esto es el gate de la constitución. La noise area necesitaría su propio preregistro como
  combinación, walk-forward fuera de muestra, DSR con el N del log y demo. Su DSR ilustrativo dentro de muestra no
  pasa con la V empírica.

## 8. Ensayos registrados

`data/trials/daytrade/indices_intradia.jsonl` (un solo escritor: indices-intradia; cadena de hash verificada). Familias y
cuotas fijadas en `13_indices/common13.py` antes de registrar: GAO_MIM 3, NOISE_AREA 3, VWAP_TREND 2, NIVELES_H31 3
(total 11, sin reserva).

| id | Ensayo | Métrica primaria (IC95) | p Holm |
|---|---|---|---|
| GAO_MIM-01 | Gao, SPY | +1.20 pb [+0.33; +2.08] | 0.034 |
| GAO_MIM-02 | Gao, QQQ | +0.32 pb [−2.08; +2.73] | 1.0 |
| GAO_MIM-03 | Gao, US100 | +0.08 pb [−1.27; +1.47] | 1.0 |
| NOISE_AREA-01 | Noise area, SPY | +3.63 pb [+2.46; +4.80] | <0.001 |
| NOISE_AREA-02 | Noise area, QQQ | +4.06 pb [−0.66; +9.61] | 0.50 |
| NOISE_AREA-03 | Noise area, US100 (TWAP) | +4.50 pb [+2.39; +6.57] | <0.001 |
| VWAP_TREND-01 | Tendencia con VWAP, QQQ | +4.26 pb [−5.15; +13.12] | 1.0 |
| VWAP_TREND-02 | Tendencia con VWAP, SPY | +5.38 pb [+3.15; +7.62] | <0.001 |
| NIVELES_H31-01 | Pivotes, SPY | −0.0012 ATR [−0.0064; +0.0041] | 1.0 |
| NIVELES_H31-02 | Camarilla, SPY | +0.0071 ATR [+0.0009; +0.0135] | 0.25 |
| NIVELES_H31-03 | Bandas de VWAP, SPY | +0.0008 ATR [−0.0028; +0.0044] | 1.0 |

N de day trading con estos 11 = 242 (277 con la cota alta de la investigación perdida) [CÁLCULO,
`11_cripto_pendientes/trials_daytrade.py`].

## 9. Reproducción

```bash
python3 -m pytest -q docs/daytrade/research/13_indices/test_mecanica13.py         # mecánica con datos de prueba
python3 -I docs/daytrade/research/13_indices/h29_h31_ensayos.py prereg            # bloque PREREG y su sha256
python3 -I docs/daytrade/research/13_indices/h29_h31_ensayos.py run               # H29 y H31 (exige el registro)
python3 -I docs/daytrade/research/13_indices/h29_complementos.py                  # equilibrio, colas, C11, DSR
python3 -I docs/daytrade/research/13_indices/h27_h28_calendario.py                # H27 y H28
python3 -I docs/daytrade/research/13_indices/h32_ic_renta_variable.py             # H32
```

Requisitos: Python 3.13, pandas 3, numpy, `exchange_calendars==4.11.1` y los datos de §1 con su sha256.

## Fuentes

- Gao, Han, Li y Zhou (2018): https://www.sciencedirect.com/science/article/abs/pii/S0304405X18301351 y
  https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2440866 (vía buscador).
- Zarattini, Aziz y Barbon: https://ideas.repec.org/p/chf/rpseri/rp2497.html y
  https://www.sfi.ch/de/publications/n-24-97-beat-the-market-an-effective-intraday-momentum-strategy-for-s-p500-etf-spy
  (vía buscador).
- Réplica de Paz Serpa (2026): https://github.com/PazSheimy/spy-intraday-momentum-oos (commit `32fd5a3`; leída como
  datos).
- Zarattini y Aziz (2023): https://papers.ssrn.com/abstract=4631351 y
  https://concretumgroup.com/volume-weighted-average-price-vwap-the-holy-grail-for-day-trading-systems/ (vía buscador);
  foro de QuantConnect: https://www.quantconnect.com/forum/discussion/16706/ (vía buscador).
- Réplica de blog de Gao: https://temperancecapital.substack.com/p/market-intraday-momentum-replicates (vía buscador).
- FOMC 2013-2020: https://www.federalreserve.gov/monetarypolicy/fomchistorical2013.htm (y 2014-2020), leídas el
  2026-12-02.
- IPC 2013-2020: archivo de bls.gov (`https://www.bls.gov/news.release/archives/cpi_MMDDYYYY.htm`), vía buscador
  [VERIFICAR]; lista completa en `13_indices/results/calendario_extendido_2013_2020.csv`.
