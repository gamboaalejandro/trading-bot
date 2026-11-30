# 09 — Day trading en Binance: qué efectos intradía de cripto sobreviven

Fecha: 2026-11-30. Rama `feature/catalogo-estrategias`. Datos: perpetuos USDT-M de Binance en velas de 15m
(BTC y ETH, con SOL como control), de 2020-09 a 2026-09. Scripts en `docs/daytrade/research/09_cripto/`. Las
salidas están en `09_cripto/results/`.

Etiquetas:
- **[EVIDENCIA]**: dato con fuente publicada. Las fuentes se leyeron a través de resúmenes del buscador; desde el
  contenedor no se puede abrir arxiv, bls.gov ni binance.com.
- **[CÁLCULO]**: cálculo propio reproducible con los scripts de `09_cripto/`.
- **[OPINIÓN]**: juicio propio.
- **[VERIFICAR]**: falta confirmarlo.

Unidades:
- **R**: múltiplo del riesgo inicial (distancia de la entrada al stop).
- **pb**: puntos básicos sobre el nocional.
- **IC95**: intervalo bootstrap del 95 %.

Costes de ida y vuelta (más detalle en la §3):
- **maker 4 pb**: 0.02 % por lado.
- **mixto 9 pb**: entrada maker y salida taker.
- **taker 14 pb**: 0.05 % por lado más 2 pb de slippage por lado (PLAN §5.4, tramo A).

---

## 0. Resumen ejecutivo

**¿Conviene el day trading en Binance?** Como motor principal, **no**, y menos con órdenes a mercado. Hay **una única
familia** con un edge bruto real y robusto: **la apertura de Nueva York en BTC y ETH**. Pero ese edge es del mismo
tamaño que el coste. Solo tendría sentido como satélite pequeño, en futuros (nunca en spot), ejecutado con órdenes
límite y validado antes en Binance Demo Trading.

**1. El efecto existe y es robusto [CÁLCULO].**
- La vela de 15m de las 09:30 ET (13:30 UTC en horario de verano de EE. UU. y 14:30 UTC en horario estándar) y la primera
  hora de la sesión de EE. UU. predicen el resto de la sesión.
  - ORB-DIR en BTC: **+0.300 R bruto [+0.146; +0.461]** (n 1 509).
  - ORB-DIR en ETH: **+0.357 R [+0.172; +0.534]**.
  - Momentum de la primera hora (M1) en ETH: **+21.8 pb [+10.6; +33.0]**.
- Supera todos los controles:
  - Holm sobre las **78 pruebas** del registro: p 0.004-0.018.
  - Placebo de dirección: p ≤ 0.006.
  - Placebo de hora: la apertura de NY queda en el percentil 93-100 de los 96 inicios posibles.
  - Mismo signo en los tres subperiodos (2020-21, 2022-23 y 2024-26).
- **SOL (control) no lo muestra**: placebo de dirección p 0.65.

**2. El efecto no sobrevive al coste taker.**
- En BTC y ETH el bruto es de +9 a +15 pb por operación, frente a 14 pb de ida y vuelta taker. Con taker el neto
  queda entre −0.10 y +0.04 R, con IC que incluyen el 0.
- Con coste maker (4 pb) sigue siendo positivo: +0.16 a +0.26 R.
- Pero el 62-72 % de las operaciones salen por stop, que siempre es taker. Con coste mixto (9 pb) queda entre
  +0.04 y +0.14 R, y el IC solo excluye el 0 en ORB-BRK de ETH.
- **Se está debilitando**: en 2024-26 el bruto de ORB-DIR en BTC baja a +0.197 R (t 1.8).

**3. Condiciones para que tenga sentido** (todas a la vez) [OPINIÓN, apoyada en lo anterior]:
1. Futuros USDT-M, nunca spot: el spot cuesta 15-20 pb de comisión de ida y vuelta.
2. Entrada con límite post-only, comisiones reales verificadas y descuento BNB o VIP.
3. Solo BTC y ETH.
4. Solo días hábiles de NYSE, solo en la apertura de NY.
5. Veto en días de FOMC e IPC.
6. Riesgo por operación pequeño.
7. Validación previa en demo midiendo la tasa de llenado maker y la selección adversa. La evidencia de Binance indica
   que las órdenes maker que se llenan rinden peor después del llenado.

**4. Basura demostrada.** Pierde o no se distingue del azar:
- El ORB de las 00:00 UTC. Es de las peores horas de inicio del día: percentil 3-10. Neto taker de −0.28 a −0.94 R.
- El filtro "gap ≥ 0.25 ATR" de acciones. En cripto funciona **al revés**: en días con gap el ORB rinde menos que en
  días al azar (p de filtro 0.78-0.98).
- El momentum de media hora de Gao y el de Shen en la sesión UTC.
- Las ventanas de liquidación del funding (00/08/16 UTC). Rinden entre −0.4 y +6.9 pb brutos, por debajo de cualquier
  coste.
- El "hueco del CME siempre se rellena". Se rellena igual que un hueco placebo de mitad de semana. Hacerle fade
  pierde: −0.27 R en BTC, Holm p 0.04.
- La estacionalidad de retornos por hora o por sesión. Ninguna hora sobrevive a Holm, incluido el "dump de las 10 de la
  mañana".
- El efecto lunes.

**5. Sirve como filtro de riesgo, no como señal [CÁLCULO]:**
- La volatilidad se concentra en la apertura de EE. UU.: la hora de las 14 UTC es ×1.23-1.38 la media.
- La vela de 15m del IPC es ×2.9 la normal y la del FOMC ×2.9-3.7.
- El fin de semana tiene un 61-80 % de la volatilidad de entre semana.
- Tras un shock bajista de 15m ≥ 4σ suele haber rebote y tras uno alcista, continuación. Conclusión: no vender en
  pánico tras una caída y no hacer fade a una subida. El rebote como operación solo aparece en SOL, sobre todo en
  2020-21, con sesgo de supervivencia.

**Para el bot multiplataforma** [OPINIÓN]:
- La apertura de NY es **un mismo concepto en los dos mercados**: el núcleo de US100 en MT5 y BTC/ETH en Binance.
  Conviene un único motor de sesión con calendario NYSE y adaptadores por instrumento.
- El coste en R del US100 (0.011-0.020 R) es entre 4 y 27 veces menor que el de BTC (0.085 R maker, 0.30 R taker). Por
  eso el instrumento natural para ese setup es el US100 en demo de MT5. Binance queda como satélite en demo.
- La base en Binance sigue siendo la investigación diaria (TREND) en nivel C, es decir, solo validación de ejecución.
- **Nada de esto pasa el gate de la constitución.** Todo es exploratorio, a nivel de catálogo: hay que preregistrarlo
  antes de pasar a demo.

---

## 1. Qué cambia cuando el mercado no cierra

