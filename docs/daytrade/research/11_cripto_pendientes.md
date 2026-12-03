# 11 · Pendientes de cripto del catálogo v0.2: log de ensayos, C13, BNB y XRP, IC95, ganadoras y vencimientos

**Fecha:** 2026-12-02. **Rama:** `feature/catalogo-estrategias`. **Agente:** pruebas-cripto.
**Huecos que cierra** (de `docs/daytrade/catalogo/CRITICA_v02.md`): H07, H12, H13, H35 y la parte de cripto de H27 y
de H32. **Scripts y resultados:** `docs/daytrade/research/11_cripto_pendientes/` (`results/` en JSON, MD y CSV).

> Nada de este informe es permiso para operar. Todas las cifras son **históricas y dentro de muestra**
> (2020-09 a 2026-09): los mismos datos en los que se descubrió M1. El gate de la constitución (principio I) exige
> además un tramo fuera de muestra, costes ×2, DSR con el N del log, PBO y demo.

> **Revisión v0.3 (2026-12-03).** Este informe incluye las correcciones de la revisión v0.3 que le afectan. R09: el
> neto de M1 y M5 ahora paga o cobra el funding de cada liquidación (antes, 0 por un error de unidades de tiempo; §4,
> §5 y `results/p10_correccion_funding.md`). R40: p del placebo de dirección con +1 y Holm separado por signo (§4).
> Ningún veredicto cambia.

---

## 0. Resumen: veredicto por pieza

Niveles del catálogo (§1.3): ✅ candidato, ⚠️ débil o sin evidencia propia, 🗑️ basura, 🔒 no comprobable.

| Hueco | Pieza | Resultado principal [CÁLCULO] | Veredicto | Nivel propuesto |
|---|---|---|---|---|
| H07 | Log de ensayos de day trading | 126 ensayos de cripto intradía (118 retroactivos + 8 nuevos) y 79 registros de US100/acciones (uno resume la investigación perdida con N ≈ 27). **N de day trading = 231** (sensibilidad alta 266; con cripto diario, 252). `verify()` pasa en los dos archivos | Hecho | — |
| H12 (a) | Stop de catástrofe a 1.0 ATR14 diario en M1 de ETH | Cuesta −1.6 pb por sesión [−4.4; +0.9] (n 1 371) frente a la misma versión sin stop; salta en el 1.9 % de las operaciones [1.3; 2.7] (25/1 343). Conserva el 90 % del neto (criterio preregistrado: ≥ 2/3) | **Pasa** | ✅ como pieza operativa |
| H12 (b) | Entrada post-only a las 10:30 ET (modelo de llenado) | Se llena el 98.0 % [97.1; 98.6] (1 343/1 370). Las 27 no llenadas eran las mejores (+98 pb de media), pero en total la selección adversa solo resta ≈1.8 pb por sesión | Coste pequeño | ✅ simulado; 🔒 el llenado real (se mide en la demo) |
| H12 | **C13 completa** (M1 de ETH + llenado + stop) | Neto mixto **+13.8 pb por sesión [+3.0; +26.1]** (t 2.42, n 1 371); bruto +22.5 [+11.6; +34.8], **Holm 0.010** en la familia ampliada; taker +10.6 [−0.4; +22.8]; mismo signo en los 3 subperiodos | Cumple los criterios preregistrados de ✅, **con tres avisos**: sin los vetos de FOMC/IPC el neto incluye el 0 (no preregistrado); con costes ×2 o sin el 1 % mejor, también; DSR en muestra 0.33-0.42 como mucho | ⚠️ hasta que un verificador independiente lo reproduzca; después, ✅ bruto y operable (nivel C del gate) |
| H12 | C4b en las mismas condiciones | +0.157 R por sesión [−0.017; +0.341] (t 1.68); con 1 vela de retraso, −0.035 R | Sigue débil | ⚠️ |
| H12 | C13 frente a C4b | Sharpe por sesión 0.76 frente a 0.70: diferencia +0.06 [−0.76; +0.94]. Ninguna domina. Al tamaño prescrito, C13 rinde **0.40 % del capital al año [−0.04; +0.87]** y C4b 3.27 % [−0.42; +7.17] | Ninguna domina | — |
| H13 | ORB-DIR y ORB-BRK de NY en BNB y XRP | Bruto de +0.08 a +0.12 R con IC95 que incluye el 0 en los cuatro; neto taker negativo con IC95 que excluye el 0 | No se distingue del azar | 🗑️ |
| H13 | M1 en BNB | +13.8 pb [+4.4; +23.8] (p 0.004, placebo de hora en el percentil 100), pero **Holm 0.40**; neto mixto +4.9 [−4.3; +14.8] (con funding, R09) | Débil | ⚠️ |
| H13 | M1 en XRP | −2.9 pb [−18.5; +11.9] | Sin efecto | 🗑️ |
| H35 | Mantener las ganadoras de M1 (ETH y BTC) con chandelier de 3 ATR de 1 h | Diferencia frente a cerrar al cierre de NY: **+5.7 pb por sesión [−10.7; +22.4]** (n 1 498); sin el 1 % mejor, −12.5 [−25.4; +1.0] | Sin evidencia | ⚠️ (S3 sigue siendo la regla) |
| H27 | Días de vencimiento de CME y Deribit (cripto) | ORB y M1 no cambian (todas las diferencias incluyen el 0). La ventana de liquidación de Deribit (07:30-08:00 UTC) es más volátil en los trimestrales (×2.0 [1.1; 3.3] en BTC), fuera de la sesión de NY | Descriptivo | No se propone como tipo de día |
| H27 | Días de NFP (empleo, 08:30 ET) en cripto | La media hora del dato es más volátil (BTC ×2.24 [1.43; 3.32], ETH ×1.70 [1.07; 2.56]; n 69), pero la sesión de NY no, y ORB y M1 no cambian de forma significativa | Descriptivo | Sin efecto medible en los setups |
| H32 | IC95 de las cifras de cripto | Llenado del 27 %: [25.0; 29.5] (BTC) y [24.6; 29.1] (ETH); del 98 %: [97.3; 98.7] (ETH) y 97.3 % [96.3; 98.0] (BTC). BTC con volatilidad objetivo: **Sharpe 0.52 [−0.44; +1.52]**, MaxDD 23.5 % (rango bootstrap [13.1; 44.4] %). Más 120 cifras en `results/p4_h32_ic.md` | Hecho | — |

