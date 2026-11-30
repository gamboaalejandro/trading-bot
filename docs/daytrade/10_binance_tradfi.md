# Binance TradFi: instrumentos, riesgos y universo de activos

Fecha: 2026-11-30. Rama: `feature/eval-tradingagents-tradfi`. Es la tarea D de la evaluación de
TradingAgents y TradFi.

**Preguntas.**
1. ¿Qué productos TradFi ofrece Binance a finales de 2026 y con qué condiciones?
2. ¿Se puede operar en Binance lo que estudiamos para MT5 (US100 y megacaps tecnológicas)? ¿Qué
   cambia?
3. ¿Qué datos históricos hay y cómo se consiguen?
4. ¿Qué universo TradFi y qué top 10 cripto debe usar el bot?

**Respuesta corta.**
- [EVIDENCIA] En 2026 Binance pasó de 2 **perpetuos TradFi** (enero) a más de un centenar: metales,
  energía, acciones y ETF de EE. UU., acciones asiáticas y divisas. Son contratos USDⓈ-M liquidados
  en USDT y los ofrece Nest Exchange Limited, regulada por la FSRA de ADGM (Abu Dabi) [F1, F2].
  - [VERIFICAR] El número exacto no está claro: los 198 que cita Binance Research pueden ser de toda
    la industria, y los recuentos independientes dan menos (§1). Se cuenta en `exchangeInfo` con
    `contractType = TRADIFI_PERPETUAL` (§12).
  - Además lanzó **acciones de EE. UU. con un bróker** (junio), **bStocks** tokenizados (junio) y
    **opciones sobre acciones** (septiembre) [F35-F37].
- [EVIDENCIA] Casi todo lo que estudiamos para MT5 existe como perpetuo: QQQ, NVDA, AAPL, MSFT,
  GOOGL, AMZN, META, TSLA, AMD y AVGO, y también SMH, con poca liquidez (§7.1). **No encontré un
  perpetuo del índice US100; solo del ETF QQQ** (es ausencia de evidencia: se confirma en
  `exchangeInfo`).
- [CÁLCULO] **El coste destruye el nicho que tenemos.**
  - En un ORB-5 sobre QQQUSDT, las comisiones solas cuestan 4-8 pb ida y vuelta, es decir,
    0.125-0.25 R. El CFD US100 cuesta 0.011-0.020 R.
  - El gate de la investigación exige coste/R ≤ 0.10 e ida y vuelta ≤ 1.5 pb (§7.3).
- [CÁLCULO] **La historia es corta.** Hasta el 2026-11-27, QQQUSDT tiene unas 165 sesiones NYSE y
  TSLAUSDT, el perpetuo de acciones más antiguo, unas 211. No alcanza para el walk-forward del gate.
- [EVIDENCIA] **Hubo riesgos materiales recientes** (§5):
  - desplome de SOXL en fin de semana (2026-10-17);
  - caída del proveedor nocturno Blue Ocean (2026-10-20);
  - hackeo de Binance por unos 6.3 bn USD (2026-10-29);
  - suspensión de servicios en el EEE (2026-07-01);
  - al menos ocho cambios de reglas en diez meses.
- **Recomendación [OPINIÓN]: TradFi en Binance, "aún no".**
  - No se envían órdenes, tampoco en demo.
  - Sí se hace: registrar datos en solo lectura y llevar un **modo sombra** para QQQUSDT y un puñado
    de megacaps.
  - Fecha de revisión preregistrada: ≈ 2027-04 para costes y base; ≈ 2028-03 para cualquier prueba
    de edge en el propio perpetuo (§9).
- **Top 10 cripto:**
  - Una regla ex-ante y determinista (§10.2).
  - Mientras no se ejecute, la lista provisional es el universo spot de la investigación: BTC, ETH,
    BNB, SOL, XRP, ADA, DOGE, AVAX, LINK y DOT [VERIFICAR con la regla].

## Cómo leer este documento

- **Etiquetas:**
  - **[EVIDENCIA]**: dato con fuente. `[Fn]` remite a la lista de Fuentes del final.
  - **[CÁLCULO]**: cuenta propia; se indica cómo.
  - **[OPINIÓN]**: juicio argumentado.
  - **[VERIFICAR]**: no confirmado, o con fuentes que se contradicen.
- **Cómo se investigó:** con búsqueda web y con el SDK oficial de Binance.
  - Desde esta sesión no resuelven `www.binance.com`, `developers.binance.com`,
    `academy.binance.com` ni `phemex.com`, así que no se pudo abrir ningún anuncio oficial de
    Binance. Lo oficial se leyó en el índice del buscador y en el SDK oficial
    `github.com/binance/binance-connector-python`, commit `da0538e` (2026-11-30) [F51].
  - Una verificación posterior (2026-11-30) revisó cada afirmación: lo refutado se corrigió y lo
    incierto lleva [VERIFICAR].
  - La API de Binance está bloqueada por el proxy: **no hay medición propia** de spreads,
    volúmenes ni funding.
- **Calidad de las fuentes:**
  - Casi todas son prensa especializada o agregadores que reproducen anuncios de Binance.
  - Lo que viene de Binance Research o de Binance Square es **material del propio exchange**, con
    interés en presentar bien el producto.
  - Cuando las fuentes se contradicen, se dice.
- **Parámetros que cambian:** Binance avisa de que puede ajustar apalancamiento, márgenes y funding
  según el mercado [F15]. Toda cifra de contrato vale para su fecha y se confirma con
  `exchangeInfo` y `fundingInfo` antes de usarla (§12).

## 1. Productos TradFi de Binance (a 2026-11-30)

| producto | qué es | desde | quién lo ofrece | horario | relevancia para el bot |
|---|---|---|---|---|---|
| **Perpetuos TradFi** | futuros perpetuos USDⓈ-M sobre materias primas, acciones, ETF, acciones asiáticas y FX, liquidados en USDT; no dan propiedad del subyacente | 2026-01 (XAU, XAG) | Nest Exchange Limited (FSRA de ADGM, Recognized Investment Exchange) [F2] | acciones y ETF 24/7; materias primas 24/5 desde 2026-09-15; FX 24/7 | es el único que encaja con "Futuros USDT-M" de `DECISIONES_USUARIO.md`, pero exige firmar un acuerdo aparte (§6) |
| **Acciones y ETF de EE. UU.** | más de 7 000 valores (un medio dice 8 000), sin comisión, fracciones desde 5 USD, pago con USDT, USDC o BNB | 2026-06-01 | Nest Trading (bróker de ADGM) introduce; Alpaca ejecuta, compensa y custodia [F35] | "24/5 trading", según Alpaca [F35] | [VERIFICAR] si hay API de órdenes, ventas en corto y margen. Sin cortos no sirve para ORB |
| **bStocks** | valores tokenizados convertibles 1:1 con la acción, sin comisión de conversión (la gestiona Nest Trading). Al lanzar: CRCL, MU, NVDA, SNDK y TSLA. Negociables 24/7 en spot y transferibles a BNB Chain como tokens BEP-20 | 2026-06-12 | BTech Holdings Limited (filial), folletos aprobados por la FSRA [F36] | 24/7 | [OPINIÓN] liquidez en spot desconocida y comisión de spot (0.10 %; hubo una promoción de 0 % maker al lanzar): no apto para intradía |
| **Opciones sobre acciones** | más de 1 000 acciones y ETF de EE. UU., entrega física, pérdida máxima = prima | 2026-09-01 | Nest Trading + Alpaca [F24, F37] | 09:30-16:00 ET | fuera de alcance (no hay estrategia de opciones) |

- [EVIDENCIA] Ninguno de estos productos se ofrece a personas de EE. UU. [F14, F15, F24, F35, F36].
- [VERIFICAR] **Escala del catálogo.** Las cifras no cuadran entre sí:
  - [EVIDENCIA] Binance Research escribe "198 TradFi perpetuals traded US$7.25B" alrededor del cierre
    del 2026-09-21, y en el mismo resumen: "Binance accounted for 32% of volume and 39% of industry
    open interest" [F27]. Eso sugiere que los 198 pueden ser **de toda la industria**, no solo de
    Binance.
  - [EVIDENCIA] Un recuento de OneKey daba 69 subyacentes activos en Binance el 2026-06-03 (blog de
    OneKey; URL no recogida).
  - [EVIDENCIA] De los 227 pares de futuros nuevos de 2026, en torno al 70 % siguen activos
    tradicionales, con datos de un solo analista (Maartunn) [F34]. [CÁLCULO] Serían ≈ 159.
  - Se resuelve contando en `exchangeInfo` los símbolos con `contractType = TRADIFI_PERPETUAL`
    (§12).

