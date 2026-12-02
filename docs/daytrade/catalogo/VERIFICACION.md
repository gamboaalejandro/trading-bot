# Verificación del catálogo de estrategias (v0.1 → v0.2 → v0.3)

**Fecha:** 2026-11-30. **Alcance:** cada afirmación con cifra o fuente del borrador 0.1 de
`docs/daytrade/CATALOGO_ESTRATEGIAS.md`. **Resultado:** el catálogo 0.2 ya incorpora todas las correcciones.

**v0.3 (2026-12-02):** el estado de cada hueco de `CRITICA_v02.md` (H01-H35), con su evidencia, está en la
última sección, [v0.3 · Estado de los huecos de la crítica](#v03--estado-de-los-huecos-de-la-crítica-h01-h35).

## Cómo se verificó

Tres verificadores independientes intentaron refutar cada afirmación con datos reales, búsqueda de fuentes y
scripts propios:

| Verificador | Ámbito | Scripts (en `catalogo/verificacion/`) |
|---|---|---|
| **A** | Acciones y US100: setups de apertura, niveles, calendario MT5, paquete `MetaTrader5` | `A/verify_open_setups.py`, `A/verify_cfd_megacaps.py`, `A/verify_calendar_mt5.py`, `A/verify_mt5_wheels.py` |
| **B** | Cripto intradía y diario: reproducción byte a byte de los JSON de `09_cripto`, robustez, llenado maker, tendencia | `B/verify_b_crypto.py` |
| **C** | Riesgo, costes, salidas, noticias, FOMC | `C/verify_c_risk_exits.py`, `C/verify_c_fomc_spy.py` |

Los datos de mercado están en `/home/user/harness/data` (fuera del repo); sus hashes quedan en
`A/results/inputs_provenance.json` y en `inputs_sha256` de `C/results/verify_c_risk_exits.json`. La aritmética que
combina resultados de los verificadores está en `catalogo/arith_post_verificacion.py`.

**Veredictos:** *confirmado* (la cifra se reproduce o la fuente existe y dice eso), *refutado* (la cifra o la
conclusión no se sostiene), *incierto* (no se pudo comprobar o solo en parte). **Nivel** de la pieza afectada tras la
verificación: ✅ candidato, ⚠️ débil, 🗑️ basura, 🔒 no comprobable hoy, — dato o regla sin nivel propio.

**Resumen:** 120 afirmaciones: 99 confirmadas (muchas con matices o cifras corregidas), 6 refutadas (una en parte) y
15 inciertas.

Las refutadas cambian el catálogo:
1. "Basta con no entrar desde las 13:30 los días de FOMC" (C32b): ahora es veto de día completo.
2. "No hace falta apalancamiento" (C13b) y la seguridad de C4 sin F1 ni P3 (C4-seg): P1 va siempre con P3 y P4.
3. El drawdown de la tendencia como evidencia (B27): la reducción viene sobre todo de la menor exposición.
4. B&H/DCA de BTC con los 100 USD (C10, opción 1): solo cabe con ≤ 26 % del capital en BTC.
5. El hueco del CME "se rellena igual que un placebo" (B21): solo en huecos pequeños.

## A · Acciones y US100

| ID | Afirmación (sección del borrador) | Veredicto | Nivel | Razón y cambio en el catálogo | Reproducción |
|---|---|---|---|---|---|
| A01 | Tasas base de pérdida: Taiwán < 1 %, Brasil 97 %, SEBI 71 %/93 %, ESMA 74-89 % (avisos de 2026 ~71 %), ASIC 68 % (§1.4) | Confirmado (5 de 6) | — | Barber, Lee, Liu y Odean 2014; Chague, De-Losso y Giovannetti; SEBI 2024; ESMA 2018; ASIC REP 828. Los "avisos de 2026" no tienen fuente: pasan a [VERIFICAR]. Son contexto, no prueba contra una pieza | Búsqueda web |
| A02 | Edge bruto publicado de ≈2-3 pb por operación (§1.4) | Confirmado con matiz | — | El rango real es 0.3-4 pb: ORB-5 SPY todos los días +0.3/+1.1 pb; con gap +3.6/+4.1; QQQ +3.0/+4.0; CFD +1.4 y +3.1/+3.6 con gap; Gao ≈2.6 pb/día. Etiqueta corregida: mezcla literatura y cálculo propio | `verify_open_setups.py`, `verify_cfd_megacaps.py` |
| A03 | Réplicas: QQQ muere con 2.2 ¢; 5 índices neto ≈0; NQ −0.014 R; noise area 0.39; Gao ausente en 2015-26 (§1.4) | Incierto | 🔒 | Solo se encontró el blog de 5 índices (un autor en mql5.com: NQ +0.002 R neto, los demás negativos): [EVIDENCIA secundaria]. Las otras cuatro cifras no tienen fuente localizada: [VERIFICAR]. Un estudio de 1974-2020 ve robusto a Gao | Búsqueda web |
| A04 | PDH/PDL, pre-market, pivotes y bandas de VWAP no se distinguen de niveles placebo (p 0.10-0.84) (§1.4, §4.7) | Confirmado | 🗑️ | Re-probado con diseño propio (fade del primer toque tras las 09:35 frente a 300 placebos): SPY PDH/PDL p 1.00 (n 3 608), QQQ 0.14; pre-market 0.99 y 0.85. Pivotes, Camarilla y VWAP no se re-probaron; las p originales no son reproducibles | `verify_open_setups.py` |
| A05 | First-candle rule: 52.1 %; +0.084 R bruto y −0.029 R neto (§4.7) | Confirmado, cifras corregidas | 🗑️ | 52.06 % (n 6 114; QQQ 57.3 %). Como operación: +0.065 R (t 1.74), −0.047 R con 0.01 USD por acción y lado, +0.002 R con 0.64 pb. Señal no nula (z ≈ 3.2), neto ≈0: basura como disparador | `verify_open_setups.py` |
| A06 | ORB-5 SPY con gap: +0.172 R (t 3.92, n 3 064), sin gap −0.071 R (§2.3, D2) | Confirmado con cifras menores | ✅ | Dirección +0.191 R (t 3.47); ruptura +0.127 R (t 3.00), subperiodos +0.107/+0.092/+0.202; placebo de filtro p < 0.001. t 3.92 no se reproduce. Neto con 2 pb ≈0, con 0.64 pb +0.09/+0.13 R. QQQ 2024-26: t ≈ 1. Cifras sustituidas | `verify_open_setups.py` |
| A07 | CFD US100 ORB-15: +0.241 R (t 3.89) con gap frente a −0.001 R (§2.3, D2) | Confirmado con cifras menores | ✅ | Ruptura +0.153 R (t 3.37, n 1 234) frente a −0.024 R; placebo p 0.0025; neto con 0.64 pb +0.136 R (t 3.0). Dirección +0.115 R (t 2.04), decae. 5.3 % de días ambiguos, contados con el peor caso. Es la base de C11 | `verify_cfd_megacaps.py` |
| A08 | Relleno del gap en el mismo día: 92/77/53/35/20/17 % (D2) | Confirmado | 🗑️ la regla popular | SPY 93.1/77.2/52.3/34.5/20.5/14.1 %; QQQ 91.5/71.9/45.0/33.3/23.7/14.3 %. El último tramo es 14 %, no 17 %. Tabla descriptiva | `verify_open_setups.py` |
| A09 | Días con gap ≈49 % de SPY (3 064/6 250), ≈124 al año | Confirmado | — | 48.7 % de 6 251 (3 045); QQQ 52.9 %; CFD 49.8 %; ≈123 operaciones al año | `verify_open_setups.py` |
| A10 | Inside day: SPY +0.361 R (t 3.37); US100 +0.218 R; US500 +0.283 R (§2.3, D3) | Incierto: no se reproduce | ⚠️ | Ruptura +0.252 R (t 2.58, n 669). Sin gap: +0.069 R (t 0.47) en SPY y −0.03 R en el CFD: el efecto es el del gap. U2 baja a ⚠️, el inside day sin gap pasa a 🗑️ y sale la fila 5 del playbook. US500 no se comprobó | `verify_open_setups.py`, `verify_cfd_megacaps.py` |
| A11 | El inside day es ≈10 % de las sesiones | Confirmado | — | SPY 10.7 % (669), QQQ 10.6 %, CFD 10.3 %: unas 25 al año | `verify_open_setups.py` |
| A12 | Open drive +0.206 R (t 4.47), decae a t 0.66 en 2020-26 (D4, E2) | Confirmado | ⚠️ | +0.178 R (t 4.07), subperiodos +0.271/+0.191/+0.046. En días sin contexto, su único uso: +0.104 R (t 1.53) y ≈0 desde 2020. Frecuencia en QQQ 25.5 %. Su entrada de las 10:00 coincide con los datos de las 10:00. Fuera de las recomendadas | `verify_open_setups.py` |
| A13 | ORB-5 por acción: ninguna significativa; cartera −0.009 R/día (E10, C3) | Confirmado | 🗑️ | Con 8 pb de ida y vuelta: cartera −0.058 R/día (t −2.11) en ruptura y −0.099 R (t −2.86) en dirección; AAPL significativamente negativa; universo con sesgo de supervivencia a favor | `verify_cfd_megacaps.py` |
| A14 | Servidor MT5 NY+7; 34 sesiones con desfase en 2026-27 (§2.3) | Confirmado | — | 20 sesiones en 2026 y 14 en 2027; quedan 14. NY+7 es [EVIDENCIA secundaria] (Pepperstone): medirlo en la demo | `verify_calendar_mt5.py` |
| A15 | Medias jornadas 2026-11-27, 2026-12-24 y 2027-11-26; cierre del 2025-01-09 | Confirmado | — | `exchange_calendars` 4.11.1. Son 1-3 al año, no 2-3; la de 2026-11-27 ya pasó | `verify_calendar_mt5.py` |
| A16 | Tercil, tendencia diaria e IPC no medidos en US100 [VERIFICAR] | Confirmado | ⚠️ | Ahora se pueden medir con los datos descargados, pero cada prueba cuesta un ensayo y se preregistra | — |
| A17 | No consta si las cifras de SPY son de dirección o de ruptura (E1) | Confirmado | — | La réplica cuadra con la versión de dirección; la de ruptura es más débil, y el RESUMEN no cuadraba internamente. El catálogo separa C11, C2 y C12; se preregistra una | `verify_open_setups.py` |
| A18 | Núcleo del veredicto: ORB con gap o inside day, open drive si no hubo ORB (C1) | Confirmado (transcripción fiel) | ⚠️ | Solo se replica el ORB con gap. C1 baja a ⚠️ y la sustituyen las versiones "solo gap" | `verify_open_setups.py` |
| A19 | Datos: SPY, QQQ, Dukascopy, `tick_volume`, barras de Bid (§3) | Confirmado | — | Fechas y huecos correctos; SPY con 15 318 duplicados exactos; Dukascopy con exactamente 200 000 filas (posible tope) y 2 514 sesiones RTH. `tick_volume` y Bid salen de la documentación, sin probar en un terminal | `verify_open_setups.py` |
| A20 | ESMA: 1:5 en acciones y 1:20 en índices (C3) | Confirmado con precisión | — | 1:20 solo en índices principales (Nasdaq-100 incluido) y 1:10 en los demás. Hoy son medidas nacionales permanentes | Búsqueda web |
| A21 | `MetaTrader5` ≥ 5.0.4682 para NumPy 2; última 5.0.6231; solo Windows (§7.6) | Confirmado | — | 5.0.6231 subida el 2026-09-27; todos los wheels `win_amd64`; 5.0.4682 es la primera con cp313 y NumPy 2. `trade_mode` y el retcode 10027 salen de la documentación de MQL5, sin terminal | `verify_mt5_wheels.py` |
| A22 | El stop más ancho del open drive implica menos coste en R (E2) | Confirmado | — | Stop mediano en SPY: ORB-5 17.1/12.7 pb frente a 38.6 pb; QQQ 29.8 frente a 57.3 pb. Pero entra justo con los datos de las 10:00 | `verify_open_setups.py` |

## B · Cripto

| ID | Afirmación (sección del borrador) | Veredicto | Nivel | Razón y cambio en el catálogo | Reproducción |
|---|---|---|---|---|---|
| B01 | 78 pruebas en cripto intradía (Holm) y 21 ensayos en diario | Confirmado con matiz | — | El recuento es correcto, pero los informes publican 2 781 t, y los cortes por tipo de día (terciles, SMA50, inside day, gap) quedan fuera de Holm. Añadido a §1.2 | `verify_b_crypto.py` |
| B02 | Placebo de hora: NY en el percentil 93-100; 00:00 UTC en el 3-10 (B1, D7) | Confirmado | ✅ | Reproducido byte a byte. Para el ORB solo equivale a p ≈ 0.03-0.07 por setup; el apoyo fuerte es M1 de ETH (percentil 100) y el placebo de dirección | `verify_b_crypto.py` |
| B03 | Hora 14 UTC ×1.23-1.38; Kaiko 2024 y Eross et al. 2019 (D7) | Confirmado, cita corregida | — | Ratios exactos. Kaiko respalda la concentración del volumen, no de la volatilidad; Eross et al. sí la volatilidad | `verify_b_crypto.py`, búsqueda web |
| B04 | Tabla del ORB de NY: bruto, Holm, mixto y taker (E3) | Confirmado | ⚠️ (bruto ✅) | Sin look-ahead; el bruto sobrevive a la winsorización (t 3.3-3.8). El neto es débil: depende de la cola, se hunde con una vela de retraso (BTC DIR taker −0.165 R, t −2.05) y el mixto supone entradas maker | `verify_b_crypto.py` |
| B05 | Mismo signo en 3 subperiodos; placebo de dirección 0.006/0.002; decae en 2024-26 (E3) | Confirmado | ⚠️ | Por año el deterioro es claro (BTC BRK 2025 +0.075 R, t 0.65). Mismo signo no excluye decaimiento | `verify_b_crypto.py` |
| B06 | SOL sin efecto direccional; "SOL y altcoins" 🗑️ (§4.7) | Confirmado con matiz | 🗑️ SOL · 🔒 otras | SOL DIR +0.078 R (placebo de dirección p 0.650); SOL BRK +0.139 R bruto (Holm 0.871). Extenderlo a "altcoins" era extrapolar desde una moneda | `verify_b_crypto.py` |
| B07 | El 62-72 % de los ORB sale por stop | Confirmado | — | DIR 71.8 %, BRK 61.7-62.2 %; mediana de −1 R en los cuatro | `verify_b_crypto.py` |
| B08 | M1 en ETH +21.8 pb, Holm 0.013; BTC +12.0; coincide con Shen et al. (E4) | Confirmado | ✅ (bruto) | Robusto a una vela de retraso (+20.2 pb, t 3.59), a salir antes y a la winsorización; sin el 1 % mejor, +13.3 (t 2.46); positivo todos los años. BTC frágil. Shen et al.: coincidencia solo cualitativa. El neto taker incluye el 0. Base de C13 | `verify_b_crypto.py` |
| B09 · H3 | M1 se probó sin stop; la versión con stop es otra estrategia | Confirmado | — | El docstring de `c_momentum.py` lo dice. Prueba pendiente (§9) | `09_cripto/c_momentum.py` |
| B10 | 1 509 sesiones; FOMC 3.2 % e IPC 4.7 % | Confirmado | — | 48/1 509 y 71/1 509. Fechas de 2020-25 coherentes con los calendarios oficiales; las de 2026, sin comprobar | `verify_b_crypto.py` |
| B11 | FOMC: ETH BRK −0.145 R; M1 BTC −36 pb; vela ×3.73 (B2) | Confirmado, cifras selectivas | ⚠️ | Con n 48 nada es significativo y BTC DIR da +0.331 R. Lo robusto es la vela ×3.73 [2.96; 4.68]: veto por riesgo, no por edge invertido | `verify_b_crypto.py` |
| B12 | IPC: M1 −23/−43 pb; vela ×2.89 (n 71) (B3, F5) | Confirmado | ⚠️ | t −0.91/−1.43; la vela se midió con n 70. El ORB no empeora (BTC DIR +0.366 R). F5 es prudencia | `verify_b_crypto.py` |
| B13 | Terciles de volatilidad (B4, D5) | Confirmado, ejemplos selectivos | ⚠️ | En M1 de ETH el tercil alto supera al bajo; en ETH DIR y BTC BRK gana el medio; nada significativo y fuera de Holm | `verify_b_crypto.py` |
| B14 | SMA50: en M1 los días bajistas dan +19.2/+36.9 pb (B5, C5) | Confirmado | ⚠️ *post hoc* | El t 3.97 es uno de ~2 800 t sin corrección | `verify_b_crypto.py` |
| B15 | Inside day en cripto (B6, D3) | Confirmado | ⚠️ | p de filtro 0.126/0.106: no se distingue del azar | `verify_b_crypto.py` |
| B16 | Gap de NY en cripto: el filtro rinde peor que el azar (B7) | Confirmado | 🗑️ positivo · ⚠️ inverso | p de filtro 0.78-0.98. El inverso (sin gap) da p 0.021, y también aparece en BTC BRK (0.019) y SOL BRK (0.025), sin corrección | `verify_b_crypto.py` |
| B17 | Fin de semana con el 61-80 % de la volatilidad; sin efecto lunes (B8, F11) | Confirmado | ✅ (no operar) | BTC 0.70, ETH 0.76, SOL 0.80; el ORB UTC del fin de semana pierde con t de −3.0 a −5.1 | `verify_b_crypto.py` |
| B18 | Con F ≥ 0.03 % la hora siguiente sube +8.1 pb en BTC (B9) | Confirmado con omisión | ⚠️ | ETH +13.9 (t 2.49) y SOL +22.7 (t 2.82) van en el mismo sentido: sube, al revés de "crowding → caída". Funding sin verificar | `verify_b_crypto.py` |
| B19 | Shocks ≥ 4σ: continuación tras subidas; rebote débil tras caídas (B10, D9, E8) | Confirmado con matices | ⚠️ | Fade a 24 h de BTC con Holm 0.068, no < 0.05; continuación concentrada en 2020-21; el rebote de SOL a 4 h sobrevive a Holm (0.023) y da +51 pb en 2024-26, subperiodo que el borrador omitía | `verify_b_crypto.py` |
| B20 | Ventanas de liquidación del funding (B11) | Confirmado | 🗑️ | +0.14 frente a +0.39 pb; neto taker de −7 a −14 pb | `verify_b_crypto.py` |
| B21 | El hueco del CME se rellena igual que un placebo; el fade pierde −0.269 R (§1.4, §4.7) | **Refutado en parte** | 🗑️ (el fade) | Igual solo en huecos pequeños. Los ≥ 0.25 ATR se rellenan más que el placebo, pero después de extenderse (un stop simétrico salta antes en el 59-66 %). El fade sigue siendo basura. §1.4 reescrito | `verify_b_crypto.py` |
| B22 | ORB de las 00:00 UTC: neto taker de −0.43 a −0.94 R | Confirmado | 🗑️ | Entre semana el bruto es ≈0; la pérdida viene del fin de semana y de stops estrechos frente al coste | `verify_b_crypto.py` |
| B23 | Gao y Shen en cripto: ±1 pb | Confirmado | 🗑️ | La versión de Shen es un análogo: ellos definen el día por volumen | `verify_b_crypto.py` |
| B24 | Ninguna hora sobrevive a Holm | Confirmado | 🗑️ | p mínimo de Holm: BTC 0.334, ETH 0.23, SOL 1.0 | `verify_b_crypto.py` |
| B25 | Day trading en spot: todo negativo por 15-20 pb de comisión | Confirmado | 🗑️ | 19-24 pb con slippage = 0.23-0.51 R; además, en spot no hay cortos | `verify_b_crypto.py` |
| B26 | T3: Sharpe 0.411, MaxDD 18.22 %, DSR 0.372 (E5) | Confirmado | ⚠️ | El 0.329 con costes ×2 es de la familia TREND (que eligió T1), no de T3; el DSR de 0.372 es con N = 21 | FINAL_REPORT |
| B27 | La tendencia diaria tiene evidencia robusta por su drawdown (16-19 % frente a 67 %) (§0) | **Refutado** | ⚠️ | BTC con volatilidad objetivo del 15 %: MaxDD 23.5 % y Sharpe 0.521, más que T3; unos 43 de los 49 puntos de reducción se deben a la menor exposición. §0, E5 y C6 corregidos | `verify_b_crypto.py` (`trend_dd`) |
| B28 | BRK4H no aguanta costes ×2 (E6) | Confirmado | ⚠️ | Spot 0.368 → −0.061; perp 0.206 → −0.129 | FINAL_REPORT, PLAN |
| B29 | CARRY: Sharpe 0.145, PBO 1.000, 10 días para cubrir el coste (E7) | Confirmado (cifras) | 🔒 | Aritmética correcta; BIS WP 1087 confirmado; el survey de 2025 no se verificó. Sin funding verificado no es comprobable | FINAL_REPORT |
| B30 | Solo CARRY tuvo A_k > 0 | Confirmado | — | A_k +1.647 con 3 celdas y PBO 1.000 | FINAL_REPORT |
| B31 | Literatura de tendencia y "réplica independiente" del 16.9 % (D6) | Confirmado con omisiones | ⚠️ | Zarattini-Pagani-Barbon, Li et al. y Hudson-Urquhart confirmados. En Hudson-Urquhart las otras criptos sí conservan predictibilidad. La réplica es una issue de GitHub inaccesible: [EVIDENCIA secundaria, no comprobable] | Búsqueda web |
| B32 | El funding se queda en 0.01 % el ~78 % del tiempo; BIS; BitMEX; FVETO 1/5 (D8) | Incierto | 🔒 | BIS, BitMEX y FVETO confirmados. El ~78 % lo contradicen los datos locales (BTC exacto en 0.0100 % el 32.5 %, máximo trimestral 59 %), aunque estén sin verificar | `verify_b_crypto.py` |
| B33 | Selectores: HMM 1.74 frente a 0.78; quitar el ADX mejoró (D10) | Incierto | 🗑️ | La cifra del HMM sale de un repositorio de GitHub; el mecanismo es correcto; lo del ADX está confirmado; la ausencia de estudios no es comprobable | FINAL_REPORT |
| B34 | Pullback de 1-4 h (De Nicola 2021) (E9) | Confirmado | ⚠️ | El artículo existe (PDF no leído). Tensión con la continuación tras subidas extremas. Sin probar | `02_mean_reversion.md` |
| B35 | Panel: REGIME 2/5 y FVETO 1/5; filtro de funding p 0.030 → 0.091 tras Holm | Confirmado | — | FINAL_REPORT | FINAL_REPORT |
| B36 | T3 con 10 monedas necesita ≥ ~200 USD | Incierto | 🔒 | Sin script. Con volatilidad objetivo el peso medio es ~3 % por moneda, así que hacen falta ~650 USD. El mínimo de 5 USD sigue sin verificar | `verify_b_crypto.py` (estimación) |
| B37 | Basura y folklore: velas, Supertrend/MACD/ADX, SMC, Urquhart 2017, SSRN 6701738, pairs (§4.7) | Confirmado | 🗑️ | IEEE BigData 2021 (el Harami sale algo útil en la versión de autor) y Urquhart 2017 confirmados. SSRN 6701738 no aparece: [VERIFICAR]. Pairs no re-verificados | Búsqueda web |
| B38 | Datos de cripto: 15 min sin relleno, sha256 coincidentes, funding 00/08/16, BNB fuera (§3) | Confirmado con omisión | — | SOL tiene el 98.96 % del funding en 00/08/16; BNB 49.8 % de ceros. Omisión añadida: la fuente es de terceros, su parquet no coincide con su manifiesto y no se contrastó con data.binance.vision | `verify_b_crypto.py` |
| B39 | Sesgo de supervivencia: faltan LUNA, FTT y SRM | Confirmado | — | Pesa más en SOL y altcoins (por ejemplo, el rebote de SOL tras shocks) | — |
| B40 | Binance Demo Trading; host de la demo de futuros [VERIFICAR] (§7.6) | Confirmado | — | La documentación da `demo-fapi.binance.com`; el código usa `testnet.binancefuture.com`, sin confirmación oficial. La demo de futuros no tiene TWAP, grid ni exportaciones; la de spot, ni bots ni copy trading | Búsqueda web |
| B41 | El coste en R de US100 es de 4 a 27 veces menor que el de BTC (C9) | Confirmado (aritmética) | — | Depende de costes de US100 que son una cota optimista | `catalog_arithmetic.py` |
| H2 | La entrada maker del ORB-BRK se llena sobre todo en rupturas que fallan; netos maker y mixto optimistas (E3, C4) | Confirmado, peor de lo dicho | 🗑️ (ruptura con maker) | Simulación de E3: llenado del 26.8-27.2 % de las sesiones; ETH −0.027 R por sesión, BTC +0.001. La dirección con límite al cierre del rango se llena el 97-98 % (ETH +0.119 R, BTC −0.002). Albers et al. lo documentan en BTCUSDT. C4 pasa a 🗑️ y nace C4b | `verify_b_crypto.py` |

## C · Riesgo, costes, salidas y noticias

| ID | Afirmación (sección del borrador) | Veredicto | Nivel | Razón y cambio en el catálogo | Reproducción |
|---|---|---|---|---|---|
| C01 | Ida y vuelta: US100 0.35-0.64 pb (1.6 en FOMC); USDT-M 4/9/14 pb; spot 15-20 pb (19-24 con slippage) | Incierto (US100) | — | Cripto confirmado (FAQ de comisiones de Binance; sumas reproducidas). US100 sin script, sin slippage y con el spread de apertura más ancho (≈1.5-1.7 pb, fuente débil); el 1.6 pb de FOMC supera la puerta de 1.5 pb. US100 queda como cota optimista y se mide en la demo | `catalog_arithmetic.py` |
| C02 | Coste real: CFD de índice 0.3-1 pb, de acción 4-12 pb, Binance 10-20 pb (§1.4) | Incierto | 🔒 | Scripts perdidos; "Binance 10-20 pb" era solo comisión y no cuadra con 4-24 pb. Sustituido por las cifras de C01 | — |
| C03 | Stop mínimo para coste/R ≤ 0.10: 40/90/140/240 pb (F1) | Confirmado | — | 240 pb es spot sin BNB (190 con BNB). Con coste mixto solo el 16-43 % de las sesiones tiene stop ≥ 90 pb | `verify_c_risk_exits.py` |
| C04 | Puertas de coste del veredicto: coste/R ≤ 0.10, spread ≤ 2× la mediana, US100 ≤ 1.5 pb (F1, F2) | Confirmado | ✅ | Son decisiones del panel, no un cálculo (sin †). La contradicción con FOMC (1.6 pb) desaparece con el veto de día completo | RESUMEN §6 |
| C05 | Stop implícito de US100 ≈32 pb (E1, S2) | Incierto | — | Solo encaja con la ruptura en QQQ 2024-26 (29.8 pb). En SPY 2001-26 es de 12.7-17.1 pb y en QQQ DIR de 23.4 pb: sobrestimaba el stop 1.4-2.5x e infravaloraba el coste en R | `verify_c_risk_exits.py` |
| C06 | Stop mediano del ORB de cripto 47/65 y 56/81 pb; coste 0.049-0.085 R maker y 0.17-0.30 R taker | Confirmado | — | Es el coste al stop mediano; la media por operación es mayor: 0.058-0.115 R maker y 0.20-0.40 R taker | `verify_c_risk_exits.py` |
| C07 · C08 | Presupuesto anual: BTC DIR 75.5 R bruto frente a 101.0 taker; ETH BRK 62.4 frente a 51.3 | Confirmado | — | Aritmética reproducida. El escenario maker es inalcanzable (salidas taker). ETH BRK con la regla en vivo: IC mixto [−0.004; +0.225] | `verify_c_risk_exits.py` |
| C09 | US100: ≈21 R de bruto al año frente a 1.4-2.5 R de coste (E1) | Incierto | — | Mezclaba el bruto de SPY (stops de 12.7-17.1 pb) con un coste en R a 32 pb: el coste real es ≈2x. Cifras nuevas: ORB-15 19 R frente a 2.1-5.3 R | `arith_post_verificacion.py` |
| C10 | Puerta F1 en cripto: con taker pasa el 6-19 % con bruto ≤ 0; con maker el 58-90 % | Confirmado | ⚠️ (F1 en cripto) | Con coste mixto pasa el 16-43 %, y el quintil de stops anchos tiene bruto ≈0: F1 elimina las sesiones con edge. No se usa en el ORB de cripto | `verify_c_risk_exits.py` |
| C11 | Las salidas son taker: 9 pb mixto frente a 4 maker y 14 taker | Confirmado | — | Consecuencia añadida: en un ORB el maker puro no existe | `catalog_arithmetic.py` |
| C12 | Albers et al. (arXiv 2502.18625): llenado maker con correlación negativa | Confirmado | — | 232 897 órdenes maker en el perpetuo BTC USDT-M | Búsqueda web |
| C13a | Nocional al stop mediano de 0.25-0.53× (US100 0.63×) | Confirmado | — | Con los stops medidos en QQQ, US100 da 0.67× (ruptura) y 0.85× (dirección) al 0.20 % | `verify_c_risk_exits.py` |
| C13b | "No hace falta apalancamiento" (P1, C4) | **Refutado** | — | Sin F1, el nocional pasa de 1x en el 12-20 % de las sesiones de BTC DIR (máximo 8-10x) y en el 18-55 % de los días de US100. P1 va siempre con P3 y P4 | `verify_c_risk_exits.py` |
| C14 | Riesgo 0.20 %, tope 0.25 %, techo en código 0.5 % | Confirmado | ✅ | Decisión del panel; en cripto choca con P4, así que allí se usa ≤ 0.10 % | RESUMEN §6 |
| C15 | Kill-switch −2 %/−5 % y 10 %/20 % | Confirmado | ✅ | Constitución III. Sin P3, la peor operación fue de −6.6 R (1.6 % del capital al 0.25 %) | `verify_c_risk_exits.py` |
| C16 | Topes: ≤ 3x aislado; 35 %/20 %/60 %; el broker permite 20x | Confirmado | ✅ | Añadido el detalle del config: 1.5x en BTC/ETH y 1x en altcoins | `config/risk_limits.yml` |
| C17 | Kelly ≤ 0.25 sobre la mitad del edge; fracción defendible 0 | Confirmado | ✅ | P4 con el neto mixto: BTC DIR 0.05 %, ETH DIR 0.14 %, BTC BRK 0.17 %, ETH BRK 0.26 %, por debajo del 0.20-0.25 % que usaba C4 | `verify_c_risk_exits.py` |
| C18 | Volatilidad objetivo (Harvey et al.; Cederburg et al.) | Confirmado | ✅ | Control de riesgo, no alfa | Búsqueda web |
| C19 | MIN_NOTIONAL de BTCUSDT ~100 USDT; capital de 188-326 USDT | Confirmado | — | Anuncio de Binance del 2023-11-02; hay que leerlo en `exchangeInfo` | Búsqueda web |
| C20 | ETH con 100 USD y 0.25 %: 44/31 USDT | Confirmado con matices | — | El mínimo de ETHUSDT es 20 USDT. Con stops > 125 pb no se opera; con stops < 25 pb hay apalancamiento | `verify_c_risk_exits.py` |
| C21 | US100 con 0.01 lotes y 100 USD = 2.82x | Confirmado | — | Muchos brokers tienen lote mínimo de 0.1 en índices (≈28x); 0.01 lotes con un stop de 32 pb arriesgan ≈0.9 % | Aritmética |
| C22 | Mínimo de spot ~5 USD | Incierto | 🔒 | Solo un ejemplo de Binance Academy; hay que leer el filtro NOTIONAL | Búsqueda web |
| C23 | Con 100 USD, −5 % ≈ 5 USD y 20 % ≈ 20 USD | Confirmado | — | Aritmética | — |
| C10 · op. 1 | B&H/DCA de BTC con los 100 USD es compatible con los límites | **Refutado** | 🗑️ tal cual | BTC cae ≥ 5 % 14.6 días al año y todas las ventanas de 1 año rompen el 20 %. Solo cabe con ≤ 26 % del capital en BTC o ≤ 18 % en ETH. C0 y C10 corregidas | `verify_c_risk_exits.py` |
| C24 | Heimer y Simsek: −40 % de pérdidas en forex | Confirmado con matiz | — | Se refiere a los operadores con alto apalancamiento afectados por el tope, no a todo el forex | Búsqueda web |
| C25 | Kaminski y Lo 2014: el stop resta en paseo aleatorio y suma con momentum | Confirmado | — | Journal of Financial Markets 18:234-254 | Búsqueda web |
| C26 | Desviación de 1.5-3.5 R con medias de 0.17-0.36 R: el edge vive en la cola | Confirmado, más fuerte | — | Desviación de 2.36-3.53 R; mediana −1 R; el 5 % mejor aporta el 163-186 % del total; sin él, de −0.17 a −0.27 R | `verify_c_risk_exits.py` |
| C27 | Salida por tiempo: 10R o cierre (Zarattini y Aziz); 15:55; cripto 1 vela antes (S3) | Confirmado | ✅ | Salir antes baja el bruto (BTC DIR +0.089 R a 1 h, +0.300 al cierre); salir 1 vela antes cuesta 0.001-0.011 R | `verify_c_risk_exits.py` |
| C28 | Trailing Donchian y chandelier; catástrofe a 3·ATR (S4, S9) | Confirmado | ✅ diario · ⚠️ intradía | No probado en intradía | PLAN |
| C29 | Ambigüedad del 5-9 % con velas de 5 min (MSFT −0.035 frente a +0.111 R) | Incierto | 🔒 | Sin script ni datos de MSFT; coherente con C30 | — |
| C30 | Peor caso intrabarra en el 5-12 % de los ORB-BRK de cripto | Confirmado | — | 5.0-7.0 % en NY y 9.4-12.4 % a las 00:00 UTC, contados como −1 R | `09_cripto/results/b_orb.json` |
| C31 · S6 | Un objetivo fijo corta la cola que paga el edge | Confirmado | 🗑️ | BTC DIR +0.300 R sin objetivo, +0.085 con 3R, −0.014 con 1R; con 3R y taker, neto de −0.08 a −0.32 R. La plantilla prohíbe objetivos < 10R | `verify_c_risk_exits.py` |
| S5 | Breakeven: sin evidencia y más salidas por ruido | Confirmado | ⚠️ | Baja el bruto en los 4 ORB y sube las salidas por stop 10-12 puntos | `verify_c_risk_exits.py` |
| C32a | FOMC: SPY ×4.40; ORB −0.366 R frente a +0.067 R; BTC ×3.73 (U4, F4) | Confirmado | ✅ | SPY 2020-26 (45 FOMC): ×4.34 [3.49; 5.31]; ORB-5 de dirección −0.61 R frente a +0.105 R | `verify_c_fomc_spy.py` |
| C32b | Basta con no entrar desde las 13:30 y estar plano a las 13:55 (F4, playbook) | **Refutado** | ⚠️ (veto parcial) | Plano a las 13:55, el ORB aún pierde −0.53 R (dirección) y −0.34 R (ruptura). F4 pasa a veto de día completo y se corrige la fila 2 de los dos playbooks. Muestra pequeña: se preregistra | `verify_c_fomc_spy.py` |
| C33 | IPC y empleo ×6.8 en el pre-market; 12 IPC al año | Incierto | 🔒 | El ×6.8 no tiene script; en 2025 no hubo IPC de octubre | — |
| C34 | Datos de las 10:00 ×1.57; discursos de la Fed ×2 | Incierto | 🔒 | Sin calendario ni script en el repo. F6 y N2 pasan a 🔒 | — |
| C35 | Las velas de evento son de 3 a 7 veces el rango normal | Confirmado como resumen | — | Mezcla rango y volatilidad, y los datos de las 10:00 y los discursos quedan por debajo de 3: §2.2 dice ahora de 1.5 a 7 | `verify_c_fomc_spy.py` |
| C36 | El 75 % de los 100 mayores movimientos de 5 min no estaba programado | Incierto (coherente) | ✅ (F8) | Cota en SPY 2020-26: el 80 % cae fuera de las ventanas de FOMC e IPC; 85 de los 100 son de 2022 y 2025 | `verify_c_fomc_spy.py` |
| C37 | Sorpresa de empleo y gap (+0.51/−0.37); BTC solo reacciona al IPC (N4) | Confirmado | 🗑️ | NY Fed SR 1052 confirmado; las correlaciones necesitan datos de consenso que no hay: no comprobables | Búsqueda web |
| C38 | Fear & Greed: ~50 % sale del precio; multiplicador; "comprar el miedo" (N6, N7) | Confirmado | ⚠️ N6 · 🗑️ N7 | Entre el 50 y el 60 % de los pesos sale del precio; el análisis de julio de 2026 existe pero su método no está verificado; el multiplicador no se ha probado | Búsqueda web |
| C39 | Redes sociales; Santiment gratis con 30 días de retraso (N9) | Confirmado | 🗑️ | El plan gratis excluye los últimos 30 días y da ~1 año de historia | Búsqueda web |
| C40 | Ratio L/S de 30 días; OI sin aviso en 7 cascadas (N10, N11) | Confirmado | 🔒 | Documentación de Binance; arXiv 2607.27070 (preprint) | Búsqueda web |
| C41 | Calendario macro: 48 FOMC y 71 IPC; pico de rango en el 83-87 % | Confirmado | — | Contraste nuevo: las 45 fechas de FOMC con datos de SPY muestran el pico de las 14:00 (≥ 1.5x; ≥ 2x en el 93 %) | `verify_c_fomc_spy.py` |
| C42 | Porcentaje de decisión: 80.5 % con gap; acciones 37-41 % | Incierto | 🔒 | Se perdieron los scripts, la regla D1-D9 y la calibración; un 80.5 % implicaba ~20 % de probabilidad de esperanza ≤ 0; en tensión con el principio VIII. Retirado del catálogo | — |
| C43 | Con 7 configuraciones se espera un Sharpe > 1 en 2 años aunque el real sea 0 | Confirmado | — | Máximo esperado de 1.352σ, un Sharpe anual de 0.96 en 2 años; 1.92 años para llegar a 1 | `verify_c_risk_exits.py` |
| C44 | El listón es t ≥ 3 (Harvey, Liu y Zhu 2016) | Confirmado | — | RFS 2016, para factores nuevos | Búsqueda web |
| C45 | Gate y situación: DSR 0.372; ningún neto taker excluye el 0 | Confirmado, redacción corregida | — | Debe decir "ningún neto taker **positivo**": hay netos taker negativos que excluyen el 0 | `09_cripto/results/e_summary.json` |
| C46 | Potencia de la demo: t 0.06-0.47 tras 4 semanas; 450-49 749 operaciones para t = 3 | Confirmado | — | Para un test preregistrado basta t ≈ 2 (448 y 367 operaciones en bruto). La tabla se amplió con las combinaciones nuevas | `catalog_arithmetic.py`, `arith_post_verificacion.py` |
| C47 | Éxito de la demo: 4 semanas sin incidencias, fills dentro de 2σ; el P&L no cuenta | Confirmado | — | FINAL_REPORT §(b) | FINAL_REPORT |
| C48 | Dinero real escalado: nivel A tras la demo, o B más 3 meses de paper | Confirmado | — | La constitución solo exige ≥ 4 semanas de demo o paper; lo demás es del PLAN | Constitución, PLAN |
| C49 | En `day-trader-skill`, el PASS de riesgo no estaba en el camino de la orden | Confirmado | — | Commit 3d0f4ef: `ticket.py` no habla con el broker, el LLM envía la orden y `check.py` acepta `--now`, `--today` y `--config`. Etiqueta cambiada: es una auditoría, no un cálculo | Repo original |
| C50 · P7 | Presupuesto conjunto ≤ 0.5 %; la correlación no se ha medido | Confirmado y medido | ✅ | QQQ como proxy: Spearman 0.45 [0.37; 0.52] con BTC y 0.46 [0.39; 0.53] con ETH; R de los ORB 0.08-0.15; P(pierden los dos) 0.50-0.55 frente a 0.48-0.53 | `verify_c_risk_exits.py` |
| C51 | MT5: sin entradas en los primeros 60 s, última a las 22:30, plano a las 22:55, tick ≤ 5 s | Confirmado | — | `03_metatrader5.md` (OPINIÓN calibrable) | `03_metatrader5.md` |
| S1 | Stop en el exchange: `STOP_MARKET` reduceOnly en futuros, `STOP_LOSS` en spot | Confirmado | ✅ | Desde ~2025-12 va por `POST /fapi/v1/algoOrder` (por `/fapi/v1/order` devuelve −4120); en spot hay que confirmar `STOP_LOSS` por símbolo | Búsqueda web, PLAN |
| C4 · seg. | C4 acota riesgo y apalancamiento con P1 y P5, sin F1 ni P3 | **Refutado** | 🗑️ (C4) | El coste llega a 6.6 R y el nocional a 8-10x; P4 exige 0.05-0.26 %. C4 pasa a 🗑️; C4b usa P3 (1.5x) y 0.10 % | `verify_c_risk_exits.py` |

## v0.3 · Estado de los huecos de la crítica (H01-H35)

**Fecha:** 2026-12-02. **Alcance:** los 35 huecos de `CRITICA_v02.md`. **Resultado:** el catálogo v0.3 los recoge
todos; 30 quedan cerrados y 5 parciales. Ninguno queda abierto.

**Estados:**
- *cerrado*: el hueco ya no existe, y la columna "Evidencia" dice qué archivo lo prueba;
- *parcial*: se hizo lo que se podía hacer desde este contenedor; la última columna dice qué falta y por qué;
- *abierto*: no se hizo (no hay ninguno).

**Ensayos.** Un ensayo es cada configuración probada sobre datos; cuantos más se prueban, más fácil es encontrar un
resultado bueno por azar. El log de day trading suma **N = 259** (`data/trials/daytrade/`; N alto 294; con los 21 del
motor diario de cripto, 280 en todo el proyecto) [CÁLCULO, `python3 -I
docs/daytrade/research/11_cripto_pendientes/trials_daytrade.py`]. El editor de la v0.3 no registró ningún ensayo: solo
reescribió textos con las cifras de los informes.

**Comprobaciones del 2026-12-02** [CÁLCULO]: `python3 -m pytest tests/daytrade -q` da 95 aprobados;
`python3 docs/daytrade/catalogo/validar_combinaciones.py` da "6/6 combinaciones válidas" con N del log 259; y
`python3 -I scripts/build_calendars.py check` da "OK: calendarios válidos hasta 2027-12-31".

| Hueco | Qué faltaba | Estado | Evidencia | Qué se hizo · qué queda y por qué |
|---|---|---|---|---|
| H01 | Los calendarios habían caducado: el fallo seguro bloqueaba todas las sesiones | parcial | `config/calendars/` (`meta.json`, `README.md`); `scripts/build_calendars.py check`; catálogo D1 y §9.5 | Regenerados con `exchange_calendars` 4.11.1: válidos hasta el 2027-12-31, con revisión antes del 2027-01-02. Las 59 filas del FOMC están verificadas en federalreserve.gov. **Queda:** 21 fechas de IPC y 21 de NFP en estado "verificar", porque bls.gov devuelve 403 a este contenedor (cuentan como evento real, así que el veto se aplica igual); el IPC de septiembre de 2027, el 14 o el 19 de octubre [VERIFICAR]; y que el motor llame a `check` cada día (spec 011, que aún no existe) |
| H02 | S7 contradecía al código del kill-switch | cerrado | `DE_LA_MESA_AL_MOTOR.md` §2; `config/daytrade_risk.yml` (`flatten_closes_all_intraday: true`, `flatten_keeps_daily_spot_longs: true`); catálogo S7 | S7 recoge la decisión del usuario del 2026-12-02 y dice qué hace hoy el código: solo cierra lo apalancado (L > 1) y los cortos. Cerrar todo lo intradía es un requisito de la spec 006. Alinear el texto de la constitución (principio III) lo decide el usuario |
| H03 | Plantilla en texto libre; "la plantilla que el motor ejecuta" era inexacto | cerrado | `combination.schema.json` v2 (con tipos); catálogo, cabecera y §6.0; `COMO_DISENAR_COMBINACIONES.md` | Reglas y parámetros con campos de tipo fijo que el validador comprueba. El catálogo y la guía dicen que la plantilla es un documento de preregistro hasta la spec 006 |
| H04 | Faltaba "qué existe y qué hay que construir" | cerrado | `DE_LA_MESA_AL_MOTOR.md` §1; catálogo, Mesa, pregunta 5, y §7.1 | Pieza por pieza, con las specs y su criterio de hecho. Que el motor no exista todavía es trabajo pendiente, no un hueco del catálogo |
| H05 | El gate de §7.5 era el del motor diario de cripto | cerrado | `GATE_INTRADIA.md`; catálogo §7.5 | Gate intradía preregistrado: niveles A, B y C, y dos miradas con límites de O'Brien-Fleming. Si el nivel B puede llevar a dinero real lo decide el usuario |
| H06 | Sin respuesta a "¿cuándo se opera con dinero?" | cerrado | `catalogo/results/rentabilidad_y_potencia.md` §6; `GATE_INTRADIA.md` §7; catálogo, Mesa, pregunta 4 | Dinero real por el edge: no antes de 2031, y solo en Binance. Mientras tanto, C0, C10 y la demo |
| H07 | No había log de ensayos de day trading | cerrado | `data/trials/daytrade/` (README y 4 archivos jsonl); `research/11_cripto_pendientes/trials_daytrade.py` | N = 259. Las plantillas citan `trials_n: 259` y el validador comprueba el log |
| H08 | No había config de riesgo de day trading | cerrado | `config/daytrade_risk.yml` | Los valores salen del catálogo y el validador los lee. Siguen con `user_confirmed: false` hasta que el usuario los confirme |
| H09 | Sin veredicto sobre "¿conviene Binance?" | cerrado | Catálogo, Mesa, pregunta 1 | Veredicto por modalidad: spot intradía no; futuros solo ETH, como hipótesis en demo; T3 solo para validar la ejecución; carry sin ventaja. Con dinero real, hoy, C0 o C10 |
| H10 | Sin rentabilidad en % del capital al tamaño prescrito | cerrado | `catalogo/rentabilidad_y_potencia.py`; `results/rentabilidad_y_potencia.md`; catálogo, Mesa, pregunta 3 | % al año con IC95, frente a C0, en 100, 1 000 y 10 000 USD, y % de operaciones ejecutables. No es un ensayo |
| H11 | Sin veredicto sobre elegir la estrategia según el mercado | cerrado | Catálogo, Mesa, pregunta 2, y §6.12 | Hoy se reduce a "operar, no operar o mitad de riesgo", y el catálogo explica por qué |
| H12 | Stop de catástrofe y llenado maker de C13 sin probar | cerrado | `research/11_cripto_pendientes.md` §3; `11_cripto_pendientes/results/p1_c13_c4b.md` | Probados como ensayos preregistrados, junto con C4b en las mismas condiciones. C13 pasa a "versión por defecto" con tres avisos. Su reproducción independiente es un pendiente aparte (catálogo §9.3) |
| H13 | BNB y XRP eran comprobables y no se habían probado | cerrado | `11_cripto_pendientes.md` §4; `results/p2_bnb_xrp.md`; catálogo D7, E3 y E4 | BNB ⚠️ y XRP 🗑️. Las demás monedas del top 10 siguen 🔒: no hay datos intradía locales |
| H14 | Datos de 15 min sin contrastar con la fuente oficial | cerrado | `catalogo/CONTRASTE_DATOS_OFICIALES.md` | OHLC y funding idénticos a data.binance.vision en los 5 perpetuos. Fuera del catálogo queda una consecuencia: la exclusión de BNB en `config/research.yml` ya no se justifica por la calidad del dato |
| H15 | Gap de US100 ambiguo (ATR de velas de 24 h o de la sesión regular) | cerrado | `combination.schema.json` (`atr_definition`: `atr14_rth_wilder`, `cfd_rth_open_m1`, `cfd_rth_prev_close_m1`); validador; catálogo U1 y D2 | Una sola definición, sobre la sesión regular. El validador rechaza otra en MT5 |
| H16 | No se identificaban muestras sin tocar | parcial | `catalogo/HOLDOUT_LOCK.md` | Bloqueados, sin mirar: spot de BTC y ETH en 15 min de 2017-08 a 2020-08, y los perpetuos de BTC y ETH desde el 2026-09-11 (solo control estructural; no es un ensayo). **Queda:** US100 posterior a 2023-09; desde este contenedor no hay ruta (Dukascopy está bloqueado). La vía es exportar las velas M1 del broker desde la demo |
| H17 | La demo puede no medir lo que se le pide | parcial | `DE_LA_MESA_AL_MOTOR.md` §4; catálogo §9.6 y §9.8 | Lista de lo que la demo puede no medir y prueba de humo del primer día. **Queda:** confirmarlo en una demo real (llenado maker, slippage de las órdenes stop, `algoOrder` y post-only); no hay cuenta demo en este contenedor |
| H18 | Faltaban las precondiciones de credenciales del principio VI | cerrado | `DE_LA_MESA_AL_MOTOR.md` §11; catálogo §7.1 | Claves separadas por entorno, sin permiso de retiro, con lista de IP, y rotación antes del dinero real. Hacerlo es tarea del usuario |
| H19 | El validador no tenía tests y faltaba la revisión de 5 perspectivas | parcial | `tests/daytrade/` (95 tests en verde); catálogo §7.1, paso 2, y §9.4 | **Queda:** la revisión de 5 perspectivas de las seis plantillas y del catálogo. La pide el principio VII antes del preregistro, y no la puede hacer el editor, que escribió los textos |
| H20 | Duplicaciones que ya divergían | parcial | `catalogo/niveles.yml` (fuente única que leen el validador y los tests); catálogo S7 y F5; banner de `RESUMEN_INVESTIGACION.md` | Los niveles salen de un solo archivo, S7 sigue la decisión del usuario y el texto de F5 está unificado en el catálogo. RESUMEN lleva un aviso "SUPERADO" con las cifras refutadas, en vez de moverse a `docs/archive/`. **Queda,** fuera de las rutas del editor: el aviso de F5 del validador y el comentario de `config/daytrade_risk.yml`, y su `source_catalog`, que aún cita la v0.2 |
| H21 | Sin regla de retirada por combinación | cerrado | `DE_LA_MESA_AL_MOTOR.md` §6; `combination.schema.json` (`retirement`) | Condiciones objetivas que retiran una combinación en vivo |
| H22 | Capital consolidado sin definir | cerrado | `DE_LA_MESA_AL_MOTOR.md` §7; `config/daytrade_risk.yml` (`never_sum_demo_and_real: true`, `reference_capital_usd`) | Demo y real nunca se suman; capital de referencia por plataforma y modo; corte a las 00:00 UTC. El capital de referencia lo fija el usuario |
| H23 | Kelly (P4) sin insumos en la plantilla | cerrado | `combination.schema.json` (`sizing.kelly_p4`); `config/daytrade_risk.yml` (`kelly_p4`); validador | La plantilla lleva edge, desviación y límite inferior del IC, y el validador avisa si el techo queda por debajo del riesgo |
| H24 | Elección de versión imprecisa | cerrado | `DE_LA_MESA_AL_MOTOR.md` §8; catálogo §6.0 | C11 y C13 por defecto; el cambio de versión tiene estadístico y n mínimo fijados antes |
| H25 | Costes ambiguos en la plantilla | cerrado | `combination.schema.json` (`costs`) | Coste por lado en campos separados; `round_trip_bp` es su suma y el validador la comprueba |
| H26 | Sin criterios para elegir el broker de MT5 | cerrado | `DE_LA_MESA_AL_MOTOR.md` §10; catálogo §9.7 | Lista para elegir. La elección es del usuario |
| H27 | Faltaban tipos de día de calendario | cerrado | `research/13_indices_intradia.md` §4; `11_cripto_pendientes.md` §6 y `results/p5_h27_vencimientos.md`; `config/calendars/expiries.csv`; catálogo U5, U11-U14, B12, B13 y "No evaluados" | Medidos: opex, cuádruple hechicería, cambio de mes, víspera de festivo, vencimientos de CME y Deribit, y NFP. Ningún setup cambia de forma detectable: todos los IC95 incluyen el 0, y son anchos. No tienen detector en el esquema, así que ninguna plantilla puede usarlos. Lo no evaluado está marcado como "no evaluado" |
| H28 | Asimetría sin explicar: el IPC se veta en cripto y no en US100 | cerrado | `research/13_indices_intradia.md` §4; catálogo §6.12, U5 y F5 | Explicada en §6.12: en US100 el dato llega antes de la apertura y crea el gap que el edge necesita, y el ORB con gap no empeora de forma detectable esos días. Se vigila aparte |
| H29 | Noise area, Gao y tendencia con VWAP sin ficha | cerrado | `research/13_indices_intradia.md` §2; catálogo E11, E12 y E13 | Noise area ⚠️, a la espera de una reproducción independiente; Gao 🗑️ (≈0 desde 2014); VWAP 🗑️ (gana solo con menos de 0.3 pb de coste) |
| H30 | Sin veredicto sobre la "basura" minorista | cerrado | `research/12_basura_minorista.md`; catálogo §4.7 | Tres tablas (niveles e indicadores; setups y contextos; monedas, bots y copy trading) y diez señales de alarma. Triángulos y banderas, sin prueba propia; copy trading y canales, sin prueba directa (🔒) |
| H31 | Veredictos de basura sin prueba propia | cerrado | `research/13_indices_intradia.md` §3; `12_basura_minorista.md` §3.5 | Pivotes, Camarilla y bandas de VWAP re-probados con placebo; Bollinger y RSI en 1 minuto, medidos: pierden neto |
| H32 | Métricas solo con t, sin IC95 | cerrado | `11_cripto_pendientes/results/p4_h32_ic.md`; `research/13_indices_intradia.md` §5; catálogo D2, E1 y U1-U3 | IC95 por bootstrap de sesiones, o de Wilson en las proporciones. Lo que aún no lo tiene está marcado [VERIFICAR] (por ejemplo, la cartera de acciones de E10) |
| H33 | Reparto de P7 sin definir | cerrado | `DE_LA_MESA_AL_MOTOR.md` §9 | Reserva por prioridad a las 09:30 ET, sin prorrateo; las órdenes stop pendientes cuentan como riesgo comprometido |
| H34 | Éxito de la demo sin criterios cerrados | cerrado | `DE_LA_MESA_AL_MOTOR.md` §5 | Lista cerrada de incidencias, n mínimo por métrica y qué hacer si una métrica no reúne muestra |
| H35 | No se evaluaba mantener las ganadoras después del cierre | cerrado | `11_cripto_pendientes.md` §5; `results/p3_h35_hold_winners.md`; catálogo S12 | Probado como ensayo: +5.7 pb [−10.7; +22.4], sin efecto. S12 queda ⚠️ |

**Qué decide el usuario** (no son huecos del catálogo): confirmar `config/daytrade_risk.yml`; el capital de referencia
de cada plataforma; el broker de MT5; si el nivel B del gate puede llevar a dinero real; si se prueban C11 y C13 juntas
(K = 2) o solo C13 (K = 1); y el texto de la constitución, principio III (`DE_LA_MESA_AL_MOTOR.md` §12).