---

## 1. Cómo leer este informe

**Términos** (la primera vez que aparecen):
- **Ensayo**: cada configuración distinta que llega a calcular métricas sobre datos. Se registra en el log.
- **Preregistro**: dejar escritas y subidas a git las reglas, los datos y el criterio de decisión **antes** de calcular
  nada. Aquí, cada script de ensayo se subió a git antes de ejecutarse (commits `e2cede2`, `1d37303` y `32064ca`).
- **IC95**: intervalo de confianza del 95 %. Aquí es un bootstrap por sesión (se remuestrean las sesiones 2 000 veces)
  o, en proporciones, el intervalo de Wilson. Si incluye el 0, el efecto no está demostrado.
- **n**: número de sesiones u operaciones detrás de cada cifra.
- **Holm**: corrección de los p por el número de pruebas. La **familia ampliada** son los 126 ensayos de cripto
  intradía del log (`results/p9_holm_familia.md`).
- **DSR** (Deflated Sharpe Ratio): probabilidad de que un Sharpe sea real tras descontar cuántas cosas se probaron (N).
- **pb**: punto básico, 0.01 % del nocional. **R**: múltiplo del riesgo inicial (la distancia al stop).
- **ATR14**: rango verdadero medio de 14 periodos (Wilder). **Chandelier**: stop que persigue al precio a k ATR del
  extremo alcanzado y solo se mueve a favor.
- **Maker / taker / mixto**: coste de ida y vuelta de 4, 14 y 9 pb en futuros USDT-M (el mixto es entrada maker y
  salida taker, el escenario realista). Los netos incluyen el **funding** de cada liquidación cruzada (en M1 y M5
  de 09, solo desde la revisión v0.3: antes el código de 09 lo dejaba en 0; ver §4).
- **Modelo de llenado**: regla del backtest que decide si una orden límite se habría ejecutado. Aquí, solo si la vela
  siguiente **atraviesa** el precio (las mismas reglas que el verificador B usó para C4b).

**Etiquetas:** [EVIDENCIA] dato con fuente; [CÁLCULO] script de este directorio; [OPINIÓN] juicio razonado;
[VERIFICAR] no confirmado.

**Datos** [CÁLCULO]. Perpetuos USDT-M de Binance de 15 min, 1 h y 1 día, y su funding, en `/home/user/harness/data`
(fuera de git), de github.com/kbsingh1399/Backtesting_Data @ `735eb87`. Cada script comprueba al arrancar el sha256
de cada archivo contra el anexo de `docs/daytrade/catalogo/DATOS_REGENERADOS.md` y lo guarda en su JSON. **No se
descargó nada nuevo.** Calendario de sesiones y eventos: `09_cripto/calendar_xnys.csv` y `09_cripto/events_us.csv`
(los mismos de 09). Vencimientos: `config/calendars/expiries.csv` (calendario canónico de esta rama), recalculado aquí
por regla.

---

## 2. H07 · Log de ensayos de day trading

**Qué se hizo** [CÁLCULO, `t0_backfill_trials.py`, `trials_daytrade.py`]:
- `data/trials/daytrade/README.md` fija el formato (el de `TrialsLog`), qué cuenta como ensayo, las familias, las
  cuotas ex ante y cómo se suma N. Las cuotas viven en un bloque JSON del README, que es su única fuente.
- `cripto_intradia.jsonl`, relleno retroactivo (etiqueta `retroactivo`):
  - las 78 pruebas de 09 (`e_summary.json`), en las familias `ORB_NY`, `ORB_UTC`, `MOM`, `FUND`, `CME` y `SHOCK`;
  - 4 variantes de entrada maker del verificador B (C4b y C4, en BTC y ETH): familia `ORB_NY_EJEC`;
  - 36 variantes de salida del verificador C (objetivos de 1, 2, 3, 5 y 10R, salidas a 1, 2 y 4 h, breakeven) en los
    4 ORB de BTC y ETH: familia `ORB_NY_SALIDAS`.
- `us100_acciones.jsonl`: 78 variantes de los verificadores A y C (ORB-5 de SPY y QQQ y ORB-15 del CFD por contexto,
  open drive, niveles, ORB-5 por acción y cartera, FOMC con salida al cierre y plano a las 13:55) y **un registro
  `perdido-aprox`** para la investigación de acciones perdida: `n_equivalente` = 27 configuraciones con cifra propia
  citadas en `RESUMEN_INVESTIGACION.md` (lista en el propio registro) y `n_cota_superior` = 62 [OPINIÓN].
- Después se añadieron los 8 ensayos nuevos de este informe (etiqueta `preregistrado`).

**Resultado.** `TrialsLog.verify()` pasa en los dos archivos. N, según el README §6, a 2026-12-02 y antes de que
existan `indices_intradia.jsonl` y `ta_minorista.jsonl` (de otros agentes; `trials_daytrade.py` los suma en cuanto
aparezcan):

| Medida | N |
|---|---|
| Ensayos de cripto intradía | 126 |
| US100 y acciones (78 + 27 de la investigación perdida) | 105 |
| **N de day trading** (todos los `data/trials/daytrade/*.jsonl`) | **231** |
| N alto (con la cota superior de la investigación perdida) | 266 |
| N del proyecto (más los 21 de cripto diario) | 252 |