- **No hay subasta de apertura ni gap nocturno.** La "apertura" en cripto es una convención. Las candidatas naturales
  son:
  - las 00:00 UTC: vela diaria de Binance y liquidación de funding;
  - la apertura de Nueva York, que coincide con la llegada de flujo de ETF, CME y mesas de EE. UU.;
  - las 08:00 y 16:00 UTC: liquidaciones de funding.
- **El "gap" hay que definirlo.** Aquí es el movimiento desde el último cierre de NYSE hasta la apertura de la sesión,
  medido en ATR diario. Equivale a "lo que pasó mientras EE. UU. dormía".
- **El coste es otro orden de magnitud** [EVIDENCIA para comisiones; CÁLCULO para el coste en R]:

  | Mercado | Ida y vuelta | Coste en R del ORB-15 de la apertura de NY (mediana) |
  |---|---|---|
  | CFD US100 (MT5) | 0.35-0.64 pb | 0.011-0.020 R (síntesis anterior) |
  | Binance USDT-M, maker | 4 pb | BTC 0.085 R; ETH 0.071 R |
  | Binance USDT-M, taker + slippage | 14 pb | BTC 0.30 R; ETH 0.25 R; SOL 0.19 R |
  | Binance spot (0.10 % por lado; 0.075 % con BNB) | 15-20 pb más slippage | peor que futuros taker |

- La volatilidad de cripto compensa en parte el coste, pero no lo suficiente:
  - riesgo mediano del ORB-DIR de 15m: BTC 47 pb, ETH 56 pb, SOL 73 pb;
  - riesgo mediano del ORB-BRK: BTC 65 pb, ETH 81 pb, SOL 106 pb.
- **Funding.** Se paga en cada liquidación que se atraviesa con posición abierta: 00/08/16 UTC, aunque algunos
  contratos usan intervalos de 4h o 1h [EVIDENCIA, FAQ de Binance].
  - Afecta poco al intradía. La sesión de NY solo cruza las 16:00 UTC.
  - El impacto medio es como mucho de 0.002 R por operación, en valor absoluto [CÁLCULO].

## 2. Evidencia publicada [EVIDENCIA, salvo que se indique]

| Tema | Qué dice | Calidad |
|---|---|---|
| Volatilidad por hora | Eross, McGroarty, Urquhart y Wolfe (2019), *The intraday dynamics of Bitcoin*, RIBAF 49: la volatilidad realizada es bastante estable, pero tiene picos en la apertura de las tres grandes bolsas; el volumen sube durante el día y cae desde las 16:00 GMT. Dyhrberg et al. (2018): máxima actividad y volatilidad y mínimo spread en horario de EE. UU. Un estudio de BTC/ETH (arXiv 2109.12142) encuentra patrones por día, hora y dentro de la hora. | Revisada por pares, datos anteriores a 2019 |
| Desplazamiento a EE. UU. | Kaiko (marzo de 2024): tras los ETF al contado, la volatilidad se concentra en la apertura de EE. UU. Coinbase (2024): el volumen en horario de EE. UU. crece más rápido. NYDIG (2021): en 2020-21 los mayores retornos se dieron en horas norteamericanas. Un estudio de Kraken 2016-2025 (87 672 horas) sitúa en noviembre de 2021 el único cambio estructural en la volatilidad del horario de EE. UU. | Industria, salvo el de Kraken |
| "Dump de las 10:00" | En 2025 se popularizó la idea de que BTC cae justo tras la apertura de EE. UU. Krüger, con datos de IBIT: −1 % acumulado de 10:00 a 10:15 y +0.9 % de 10:00 a 10:30, sin patrón consistente. Cointelegraph (feb. 2026): no es consistente. CryptoSlate: −3.24 % compuesto en horario bursátil frente a +6.07 % fuera, pero en una ventana corta. | Folklore con ventanas seleccionadas |
| Momentum intradía | Gao, Han, Li y Zhou (JFE 2018): en SPY 1993-2013, la primera media hora predice la última (R² 1.6 %). Shen, Urquhart y Wang (*Financial Review* 2022): en BTC, con sesiones definidas por volumen, la primera media hora predice la última; es más fuerte en sesiones de mucho volumen o volatilidad, significativo dentro y fuera de muestra, y con ganancias económicas sobre todo en caídas. Wen, Bouri, Xu y Zhao (NAJEF 2022) estudian momentum frente a reversión, pero no se pudo leer su resultado [VERIFICAR]. MDPI JRFM 2024: en datos horarios, BTC muestra reversión condicional y ETH deriva nocturna con reversión diurna [VERIFICAR]. | Revisada por pares, sin costes realistas |
| Día de la semana | Caporale y Plastun (2019): solo BTC tiene un efecto lunes (más retorno), y los beneficios de operarlo no difieren de los aleatorios. Yaya y Ogbonna (MPRA): sin efecto en retornos, posible efecto lunes y viernes en volatilidad. Aharon y Qadan (FRL 2019): solo la referencia [VERIFICAR]. | Débil y antiguo |
| Hueco del CME | No hay ningún estudio riguroso. El "≈95 % de los huecos se cierran" de TradingView no tiene fuente. CryptoSlate y Blockworks: se rellenan a menudo pero sin plazo, y hay contraejemplos. | Anecdótico |
| Efecto cuarto de hora | arXiv 2607.09426 (2026), sobre 6 perpetuos de Binance 2021-2024: picos de volumen y precio en los minutos 0/15/30/45, durante los primeros 10 s, ligados a algoritmos. El retorno es predecible, pero ≈0.51 pb bruto por operación, muy por debajo de la comisión. El efecto se mantiene al quitar las ventanas de funding. | Preprint |
| Ventanas de funding | La FAQ de Binance sitúa la liquidación a las 00/08/16 UTC, con el tipo como media ponderada en el tiempo de la prima. MDPI IJFS 2026 (CEX-DEX, nov. 2025 a ene. 2026): el spread entre plataformas es máximo unas 2h después de la liquidación. No se encontró ningún estudio del patrón de precio de Binance alrededor de la liquidación. | Preprint o indirecto |
| Liquidaciones | arXiv 2607.27070, sobre 7 cascadas de BTCUSDT: ninguna métrica (OI, L/S, flujo taker) avisa en las 7. arXiv 2608.03616: dinámica de ramificación de la cascada. 10-oct-2025: más de 19 000 M USD liquidados en 24h, con ADL y fallos de infraestructura (FTI; JFDA 2026). **No se encontró ningún estudio revisado por pares sobre el retorno después de una cascada.** | Preprints |
| Noticias macro | NY Fed Staff Report 1052, con datos intradía: BTC es ortogonal a las noticias macro **salvo el IPC**. IREF 2025: ETH es más sensible a los anuncios de EE. UU. que BTC. | Revisada por pares |
| Coste maker/taker | Albers, Cucuringu, Howison y Shestopaloff (arXiv 2502.18625), con un experimento en vivo en el perpetuo BTCUSDT de Binance: la probabilidad de llenado maker tiene **correlación negativa** con el retorno tras el llenado (selección adversa), lo que vuelve "muy poco rentables" estrategias habituales. "The good, the bad, and latency" (*Quant. Finance* 2025): desventaja sistemática para el taker y llenados fallidos de órdenes límite marcables. | Revisada por pares o preprint |
| ORB | Zarattini y Aziz (SSRN 4416622) definen el ORB-5 de QQQ: dirección de la primera vela, entrada en la apertura de la segunda, stop en el extremo opuesto y objetivo de 10R o cierre. Una réplica en 5 índices (MQL5) reproduce el bruto y da un neto de 0. Para cripto solo hay anécdotas (Reddit, Altrady "resultados próximamente"). | Revisada por pares, réplica independiente |