## 2. Perpetuos TradFi: reglas comunes

| aspecto | qué se sabe | fuente |
|---|---|---|
| Mercado y margen | USDⓈ-M, liquidación en USDT, sin vencimiento. Aparecen en la pestaña [TradFi] de Binance Futures (web, app y API) | [F1, F2] |
| Acuerdo previo | hay que firmar el acuerdo TradFi-Perps, también por API: `POST /fapi/v1/stock/contract` ("Sign TradFi-Perps agreement contract", USER_DATA, peso 50), disponible desde diciembre de 2025. DeFiLlama marca el acceso como "permissioned" | [F22, F54]; SDK: `CHANGELOG.md:988-998` (v5.0.0, 2025-12-22) y `trade_api.py:918-929` [F51] |
| Horario y sesiones | `GET /fapi/v1/tradingSchedule` (peso 5) da las sesiones del subyacente en una ventana de una semana hacia delante y una hacia atrás, contada desde el día anterior. Acciones de EE. UU.: `PRE_MARKET`, `REGULAR`, `AFTER_MARKET`, `OVERNIGHT` y `NO_TRADING`. Materias primas: `REGULAR` y `NO_TRADING`. Después se añadieron `KR_EQUITY` (2026-06-09), `CN_EQUITY` (2026-08-18), `HK_EQUITY` y `FX` (2026-09-21), todos con `REGULAR` y `NO_TRADING`. Hay stream WebSocket `tradingSession` | [F22]; SDK: `market_data_api.py:1861-1879`; `CHANGELOG.md:107, 172, 684, 1003` [F51] |
| Acciones y ETF | se negocian **24/7** aunque el subyacente esté cerrado | [F2, F7, F8] |
| Materias primas | **24/5 desde 2026-09-15 21:00 UTC**: cierran el fin de semana y se quita la pausa diaria de una hora | [F13] |
| FX | 24/7, también fines de semana y festivos, con un precio "de dos modos" fuera de horario | [F14] |
| Precio índice (acciones) | mediana ponderada de varios proveedores. Según la nota de lanzamiento, se actualiza cada segundo en horario de mercado y fuera de él queda fijo en el último valor (puede estar desfasado: ver dos filas más abajo). La sesión nocturna usa datos de un ATS nocturno: la prensa lo identifica con Blue Ocean, aunque Binance no lo nombró (§5). `GET /fapi/v1/constituents` muestra como `-1` los precios de los proveedores TradFi, así que **la composición del índice no se puede auditar por API** | [F17, F18]; SDK: `market_data_api.py:1261` [F51] |
| Precio mark | fuera de horario usa un precio suavizado con una EWMA, con un límite de desviación frente al índice. Ejemplo publicado: ±3 % en XAUUSDT; ±3 % en SOXL el fin de semana. La banda limita la **distancia** entre mark e índice, no el movimiento total del mark: en SOXL el mark cayó un 5.9 % con todos los huecos por minuto por debajo del 3 % | [F17, F20] |
| Índice fuera de horario (materias primas) | desde 2026-05-08, una EWMA ponderada por el libro de órdenes sustituye al precio fijo. Cubre oro, plata, platino, paladio, cobre, WTI, Brent y gas natural | [F12] |
| Índice fuera de horario (acciones) | [VERIFICAR] Hay señales contradictorias. Un informe dice que Binance aplicó la EWMA de libro a **todos** los perpetuos TradFi de acciones desde 2026-05-15 21:00 UTC; otra fuente lo cuenta solo para METAUSDT, de 20:00 a 08:00 UTC [F19]. Cointelegraph (2026-05-05) decía que las acciones seguían con el método fijo [F12]. En el episodio de SOXL el índice se movió en fin de semana [F20]. Si el cambio del 05-15 es general, la frase "queda fijo" de la nota de lanzamiento está desfasada | [F12, F19, F20] |
| Funding (acciones y ETF) | cada **8 h**, componente de interés **0 %**, tope **±2.00 %** por intervalo. **No** pasa a 1 h aunque toque el tope. En los primeros listados el interés no siempre era 0 %: a INTC y HOOD se les puso a 0 % desde 2026-02-03 16:15 UTC [F52] | [F16, F55] |
| Funding (metales) | XAU y XAG (y también TSLA) pasaron de 4 h a 8 h el 2026-01-30 a las 20:15 UTC+8, según un agregador que cita el aviso de Binance. [VERIFICAR] El tope de XAU/XAG de ±0.05 % solo aparece en fuentes secundarias, y el anterior varía según la fuente (±0.375 %, ±0.38 % o ±2 % al lanzar). **Riesgo de contaminación:** KuCoin publicó un aviso de su propio XAGUSDT con las mismas cifras (4 h ±2 % → 8 h ±0.05 %), y Bitget uno en sentido contrario. Se confirma con `fundingInfo` | [F4] |
| Apalancamiento máximo | acciones: 5x (TSLA al lanzar), 10x en la mayoría (fuentes secundarias), hasta 20x en algunos listados de agosto. Metales: 50x (XAU, XAG). XPT, XPD y energía: 100x. FX: 100x | [F1, F3, F5, F7, F10, F11, F14, F15, F16, F52, F53] |
| Mínimos | nocional mínimo 5 USDT en los listados de acciones de agosto. Paso de precio 0.01 y cantidad mínima 0.01 acciones según un post de Binance sobre MSTR y AMZN [VERIFICAR] | [F15] |
| Comisiones | tabla propia de TradFi Perps. Con la promoción vigente "hasta nuevo aviso" desde 2026-03-31: **usuario regular 0.0000 % maker y 0.0400 % taker**. Descuento taker del 20 % de Regular a VIP3 y del 50 % de VIP4 a VIP9 (taker VIP9: 0.0085 %). El recorte al 40 % anunciado el 2026-10-28 se canceló el 2026-11-04. Referencia cripto USDⓈ-M regular: 0.02 % / 0.05 %. [CÁLCULO] Cuadra con la tabla USDⓈ-M: 0.05 × 0.8 = 0.04 y 0.017 × 0.5 = 0.0085. [VERIFICAR] Se leyó una copia del aviso, no la página de Binance, y un tercero dice que la promoción iba del 03-31 al 05-26. La comisión real se mide con `commissionRate` (§12) | [F21] |
| Demo Trading | [VERIFICAR] No encontré ninguna fuente que diga si hay perpetuos TradFi en Binance Demo Trading o en el testnet. Se comprueba con `exchangeInfo` en `demo-fapi.binance.com` desde el PC del usuario (§12) | [F46] |
| Marcador de categoría | el SDK oficial tiene `contractType = "TRADIFI_PERPETUAL"` (v13.0.0, 2026-07-14, en `continuousKlines`), y `exchangeInfo` expone `contractType` y `underlyingType`. [VERIFICAR] en vivo que los símbolos TradFi devuelven ese valor. Para los bStocks de spot no encontré un marcador equivalente | SDK: `enums.py:62`; `CHANGELOG.md:366-371`; `exchange_information_response_symbols_inner.py:34, 75` [F51] |
| Órdenes condicionales (stops) | desde ≈ diciembre de 2025, en USDⓈ-M van por `POST /fapi/v1/algoOrder` (`algoType=CONDITIONAL`, `triggerPrice`, `workingType`, `priceProtect`). `/fapi/v1/order` ya solo documenta `LIMIT` y `MARKET`, y una condicional enviada por esa ruta devuelve `-4120` | SDK: `trade_api.py:1361-1381, 1520-1526` [F51]; [F57] |

## 3. Tabla de instrumentos

Fechas en UTC. "Sesiones" es el número de sesiones NYSE desde el lanzamiento hasta el 2026-11-27
[CÁLCULO: `pandas.bdate_range` menos los festivos NYSE de 2026, puestos a mano; recalculado con
`numpy.busday_count` y los mismos festivos, con igual resultado. Es solo una estimación; el motor
usará el calendario XNYS]. Salvo que se diga otra cosa, las fechas y el apalancamiento vienen de
prensa o de agregadores que reproducen los anuncios de Binance.

### 3.1 Materias primas y FX