**Cambios respecto a lo pedido:**
- Los objetivos de 1-10R, el breakeven y las salidas a 1, 2 y 4 h se pidieron en `us100_acciones.jsonl`, pero el
  verificador C los midió sobre el ORB de **cripto** (BTC y ETH). Están en `cripto_intradia.jsonl`. N total no cambia.
- No cuentan como ensayo (README §4): la robustez (1 vela de retraso, salir 1 vela antes, llenado "tocando"), los
  benchmarks (BTC con volatilidad objetivo, comprar y mantener) y los cortes descriptivos (las ~2 781 t de 09).

**Consecuencia.** Las plantillas de C13 y C4b dicen `trials_before: 78`. El N real de cripto intradía antes de este
ciclo era 118, y el de day trading, 223. Hay que actualizarlas.

---

## 3. H12 · Las dos piezas sin probar de C13, y C13 frente a C4b

### 3.1 Preregistro

[CÁLCULO, `p1_c13_catstop_fill.py`, bloque `PREREG`, subido en `e2cede2` antes de ejecutarse; ensayo `M1_OPER-01`]
- **Sesiones**: días completos de NYSE sin FOMC ni IPC, con todas las velas de 09:30 a 15:45 ET: 1 371 sesiones de
  2020-09-15 a 2026-09-09. Las mismas para C13 y C4b.
- **Señal** (la de la plantilla): signo de cierre(10:15-10:30) / apertura(09:30) − 1.
- **Entrada**: límite post-only al cierre de la primera hora, válido 1 vela; se llena solo si la vela de 10:30-10:45
  atraviesa el precio. Si no se llena, la sesión cuenta 0.
- **Stop de catástrofe**: 1.0 × ATR14 diario de D−1 desde la entrada. El ATR quedó definido ex ante: Wilder sobre las
  velas diarias UTC del perpetuo, semilla con la media de los 14 primeros TR, sin rellenar días que faltan.
- **Salida**: 15:45 ET. Sin objetivo ni breakeven.
- **Métrica primaria**: neto mixto por sesión operable (pb). **Criterios** (resumen): (a) el stop pasa si conserva al
  menos 2/3 del neto sin stop; C13 sería ✅ si su neto mixto excluye el 0, Holm < 0.05, mismo signo en los 3
  subperiodos y (a) pasa; ⚠️ si el neto es positivo pero falla algo; 🗑️ si el neto es ≤ 0 o (a) falla.

### 3.2 Resultados de C13 [CÁLCULO, `results/p1_c13_c4b.md`]

Descomposición, en pb del nocional por sesión (n 1 371 en todas):

| Paso | Bruto | Neto |
|---|---|---|
| M1 de 09, réplica (todos los días completos; salida 16:00) | +21.8 [+10.6; +33.0] (n 1 498) | — |
| Plantilla, entrada a mercado, sin stop (taker 14 pb) | +26.1 [+14.8; +38.5] | +12.2 [+1.0; +24.5] |
| Igual, suponiendo todas las entradas maker (lo que suponía el catálogo) | +26.1 [+14.8; +38.5] | +17.2 [+6.0; +29.5] |
| + modelo de llenado, sin stop | +24.1 [+12.9; +36.3] | +15.4 [+4.2; +27.7] |
| **+ stop de catástrofe = C13, mixto** | **+22.5 [+11.6; +34.8]** | **+13.8 [+3.0; +26.1]** |
| C13, maker (cota: las salidas son taker) | +22.5 | +18.7 [+7.9; +31.0] |
| C13 con entrada taker en todas las sesiones | +24.5 [+13.4; +36.7] | +10.6 [−0.4; +22.8] |

- **(a) Stop**: el neto con stop es el 90 % del neto sin stop. Diferencia −1.6 pb por sesión [−4.4; +0.9]. Salta en
  el 1.9 % de las operaciones [1.3; 2.7], y cada vez pierde exactamente −1 R (un ATR). **Pasa.** El stop medio está a
  545 pb (mediana), así que solo corta colas raras.
- **(b) Llenado**: 98.0 % [97.1; 98.6]; "tocando" en vez de "atravesando", 99.6 % [99.1; 99.8]. Las no llenadas son
  las que salen disparadas a favor: +98.1 pb de media [+45.9; +157.3] (n 27). Es selección adversa real, pero pequeña
  en total: el supuesto del catálogo (todas maker) sobrestima el neto en ≈1.8 pb por sesión.
- **Robustez** (neto por sesión): costes ×2, +5.0 [−5.8; +17.3]; funding ×2, +14.0 [+3.1; +26.3]; llenado tocando,
  +15.0 [+3.8; +27.2]; **1 vela de retraso, +12.4 [+1.8; +23.8]**; sin el 1 % mejor de las sesiones, +5.6
  [−4.6; +16.2].
- **Subperiodos** (bruto por sesión): 2020-21 +27.5 [−1.1; +55.5] (n 298); 2022-23 +23.9 [+5.5; +41.4] (n 457);
  2024-26 +19.2 [+3.6; +35.8] (n 616). Mismo signo; el neto mixto de cada subperiodo, por separado, incluye el 0.
- **Holm** (familia ampliada de 126 ensayos): p = 7.9·10⁻⁵ → **0.010**. Con la convención de 09 (78 + 8 nuevos): 0.007.

**Aviso 1: los vetos ayudan dentro de muestra** (comprobación **no preregistrada**, añadida tras ver los resultados).
Sin los vetos de FOMC e IPC (1 488 sesiones), C13 da +9.1 pb [−1.2; +20.2]: el IC95 incluye el 0. En los 117 días con
evento, −46.4 pb [−96.6; −1.6]. Los vetos se justifican por riesgo (velas ×2.9-3.7), pero en esta muestra ya se sabía
que M1 perdía esos días (B3 del catálogo). Su mejora dentro de muestra no es evidencia de edge [OPINIÓN].