**Lectura** [OPINIÓN]:
- La literatura apoya que la apertura de EE. UU. concentra volatilidad y flujo, y que existe momentum intradía en BTC.
- No apoya ninguna regla de calendario ni de funding con valor después de costes.
- La advertencia común de las réplicas es la misma que en acciones: el bruto se reproduce y el neto desaparece.

## 3. Datos y método [CÁLCULO]

**Datos**
- Perpetuos 15m de `Backtesting_Data` @735eb87. Procedencia y control de calidad en `catalogo/DATOS_REGENERADOS.md`.
- Hashes sha256 de los CSV usados:

  | Símbolo | 15m | 1d | Funding |
  |---|---|---|---|
  | BTC | `578793ae…` | `c268e7bc…` | `bed68ff8…` |
  | ETH | `bf94f1ac…` | `d763bd0e…` | `16542a31…` |
  | SOL | `6d8cc208…` | `4fe5822d…` | `bbc5852b…` |

- Periodo: 2020-09-01 a 2026-09-09 (SOL desde 2020-09-14). Las velas que faltan quedan como NaN, y cualquier sesión
  que toque una se descarta.

**Calendarios** (`build_calendars.py`)
- NYSE: `exchange_calendars==4.11.1` (XNYS), guardado en `calendar_xnys.csv`. Tiene en cuenta el horario de verano, las
  medias jornadas y cierres extraordinarios como el 2025-01-09. Se comprueba que la apertura cae siempre a las 09:30 de
  Nueva York.
- FOMC (14:00 ET) e IPC (08:30 ET): `events_us.csv`, con 48 FOMC y 71 IPC dentro del periodo. El QA cubre 47 y 70,
  porque el primero de cada tipo tiene poco historial previo.
  - Por búsqueda se confirmaron 16 fechas de FOMC (2022-12, 2023-02, 2024-01, 2025 y 2026) y 11 de IPC.
  - El resto está marcado [VERIFICAR]. bls.gov y federalreserve.gov no se pueden abrir desde el contenedor: hay que
    permitir **www.bls.gov** en la configuración de red de la sesión para comprobarlas.
- **QA con los datos.** En BTC, la vela de 15m del dato tiene un rango mayor que 1.5 veces la mediana de la misma
  franja en los 20 días hábiles previos sin evento en el 83 % de los IPC y el 87 % de los FOMC. Las excepciones son
  sobre todo IPC de 2020-21, cuando BTC apenas reaccionaba al IPC.

**Reglas comunes** (`common.py`)
- Solo velas cerradas. El contexto del día D usa datos hasta D−1:
  - ATR14 diario;
  - inside day de D−1;
  - cierre de D−1 frente a su SMA50;
  - tercil de ATR14/precio frente a los 365 días previos.
- Stops con gap: si la vela abre más allá del stop, se llena en la apertura.
- Peor caso intrabarra: una vela que toca los dos lados del rango antes de saber en cuál se entró cuenta como −1R. Pasa
  en el 5-12 % de los ORB-BRK de todos los días.
- Costes de ida y vuelta en pb, convertidos a R con el riesgo de cada operación. El funding se carga en cada
  liquidación que se mantiene.

**Estadística**
- IC95 bootstrap con 2 000 réplicas, t y p normales.
- **Holm sobre las 78 pruebas** de `e_summary.md`.
- Placebos:
  - de hora: la misma regla con inicio en las 96 franjas de 15 minutos del día;
  - de dirección: dirección aleatoria con la misma distancia de stop;
  - de filtro: subconjuntos aleatorios del mismo tamaño;
  - de permutación de signos para el momentum;
  - de pseudo-hueco de martes a jueves para el CME.
- Subperiodos: 2020-21, 2022-23 y 2024-26.

**Validación del motor**
- El ORB vectorizado coincide con una implementación en bucle en 216 de 216 sesiones de prueba.
- Una operación ORB-DIR se verificó a mano (BTC, 2023-11-08).

**Ensayos**
- 78 pruebas principales, más los cortes por tipo de día, que son descriptivos.
- Todas las reglas se fijaron antes de ver resultados (docstrings de `b_orb.py`, `c_momentum.py` y
  `d_funding_weekend.py`).
- Las lecturas post hoc se marcan como tales.

## 4. Resultados

### 4.1 Estructura intradía (descriptiva) [CÁLCULO, `results/a_seasonality.md`]

**Retornos por hora UTC**
- Ninguna hora es significativa tras Holm. El mínimo p de Holm es 0.33 en BTC (hora 21, +3.2 pb, t 2.46) y 0.23 en ETH.
- Los signos cambian entre subperiodos. Por ejemplo, la hora de las 13 UTC en BTC da +12.9, −3.0 y −3.1 pb.

**Retornos por sesión en días de NYSE** (BTC, pb por día):

| Sesión | Retorno |
|---|---|
| Asia (00-08 UTC) | −0.9 (t −0.21) |
| Europa (08 UTC a la apertura de NY) | +8.1 (t 1.88) |
| Horario regular de EE. UU. | −5.0 (t −0.89) |
| Del cierre de EE. UU. a las 24:00 | +5.0 (t 1.68) |

- En 2024-26 el tramo posterior al cierre de EE. UU. da +8.2 pb (t 2.44) en BTC y +13.0 pb (t 2.61) en ETH, y el
  horario de EE. UU. da −6.3 y −17.8 pb.
- Esto es coherente con el relato de "sube cuando EE. UU. duerme", pero **no es significativo en la muestra completa**,
  no sobreviviría a la corrección por número de pruebas y no hay un trade con coste que lo capture con seguridad. Es
  candidato a investigación diaria, no intradía.

**Volatilidad**
- Picos de la vela de 15m:
  - BTC: 14:30 UTC (60.8 pb), 13:30 (59.3), 15:00 (58.1) y 16:00 (56.5).
  - SOL: 16:00 UTC (109 pb) y 00:00 (104).
- Las franjas de 13:30 y 14:30 son la apertura de NY según el horario de verano. Las 16:00 UTC son liquidación de
  funding y están cerca del fix de Londres; esa relación causal es [VERIFICAR].
- Por hora: la de las 14 UTC es ×1.38 la media en BTC (ETH ×1.30, SOL ×1.23); la de las 04 UTC es la más tranquila
  (×0.74-0.84).