| símbolo | subyacente | lanzamiento | apalancamiento máx. | funding | horario | índice fuera de horario | volumen (dato y fecha) |
|---|---|---|---|---|---|---|---|
| XAUUSDT | oro | disponible 2026-01-05; anuncio 2026-01-08 [F1, F2] | 50x [F1] | 8 h, ±0.05 % desde 2026-01-30 [F4] [VERIFICAR] | 24/5 desde 2026-09-15 [F13] | EWMA de libro desde 2026-05-08 [F12] | 2.15 bn USD en 24 h, 4.º de Binance Futures (2026-04-01) [F29] |
| XAGUSDT | plata | 2026-01-07 [F1, F2] | 50x | 8 h, ±0.05 % desde 2026-01-30 [F4] [VERIFICAR] | 24/5 | EWMA | 1.98 bn (2026-04-01) [F29]; 826 M (2026-08-19) [F28] |
| XPTUSDT, XPDUSDT | platino, paladio | 2026-01-30 [F5] | 100x [F5] | 8 h [F5] | 24/5 | EWMA | sin dato |
| COPPERUSDT | cobre | [VERIFICAR] | [VERIFICAR] | [VERIFICAR] | 24/5 | EWMA [F12] | sin dato |
| CLUSDT, BZUSDT, NATGASUSDT | WTI, Brent, gas natural | 2026-04-01, de 09:00 a 09:20 [F11] | 100x [F11] | 4 h al lanzar [F11] [VERIFICAR hoy] | 24/5 | EWMA | sin dato |
| USDBRLUSDT | dólar/real brasileño | 2026-09-21 14:00 [F14] | 100x | 8 h, tope ±0.375 % [F14]; componente de interés [VERIFICAR] | 24/7, con precio de fin de semana por libro [F14] | modo dual | sin dato. Paso de precio 0.0001 y mínimo de 5 USDT [F14] |

### 3.2 Acciones y ETF de nuestro universo tecnológico

Todas son USDⓈ-M, 24/7 y con funding de 8 h, interés 0 % y tope ±2 % [F16], salvo que se indique
otra cosa.

| símbolo | subyacente | lanzamiento | apal. máx. | sesiones | volumen (dato y fecha) | nota |
|---|---|---|---|---|---|---|
| TSLAUSDT | Tesla | 2026-01-28 14:30 [F3] | 5x al lanzar [F3] | 211 | "decenas de millones" en abril [F29] | primer perpetuo de acciones; funding de 4 h hasta 2026-01-30 [F4] |
| AMZNUSDT | Amazon | 2026-02-09 14:40 [F6] | 10x | 203 | sin dato | |
| COINUSDT, PLTRUSDT | Coinbase, Palantir | 2026-02-09 15:00 / 15:10; anuncio el 2026-02-05 [F52] | 10x [F52] | 203 | sin dato | COIN está excluido en nuestra lista; PLTR, en reserva |
| MSTRUSDT | Strategy | 2026-02-09 14:30 [F6] | 10x | 203 | "decenas de millones" en abril [F29] | excluido en nuestra lista |
| INTCUSDT, HOODUSDT | Intel, Robinhood | 2026-02-02 14:30 / 14:45; anuncio el 2026-01-30 [F52] | 10x [F52] | 208 | sin dato | INTC está en reserva. Interés del funding a 0 % desde 2026-02-03 [F52] |
| METAUSDT, NVDAUSDT, GOOGLUSDT | Meta, NVIDIA, Alphabet | 2026-03-26 14:30 / 14:40 / 14:50 [F7] | 10x [F7] | 171 | NVDA: 360 M en 24 h en un fin de semana; capturas de DeFiLlama de 47.6 a 157.4 M [F30] | índice nocturno [VERIFICAR] (§2). KuCoin listó los mismos tickers ese día (14:35): no hay que mezclar fuentes |
| **QQQUSDT**, SPYUSDT, AAPLUSDT, TSMUSDT | Invesco QQQ, SPDR S&P 500, Apple, TSMC | 2026-04-06 [F8]; hora [VERIFICAR]: las 13:30 salen de un artículo que fecha el lanzamiento en 2025. Binance ajustó los tramos de QQQ y SPY el 2026-04-21 | 10x [F8] | 165 | [VERIFICAR] un resumen da 5.94 bn para QQQ y 1.71 bn para SPY sin periodo claro [F26] | **el sustituto más cercano del US100** |
| MUUSDT | Micron | 2026-04-07 13:30 [F47] | 10x [F47] | 164 | sin dato | reserva. SNDKUSDT (SanDisk) se lanzó el mismo día, también con 10x |
| MSFTUSDT, **AVGOUSDT** | Microsoft, Broadcom | 2026-04-20, por tandas (AVGO a las 13:40); anuncio el 2026-04-16 [F9, F53] | 10x [F53] | 155 | sin dato | en la misma tanda entró BABAUSDT. Bybit y KuCoin tienen su propio AVGOUSDT: no hay que mezclar fuentes |
| AMDUSDT | AMD | 2026-05-06; anuncio el 2026-05-04, junto con QCOM y USAR [F10] | 10x [F10] | 143 | sin dato | |
| SMHUSDT | VanEck Semiconductor ETF | [VERIFICAR fecha] | [VERIFICAR] | — | captura de DeFiLlama del 2026-10-28: OI ≈ 1.18 M USD y volumen de 30 días ≈ 28 M USD [F54] | reserva; **liquidez baja**. Bybit, HTX y Gate tienen su propio SMHUSDT |
| ORCLUSDT | Oracle | [VERIFICAR existencia]: "mayo de 2026" [F34], pero el único informe encontrado sobre esa tanda (15-18 de mayo) no nombra ORCLUSDT | [VERIFICAR] | — | sin dato | reserva |
| NFLXUSDT | Netflix | [VERIFICAR existencia]: solo hay un post de la comunidad en Binance Square y un agregador sin fecha [F48]. KuCoin listó su propio NFLXUSDT el 2026-04-20 | [VERIFICAR] | — | sin dato | reserva |

[CÁLCULO] Las sesiones salen de contar días hábiles desde la fecha de lanzamiento hasta el
2026-11-27 y restar los festivos NYSE que caen en el tramo (2026-02-16, 04-03, 05-25, 06-19,
07-03, 09-07 y 11-26).

### 3.3 Otros perpetuos TradFi (contexto, no candidatos)

- **ETF apalancados**, que suman su propio apalancamiento al del perpetuo. Ejemplos: SOXL
  (semiconductores 3x) y, desde 2026-08-25 con hasta 20x, SKUU y SKDD (SK Hynix diario) y RAM
  (DRAM apalancado). En la misma tanda entraron DJT y MRNA, que no son ETF apalancados [F15, F20].
- **Otras acciones de EE. UU.:**
  - SanDisk (`SNDKUSDT`, desde 2026-04-07 [F47]): 6.87 bn USD en 24 h el 2026-08-19 (captura de
    las 09:00 UTC), el contrato con más volumen de Binance ese día, en torno al 22 % del volumen de
    SanDisk en Nasdaq [F28]. Otro medio da 7.38 bn en otra ventana;
  - TEM, MRK, IONQ, MARA y PDD (agosto) [F50];
  - CEG y BAC (octubre) [F34].
- **ETF de otros países:** EWY y EWJ desde abril [F8]; un ETF del STAR 50 chino en la tanda de ocho
  contratos del 2026-07-02 [F49].

## 4. Liquidez, volumen y spread

- **[EVIDENCIA] Volumen de Binance** en perpetuos TradFi: **433.4 bn USD** en agosto de 2026, unas
  15 veces el de enero; los ligados a acciones fueron 342.9 bn, el 79 % [F24].
- **[EVIDENCIA] Volumen del mercado** (todas las plataformas), según Binance Research [F25]:
  - media diaria de unos 3 bn USD en enero de 2026 y 8.6 bn en marzo;
  - Binance, en torno al 41 % del volumen histórico;
  - el volumen de fin de semana llegó al 38 % del de entre semana en las cuatro semanas medidas.
- **[EVIDENCIA] Peso en Binance:** el 2026-08-19, **10 de los 15 perpetuos con más volumen de
  Binance** eran TradFi [F28].
- **[EVIDENCIA] Cuota de Binance:** las fuentes no usan la misma definición de "mercado".
  - 74 % de los perpetuos de ETF en julio, según Binance Research [F26];
  - 76 % de los perpetuos de acciones en julio, según CryptoQuant [F33];
  - 68.5 % de los perpetuos de RWA en septiembre, según CoinDesk [F32] [VERIFICAR: no comprobado];
  - 35.9 % de los perpetuos TradFi en lo que va de 2026, según CoinGecko [F31].
- **[EVIDENCIA] Frente al mercado subyacente:** CoinGecko estima que este volumen sigue por debajo
  del 1 % del de las bolsas correspondientes [F31].