**Aviso 2: el DSR** [CÁLCULO ilustrativo, `p8_dsr_ilustrativo.py`]. Con N = 231 y la varianza de un Sharpe nulo (1/T),
el Sharpe mínimo por sesión que exige el DSR es 0.076; C13 tiene 0.066 en neto (DSR 0.35) y 0.107 en bruto (DSR 0.88).
Con la varianza empírica de los 126 ensayos, el listón sube a 0.20 y el DSR cae a ≈0. Ni en el caso más benigno llega
al 0.95 del gate, y eso dentro de muestra.

**Aviso 3: es muy poco dinero al tamaño prescrito.** Con 0.10 % de riesgo a un stop de 1 ATR (≈5.4 % del precio), el
nocional medio es 0.019 veces el capital: **+0.40 % del capital al año [−0.04; +0.87]**.

### 3.3 C4b en las mismas condiciones

Mismas sesiones, salida a las 15:45, costes, funding, llenado y tamaño. Es robustez del ensayo C4b ya registrado
(`ORB_NY_EJEC-02`), no un ensayo nuevo.

| Escenario | Bruto R por sesión | Neto R por sesión |
|---|---|---|
| Mixto (con llenado) | +0.368 [+0.194; +0.556] | **+0.157 [−0.017; +0.341]** (t 1.68) |
| Taker (entrada a mercado) | +0.386 [+0.207; +0.574] | +0.050 [−0.124; +0.236] |
| Mixto, costes ×2 | — | −0.055 [−0.226; +0.129] |
| Mixto, 1 vela de retraso | +0.130 [+0.014; +0.245] | **−0.035 [−0.152; +0.082]** |
| Mixto, sin vetos (no preregistrado) | — | +0.123 [−0.048; +0.300] (n 1 488) |

Llenado: 98.0 % [97.1; 98.6]. Con la definición original del verificador B (sin vetos, salida al cierre) el neto era
+0.119 R por sesión [−0.062; +0.291] (n 1 509; IC nuevo de H32).

### 3.4 C13 frente a C4b, en igualdad de condiciones

[CÁLCULO; coste mixto; P1 = 0.10 % de riesgo al stop; P3 = nocional ≤ 1.5 veces el capital; bootstrap pareado por sesión]

| Métrica | C13 | C4b | C13 − C4b |
|---|---|---|---|
| pb del capital por sesión | +0.176 [−0.019; +0.381] | +1.428 [−0.182; +3.129] | −1.25 [−2.88; +0.28] |
| % del capital al año (229 sesiones) | +0.40 [−0.04; +0.87] | +3.27 [−0.42; +7.17] | — |
| Sharpe anualizado por sesión (√252) | 0.76 | 0.70 | +0.06 [−0.76; +0.94] |
| Nocional medio (veces el capital) | 0.019 | 0.236 | — |
| Con 1 vela de retraso (neto) | +12.4 pb, IC > 0 | −0.035 R, IC con 0 | — |

Correlación entre las dos por sesión: 0.44.

**Lectura** [OPINIÓN]:
- Ninguna domina: la diferencia de Sharpe incluye el 0 de sobra. "C13 recomendada" no se apoya en una diferencia de
  rendimiento.
- El argumento a favor de C13 es **operativo**: aguanta una vela de retraso y tiene más muestra significativa; C4b
  depende de entrar en los primeros 15 minutos.
- La diferencia de rendimiento al tamaño prescrito sale casi entera del tamaño: el "0.10 % de riesgo" significa unas
  12 veces menos nocional en C13 que en C4b. Comparar las dos en % del capital es comparar dos tamaños, no dos señales.
  Cuánto riesgo dar a C13 es una decisión de tamaño (P4, H10), no de evidencia.

### 3.5 Veredicto H12

- **(a) Stop de catástrofe a 1 ATR**: pasa el criterio preregistrado. Pieza operativa ✅ para M1.
- **(b) Modelo de llenado**: ✅ como simulación (98 %); la tasa real y la selección adversa se miden en la demo
  (🔒 hasta entonces).
- **C13**: cumple los cuatro criterios preregistrados de ✅. Pero el catálogo exige además que un verificador
  independiente lo reproduzca, y los avisos 1-3 pesan. **Nivel propuesto: ⚠️ hasta la reproducción independiente;
  después, ✅ bruto · ✅ operable, siempre en nivel C del gate.** El veredicto definitivo es el del tramo fuera de
  muestra (datos posteriores a 2026-09-09).
- **C4b**: ⚠️ (neto con IC95 que incluye el 0 y no aguanta una vela de retraso).

---

## 4. H13 · BNB y XRP en la apertura de NY

[CÁLCULO, `p2_bnb_xrp.py`, preregistro subido en `1d37303`; las funciones de 09 sin cambios; ensayos `ORB_NY-19` a
`ORB_NY-22`, `MOM-16` y `MOM-17`; `results/p2_bnb_xrp.md`]

| Prueba | Símbolo | Bruto [IC95] (n) | Neto mixto | Neto taker | Placebo de hora | Placebo de dirección o permutación | Holm ampliada |
|---|---|---|---|---|---|---|---|
| ORB-DIR | BNB | +0.105 R [−0.044; +0.267] (1 504) | −0.176 R | −0.333 R [−0.483; −0.175] | percentil 64 | p 0.352 | 1.000 |
| ORB-BRK | BNB | +0.087 R [−0.018; +0.195] (1 510) | −0.082 R | −0.177 R [−0.281; −0.067] | 57 | — | 1.000 |
| M1 | BNB | **+13.8 pb [+4.4; +23.8]** (1 498) | +4.9 pb [−4.3; +14.8] | −0.1 pb | 100 | p 0.003 | **0.404** |
| ORB-DIR | XRP | +0.118 R [−0.021; +0.261] (1 486) | −0.097 R | −0.218 R [−0.360; −0.075] | 94 | p 0.167 | 1.000 |
| ORB-BRK | XRP | +0.082 R [−0.022; +0.189] (1 509) | −0.048 R | −0.122 R [−0.227; −0.015] | 86 | — | 1.000 |
| M1 | XRP | −2.9 pb [−18.5; +11.9] (1 498) | −11.5 pb | −16.5 pb [−32.0; −1.7] | 52 | p 0.575 | 1.000 |