**Fin de semana**
- Volatilidad realizada de sábado y domingo frente a entre semana: BTC 0.70 (0.84 en 2020-21, 0.66 en 2022-23 y
  **0.61** en 2024-26), ETH 0.76 y SOL 0.80. El fin de semana es cada vez más tranquilo.
- No hay efecto lunes en retornos: BTC +22.6 pb (t 1.07), ETH +19.7 pb (t 0.73), SOL +4.0 pb (t 0.11).

**Macro** (multiplicador de rango de la vela de 15m del dato frente a la misma franja en días sin evento):

| Evento | BTC | ETH | SOL |
|---|---|---|---|
| IPC | ×2.89 [2.32; 3.49] | ×2.89 | ×2.93 |
| FOMC | ×3.73 [2.96; 4.68] | ×3.71 | ×2.87 |

### 4.2 ORB: apertura de Nueva York frente a 00:00 UTC [CÁLCULO, `results/b_orb.md`]

Definiciones preregistradas:
- **ORB-DIR** (análogo de Zarattini-Aziz con vela de 15m): dirección = color de la primera vela; entrada en la apertura
  de la siguiente; stop en el extremo opuesto; sin objetivo; cierre al final de la sesión.
- **ORB-BRK**: stop de compra en el máximo del rango de apertura y stop de venta en el mínimo; solo el primer disparo;
  stop en el otro lado; cierre al final de la sesión.
- Sesión de NY: de la apertura al cierre de NYSE, solo en días hábiles. Sesión UTC: de 00:00 a 24:00, todos los días.

| Setup | Activo | n | Bruto R [IC95] | Neto maker | Neto mixto | Neto taker [IC95] | p Holm | Placebos | Signo por subperiodo |
|---|---|---|---|---|---|---|---|---|---|
| ORB-DIR NY | BTC | 1 509 | **+0.300** [+0.146; +0.461] | +0.187 [+0.034; +0.349] | +0.043 [−0.109; +0.206] | −0.101 [−0.252; +0.063] | **0.018** | hora p95; dirección p=0.006 | +/+/+ |
| ORB-DIR NY | ETH | 1 509 | **+0.357** [+0.172; +0.534] | +0.261 [+0.077; +0.437] | +0.141 [−0.043; +0.315] | +0.021 [−0.161; +0.194] | **0.006** | hora p97; dirección p=0.002 | +/+/+ |
| ORB-DIR NY | SOL | 1 495 | +0.078 [−0.060; +0.228] | +0.006 | −0.084 | −0.174 [−0.313; −0.022] | 1.000 | hora p58; dirección p=0.650 | −/+/+ |
| ORB-BRK NY | BTC | 1 507 | **+0.231** [+0.117; +0.357] | +0.161 [+0.048; +0.286] | +0.073 [−0.041; +0.197] | −0.015 [−0.130; +0.108] | **0.011** | hora p93 | +/+/+ |
| ORB-BRK NY | ETH | 1 510 | **+0.248** [+0.137; +0.367] | +0.189 [+0.080; +0.308] | **+0.117 [+0.008; +0.235]** | +0.044 [−0.065; +0.162] | **0.004** | hora p97 | +/+/+ |
| ORB-BRK NY | SOL | 1 502 | +0.139 [+0.020; +0.249] | +0.097 | +0.044 | −0.009 [−0.127; +0.100] | 0.871 | hora p82 | +/+/+ |
| ORB-DIR 00 UTC | BTC | 2 190 | −0.094 [−0.258; +0.084] | −0.336 | −0.638 | −0.941 [−1.116; −0.747] | 1.000 | hora p7; dirección p=0.679 | +/−/− |
| ORB-DIR 00 UTC | ETH | 2 189 | −0.064 [−0.229; +0.129] | −0.248 | −0.476 | −0.704 [−0.875; −0.506] | 1.000 | hora p10 | −/−/+ |
| ORB-BRK 00 UTC | BTC | 2 191 | −0.095 [−0.225; +0.055] | −0.245 | −0.432 | −0.619 [−0.754; −0.472] | 1.000 | hora p4 | −/−/− |
| ORB-BRK 00 UTC | ETH | 2 193 | −0.042 [−0.183; +0.087] | −0.155 | −0.295 | −0.434 [−0.577; −0.304] | 1.000 | hora p6 | +/−/− |

Notas:
- En pb brutos por operación: ORB-DIR NY da BTC +9.0 [+2.3; +15.8] y ETH +14.8 [+6.1; +23.6]; ORB-BRK NY da BTC +9.8
  y ETH +14.5.
- Salen por stop el 72-76 % de las operaciones ORB-DIR y el 62-65 % de las ORB-BRK.
- Placebo de hora:
  - La misma regla aplicada a una hora cualquiera del día da una mediana de +0.08 R. Indica un momentum genérico de
    15m a horas, pequeño.
  - La apertura de NY multiplica eso por 3-4, pero no es la única franja alta: algunas franjas como 06:15 o 01:00 UTC
    dan valores parecidos, lo esperable entre 96 medias ruidosas.
  - Las 00:00 UTC están entre las **peores** franjas del día.
- Subperiodos de ORB-DIR NY:

  | Activo | 2020-21 | 2022-23 | 2024-26 |
  |---|---|---|---|
  | BTC | +0.258 R | +0.466 | +0.197 |
  | ETH | +0.428 | +0.454 | +0.250 |

  El neto taker de BTC en 2024-26 es −0.139 R. **Tendencia a la baja.**
- **Lectura** [OPINIÓN]: hay información real en la apertura de NY, compatible con la entrada de flujo de EE. UU. (ETF,
  CME, mesas). Se concentra en los activos más institucionales (BTC y ETH) y no en SOL.

### 4.3 Contexto heredado de acciones: inside day y "gap" [CÁLCULO]

| Setup y contexto | Activo | n | Bruto R | Neto taker | p de filtro (frente a días al azar) | Lectura |
|---|---|---|---|---|---|---|
| ORB-DIR NY, inside day previo | BTC | 221 | +0.546 [+0.036; +1.117] | +0.092 [−0.402; +0.644] | 0.126 | no concluyente |
| ORB-DIR NY, inside day previo | ETH | 231 | +0.618 [+0.184; +1.096] | +0.292 [−0.146; +0.764] | 0.106 | hipótesis |
| ORB-BRK NY, inside day previo | BTC | 221 | +0.472 [+0.113; +0.857] | +0.200 [−0.151; +0.582] | 0.052 | hipótesis |
| ORB-DIR NY, \|gap\| ≥ 0.25 ATR | BTC | 906 | +0.171 [−0.017; +0.367] | −0.189 [−0.374; +0.008] | **0.975** | peor que al azar |
| ORB-DIR NY, \|gap\| ≥ 0.25 ATR | ETH | 896 | +0.303 [+0.082; +0.568] | −0.013 [−0.228; +0.247] | 0.779 | no ayuda |
| ORB-BRK NY, \|gap\| ≥ 0.25 ATR | BTC | 905 | +0.135 [+0.002; +0.274] | −0.096 [−0.230; +0.043] | **0.972** | peor que al azar |