- [CÁLCULO] **Escala con nuestros datos:** la liquidez mediana de QQQ y NVDA en bolsa es de 30.0 y
  29.4 bn USD/día (`RESUMEN_INVESTIGACION.md` §3). Una captura de 47.6-360 M USD/día de NVDAUSDT
  [F30] equivale al 0.2-1.2 % de NVDA.
- **[VERIFICAR] Spread y profundidad:** no encontré datos fiables de Binance.
  - El único estudio comparativo (Block Scholes con datos de Bitget, julio de 2026) mide
    Hyperliquid y Bitget, no Binance.
  - Hay que medir `bookTicker` y `depth` por sesión (`REGULAR`, `OVERNIGHT`, fin de semana) desde el
    PC del usuario (§8).

## 5. Riesgos

| riesgo | evidencia | qué implica para el bot [OPINIÓN] |
|---|---|---|
| **Desacople con el subyacente** | el índice depende de proveedores. El 2026-10-20 Blue Ocean, el ATS nocturno de EE. UU., paró de 23:46 a 02:30 ET; Binance quitó esos datos (≈ 03:46-06:30 UTC del 2026-10-21) del cálculo de funding de las 08:00 UTC de **todos** los perpetuos de acciones de EE. UU., solo en esa liquidación y sin nombrar al proveedor [F18] | registrar índice, mark y último precio, no solo velas; marcar las ventanas con incidencias del proveedor |
| **Gap al reabrir y fines de semana** | con el subyacente cerrado, el mark se limita a una banda (±3 %) frente a un índice que no es de mercado. El 2026-10-17 (sábado; un medio lo fecha el 10-18) se liquidaron unos **51.6 M USD en ~10 min** desde las 21:22 UTC en perpetuos de chips, sumando varias plataformas (≈ 12.7 M en SOXL; ≈ 74 % largos); el mark de SOXL en Binance cayó un 5.9 % en la hora, aunque minuto a minuto se mantuvo a menos del 3 % del índice [F20] | ninguna posición TradFi abierta en `NO_TRADING` sin un tope de pérdida que cubra un gap mayor que la banda |
| **Manipulación o iliquidez fuera de horario** | el episodio de SOXL empezó con una venta en Binance que arrastró a otros exchanges, según Tread.fi [F20] | sin entradas en sesiones `NO_TRADING` ni `OVERNIGHT` mientras no haya medición de spread y profundidad |
| **Binance como contraparte** | 2026-10-29: robo de unos **6.3 bn USD** de hot wallets (Binance reservó ≈ 6.34 bn; el FBI lo atribuyó a Corea del Norte el 10-31; al principio Binance evitó la palabra "hack"). Depósitos y retiros congelados y reanudados por fases desde el 2026-11-01. Salida neta de 3.64 bn USD de 06:00 a 15:30 UTC del día de la reapertura, según Binance; DefiLlama da 4.05-5.8 bn en 24 h [F39] | mantener en Binance solo el capital necesario. Para la decisión de "Binance principal", ver §6 y §12 |
| **Regulación y acceso** | EEE: sin licencia MiCA; desde 2026-07-01 hay restricciones para los residentes del EEE (depósitos nuevos, órdenes spot nuevas, altas y Earn, según una fuente de baja calidad) [F38, F56] | ver §6 |
| **Reglas que cambian** | ≈ 2025-12 órdenes condicionales a `algoOrder`; 2026-01-30 funding; 2026-02-03 interés 0 % en INTC y HOOD; 2026-03-31 comisiones; 2026-04-21 tramos de QQQ y SPY; 2026-05-08 EWMA de materias primas; 2026-05-15 EWMA de acciones [VERIFICAR alcance]; 2026-09-15 materias primas 24/5; 2026-10-21 exclusión puntual de datos de funding; 2026-10-28 y 11-04 comisiones [F4, F8, F12, F13, F18, F19, F21, F51, F52] | [CÁLCULO] al menos 8 cambios en 10 meses, y es un mínimo. Un backtest debe partir la historia por régimen de reglas |
| **Stops que no se disparan** | en USDⓈ-M el stop es una orden condicional de `POST /fapi/v1/algoOrder` que se dispara por `MARK_PRICE` o `CONTRACT_PRICE` (`workingType`). Con la protección de precio (`priceProtect`), si el último y el mark se separan más de un umbral, **el stop puede expirar sin ejecutarse** (aviso de Binance actualizado el 2022-11-22) [F23, F51]. Por API, `priceProtect` es un parámetro de cada orden que fija el bot; el ajuste de la interfaz no se aplica | choca con la constitución, principio III (stop protector en el broker), pero se puede evitar en código: el conector fija `priceProtect` de forma explícita y usa `algoOrder` (por `/fapi/v1/order` una condicional da `-4120`). Aun así, debe detectar stops expirados o cancelados y cerrar la posición |
| **Acciones corporativas** | no encontré la política de Binance sobre dividendos y splits en perpetuos de acciones. Hay un precedente: el rebase 1.1x del perpetuo pre-IPO de SpaceX. Bybit congela posiciones y cancela órdenes en los splits [F45] | [VERIFICAR] antes de mantener posiciones en una fecha ex-dividendo o de split |
| **Doble apalancamiento** | perpetuos sobre ETF apalancados (SOXL, SKUU, SKDD, RAM) con hasta 20x [F15] | excluirlos. Un 3x sobre SOXL equivale a ~9x sobre el índice |
| **Colisión de tickers** | `SPXUSDT` es el memecoin SPX6900 (75x, lanzado un 10 de diciembre, probablemente de 2024), no el S&P 500 [F41]. La prensa llamó `SANDUSDT` (el ticker de The Sandbox) al perpetuo de SanDisk, que es `SNDKUSDT` [F28, F47]. Además, KuCoin, Bybit, HTX y Gate usan los mismos tickers (`AVGOUSDT`, `SMHUSDT`, `NFLXUSDT`…) para sus propios contratos | identificar los instrumentos por los metadatos de `exchangeInfo` (`contractType`) y la lista TradFi, nunca por el nombre, y no mezclar fuentes de otros exchanges |
| **Historia corta para backtest** | lanzamientos de enero a mayo de 2026 (§3) | ver §7.4 y §9 |

## 6. Restricciones por país y acceso

- [EVIDENCIA] **Entidad.** Los perpetuos TradFi los ofrece Nest Exchange Limited (ADGM) a
  "usuarios elegibles" de jurisdicciones permitidas, nunca a personas de EE. UU. [F2, F14, F15].
- [EVIDENCIA] **Acuerdo previo.** Hay que firmar el acuerdo TradFi-Perps, también por API
  (`POST /fapi/v1/stock/contract`) [F22, F51]. DeFiLlama marca el acceso como "permissioned" [F54].
  - [OPINIÓN] Firmar un contrato es un acto jurídico del usuario. **Ni el bot ni los agentes
    llaman a `POST /fapi/v1/stock/contract`.** Es coherente con los principios III y VI.
- [EVIDENCIA] **EEE.** Binance retiró su solicitud MiCA en Grecia el 2026-06-24 (lo confirman
  Bloomberg Law, The Block y Decrypt) [F38, F56]. Desde el 2026-07-01 hay restricciones para los
  residentes del EEE; los retiros siguen abiertos.
  - [VERIFICAR] La lista concreta (depósitos nuevos, órdenes spot nuevas, altas y Earn) viene sobre
    todo de una fuente de baja calidad; otros medios hablan de Francia, Italia, Polonia y España.
  - [EVIDENCIA] Binance dijo que pediría la licencia en Francia. En octubre de 2026 seguía sin
    licencia MiCA, y ESMA revisaba que se atendiera a clientes de la UE desde una entidad de Abu
    Dabi [F56]. No encontré ninguna reanudación hasta noviembre.
  - [VERIFICAR] Las fuentes no aclaran si los derivados quedan incluidos.
- [VERIFICAR] **Otros países.** Reino Unido, Canadá, Países Bajos y Australia aparecen con
  restricciones a derivados, pero solo en fuentes de baja calidad [F44].
- [OPINIÓN] **Esto es bloqueante para la decisión "Binance como plataforma principal"
  (2026-11-30).** Antes de construir sobre Binance hay que confirmar desde la cuenta del usuario:
  1. que puede depositar y operar Spot y Futuros USDT-M;
  2. si ve la pestaña TradFi y en qué condiciones;
  3. que Binance Demo Trading expone los símbolos que se vayan a usar.

  El código no debe suponer nada de esto: lo comprueba con `exchangeInfo` y con los permisos de la
  cuenta al arrancar.