**Correcciones de la revisión v0.3** [CÁLCULO, mismos ensayos, N igual; registros de métricas añadidos al final del
log con una "nota", sin editar ninguna línea]:
- **R09, funding de M1.** El neto se publicó con funding 0: con pandas 3, `09_cripto/c_momentum.funding_between`
  compara enteros de un índice en milisegundos con un calendario en microsegundos y nunca encuentra una liquidación.
  Con el funding de cada liquidación cruzada (`common11.funding_between`), M1 cobra de media 0.11 pb por operación en
  BNB [−0.31; +0.09] y 0.39 pb en XRP [−0.59; −0.20]. El neto mixto pasa de +4.8 a **+4.9 pb [−4.3; +14.8]** en BNB
  y de −11.9 a **−11.5 pb [−27.0; +3.3]** en XRP; el taker, de −0.2 a −0.1 y de −16.9 a −16.5. El bruto, sus p, los
  placebos y Holm no cambian. Lo mismo en BTC, ETH y SOL (ensayos de 09): `results/p10_correccion_funding.md`.
- **R40, placebos.** El p del placebo de dirección pasa a (1 + sorteos ≥ observado) / (1 + sorteos): 0.351 → 0.352
  en BNB; 0.167 en XRP. El de hora compara con los 96 inicios del día, incluidos los reales y sus vecinos, como en 09;
  sin ellos (90 inicios, `GATE_INTRADIA.md` §6.6), los percentiles son 62, 57 y 100 en BNB (ORB-DIR, ORB-BRK, M1) y
  94, 88 y 52 en XRP.
- **R40, Holm.** El p es bilateral: un ensayo puede sobrevivir porque pierde. En la familia de 09 más los nuevos,
  SHOCK-12 y CME-01 sobreviven con efecto **negativo**; `results/p9_holm_familia.md` ya los separa.

**Veredicto:**
- **ORB de NY en BNB y XRP: 🗑️.** El bruto no se distingue del azar y el neto taker pierde con IC95 que excluye el 0.
- **M1 en BNB: ⚠️.** Mismo patrón que ETH (placebo de hora en el percentil 100, mismo signo en los 3 subperiodos), pero
  no sobrevive a Holm y el neto no excluye el 0. Es una hipótesis para datos posteriores a 2026-09.
- **M1 en XRP: 🗑️.**
- El catálogo debe cambiar "altcoins distintas de SOL: 🔒" por estas cifras.

**Top 10 del usuario** (decisión 2026-11-30) [CÁLCULO y OPINIÓN]:
- Con datos locales solo se pueden probar 5 monedas (BTC, ETH, SOL, BNB y XRP). Las otras 5 del top 10 necesitan datos
  que hoy no están en el contenedor.
- Cada moneda extra cuesta 3 ensayos (ORB-DIR, ORB-BRK y M1). Las 5 que faltan suman 15: N pasaría de 231 a 246.
- Con la varianza nula, el Sharpe mínimo por sesión del DSR subiría solo de 0.0760 a 0.0765. El coste real no es ese:
  es que, con más monedas, aparece alguna "ganadora" por azar, como M1 en BNB (p 0.004 sin corregir).
- La cuota de `ORB_NY` no tiene margen y la de `MOM` solo guarda 1 ensayo (para C5): probar más monedas exige
  ampliarlas antes, con una fila en el README.
- De las 5 monedas probadas, en la apertura de NY solo BTC y ETH tienen algo que sobrevive a Holm (el ORB bruto en las
  dos; M1 solo en ETH), y con un coste realista solo C13 (M1 de ETH) deja un neto cuyo IC95 excluye el 0, dentro de
  muestra y con los vetos. Esta muestra no apoya ampliar el universo del day trading [OPINIÓN].

---

## 5. H35 · Mantener las ganadoras más allá de la sesión

### 5.1 Ficha de hipótesis

**S12 · Extender las ganadoras de M1 con trailing** · ⚠️ (hipótesis; un ensayo histórico sin efecto)
- **Lógica:** el mercado de cripto no cierra. Si M1 ya gana al cierre de NY, la tendencia del día podría seguir varios
  días, y cerrar a las 16:00 la corta (S3).
- **Mecanismo** [OPINIÓN]: momentum de cripto a horizonte de días (Liu y Tsyvinski 2021 [EVIDENCIA]); según Kaminski
  y Lo (2014), un stop solo añade valor si hay autocorrelación positiva [EVIDENCIA].
- **Reglas** (preregistradas en `p3_h35_hold_winners.py`, commit `32064ca`):
  - entradas de M1 sin cambios (reglas de 09);
  - al cierre de NYSE, si la operación gana en bruto, no se cierra: un chandelier de 3 × ATR14 de 1 h por debajo del
    máximo desde la entrada (por encima del mínimo en cortos). Se recalcula al cierre de cada vela de 1 h y solo sube;
  - se sale cuando salta el trailing o a las 120 h de la entrada;
  - mientras dura, no se abre ningún M1 nuevo en esa moneda (una posición por instrumento, S11);
  - no añade comisión (la salida taker solo se desplaza); paga el funding de cada liquidación que cruza.
- **Datos:** ETHUSDT y BTCUSDT, 15 min y 1 h, 2020-09 a 2026-09. Un solo ensayo: la métrica primaria suma las dos
  monedas.
- **Sirve en:** tendencias de varios días. **Falla en:** giros nocturnos y mercados laterales.
- **Costes:** solo el funding de la extensión (de media 0.4 pb en BTC y 1.2 pb en ETH por extensión); ahorra el coste
  de los M1 bloqueados.