- **El filtro de gap de acciones no se transfiere.** En SPY y US100 era el mejor filtro (ORB en US100 sin gap −0.001 R,
  con gap +0.241 R). En cripto los días con gap son **peores** que los días al azar, y los de |gap| < 0.25 ATR son los
  mejores: BTC ORB-DIR +0.505 R con p de filtro 0.021.
  - Esa lectura inversa es **post hoc**: el preregistro decía lo contrario. Necesitaría su propio ensayo.
  - Una explicación plausible [OPINIÓN]: en cripto el "gap" no es información acumulada que la subasta incorpora de
    golpe, sino precio ya negociado durante 17 horas. La apertura de NY rinde más cuando no se ha movido nada antes.
- **Inside day.** Las medias son altas y del mismo signo en los tres subperiodos, pero no se distinguen de un
  subconjunto aleatorio del mismo tamaño (p 0.05-0.13). Es una hipótesis para un preregistro, no una regla.
- En la sesión de 00:00 UTC ningún contexto lo arregla: todos son negativos y el neto taker va de −0.2 a −1.3 R.

### 4.4 Momentum intradía [CÁLCULO, `results/c_momentum.md`]

| Especificación | Activo | n | b (t HC1) | Bruto pb [IC95] | Neto maker | Neto taker [IC95] | p perm. | p Holm | Signos |
|---|---|---|---|---|---|---|---|---|---|
| **M1**: 1.ª hora de EE. UU. → resto de la sesión | BTC | 1 497 | +0.247 (3.50) | **+12.0** [+3.0; +21.4] | +8.0 [−1.0; +17.4] | −2.0 [−11.0; +7.4] | 0.007 | 0.726 | +/+/+ |
| M1 | ETH | 1 498 | +0.186 (3.07) | **+21.8** [+10.6; +33.0] | +17.8 [+6.6; +29.0] | +7.8 [−3.4; +19.0] | 0.000 | **0.013** | +/+/+ |
| M1 | SOL | 1 490 | −0.011 (−0.14) | +4.3 [−14.1; +21.7] | +0.3 | −9.7 | 0.343 | 1.000 | −/+/+ |
| M2: 1.ª hora → última hora | BTC / ETH | 1 497 / 1 498 | +0.036 / +0.020 | +2.4 / +3.9 | −1.6 / −0.1 | −11.6 / −10.1 | 0.098 / 0.043 | 1.000 | |
| M3 (Gao): cierre previo → 10:00 ET, frente a la última media hora | BTC / ETH | 1 498 | −0.013 / −0.012 | +0.8 / −1.0 | −3.2 / −5.0 | −13.2 / −15.0 | 0.30 / 0.76 | 1.000 | |
| M4 (estilo Shen): 00:00-00:30 → 23:30-24:00 UTC | BTC / ETH | 2 197 | −0.025 / +0.016 | −1.2 / +0.4 | −5.2 / −3.6 | −15.2 / −13.6 | 0.92 / 0.35 | 1.000 | |
| M5: 00:00-01:00 UTC → resto del día | BTC / ETH | 2 197 | −0.255 / −0.282 | −15.8 / −18.3 | −19.8 / −22.3 | −29.8 / −32.3 | 0.99 / 0.98 | 0.81 / 1.00 | −/−/− |

- **M1 es el mismo fenómeno que el ORB de NY**, visto sin stop. Su placebo de hora queda en el percentil 99 en BTC y
  100 en ETH: es la franja más especial del día.
- La versión de "última media hora" de Gao no existe en cripto. Tampoco hay una sesión "de cierre" que concentre el
  rebalanceo.
- M5 muestra **reversión** de la primera hora UTC, con −16 a −18 pb en la dirección de momentum. Es una lectura post hoc
  (no se preregistró), decae (en BTC −38.6 pb en 2020-21 y −8.0 en 2024-26) y sobre la reversión de M5 un trade taker
  apenas quedaría en +2-4 pb. No es operable.

### 4.5 Ventanas de funding [CÁLCULO, `results/d_funding_weekend.md`]

- **Sin condicionar, la liquidación no se distingue de cualquier otra hora.** En BTC:
  - de t−1h a t: +0.14 pb [−1.41; +1.76] en liquidación, +0.39 en otras horas;
  - de t a t+1h: +0.97 pb [−0.61; +2.59] en liquidación, +0.27 en otras horas.
- Condicionado al funding anterior, F(t−8h):
  - Con F ≥ 0.03 % el tramo posterior sube: BTC +8.1 pb (t 1.81), ETH +13.9 (t 2.49), SOL +22.7 (t 2.82).
  - Con F < 0 el tramo previo sube: BTC +5.6 pb (t 2.39).
  - Son pocos casos (470-570 liquidaciones con F ≥ 0.03 %) y son celdas de una tabla de 4×2: lectura descriptiva.
- Operaciones preregistradas (bruto en pb y neto taker):

  | Operación | BTC | ETH | SOL |
  |---|---|---|---|
  | PRE: −signo(F) de t−1h a t | bruto +3.2 / taker −10.8 | +1.7 / −12.3 | 0.0 / −14.0 |
  | POST: +signo(F) de t a t+1h | bruto −0.4 / taker −14.4 | +3.9 / −10.1 | +6.9 / −7.1 |

- **Es basura como operación.** Coincide con el preprint del efecto cuarto de hora: es predecible y vale ≈0.5 pb, muy
  por debajo del coste.
- **Uso legítimo** [OPINIÓN]: evitar abrir justo antes de una liquidación con funding extremo en contra, porque el
  coste se conoce de antemano. Y medir el funding en demo.

### 4.6 Fin de semana y "hueco del CME" [CÁLCULO]

Se compara el precio de Binance en la reapertura del CME (domingo 17:00 CT) con el del cierre del viernes (16:00 CT),
con conversión de horario CT/UTC. El precio del CME tiene base propia, así que esto es una aproximación [OPINIÓN].

| Serie (BTC) | n | Se rellena en la semana | Se rellena en 24h | Rellena antes de tocar el nivel simétrico | Mediana \|hueco\| |
|---|---|---|---|---|---|
| Fin de semana, todos | 308 | 81.8 % | 58.8 % | 36.4 % | 100 pb |
| Fin de semana, \|g\| < 0.25 ATR | 158 | 94.9 % | 78.5 % | 36.7 % | 42 pb |
| Placebo martes→jueves, \|g\| < 0.25 ATR | 79 | 94.9 % | 83.5 % | 54.4 % | 51 pb |
| Fin de semana, \|g\| ≥ 0.5 ATR | 71 | 57.7 % | 28.2 % | 38.0 % | 376 pb |
| Placebo, \|g\| ≥ 0.5 ATR | 168 | 39.3 % | 12.5 % | 32.1 % | 423 pb |