## 7. ¿Se puede operar en Binance lo que estudiamos para MT5?

### 7.1 Correspondencia de instrumentos

| lista de `RESUMEN_INVESTIGACION.md` §3 | en Binance | ¿existe? |
|---|---|---|
| Núcleo: CFD US100 | QQQUSDT (ETF del Nasdaq-100) | parcial: **no encontré perpetuo del índice** (NDX, US100 o NAS100); se confirma en `exchangeInfo` |
| Sombra: NVDA, AAPL, MSFT, GOOGL, AMZN, TSLA, META, AMD | NVDAUSDT, AAPLUSDT, MSFTUSDT, GOOGLUSDT, AMZNUSDT, TSLAUSDT, METAUSDT, AMDUSDT | sí (§3.2) |
| Sombra: AVGO | AVGOUSDT | sí, desde 2026-04-20 (§3.2) |
| Reserva: MU, PLTR, TSM, INTC | MUUSDT, PLTRUSDT, TSMUSDT, INTCUSDT | sí (§3.2) |
| Reserva: NFLX, ORCL | NFLXUSDT, ORCLUSDT | [VERIFICAR existencia] (§3.2) |
| Reserva: SMH | SMHUSDT | sí, con liquidez baja; fecha [VERIFICAR] (§3.2) |
| Excluidos: COIN, MSTR | COINUSDT, MSTRUSDT | existen; siguen excluidos |

### 7.2 Qué cambia frente al CFD de MT5

| aspecto | CFD en MT5 (demo) | perpetuo TradFi en Binance |
|---|---|---|
| Coste ida y vuelta | US100: 0.35-0.64 pb; acción: 4-12 pb (`RESUMEN_INVESTIGACION.md` §1) | comisiones de 0 a 8 pb para un usuario regular (maker 0 %, taker 0.04 %) [F21], más un spread sin medir [VERIFICAR] |
| Horario | sesión del broker; cerrado el fin de semana | acciones y ETF 24/7; materias primas 24/5 |
| Fin de semana y festivos NYSE | el mercado está cerrado: el riesgo es el gap del lunes | se sigue negociando con un índice que no viene del mercado y una banda de mark (±3 %) [F17, F20]. [OPINIÓN] Los festivos NYSE deberían aparecer como `NO_TRADING` en `tradingSchedule` [VERIFICAR] |
| Coste de mantener | swap en el rollover | funding cada 8 h a las 00, 08 y 16 UTC; tope ±2 % por intervalo [F16] |
| Precio de referencia | precio del CFD del broker (velas de Bid) | último precio del contrato; el mark sale del índice de proveedores y de la EWMA |
| Apalancamiento | el del broker | 10x en la mayoría (algunos 20x). Nuestro tope sigue en **3x aislado** |
| Stops | en el servidor de MT5 | orden condicional por `algoOrder`, con `workingType` y `priceProtect`; con la protección de precio, el stop puede expirar [F23, F51] |
| Datos | exportación de MT5 (gratis en demo) | desde el lanzamiento: ≤ 211 sesiones |

[CÁLCULO] **El funding cae dentro de la sesión.** La liquidación de las 16:00 UTC son las
11:00 ET en horario estándar y las 12:00 ET en horario de verano. Por tanto, toda posición ORB-5
abierta de ~09:35 a 15:55 ET paga o cobra un funding. El RTH va de 13:30 a 20:00 UTC en verano y de
14:30 a 21:00 UTC en invierno.

### 7.3 Coste frente al gate del nicho ORB-5 [CÁLCULO]

- **Tamaño de R.** `RESUMEN_INVESTIGACION.md` §3 da para el CFD US100 un coste de 0.35-0.64 pb, que
  equivale a 0.011-0.020 R. De ahí sale **1 R ≈ 32 pb** (0.35/0.011 = 31.8; 0.64/0.020 = 32.0).
- **Coste de comisiones** con ese R (US100 y QQQ siguen el mismo índice):

  | escenario (solo comisiones) | ida y vuelta | coste/R |
  |---|---|---|
  | taker en la entrada (ruptura con stop) y taker en la salida (stop o cierre a las 15:55) | 2 × 4 pb = **8 pb** | **0.25 R** |
  | maker en la entrada y taker en la salida (poco realista en una ruptura) | 4 pb | 0.125 R |
  | taker VIP9 en los dos lados (inalcanzable con < 10 000 USD) | 1.7 pb | 0.053 R |
  | CFD US100 en MT5 | 0.35-0.64 pb | 0.011-0.020 R |

- **El gate del debate** (`RESUMEN_INVESTIGACION.md` §6) exige coste/R ≤ 0.10 e ida y vuelta en
  US100 ≤ 1.5 pb. **QQQUSDT lo incumple solo con las comisiones**, antes de sumar spread,
  slippage y funding.
- **El edge bruto no cubre el coste.** Las estrategias intradía publicadas tienen un edge bruto de
  2-3 pb por trade; el ORB-5 de SPY con filtro de gap da +4.4 pb (§1-§2 del mismo documento).
  En el escenario realista (taker-taker) la comisión sola es de 8 pb.
- **Acciones individuales.** El CFD cuesta 4-12 pb, en el mismo rango que Binance. Pero el ORB-5
  por acción no fue significativo en ninguna de las 9, así que no hay nada que trasladar.

### 7.4 Lo que sí podría aportar Binance TradFi [OPINIÓN]

1. **Medir la base entre perpetuo y CFD.**
   - Con MT5 demo en paralelo, comparar QQQUSDT con US100 y XAUUSDT con XAUUSD en la apertura
     (09:30-09:35 ET), cuando el índice pasa de `PRE_MARKET` a `REGULAR`.
   - No es una estrategia: sirve para saber si un precio vale como dato del otro.
2. **Contexto de fin de semana para el lunes.**
   - Binance Research dice que los perpetuos de fin de semana acertaron la dirección del gap del
     lunes el 89 % de las veces, con una correlación de 0.80 y una captura mediana del 57 % en
     oro [F25].
   - Es material del propio exchange.
   - Usarlo como filtro de riesgo del calendario (no como señal) sería una familia nueva en el log
     de ensayos, con su gate.

## 8. Datos históricos y cómo conseguirlos

| qué | cobertura | cómo se consigue | estado |
|---|---|---|---|
| Velas, mark, índice, premium y funding de los perpetuos TradFi | desde el lanzamiento (enero-mayo de 2026) | REST público de USDⓈ-M, sin clave: `klines`, `markPriceKlines`, `indexPriceKlines`, `premiumIndexKlines`, `fundingRate`, `fundingInfo`, `exchangeInfo`, `tradingSchedule`. Desde el **PC del usuario o un VPS con acceso**: este contenedor no llega a `*.binance.com` (`docs/research/DATA.md`) | [VERIFICAR] que estos endpoints acepten los símbolos TradFi |
| Archivos mensuales y diarios | `futures/um/{daily,monthly}/klines/{SYMBOL}/{interval}/` | `data.binance.vision`, repositorio `binance/binance-public-data` [F40] | [VERIFICAR] si incluyen los símbolos TradFi |
| Dataset de terceros | futuros de Binance en 1 min hasta 2026-07 | Hugging Face `rogerdehe/klines-binance` [F40] | [VERIFICAR] si cubre TradFi; licencia sin revisar |
| Subyacente intradía (historia larga) | QQQ y 9 megacaps en 1 min SIP (2024-08-22 a 2026-08-21); SPY en 1 min (2000-2026-04); US100 Dukascopy en 15 min (hasta 2023-09) | `docs/daytrade/DATA_SOURCES.md` (commits fijados) | disponible, pero hay que volver a descargarlo |
| CFD del broker (US100, XAUUSD, acciones) | depende del broker demo | exportación desde el MT5 del PC del usuario (gratis en demo) | pendiente |
| Spread y profundidad de Binance | — | solo hacia adelante: snapshots de `bookTicker` y `depth` | hay que empezar a registrarlos |

**[OPINIÓN] Qué registrar desde ya** (solo lectura, sin claves y sin órdenes):
- **Datos de mercado:** `klines` de 1 min del contrato, del mark y del índice; `premiumIndexKlines`;
  funding de cada liquidación.
- **Spread:** un snapshot de `bookTicker` por minuto y por sesión.
- **Calendario y parámetros:** `tradingSchedule` diario y `exchangeInfo` diario, para detectar
  cambios de apalancamiento, filtros y tramos.