- **Automatizable:** sí, con `STOP_MARKET` reduceOnly que se reemplaza cada hora.

### 5.2 Resultado

[CÁLCULO, ensayo `M1_OPER-02`, `results/p3_h35_hold_winners.md`; diferencia H1 − B0 en pb del nocional, ETH + BTC,
n = 1 498 sesiones]

| Métrica | Valor |
|---|---|
| Diferencia bruta por sesión | +4.2 [−12.2; +20.6] |
| **Diferencia neta mixta por sesión (primaria)** | **+5.7 [−10.7; +22.4]** |
| Neta taker | +6.9 [−9.5; +23.7] |
| Sin el 1 % mejor de las sesiones | −12.5 [−25.4; +1.0] |
| Subperiodos (mixta) | 2020-21 +12.9; 2022-23 −4.9; 2024-26 +10.0 (todos con IC que incluye el 0) |
| Holm de la diferencia bruta (familia ampliada) | 1.000 |

- Ganadoras al cierre: 676 en ETH y 675 en BTC; casi todas se extienden. La extensión dura 16 h de mediana (p90: 36-38
  h) y siempre termina por el trailing, nunca por el límite de 120 h.
- Bloquea 199 M1 de ETH y 178 de BTC. Por ganadora, ETH +11.2 pb [−12.6; +35.0] y BTC +1.4 [−17.1; +20.0].
- **Corrección R09 (revisión v0.3)** [CÁLCULO, mismo ensayo, N igual]: B0, el M1 de 09, no pagaba funding por el
  error de unidades de §4; la extensión sí. El sesgo era de 0.035 pb por sesión a favor de H1: la diferencia neta
  mixta pasa de +5.72 a +5.69 pb [−10.65; +22.35]. B0 pasa de +15.7 a +16.0 pb por sesión [−2.1; +33.9]. La diferencia
  bruta (+4.2, p 0.62) y el criterio no cambian.

**Veredicto:** sin evidencia (criterio preregistrado "débil"). La pequeña media positiva depende de unas pocas
sesiones: sin el 1 % mejor, es negativa. **S3 (salida por tiempo al cierre) sigue siendo la regla**; la ficha S12 queda
como ⚠️ y no se vuelve a probar con otro multiplicador del trailing sin una razón nueva (cada variante sería un ensayo).

---

## 6. H27 (cripto) · Vencimientos de CME y Deribit, y días de NFP

[CÁLCULO descriptivo, sin ensayos, `p5_h27_vencimientos.py`, `results/p5_h27_vencimientos.md`]

**Fechas por regla.**
- **CME** (futuro de BTC): último viernes del mes, liquidación a las 16:00 de Londres; si ese día no es hábil ni en
  Reino Unido ni en EE. UU., el día anterior que lo sea (Rule 35002.F, según CME SER 8848) [EVIDENCIA, vía buscador].
  La página del contrato lo redacta con "y" en vez de "o" [VERIFICAR]; solo cambiaría 2025-12 (el 26 frente al 24).
- **Deribit:** cada viernes a las 08:00 UTC; mensual, el último viernes; trimestral, el de marzo, junio, septiembre y
  diciembre [EVIDENCIA, `config/calendars/expiries.csv`, status "verificar"].
- La regla recalculada aquí coincide al 100 % con `config/calendars/expiries.csv`. Dos vencimientos del CME se
  adelantan por festivo: 2020-12-24 y 2024-03-28.
- Como los dos vencimientos mensuales caen casi siempre el mismo día, sus efectos no se pueden separar.

**Grupos** (sesiones de NYSE de 2020-09 a 2026-09): vencimiento mensual (n 72), trimestral (n 24), otros viernes
(n 231-232, control por día de la semana) y resto (n 1 206).

| Medida | BTC | ETH |
|---|---|---|
| Volatilidad de la sesión de NY: mensual / resto | ×0.81 [0.61; 1.04] | ×0.69 [0.54; 0.88] |
| Ídem: mensual / otros viernes | ×0.94 [0.69; 1.26] | ×0.78 [0.58; 1.05] |
| Ventana de Deribit (07:30-08:00 UTC): trimestral / resto | ×2.01 [1.09; 3.25] | ×1.74 [1.06; 2.60] |
| Ventana del CME (15:00-16:00 Londres): mensual / resto | ×1.05 [0.74; 1.43] | ×0.89 [0.66; 1.19] |
| ORB-DIR bruto: mensual − resto | +0.25 R [−0.38; +1.05] | −0.14 R [−0.62; +0.37] |
| ORB-BRK bruto: mensual − resto | +0.08 R [−0.36; +0.56] | −0.18 R [−0.55; +0.20] |
| M1 bruto: mensual − resto | −7.3 pb [−46.7; +35.3] | +0.2 pb [−44.4; +46.1] |

**Días de NFP** (informe de empleo de EE. UU., 08:30 ET; fechas de `config/calendars/us_events.csv`, el calendario
canónico de H01; 69 sesiones con datos; de las 72 fechas del rango, 66 tienen estado "verificado" en ese
calendario):

| Medida | BTC | ETH |
|---|---|---|
| Volatilidad de 08:30 a 09:00 ET: NFP / sin NFP | ×2.24 [1.43; 3.32] | ×1.70 [1.07; 2.56] |
| Volatilidad de la sesión de NY: NFP / sin NFP | ×0.97 [0.76; 1.21] | ×0.86 [0.66; 1.11] |
| ORB-DIR bruto: NFP − sin NFP | −0.27 R [−0.82; +0.38] | +0.11 R [−0.50; +0.79] |
| ORB-BRK bruto: NFP − sin NFP | −0.41 R [−0.82; +0.09] | −0.05 R [−0.49; +0.48] |
| M1 bruto: NFP − sin NFP | −22.0 pb [−67.1; +24.3] | +2.5 pb [−55.6; +61.5] |