- **Que "casi siempre se rellena" es aritmética de paseo aleatorio.** Un hueco placebo del mismo tamaño a mitad de
  semana se rellena igual (94.9 % frente a 94.9 % en huecos pequeños).
- En la carrera simétrica (volver al cierre del viernes antes de alejarse otro tanto) el hueco del fin de semana
  **pierde** con más frecuencia que el placebo.
- Hacer fade al hueco cuando |g| ≥ 0.25 ATR:
  - BTC **−0.269 R** [−0.415; −0.122] (Holm p 0.043; subperiodos −/−/−);
  - ETH −0.118 R;
  - SOL −0.045 R;
  - placebo de BTC −0.139 R.
- Del fin de semana al lunes no hay relación: correlación de +0.074 en BTC, +0.001 en ETH y −0.052 en SOL.
- **Basura.** Como mucho, el cierre del viernes es un nivel que se visita a menudo, nada más.

### 4.7 Shocks de 15m ≥ 4σ (aproximación a cascadas de liquidación) [CÁLCULO]

Sin datos de liquidaciones, un shock es un retorno de 15m de al menos 4σ, con σ de los 30 días previos, y separado al
menos 4h del anterior del mismo signo. Hay 1 233 en BTC, 1 183 en ETH y 1 021 en SOL. La operación es el rebote: se
entra en la apertura de la vela siguiente, en sentido contrario al shock.

| Rebote | BTC bruto / taker (pb) | ETH | SOL | Lectura |
|---|---|---|---|---|
| 4h tras una caída | +19.1 [+3.9; +34.7] / +5.1 | +5.1 / −8.9 | **+86.1 [+37.5; +131.8] / +72.1** (Holm 0.023) | inconsistente entre activos |
| 24h tras una caída | +33.0 / +16.3 | +33.4 / +16.6 | +112.0 / +108.6 | concentrado en 2020-21 (SOL +609 pb) |
| 24h tras una subida (fade) | **−53.3** / −64.0 | **−73.8** / −84.0 (Holm 0.039) | −77.7 / −100.5 | no hacer fade a subidas |

- Tras un shock alcista hay **continuación** en las tres monedas y en todos los subperiodos de BTC y ETH.
- El rebote tras un shock bajista es fuerte en SOL, débil en BTC y nulo en ETH.
  - En SOL hay sesgo de supervivencia: sobrevivió a 2022.
  - En SOL 2022-23 el rebote de 4h fue +18 pb (t 0.42) y el de 24h −116 pb.
- **No es operable.** Sí sirve como **filtro de riesgo** [OPINIÓN]: no abrir cortos tras una caída extrema ni hacer
  fade a una subida extrema.

### 4.8 Tipos de día ex ante → cómo cambia cada setup [CÁLCULO, descriptivo]

Bruto en R para el ORB y en pb para M1 (t entre paréntesis). Todas las clasificaciones se conocen antes de la apertura
del día.

| Tipo de día (ex ante) | ORB-DIR NY BTC | ORB-DIR NY ETH | ORB-BRK NY ETH | M1 BTC (pb) | M1 ETH (pb) |
|---|---|---|---|---|---|
| Sin FOMC ni IPC | +0.293 (3.51) | +0.381 (3.96) | +0.271 (4.23) | | |
| **FOMC** (n 48) | +0.331 (0.43) | +0.018 (0.04) | **−0.145** (−0.41) | **−36.0** (−1.07) | −19.7 (−0.51) |
| **IPC** (n 71) | +0.366 (1.27) | +0.070 (0.27) | +0.028 (0.12) | **−23.2** (−0.91) | **−43.0** (−1.43) |
| Volatilidad baja (tercil 1) | **+0.420** (2.88) | +0.405 (2.81) | **+0.418** (3.64) | +15.2 (2.26) | +16.6 (2.00) |
| Volatilidad media | +0.285 (1.92) | +0.567 (2.48) | +0.224 (1.89) | +17.2 (1.96) | +36.3 (3.20) |
| **Volatilidad alta** (tercil 3) | +0.183 (1.25) | +0.178 (1.45) | +0.092 (1.00) | +5.2 (0.49) | +19.1 (1.58) |
| Tendencia alcista (cierre > SMA50) | +0.281 (2.44) | +0.436 (3.13) | +0.237 (2.84) | +6.1 (1.04) | +8.9 (1.21) |
| Tendencia bajista | +0.335 (2.82) | +0.304 (2.59) | +0.255 (2.79) | +19.2 (2.45) | +36.9 (3.97) |

- Con FOMC e IPC el setup se diluye o se invierte. Además, la vela del dato multiplica el rango por 2.9-3.7, lo que
  aumenta el riesgo de cola. Coincide con lo visto en SPY: ORB en días de FOMC −0.366 R frente a +0.067 R.
  **Veto recomendado.**
- Con volatilidad alta el edge baja. Es lo contrario de la intuición de "más volatilidad, más oportunidad". Reducir o
  saltar.
- **Tendencia diaria:**
  - En el ORB no separa de forma consistente: la diferencia cambia de signo entre BTC y ETH.
  - En M1 los días bajistas dan más que los alcistas: BTC +19.2 frente a +6.1 pb; ETH +36.9 frente a +8.9. Es coherente
    con Shen et al., que encuentran ganancias sobre todo en caídas. Es una hipótesis post hoc.
- n pequeños (48 y 71 días de evento) y muchos cortes: son lecturas para diseñar el preregistro, no reglas validadas.

## 5. Qué sobrevive a costes: taker frente a maker [CÁLCULO]

- **Taker (14 pb de ida y vuelta).** Nada sobrevive con un IC que excluya el 0. El mejor es ETH ORB-BRK NY con
  +0.044 R [−0.065; +0.162].
  - Si se aplica la puerta de coste del playbook de MT5 (coste/R ≤ 0.10), solo pasa el 6-19 % de las sesiones de
    BTC/ETH: las de vela de apertura muy grande (riesgo ≥ 140 pb).
  - **En esas sesiones el bruto es ≤ 0** (−0.02 a −0.16 R). El edge vive justo en las sesiones donde el coste pesa
    más.
- **Maker (4 pb).**
  - Con la puerta de coste pasan el 58-90 % de las sesiones, con bruto de +0.19 a +0.25 R y neto maker de +0.13 a
    +0.19 R.
  - Es una cota optimista: el 62-72 % de las salidas son stops (taker). Además, la entrada con límite no siempre se llena,
    y cuando se llena tiende a ser con selección adversa (Albers et al., en el propio BTCUSDT de Binance).
- **Mixto (9 pb; entrada maker y salida taker).** Es el escenario realista con buena ejecución:
  - BTC ORB-DIR +0.043, ORB-BRK +0.073;
  - ETH ORB-DIR +0.141, ORB-BRK **+0.117 [+0.008; +0.235]**, M1 +12.8 pb [+1.6; +24.0].
  - Es positivo pero frágil, y se debilita en 2024-26.