- **Símbolos:** QQQUSDT, SPYUSDT, NVDAUSDT, AAPLUSDT, MSFTUSDT, GOOGLUSDT, AMZNUSDT, METAUSDT,
  TSLAUSDT, AMDUSDT y XAUUSDT.
- **Trazabilidad (principio II):** cada archivo guarda fuente, hora de descarga, sha256 y la
  respuesta cruda.

## 9. Recomendación de universo TradFi para el bot

**Veredicto [OPINIÓN]: "aún no".** No se envían órdenes TradFi a Binance, ni en demo ni en real.
Por eso **el allowlist de símbolos ejecutables del bot sigue siendo solo cripto**: una regla en
código y en la configuración única que rechaza cualquier contrato de la categoría TradFi hasta que
una spec lo habilite (principios III y V).

**Por qué:**
1. **Principio I.** No hay ningún setup con edge neto en estos contratos. El único nicho con
   evidencia (ORB-5 en US100) no supera el gate de costes en QQQUSDT (§7.3).
2. **Principio I.** La historia no da para el gate: 143-211 sesiones frente a los walk-forward de
   17 folds trimestrales de la investigación cripto. Además, las reglas cambiaron al menos 8 veces
   (§5).
3. **Principio III.** Riesgos de microestructura sin medir: banda de mark de fin de semana, stops
   que pueden expirar, caídas de proveedores, gaps al reabrir.
4. **Acceso sin confirmar** (§6) y Demo Trading sin confirmar (§2).

**Plan por fases** (cada una exige la anterior):

| fase | qué se hace | criterio para avanzar |
|---|---|---|
| 0. Acceso | el usuario confirma desde su cuenta: jurisdicción, pestaña TradFi, símbolos en Demo Trading. **No firma el acuerdo TradFi todavía** | respuestas en `DECISIONES_USUARIO.md` |
| 1. Registro | registrador de solo lectura (§8) en el PC o VPS del usuario | ≥ 60 días sin huecos |
| 2. Sombra | señales ORB-5 calculadas sobre QQQUSDT en paralelo con US100 en MT5 demo, sin órdenes. Se miden coste/R, base en la apertura, funding de las 16:00 UTC y spread por sesión | informe con IC |
| 3. Revisión preregistrada | ≈ **2027-04-02** (≈ 250 sesiones de QQQUSDT): estudio de costes y base. ≈ **2028-03-29** (≈ 500 sesiones): primera prueba de edge sobre el propio perpetuo, como ensayo nuevo en el log | gate completo del principio I; coste/R ≤ 0.10; ida y vuelta ≤ 1.5 pb |

[CÁLCULO] Fechas: `pandas.bdate_range` desde 2026-04-06, menos los festivos NYSE de 2026-2028
puestos a mano; son estimaciones.

**Excluidos** hasta una spec propia:
- perpetuos de ETF apalancados y pre-IPO;
- materias primas (sin hipótesis estudiada; reglas de 24/5 y EWMA recién cambiadas);
- FX (100x, sin estudio);
- bStocks (liquidez en spot desconocida);
- el bróker de acciones (API, cortos y regla PDT sin verificar).

## 10. Top 10 cripto de Binance por liquidez

### 10.1 Qué se sabe

- [EVIDENCIA] **Universo actual de la investigación:** 10 símbolos spot (BTC, ETH, BNB, SOL, XRP,
  ADA, DOGE, AVAX, LINK, DOT) más 8 de futuros (TRX, LTC, BCH, NEAR, OP, APT, ARB, SUI), según
  `docs/research/DATA.md`. Los 10 de spot tienen historia en Binance desde 2020-09 o antes.
- [EVIDENCIA] **Ranking de Kaiko** (Q3 2025): es un ranking **compuesto** (seis criterios con igual
  peso), no de liquidez. BTC queda primero, y ETH y XRP empatan en segundo lugar; las fuentes
  secundarias se contradicen sobre el resto [F42]. **No sirve como ranking de liquidez en
  Binance.** No encontré un ranking por activo de 2026.
- [EVIDENCIA] **Composición del volumen de Binance:**
  - [VERIFICAR] La cuota de Binance depende de la métrica. El informe mensual de CMC mide el
    volumen total, no solo el spot (mayo de 2026: 38.57 %, ≈ 1.64 T USD), y la cifra de junio que
    se citaba (34.58 % del spot) no se pudo confirmar. CoinDesk sitúa la cuota spot de Binance en
    ~24-27 % (Q2 y julio de 2026) [F43];
  - el par con más volumen es USDC/USDT (21.8 % a finales de octubre, y los 5 primeros pares suman
    el 55 %, según CoinPaprika); CoinGecko también lo pone primero [F43];
  - en futuros, 10 de los 15 contratos con más volumen eran TradFi (§4).

  **Un ranking ingenuo por volumen saldría lleno de stablecoins y de acciones.**
- [VERIFICAR] **No hay un ranking por par de noviembre de 2026.** No se pudo calcular aquí porque
  la API está bloqueada y no hay datos locales.

### 10.2 Regla propuesta (ex-ante y determinista) [OPINIÓN]

1. **Fecha de corte** T, por ejemplo 2026-12-01 00:00 UTC. La ventana W son los 90 días UTC
   completos anteriores.
2. **Candidatos:** activos con par spot `BASEUSDT` y perpetuo USDⓈ-M `BASEUSDT` en estado
   `TRADING`, los dos listados antes del inicio de W.
3. **Exclusiones:**
   - stablecoins y activos con paridad fija (USDC, FDUSD, TUSD, USDP, DAI, USD1, EUR…);
   - envoltorios y derivados de staking (WBTC, WBETH, BETH…);
   - tokens respaldados por materias primas (PAXG, XAUT);
   - tokens apalancados;
   - bStocks y **todo contrato de la categoría TradFi**, identificado por los metadatos de
     `exchangeInfo` (`contractType = TRADIFI_PERPETUAL`), nunca por el ticker (§2, §5). Para los
     bStocks de spot no hay un marcador equivalente conocido: hace falta una lista explícita
     [VERIFICAR].
4. **Métrica:** mediana del volumen diario en USDT del par spot en W. Desempate por la mediana del
   perpetuo.
5. **Requisito de historia:** ≥ 3 años de spot en Binance para que el walk-forward tenga folds. Los
   que no cumplen van a una lista de vigilancia, no al universo.
6. **Congelado:** se guardan las respuestas crudas con sha256. La lista se revisa una vez por
   trimestre. **Cada alta es un ensayo nuevo** en el log, como fija `DECISIONES_USUARIO.md`
   (2026-11-30).

La ventana, los umbrales y las exclusiones los confirma el usuario **antes** de ejecutar la regla.
Con eso no se elige el universo mirando resultados.

### 10.3 Lista provisional [VERIFICAR]

- **Lista:** BTC, ETH, BNB, SOL, XRP, ADA, DOGE, AVAX, LINK y DOT, el universo spot actual.
- **Candidatos a desplazar** a ADA, AVAX, LINK o DOT si la regla los pone por delante: TRX, LTC,
  BCH y SUI, ya presentes en nuestros datos de futuros, y otros como ZEC, que aparece en tablas de
  mercados de Binance.
- [OPINIÓN] La lista es el universo de la investigación, **no una medición**. Hay que ejecutar la
  regla de §10.2 con datos reales antes de darla por buena.
- Recordatorio de `FINAL_REPORT.md`:
  - todos los motores diarios quedaron en nivel C;
  - con 100 USD reales solo caben BTCUSDT y ETHUSDT por minNotional;
  - **ampliar el universo no crea edge.**

## 11. Relación con TradingAgents

- TradingAgents v0.7.1 analiza el **subyacente** con Yahoo, SEC y noticias: QQQ, NVDA, `GC=F`.
  No ve el funding, la base, el índice de proveedores ni el horario del perpetuo
  (`docs/agents/01_auditoria_tradingagents_v071.md` §2.2).
- Si se usa como contexto de un perpetuo TradFi, el mapeo tiene que ser explícito y estar en
  configuración: `QQQUSDT→QQQ`, `XAUUSDT→XAUUSD`. **Nada de heurísticas**: `SPXUSDT` es un memecoin
  (§5).
- Por el principio III, su salida es como mucho contexto para el calendario de vetos. Ni el
  universo ni el tamaño los decide un agente.

## 12. Pendiente de verificar y preguntas para el usuario