**Lectura:**
- Los setups de la apertura de NY no cambian en días de vencimiento.
- El dato de empleo mueve cripto en su media hora (como el IPC, B3), pero antes de la apertura: la sesión de NY no es
  más volátil y ningún setup cambia de forma significativa. En BTC los tres setups dan menos en días de NFP, con IC que
  incluyen el 0. Si el IPC se veta por riesgo (F5), la coherencia pide decidir lo mismo para el NFP de forma explícita;
  con estos datos, el riesgo de la vela del dato es menor que el del IPC y queda fuera de la sesión [OPINIÓN].
- La sesión de NY es algo más tranquila esos días, pero frente a otros viernes la diferencia incluye el 1: parece un
  efecto viernes, no de vencimiento.
- Lo único visible es más volatilidad en la ventana de liquidación de Deribit de los vencimientos trimestrales, a las
  03:00-04:00 ET, fuera de la sesión de NY.
- No se propone como tipo de día ni como veto. Convertirlo en regla exigiría su propio preregistro.

---

## 7. H32 (cripto) · Intervalos de confianza

[CÁLCULO, `p4_h32_ic.py`, `results/p4_h32_ic.md`: 130 filas]

**Tasas de llenado** (Wilson):

| Orden | BTC | ETH |
|---|---|---|
| DIR, límite al cierre del rango, llenado atravesando (C4b) | 97.3 % [96.3; 98.0] (1 468/1 509) | 98.1 % [97.3; 98.7] (1 480/1 509) |
| Ídem, llenado tocando | 99.1 % [98.4; 99.4] | 99.1 % [98.5; 99.5] |
| BRK, límite en el nivel roto, atravesando (C4) | 27.2 % [25.0; 29.5] (410/1 507) | 26.8 % [24.6; 29.1] (405/1 510) |
| Llenadas de C4 que salen por stop | 60.5 % [55.7; 65.1] | 66.2 % [61.4; 70.6] |
| M1 a las 10:30, plantilla de C13 | — | 98.0 % [97.1; 98.6] (1 343/1 370) |

**BTC con volatilidad objetivo del 15 %** (benchmark de B27; 1 525 días de 2022-01-01 a 2026-03-09; bootstrap por
día, iid y por bloques de 21 días [OPINIÓN: un mes, conserva las rachas de volatilidad]):

| Serie | Sharpe | IC95 (bloques) | MaxDD | Rango 95 % del MaxDD (bloques) |
|---|---|---|---|---|
| BTC con volatilidad objetivo | 0.521 | [−0.44; +1.52] | 23.5 % | [13.1; 44.4] % |
| BTC comprar y mantener | 0.441 | [−0.47; +1.41] | 66.9 % | [39.5; 90.1] % |

El "rango del MaxDD" es la distribución del drawdown máximo en trayectorias remuestreadas, no un IC de un parámetro.
Con estos IC, ni la volatilidad objetivo ni T3 (0.411 [−0.876; 1.673], FINAL_REPORT) tienen un Sharpe distinto de 0,
y sus diferencias no son significativas.

**Cifras del catálogo que solo tenían t o media** (selección; el resto en `results/p4_h32_ic.md`):
- **"M1 de ETH positivo todos los años"**: es cierto solo en la media. El IC95 por año incluye el 0 en 5 de 7 años
  (2020, 2021, 2023, 2024 y 2026); excluyen el 0 2022 (+46.1 [+14.0; +78.3]) y 2025 (+33.0 [+1.4; +65.5]).
- **Mediana de M1 de ETH**: +6.2 pb [−3.0; +14.7]; incluye el 0.
- **Sin el 1 % mejor**: M1 ETH +13.3 pb [+3.0; +24.3]; M1 BTC +4.8 [−3.8; +13.5]; ORB-DIR BTC +0.097 R
  [−0.016; +0.223]; ORB-DIR ETH +0.133 R [+0.016; +0.267].
- **Con una vela de retraso**: ORB-DIR BTC neto taker −0.165 R [−0.327; −0.008]; M1 ETH bruto +20.2 pb [+9.5; +31.1].
- **C4b por sesión (verif. B)**: ETH +0.119 R [−0.062; +0.291]; BTC −0.002 R [−0.144; +0.145]. **C4**: ETH −0.027 R
  [−0.083; +0.038].
- **M1 en días bajistas (C5)**: ETH +36.9 pb [+18.8; +55.2]; BTC +19.2 [+4.4; +34.8] (fuera de Holm, *post hoc*).
- **Fin de semana, ORB UTC**: BTC DIR −0.342 R [−0.542; −0.111] … ETH DIR −0.492 R [−0.661; −0.291]; SOL sin efecto
  claro (−0.103 [−0.398; +0.270]).
- **Rebote de SOL a 4 h en 2024-26**: +51 pb [+5.0; +96.8] (n 202).

---

## 8. Series de operaciones para el agente de rentabilidad

En `docs/daytrade/research/11_cripto_pendientes/results/`, una fila por operación (CSV, UTF-8):

| Archivo | Combinación | Filas |
|---|---|---|
| `trades_C13_ETHUSDT.csv` | C13 con modelo de llenado (maker y mixto) | 1 343 |
| `trades_C13taker_ETHUSDT.csv` | C13 con entrada taker | 1 370 |
| `trades_C4b_ETHUSDT.csv`, `trades_C4btaker_ETHUSDT.csv` | C4b en las mismas condiciones | 1 343 / 1 370 |
| `sessions_C13_C4b_ETHUSDT.csv` | Las 1 371 sesiones operables, con 0 cuando no se opera (para medias por sesión) | 1 371 |
| `trades_M1_{BTC,ETH,BNB,XRP}USDT.csv` | M1 con las reglas de 09 (sin stop: sin R ni tamaño) | ≈1 498 cada una |
| `trades_ORB-DIR_*.csv`, `trades_ORB-BRK_*.csv` | ORB de NY con las reglas de 09, 4 monedas | ≈1 500 cada una |
| `trades_H35_hold_{ETH,BTC}USDT.csv` | Extensiones de H35 y su diferencia frente a B0 | 676 / 675 |