- **Spot.** Con 15-20 pb de comisión de ida y vuelta, todo es negativo. El day trading en spot está descartado.

## 6. Qué es basura

Cada línea tiene un número y un placebo detrás; no se repite en el catálogo como opción:

1. **ORB de las 00:00 UTC** en cualquier versión y contexto. Percentil 3-10 entre horas; neto taker de −0.28 a −0.94 R.
2. **Filtro "gap ≥ 0.25 ATR"** trasladado de acciones. p de filtro de 0.78 a 0.98, es decir, peor que el azar.
3. **Momentum de media hora de Gao** (cierre previo → 10:00 ET, frente a la última media hora) y **M4 al estilo Shen**
   en la sesión UTC. Bruto de ±1 pb.
4. **Ventanas de liquidación del funding** como operación. Bruto ≤ 7 pb, neto taker de −7 a −14 pb.
5. **"El hueco del CME se rellena"** como señal. Se rellena igual que un placebo, y el fade pierde (BTC −0.27 R).
6. **Estacionalidad de retornos por hora o sesión**, "dump de las 10:00" y **efecto lunes**. Nada sobrevive a Holm y los
   signos cambian entre subperiodos.
7. **Fade de subidas extremas** (shock ≥ 4σ alcista). Continuación de −53 a −78 pb a 24h.
8. **Cualquier day trading en spot** por coste. Y **SOL o altcoins** para la apertura de NY: no hay efecto direccional
   (placebo de dirección p 0.65).

## 7. Recomendaciones para el bot multiplataforma [OPINIÓN, salvo cita]

1. **Un solo módulo "apertura de NY" con adaptadores.**
   - El reloj de sesión sale del calendario XNYS (`exchange_calendars`), nunca de horas escritas a mano, con el horario
     de verano y las medias jornadas incluidos.
   - Si el calendario no está actualizado, no se opera (fallo seguro).
   - Instrumentos, en orden de preferencia por coste en R: **US100 en demo de MT5** (núcleo de la síntesis anterior) y
     **BTCUSDT/ETHUSDT perpetuos en Binance Demo Trading** como satélite.
   - El contexto **es distinto por instrumento**. US100: gap ≥ 0.25 ATR o inside day. Cripto: sin filtro de gap, y
     el inside day y el "gap pequeño" como hipótesis preregistradas por separado.
2. **Playbook "tipo de día → combinación"** (reglas ex ante, para preregistrar):

   | Tipo de día (ex ante) | Binance BTC/ETH | Motivo |
   |---|---|---|
   | Día hábil de NYSE, sin FOMC ni IPC, volatilidad baja o media | ORB-BRK o M1 de NY, **1 operación al día**, entrada maker | edge bruto concentrado en esos días (§4.8) |
   | Día hábil de NYSE con volatilidad alta | mitad de riesgo o no operar | edge menor (§4.8) |
   | Día de FOMC | sin entradas desde 13:30 ET; plano a 13:55 ET | ORB/M1 se diluyen o invierten; FOMC ×2.9-3.7 |
   | Día de IPC | no operar la apertura | M1 −23/−43 pb; IPC ×2.9 |
   | Fin de semana o festivo de NYSE | no hacer day trading | no hay apertura de NY; ORB UTC negativo; volatilidad del 61-80 % |
   | Día hábil de NYSE en tendencia bajista (cierre < SMA50) | M1 como variante preferente (hipótesis post hoc) | M1 +19/+37 pb frente a +6/+9 pb (§4.8) |
   | Tras un shock de 15m ≥ 4σ | no abrir en contra de la recuperación; no hacer fade a subidas | §4.7 |
   | Cualquier día, 00:00 UTC | nunca | §4.2 |

3. **Ejecución en Binance (USDT-M)**:
   - margen aislado, one-way, apalancamiento efectivo ≤ 1x;
   - entrada con límite post-only (GTX) al cierre de la vela del rango, con caducidad de 1 vela; las entradas perdidas
     se registran y se miden;
   - stop `STOP_MARKET` con `reduceOnly` colocado en el exchange en cuanto hay llenado. Si no se puede colocar, se cierra
     (constitución, principio III);
   - salida por tiempo 1 vela antes del cierre de NYSE;
   - tamaño con `exchangeInfo` (LOT_SIZE y MIN_NOTIONAL; en el perpetuo de BTC el mínimo es ~100 USDT [VERIFICAR]) y
     riesgo del 0.20-0.25 % por operación. Con un stop de ~50 pb, el nocional es ≈0.4-0.5× el capital: no hace falta
     apalancamiento;
   - comisiones reales con `/fapi/v1/commissionRate`. El descuento de BNB en futuros (≈10 %) es [VERIFICAR].
4. **Qué medir en demo** (Binance Demo Trading, mínimo 4 semanas; constitución, principio I):
   - tasa de llenado maker de la entrada;
   - deslizamiento del stop y coste real de ida y vuelta;
   - selección adversa: retorno a 15/60 min de las entradas llenadas frente a las perdidas;
   - número de vetos.
   Con unas 20 operaciones al mes, el P&L de 4 semanas no tiene potencia: t ≈ 0.1-0.4 [CÁLCULO: media de 0.1-0.3 R,
   desviación ≈3.2 R]. Mide la ejecución, no el edge.
5. **Antes de cualquier dinero real**:
   - preregistrar una sola especificación (por ejemplo, ORB-BRK NY ETH+BTC, tipos de día de §7.2 y entrada maker) con
     la regla de decisión del gate §5.6;
   - registrar los ensayos: este informe suma 78 pruebas principales;
   - reabrir solo con datos posteriores a 2026-09 como fuera de muestra genuino.
   Hoy el nivel es **C (exploratorio)**.
6. **Asignación**. La base en Binance sigue siendo la investigación diaria (TREND, sin ventaja ajustada por riesgo,
   solo validación de ejecución). El intradía de cripto no la sustituye. En el mejor caso es un satélite pequeño.

## 8. Limitaciones

- **Fechas [VERIFICAR].** 32 de 48 FOMC y 60 de 71 IPC proceden de memoria y están marcados en `events_us.csv`. El QA
  con datos las respalda (el 83-87 % muestra un pico de rango) pero no sustituye a la fuente: hay que permitir
  www.bls.gov y federalreserve.gov en la red de la sesión.
- **Resolución de 15m.** Los rangos de apertura son de 15m (no de 5m como en SPY/QQQ) y no hay datos de libro ni de
  trades. El escenario maker no modela la cola ni la probabilidad de llenado.
- **Funding sin verificar** contra `/fapi/v1/fundingRate`. Se muestrea a las 00/08/16 UTC, así que los intervalos de 4h
  de SOL en noviembre de 2022 quedan infracontados.