**Comprobaciones de solo lectura**, desde el PC del usuario o un VPS:
- `GET /fapi/v1/exchangeInfo`: símbolos TradFi, filtros (paso de precio, cantidad mínima,
  nocional), tramos, y que los símbolos TradFi devuelven `contractType = TRADIFI_PERPETUAL`. Con
  ese campo se cuenta el catálogo real (§1). Hay que hacerlo en producción y en Demo Trading
  (`demo-fapi.binance.com`; spot en `demo-api.binance.com`) o en el testnet
  (`testnet.binancefuture.com`, ver `FINAL_REPORT.md` §7(d)). Los hosts salen del SDK oficial
  (`common/src/binance_common/constants.py:73-76`) [F51].
- `GET /fapi/v1/tradingSchedule` en una semana con festivo NYSE: comprobar que el festivo sale como
  `NO_TRADING` y que los cierres a las 13:00 ET acortan la sesión `REGULAR`.
- `GET /fapi/v1/fundingInfo` y `fundingRate`: intervalos y topes vigentes de QQQUSDT, XAUUSDT y
  CLUSDT, y distribución histórica del funding de las 16:00 UTC.
- `GET /fapi/v1/commissionRate` (firmado, con la clave en variables de entorno): comisión real
  TradFi del usuario.
- Sin confirmar: existencia de ORCLUSDT y NFLXUSDT; fecha y apalancamiento de SMHUSDT; datos de
  COPPERUSDT; hora de lanzamiento de QQQ, SPY, AAPL y TSM. Las fechas y el apalancamiento de COIN,
  PLTR, INTC, HOOD, MSFT, AVGO y AMD solo tienen fuentes secundarias.
- Órdenes condicionales en Demo Trading: que `POST /fapi/v1/algoOrder` acepta `priceProtect` y
  `workingType=MARK_PRICE`, y qué estado devuelve un stop que expira.

**Preguntas para el usuario:**
1. ¿Puede tu cuenta de Binance depositar y operar Spot y Futuros USDT-M desde tu país de
   residencia? Sirve para ver si te afecta la suspensión del EEE de 2026-07-01. La respuesta se
   queda en el repositorio como decisión, sin datos personales.
2. ¿Ves la pestaña [TradFi] en Binance Futures y en Demo Trading? La recomendación es no firmar
   todavía el acuerdo TradFi-Perps.
3. ¿Aceptas "aún no" para operar TradFi y empezar solo con el registro de datos y el modo sombra
   (§9)?
4. ¿Confirmas la regla del top 10 (§10.2): ventana de 90 días, exclusiones y 3 años de historia?
5. Tras el hackeo del 2026-10-29, ¿mantienes Binance como plataforma principal con el capital
   mínimo necesario en el exchange?

## Fuentes

Todas se consultaron con búsqueda web el 2026-11-30. Las marcadas "agregador" o "Binance Square"
son reproducciones de terceros o material del propio exchange.

- **F1** The Block, lanzamiento de XAU y XAG (2026-01-08):
  https://www.theblock.co/news/markets/2026-01-08-binance-gold-silver-perpetual-contracts-usdt-settled-384743
- **F2** Nota de prensa de Binance (Cision/AAP, 2026-01-08):
  https://www.aap.com.au/aapreleases/cision20260108ae59114
- **F3** TSLAUSDT:
  https://onekey.so/blog/ecosystem/binance-revives-tesla-stock-exposure-after-nearly-5-years-what-tslausdt-perpetuals-mean-for-crypto-traders-20260126204029 ;
  https://www.tekedia.com/binance-is-launching-tesla-linked-perpetual-futures-contracts/
- **F4** Cambio de funding de XAU, XAG y TSLA, 2026-01-30 (agregador):
  https://www.mexc.com/news/593884
- **F5** XPT y XPD: https://cryptorank.io/news/feed/d20f6-binance-xpt-xpd-perpetual-futures
- **F6** MSTR y AMZN:
  https://www.onebullex.com/news/articles/binance-lists-mstrusdt-perpetual-with-10x-leverage-tracking-strategy-stock ;
  https://www.onebullex.com/news/articles/binance-launches-amznusdt-perpetual-tracking-amazon-shares-at-385
- **F7** META, NVDA y GOOGL:
  https://www.coingabbar.com/en/crypto-currency-news/binance-futures-stock-based-meta-nvda-googl-contracts ;
  https://yellow.com/news/binance-us-stocks-trading-24-7-crypto
- **F8** QQQ, SPY, AAPL y TSM; tramos de 2026-04-21:
  https://cryptorank.io/news/feed/c82b6-binance-perpetual-futures-qqq-stocks ;
  https://www.onebullex.com/news/articles/binance-futures-adds-spyusdt-perpetual-with-10x-leverage-and-24-7-etf-trading ;
  https://www.chaincatcher.com/en/article/2259707 . Se quitó un aviso de KuCoin que se citaba aquí:
  era el listado propio de KuCoin, no evidencia sobre Binance.
- **F9** MSFTUSDT (da la fecha del anuncio, 2026-04-16):
  https://www.onebullex.com/news/articles/binance-futures-launches-msftusdt-perpetual-with-10x-leverage-ahead-of-microsoft-earnings
- **F10** AMD, QCOM y USAR: https://www.techflowpost.com/en-US/newsletter/121566
- **F11** WTI, Brent y gas natural:
  https://cryptorank.io/news/feed/58b3b-how-to-trade-oil-and-natural-gas-futures-on-binance ;
  https://en.bloomingbit.io/feed/news/108890
- **F12** EWMA fuera de horario en materias primas:
  https://cointelegraph.com/news/binance-changes-off-hours-pricing-method-commodity-perpetual-futures
- **F13** Materias primas en 24/5:
  https://www.cryptotimes.io/2026/09/15/binance-changes-trading-hours-for-commodity-tradfi-perpetuals/ ;
  https://www.tronweekly.com/binance-ends-risky-24-7-trading-for-commodity/
- **F14** FX (USDBRLUSDT):
  https://cointelegraph.com/news/binance-expands-tradfi-push-with-247-foreign-exchange-perpetuals ;
  https://www.financemagnates.com/cryptocurrency/exchange/binance-follows-bybit-into-247-fx-perpetuals-with-100x-usdbrl-contract/ ;
  https://cryptobriefing.com/binance-fx-perpetuals-weekend-pricing/ ;
  https://coingape.com/binance-launches-24-7-foreign-exchange-perpetual-futures-with-100x-leverage/ ;
  https://www.gncrypto.news/news/binance-24-7-usdbrlusdt-fx-perpetual-100x/
- **F15** Perpetuos con 20x (2026-08-25):
  https://crypto.news/binance-launches-5-stock-perpetuals-with-20x-leverage/
- **F16** Funding de los perpetuos de acciones (Binance Square; Bitrue):
  https://www.binance.com/en/square/post/314524912786802 ;
  https://www.bitrue.com/blog/binance-tradfi-perpetuals-four-new-20x-contracts
- **F17** Índice y mark fuera de horario (nota de Binance reproducida en Binance Square;
  DeFiLlama): https://www.binance.com/ar/square/post/350220182879938 ;
  https://defillama.com/rwa/perps/contract/binance%3Ametausdt
- **F18** Blue Ocean y funding:
  https://unchainedcrypto.com/binance-adjusts-us-stock-perp-funding-after-blue-oceans-overnight-trading-halt/ ;
  https://cryptobriefing.com/binance-excludes-blue-ocean-data-stock-perp-funding/
- **F19** METAUSDT (agregador):
  https://www.onebullex.com/news/articles/binance-switches-metausdt-index-to-order-book-pricing-during-overnight-window
- **F20** SOXL (2026-10-17):
  https://cryptoslate.com/binances-soxl-selloff-shows-how-a-3-price-band-can-allow-larger-losses/ ;
  https://cryptobriefing.com/soxl-liquidations-52m-chip-perpetuals/ ;
  https://blockonomi.com/semiconductor-flash-crash-wipes-out-52m-in-weekend-crypto-bets/ ;
  https://en.coinotag.com/soxl-linked-futures-51-6m-weekend-liquidations-binance
- **F21** Comisiones de TradFi Perps (copia del aviso del 2026-11-04; resumen de terceros) y
  estructura general de comisiones: https://www.treeofalpha.com/preview_article?id=1793772000784 ;
  https://cryptoexchange.discount/blog/binance-tradfi-perps-fee-discount ;
  https://www.binance.com/support/faq/360033544231
- **F22** API (Trading Schedule, changelog y acuerdo TradFi):
  https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Trading-Schedule ;
  https://developers.binance.com/docs/derivatives/change-log ;
  https://www.theblock.co/news/markets/2025-12-11-binance-api-update-hints-at-stock-perpetual-contracts-as-exchanges-eye-tradfi-markets-382209