Columnas comunes: `fecha` (sesión de NYSE), `lado` (+1/−1), `R_bruto`, `pb_bruto`, `funding_pb` (coste: positivo =
se paga), `coste_ida_vuelta_pb_<escenario>`, `pb_neto_<escenario>` y `R_neto_<escenario>`. Las de C13, C4b y ORB
añaden `nocional_x_P1_0.10_P3_1.5` (nocional / capital con 0.10 % de riesgo y tope de 1.5x) y
`capital_pb_<escenario>` (pb del capital). Las horas de entrada y salida son el inicio de la vela en UTC; la orden se
ejecuta dentro de esa vela.

---

## 9. Propuestas para la v0.3 del catálogo

[OPINIÓN; este agente no edita el catálogo]
1. **Mesa de trabajo y §4.7**: sustituir "altcoins distintas de SOL: 🔒" por "BNB y XRP: ORB 🗑️; M1 ⚠️ en BNB y 🗑️ en
   XRP".
2. **E4 y C13**: el stop de catástrofe ya está probado (pasa) y el modelo de llenado cuesta ≈1.8 pb. Añadir los tres
   avisos: vetos dentro de muestra, DSR y tamaño (0.40 % al año). Nivel: ⚠️ hasta la reproducción independiente.
3. **C13 frente a C4b**: quitar "recomendada" como argumento de rendimiento; dejarlo como argumento operativo
   (latencia).
4. **§1.2, §7.2 y plantillas**: `trials_before` = N del log (hoy 126 en cripto intradía; 231 en day trading).
5. **S4 / S12**: añadir la ficha de H35 como ⚠️ sin efecto.
6. **Tipos de día de calendario en cripto**: los vencimientos de CME y Deribit y los días de NFP, medidos y sin efecto
   en los setups (§6).
7. **IC95**: sustituir las cifras con solo t por las de `results/p4_h32_ic.md`, sobre todo "positivo todos los años".

---

## 10. Limitaciones y pendientes

- **Todo es dentro de muestra.** La prueba que decide es la de datos posteriores a 2026-09-09, que hay que descargar
  desde la máquina del usuario.
- **Datos de terceros:** el parquet de la fuente no coincide con su propio manifiesto; el contraste con
  data.binance.vision lo lleva otro agente (H14) [VERIFICAR].
- **El modelo de llenado usa velas de 15 min**: no ve la cola del libro. La tasa real se mide en la demo (H17).
- **Calendario de eventos:** las pruebas usan `events_us.csv` de 09. Sus fechas de FOMC e IPC de 2020-09 a 2026-09
  coinciden una a una con el calendario canónico `config/calendars/us_events.csv` (H01) [CÁLCULO]. Los vetos cambian
  el resultado de C13 (§3.2, aviso 1).
- **Muestras bloqueadas:** ningún script de este informe lee `/home/user/harness/data/holdout/`
  (`docs/daytrade/catalogo/HOLDOUT_LOCK.md`). La prueba fuera de muestra de C13 debe usar la muestra hacia delante
  (perpetuos desde el 2026-09-11) con una especificación preregistrada.
- **Funding de BNB:** 36-65 % de ceros exactos, quizá correctos (interés 0 % en BNBUSDT) [VERIFICAR]. No afecta al
  bruto, que es lo que decide.
- **Regla del CME:** la redacción del reglamento y la de la página del contrato difieren; afecta a una fecha
  (2025-12) [VERIFICAR].
- **Sharpe anualizado con √252** en §3.4 cuando hay 229 sesiones operables al año: infla los dos Sharpe en ≈5 % por
  igual; la comparación no cambia.
- Los ficheros de bloqueo `.cripto_intradia.jsonl.flock` y `.us100_acciones.jsonl.flock` que crea `TrialsLog` no se
  suben: `.gitignore` solo cubre `data/trials/.*.flock`, no el subdirectorio.

---

## 11. Reproducción

```bash
python3 -I docs/daytrade/research/11_cripto_pendientes/t0_backfill_trials.py     # H07 (idempotente)
python3 -I docs/daytrade/research/11_cripto_pendientes/p1_c13_catstop_fill.py    # H12 (ensayo M1_OPER-01)
python3 -I docs/daytrade/research/11_cripto_pendientes/p2_bnb_xrp.py             # H13 (6 ensayos)
python3 -I docs/daytrade/research/11_cripto_pendientes/p3_h35_hold_winners.py    # H35 (ensayo M1_OPER-02)
python3 -I docs/daytrade/research/11_cripto_pendientes/p4_h32_ic.py              # H32
python3 -I docs/daytrade/research/11_cripto_pendientes/p5_h27_vencimientos.py    # H27
python3 -I docs/daytrade/research/11_cripto_pendientes/s1_series_09.py           # series de 09
python3 -I docs/daytrade/research/11_cripto_pendientes/p8_dsr_ilustrativo.py     # DSR ilustrativo
python3 -I docs/daytrade/research/11_cripto_pendientes/p9_holm_familia.py        # Holm de la familia ampliada
python3 -I docs/daytrade/research/11_cripto_pendientes/p10_correccion_funding.py # R09: M1-M5 de 09 con funding (solo, en su propio proceso)
python3 -m pytest -q docs/daytrade/research/11_cripto_pendientes/test_funding11.py  # unidades de tiempo del funding
python3 -I docs/daytrade/research/11_cripto_pendientes/trials_daytrade.py        # verifica los logs e imprime N
```

Volver a ejecutar un ensayo no gasta cuota ni duplica líneas: `register` devuelve el mismo id y las métricas
idénticas no se añaden. Bootstrap con semilla 20261130 y 2 000 remuestreos, como en 09.