- **CME aproximado** con precios de Binance (sin base del CME) y sin calendario de festivos del CME.
- **Universo superviviente** (BTC, ETH y SOL siguen listados) y periodo hasta 2026-09-09.
- **Literatura.** Varias fuentes se leyeron solo por resúmenes del buscador. Las cifras de terceros que no se pudieron
  abrir van marcadas.

## 9. Reproducibilidad

```bash
cd docs/daytrade/research/09_cripto
# calendar_xnys.csv ya está en el repo; para regenerarlo: pip install exchange_calendars==4.11.1
python3 build_calendars.py      # events_us.csv (+ calendar_xnys.csv si está el paquete)
python3 a_seasonality.py        # results/a_seasonality.{json,md}   (~8 s)
python3 b_orb.py                # results/b_orb.{json,md}           (~35 s)
python3 c_momentum.py           # results/c_momentum.{json,md}      (~7 s)
python3 d_funding_weekend.py    # results/d_funding_weekend.{json,md} (~12 s)
python3 e_summary.py            # results/e_summary.{json,md}: 78 pruebas con p de Holm
```

- Entorno: Python 3.13, pandas 3.0.5, numpy 2.5.3.
- Semilla: 20261130.
- Datos: `RESEARCH_DATA_ROOT` (por defecto `/home/user/harness/data`). Nunca se suben al repo.

## Fuentes

- Eross, McGroarty, Urquhart y Wolfe (2019), *The intraday dynamics of Bitcoin*: [Southampton](https://eprints.soton.ac.uk/429352/), [RePEc](https://econpapers.repec.org/RePEc:eee:riibaf:v:49:y:2019:i:c:p:71-81)
- Baur, Cahill, Godfrey y Liu (2019), *Bitcoin time-of-day, day-of-week and month-of-year effects*: [UWA](https://research-repository.uwa.edu.au/en/publications/bitcoin-time-of-day-day-of-week-and-month-of-year-effects-in-retu/)
- Patrones de volatilidad y volumen de BTC/ETH: [arXiv 2109.12142](https://arxiv.org/pdf/2109.12142v2.pdf)
- Shen, Urquhart y Wang (2022), *Bitcoin intraday time-series momentum*: [Reading](https://centaur.reading.ac.uk/100181), [Birmingham](https://research.birmingham.ac.uk/en/publications/bitcoin-intraday-time-series-momentum/)
- Gao, Han, Li y Zhou, *Market intraday momentum* (resumen): [Alpha Architect](https://alphaarchitect.com/2014/08/attention-prop-traders-the-first-half-hour-of-trading-predicts-the-last-half-hour/)
- Wen, Bouri, Xu y Zhao (2022), NAJEF: [IDEAS](https://ideas.repec.org/a/eee/ecofin/v62y2022ics1062940822000833.html)
- BTC/ETH: sesiones diurna y nocturna: [MDPI JRFM 19(9):692](https://www.mdpi.com/1911-8074/19/9/692)
- Horario de EE. UU.:
  - [Blockworks/Kaiko](https://www.blockworks.com/news/bitcoin-trading-activity)
  - [Coinbase Institutional](https://www.coinbase.com/institutional/research-insights/research/market-intelligence/trading-activity-from-a-us-lens)
  - [NYDIG](https://www.nydig.com/research/a-look-at-geographic-drivers-of-returns-2)
  - [InvestmentNews](https://www.investmentnews.com/alternatives/news/bitcoin-volatility-is-more-pronounced-in-us-trading-hours-251428)
- "Dump de las 10:00":
  - [Finviz/Krüger](https://finviz.com/news/323802/whats-behind-bitcoins-10-am-drop-economist-says-data-tells-a-different-story)
  - [Cointelegraph](https://cointelegraph.com/news/bitcoin-10am-dump-theory-jane-street-ibit-13f-terraform-lawsuit)
  - [CryptoSlate](https://cryptoslate.com/bitcoin-keeps-losing-ground-when-wall-street-opens-as-coinbase-discount-deepens/)
- Día de la semana:
  - [Caporale y Plastun](https://ideas.repec.org/p/ces/ceswps/_6716.html)
  - [Yaya y Ogbonna (MPRA)](https://mpra.ub.uni-muenchen.de/91429/)
  - [arXiv 2610.35702](https://arxiv.org/pdf/2610.35702)
- Huecos del CME:
  - [CryptoSlate](https://cryptoslate.com/do-cme-gaps-always-have-to-fill-bitcoins-60k-flush-says-no/)
  - [Blockworks](https://blockworks.co/news/bitcoin-futures-march-2023-gap)
  - [TradingView (afirmación sin fuente)](https://www.tradingview.com/ideas/btccmeanalysis)
- Efecto cuarto de hora: [arXiv 2607.09426](https://arxiv.org/pdf/2607.09426), [IDEAS](https://ideas.repec.org/p/arx/papers/2607.09426.html)
- Funding:
  - [FAQ de Binance](https://www.binance.com/en/support/faq/introduction-to-binance-futures-funding-rates-360033525031)
  - [Binance: fórmula del funding (2025-09-18)](https://www.binance.com/en-AE/support/announcement/detail/c00588a7e8504b3eb28d02a2da00530b)
  - [MDPI IJFS 14(5):103](https://www.mdpi.com/2227-7072/14/5/103)
- Liquidaciones:
  - [arXiv 2607.27070](https://arxiv.org/html/2607.27070v1)
  - [CryptoSlate (resumen)](https://cryptoslate.com/new-bitcoin-study-shows-the-strongest-recurring-liquidation-warning-signs-cannot-warn-of-an-individual-crash/)
  - [arXiv 2608.03616](https://arxiv.org/pdf/2608.03616)
  - [FTI Consulting](https://www.fticonsulting.com/en/canada/insights/articles/crypto-crash-october-2025-leverage-met-liquidity)
  - [JFDA 2026](https://journals.lincoln.ac.nz/index.php/JFDA/article/download/1395/965/3881)
- Noticias macro:
  - [NY Fed Staff Report 1052](https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr1052.pdf)
  - [IREF 2025](https://ideas.repec.org/a/eee/reveco/v103y2025ics1059056025006720.html)
- Maker/taker:
  - [Albers et al., arXiv 2502.18625](https://arxiv.org/abs/2502.18625v2)
  - [*Quant. Finance* 25(6)](https://ideas.repec.org/a/taf/quantf/v25y2025i6p919-947.html)
- ORB:
  - [Zarattini y Aziz, SSRN 4416622](https://papers.ssrn.com/abstract=4416622)
  - [Réplica en 5 índices (MQL5)](https://www.mql5.com/en/blogs/post/776235)
  - [QuantInsti](https://www.quantinsti.com/articles/opening-range-breakout-strategy/)
  - [Altrady](https://www.altrady.com/charts/library/strategy/opening-range-breakout)
- Calendarios:
  - [FOMC (federalreserve.gov)](https://federalreserve.gov/monetarypolicy/fomccalendars.htm)
  - [IPC (bls.gov)](https://www.bls.gov/schedule/news_release/cpi.htm)