- **F23** Órdenes stop, `workingType` y protección de precio. El primer enlace es de COIN-M, otro
  producto; para USDⓈ-M, ver F51:
  https://developers.binance.com/docs/derivatives/coin-margined-futures/trade/New-Order ;
  https://www.binance.com/en/blog/futures/what-are-stop-orders-in-binance-futures-2094497753519691034
- **F24** Volumen de agosto y opciones (The Block, 2026-09-01):
  https://theblock.co/news/business/2026-09-01-binance-adds-options-1000-us-stocks-etfs-monthly-tradfi-perpetual-volume-surge-413213
- **F25** Binance Research, "The Rise of TradFi-Perps" (resúmenes):
  https://coingape.com/tradfi-perps-daily-volume-surges-188-in-q1-2026/ ;
  https://news.bitcoin.com/weekend-crypto-perps-are-signal-not-noise-binance-research-finds
- **F26** Binance Research, perpetuos de ETF:
  https://www.binance.com/research/analysis/how-etf-tradfi-perps-evolved ;
  https://cryptobriefing.com/etf-perpetuals-116b-trading-volume/
- **F27** Binance Research, "Beyond the Closing Bell":
  https://www.binance.com/research/analysis/beyond-the-closing-bell
- **F28** Top 15 del 2026-08-19 y SanDisk:
  https://www.mitrade.com/insights/news/live-news/article-3-2013003-20260819 ;
  https://en.cryptonomist.ch/2026/08/19/binance-tradfi-perpetuals/ ;
  https://defillama.com/rwa/perps/contract/binance%3Asndkusdt
- **F29** Volumen de oro y plata (2026-04-01):
  https://cryptorank.io/news/feed/723e6-gold-silver-binance-futures-volume
- **F30** NVDAUSDT: https://cryptobriefing.com/binance-leads-nvidia-perpetual-trading-volume/ ;
  https://defillama.com/rwa/perps/contract/binance%3Anvdausdt
- **F31** CoinGecko, informe TradFi 2026:
  https://www.coingecko.com/research/publications/tradfi-on-crypto-exchanges-report-2026 ;
  https://www.financemagnates.com/cryptocurrency/exchange/tradfi-perpetuals-outpace-spot-rwas-eightfold-on-crypto-exchanges/
- **F32** CoinDesk, exchange review de septiembre y octubre de 2026:
  https://coindesk.com/research/exchange-review-september-2026 ;
  https://coindesk.com/research/exchange-review-october-2026
- **F33** Cuota en perpetuos de acciones (CryptoQuant):
  https://cryptobriefing.com/binance-dominates-tradfi-equity-perps-gate-growth
- **F34** 227 pares de futuros en 2026:
  https://cryptobriefing.com/binance-227-futures-pairs-2026-tradfi/
- **F35** Acciones de EE. UU.:
  https://www.theblock.co/news/markets/2026-06-01-binance-adds-us-stocks-etfs-traders-outside-united-states-super-app-push-403155 ;
  https://alpaca.markets/blog/binance-launches-us-stocks-and-etfs-trading-with-alpaca
- **F36** bStocks:
  https://crypto.news/binance-launches-bstocks-with-24-7-trading-for-tokenized-u-s-equities/ ;
  https://www.aap.com.au/aapreleases/cision20260612ae82369/
- **F37** Opciones:
  https://www.financemagnates.com/cryptocurrency/exchange/binances-push-into-us-stock-options-shows-how-far-it-has-moved-beyond-crypto/
- **F38** EEE:
  https://www.euronews.com/business/2026/06/25/binance-to-halt-crypto-services-across-eu-countries-after-failing-to-secure-mica-approval ;
  https://www.crowdfundinsider.com/2026/06/288066-binance-to-limit-crypto-services-for-eu-users-after-withdrawing-mica-license-bid-in-greece/ ;
  https://tech-insider.org/binance-eu-exit/
- **F39** Hackeo de 2026-10-29: https://cryptobriefing.com/binance-safu-partial-deployment-breach/ ;
  https://techcrunch.com/2026/11/01/binance-resumes-withdrawals-following-6-3-billion-breach/ ;
  https://www.theblock.co/news/business/2026-11-01-binance-sees-3-64-billion-in-outflows-after-reopening-withdrawals-following-record-hack-432259 ;
  https://www.newsbytesapp.com/news/business/binance-resumes-withdrawals-after-major-hack/story
- **F40** Datos públicos: https://github.com/binance/binance-public-data/ ;
  https://huggingface.co/datasets/rogerdehe/klines-binance
- **F41** SPXUSDT = SPX6900:
  https://crypto.news/binance-will-launch-spx6900-on-usdt-perpetual-contract-on-dec-10/
- **F42** Kaiko Q3 2025 (research.kaiko.com; y dos fuentes secundarias que se contradicen):
  https://www.kucoin.com/news/flash/xrp-ranks-second-in-kaiko-s-q3-2025-crypto-asset-report-outperforms-solana-and-dogecoin ;
  https://www.newsbtc.com/news/dogecoin-and-xrp-beat-out-cardano-and-solana-to-secure-new-milestone
- **F43** Cuota y pares: https://s3.coinmarketcap.com/uploads/CMC_Monthly_Exchange_Report_June.pdf
  (volumen total, no solo spot); https://coinpaprika.com/exchange/binance ; cuota spot de CoinDesk
  (Q2 y julio de 2026, vía buscador)
- **F44** Países restringidos (fuente de baja calidad):
  https://www.datawallet.com/crypto/binance-restricted-countries
- **F45** Acciones corporativas:
  https://www.cryptowisser.com/news/binances-spacex-pre-ipo-rebase-highlights-new-standard-for-crypto-derivatives/ ;
  https://www.bybit.com/en/help-center/article/Stock-Splits-and-Reverse-Stock-Splits-for-TradFi-Perpetual-Contracts
- **F46** FAQ de Demo Trading de Binance (no confirma TradFi) [VERIFICAR]:
  https://www.binance.com/es/support/faq/9be58f73e5e14338809e3b705b9687dd
- **F47** MUUSDT y SNDKUSDT (agregador): https://www.chaincatcher.com/en/article/2256640
- **F48** NFLXUSDT y otros (agregador, sin fecha) [VERIFICAR]: https://en.bitcoinsistemi.com/?p=191969
- **F49** Ocho perpetuos TradFi del 2026-07-02, con un ETF del STAR 50 (agregador):
  https://onekey.so/blog/ecosystem/binance-lists-8-new-tradfi-perpetual-contracts-us-equities-meet-the-50-etf-in-crypto-style-futures-20260702170519/
- **F50** TEM, MRK, IONQ, MARA y PDD (agregador):
  https://onekey.so/blog/ecosystem/binance-lists-five-us-stock-related-perpetual-contracts-covering-tem-mrk-ionq-mara-and-pdd-20260828171920/
- **F51** SDK oficial de Binance, leído como datos: https://github.com/binance/binance-connector-python ,
  commit `da0538e` (2026-11-30). Archivos citados: `CHANGELOG.md`, `market_data_api.py`,
  `trade_api.py`, `enums.py` y `exchange_information_response_symbols_inner.py` del cliente de
  futuros USDⓈ-M, y `common/src/binance_common/constants.py`
- **F52** INTC, HOOD, COIN y PLTR, e interés 0 % de INTC y HOOD (agregadores; MEXC y PANews):
  https://www.chaincatcher.com/en/article/2241905
- **F53** MSFT, AVGO y BABA (2026-04-20): https://www.techflowpost.com/en-US/newsletter/119989 ;
  https://en.bloomingbit.io/feed/news/110112 ;
  https://defillama.com/rwa/perps/contract/binance%3Aavgousdt
- **F54** SMHUSDT en Binance (DeFiLlama; también lo lista Coinalyze como `binance/smhusdt_perp`):
  https://defillama.com/rwa/perps/contract/binance%3Asmhusdt
- **F55** Binance Academy, "How to Trade Stock Perpetual Contracts on Binance" (academy.binance.com,
  ≈ abril de 2026; leída en el índice del buscador)
- **F56** EEE después de julio: retirada en Grecia (Bloomberg Law, The Block y Decrypt); ESMA y la
  entidad de Abu Dabi (PYMNTS, 2026-10-01; Cointelegraph). URL no recogidas: buscar por medio y fecha
- **F57** Condicionales por `/fapi/v1/order` devuelven `-4120`:
  https://github.com/nautechsystems/nautilus_trader/issues/3287
