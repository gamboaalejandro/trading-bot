# Calendarios canónicos

Esta carpeta es la **única fuente de verdad** (constitución, principio V) de las sesiones de NYSE, los eventos macro de
EE. UU. y los vencimientos que usará el motor de day trading. Cierra el hueco **H01** de
`docs/daytrade/catalogo/CRITICA_v02.md` y la parte de fechas de **H27**.

> **Regla de fallo seguro.** Si hoy es posterior a `valid_until` de `meta.json`, o si el sha256 de algún archivo no
> coincide con `meta.json`, **no se opera**. `python3 -I scripts/build_calendars.py check` lo comprueba y devuelve
> código 1 en ese caso.

- **El motor lee solo esta carpeta.** `docs/daytrade/research/09_cripto/calendar_xnys.csv` y `events_us.csv` son la
  instantánea de esa investigación: no se tocan y el motor **no** las lee. Caducaron el 2026-10-30 y el 2026-08-12.
- **Los CSV se generan; no se editan a mano.** Para cambiar una fecha se edita la tabla del generador
  (`scripts/build_calendars.py`), con su fuente y su estado, y se regenera. Una edición a mano rompe el sha256 y el
  motor se bloquea: es a propósito.
- Hoy (2026-12-02): `valid_until` = **2027-12-31**; revisión recomendada antes del **2027-01-02** (`review_by`).

Términos: **ET** = hora de Nueva York (America/New_York, con horario de verano). **UTC** = hora universal, la que usa el
motor por dentro. **FOMC** = comité de la Reserva Federal que decide los tipos de interés. **SEP** = proyecciones
económicas que la Fed publica en algunas reuniones. **IPC** (CPI en inglés) = índice de precios al consumo. **NFP** =
informe de empleo de EE. UU. (*The Employment Situation*). **Opex** = vencimiento de opciones.

## Archivos

| Archivo | Qué tiene | Columnas |
|---|---|---|
| `xnys_sessions.csv` | 2 010 sesiones de NYSE del 2020-01-02 al 2027-12-31, de `exchange_calendars==4.11.1` (calendario XNYS) | `date` (día de Nueva York), `open_utc`, `close_utc`, `open_et`, `close_et`, `early_close` (media jornada, cierre a las 13:00 ET), `pre_holiday` (el siguiente día laborable es festivo de NYSE), `post_holiday` (el anterior lo fue) |
| `us_events.csv` | FOMC, IPC y NFP de 2020-09 a 2027-12 (233 filas) | `date`, `event` (`FOMC`, `FOMC_ESTRATEGIA`, `CPI`, `NFP`), `time_et`, `time_utc`, `ref_period` (mes al que se refiere el dato), `sep` (FOMC: `si`, `no`, `desconocido`), `source_url`, `status`, `method` (cómo se comprobó), `note` |
| `expiries.csv` | Vencimientos por regla, 2020-01 a 2027-12 (706 filas) | `date`, `market` (`us_equity`, `crypto`), `event`, `time_utc`, `rule`, `note`, `source_url`, `status` |
| `evidence_0830.csv` | Comprobación con datos de las fechas pasadas de IPC y NFP (ver abajo) | `date`, `event`, `source` (SPY o QQQ), barras, rangos, `ratio_range`, `ratio_vol`, `pct60`, `neighbors_max_ratio`, `verdict` |
| `meta.json` | `valid_until`, `review_by`, versión y sha256 del generador, cobertura, último evento verificado y sha256 y filas de cada CSV | — |

Medias jornadas en el periodo: 15 (la próxima, el 2026-12-24; luego el 2027-11-26). Cierre extraordinario incluido:
2025-01-09 (luto nacional por Jimmy Carter). El calendario de 2027 coincide con el anuncio oficial de NYSE de festivos
y cierres anticipados de 2026-2028 [EVIDENCIA, vía buscador:
[NYSE Group, 2025-12-23](https://ir.theice.com/press/news-details/2025/NYSE-Group-Announces-2026-2027-and-2028-Holiday-and-Early-Closings-Calendar/default.aspx)].

## Estados: `verificado` y `verificar`

| Evento | `verificado` | `verificar` |
|---|---|---|
| FOMC (58 decisiones y 1 reunión de estrategia) | Las 59: leídas directamente en federalreserve.gov el 2026-12-02 (calendario 2021-2027, página histórica de 2020 y comunicado del 2026-11-12 sobre 2027). Las de 2027 son **tentativas** hasta la reunión anterior, como dice la propia Fed | — |
| IPC (87) | 66: fechas hasta el 2026-08-21 con pico claro a las 08:30 ET en SPY o QQQ | 21: 5 de 2020-21 con reacción débil, 3 del 2026-09/11 confirmadas solo por noticias del mismo día, 1 programada en 2026 y las 12 de 2027 |
| NFP (87) | 66, igual que el IPC | 21: 1 de 2020 con reacción débil, 3 en Viernes Santo (bolsa cerrada), 2025-04-04 (pre-market ya muy volátil por los aranceles), 3 del 2026-09/11 con noticias, 1 programada en 2026 y las 12 de 2027 |

**Una fila `verificar` cuenta como evento real:** el veto se aplica igual. Equivocarse en ese sentido cuesta un día sin
operar; equivocarse en el otro deja operar en un día de dato [OPINIÓN].

`FOMC_ESTRATEGIA` (2027-10-27) es una reunión **sin decisión de política**: "will announce its policy decision as usual
on the second day of each meeting, except the October 26-27 meeting" [EVIDENCIA:
[Fed, 2026-11-12](https://www.federalreserve.gov/newsevents/pressreleases/monetary20261112a.htm)]. No tiene hora. El veto
F4 del catálogo se refiere a las filas `FOMC` (comunicado a las 14:00 ET); qué hacer el día de estrategia lo decide la
combinación.

### Por qué IPC y NFP no salen de bls.gov

bls.gov responde 403 a este contenedor, también con un navegador Chromium (un solo intento, el 2026-12-02, sin cambiar
cabeceras). Por eso [CÁLCULO, `verify-0830`]:
- **Pasado con datos** (hasta el 2026-08-21, último día de QQQ 1 min; SPY 1 min llega al 2026-04-09): se mide cada fecha
  candidata en los datos de 1 minuto con pre-market desde las 04:00 ET. Criterio fijado antes de mirar: **pico** si el
  rango de 08:30-08:34 ET es ≥ 3 veces la mediana de los bloques de 5 min de 07:00-08:29 del mismo día, el volumen
  también ≥ 3 veces y el rango supera al 80 % de los 60 días anteriores. **132 de 142** fechas dan pico.
- Lo que el pico prueba: ese día salió un dato importante a las 08:30. Lo que no prueba: que fuera el IPC y no otro dato
  de las 08:30. Las fechas candidatas salen del calendario anterior de la investigación (IPC) y del patrón de BLS (NFP).
- **Las 10 sin pico** quedan en `verificar` con su motivo en `method` y `note`.
- **Después del 2026-08-21** no hay datos locales: las fechas salen del buscador (fragmentos de las páginas de BLS o
  noticias del mismo día) y quedan en `verificar` [VERIFICAR].
- La instantánea anterior (`09_cripto/events_us.csv`) y este calendario coinciden en las 48 fechas de FOMC y las 71 de
  IPC que tienen en común [CÁLCULO].

Cambios de fecha que recoge el calendario [EVIDENCIA, notas de cada fila]: cierre del Gobierno de octubre-noviembre de
2025 (IPC de septiembre el 2025-10-24, IPC de octubre cancelado, empleo de septiembre el 2025-11-20 y el de octubre y
noviembre juntos el 2025-12-16); cierre parcial de febrero de 2026 (empleo el 2026-02-11 e IPC el 2026-02-13); y
empleo en jueves cuando el viernes es festivo (2025-07-03 y 2026-07-02).

## Vencimientos (`expiries.csv`)

| `event` | Regla | Fuente | Estado |
|---|---|---|---|
| `opex_mensual` | 3.er viernes del mes; si es festivo de NYSE, el día hábil anterior | Circular de Cboe sobre Viernes Santo ([RG00-039](https://res-certification.cboe.com/resources/regulation/circulars/regulatory/RG00-039.pdf)) y cambio de la OCC al viernes en 2015 ([SR-OCC-2013-802](https://www.sec.gov/rules-regulations/self-regulatory-organization-rulemaking/sr-occ-2013-802)) | `verificar` (leídas vía buscador) |
| `cuadruple_hechiceria` | El opex de marzo, junio, septiembre y diciembre: vencen a la vez futuros y opciones sobre índices y opciones sobre acciones. Incluye el opex mensual (no se duplica la fila). El nombre es histórico: los futuros sobre acciones individuales ya no cotizan en EE. UU. | ídem | `verificar` |
| `fin_de_mes` | Última sesión de NYSE del mes. El primer día del mes siguiente se obtiene de `xnys_sessions.csv` | `exchange_calendars` 4.11.1 | `verificado` |
| `cme_btc_vencimiento` | Último viernes del mes a las 16:00 de Londres (15:00 o 16:00 UTC). Si no es día hábil **ni** en Reino Unido **ni** en EE. UU., el día anterior. Días hábiles: XLON y XNYS | [CME Rulebook, cap. 350, Rule 35002.F](https://www.cmegroup.com/rulebook/CME/IV/350/350.pdf) | `verificar`: la ficha del contrato dice "si no es día hábil en ambos", que es más estricto. El 2025-12-26 (Boxing Day) da viernes con el reglamento, y fuentes de terceros también dan el 26 |
| `deribit_semanal` | Cada viernes a las 08:00 UTC | [Deribit, Contract Introduction Policy](https://support.deribit.com/hc/en-us/articles/25944688876957-Contract-Introduction-Policy) | `verificar` |
| `deribit_mensual` | Último viernes del mes a las 08:00 UTC (incluye el semanal) | ídem | `verificar` |
| `deribit_trimestral` | Último viernes de marzo, junio, septiembre y diciembre a las 08:00 UTC (incluye el mensual) | ídem | `verificar` |

Casos movidos por festivo en el periodo: opex del 2022-04-14 y 2025-04-17 (Viernes Santo); cuádruple hechicería del
2026-06-18 y 2027-06-17 (Juneteenth); CME del 2020-12-24, 2024-03-28, 2026-12-24 y 2027-03-25.

## Tipos de día de H27 que ya tienen fechas

Opex mensual, cuádruple hechicería, fin de mes, vísperas y días posteriores a festivo (`pre_holiday`,
`post_holiday`), vencimientos de CME y Deribit, y NFP. **Ninguno está medido:** medir su efecto en un setup cuesta un
ensayo y se preregistra antes, como cualquier otro (catálogo, §1.3). Aquí solo están las fechas.

## Cómo se regenera

```bash
python3 -I scripts/build_calendars.py verify-0830   # opcional: rehace evidence_0830.csv; necesita SPY y QQQ locales
python3 -I scripts/build_calendars.py build         # escribe los CSV y meta.json; byte a byte reproducible
python3 -I scripts/build_calendars.py check         # fallo seguro: código 0 = se puede operar; 1 = no
python3 -I scripts/build_calendars.py check --today 2027-06-01   # prueba con otra fecha
```

Requisitos: `exchange_calendars==4.11.1` (el generador se niega con otra versión) y pandas. `build` usa el
`evidence_0830.csv` guardado, así que no necesita los datos de mercado.

Cuándo regenerar [OPINIÓN]:
1. **Cada mes**, antes de `review_by`: comprobar en bls.gov y federalreserve.gov (desde una máquina con acceso) que no
   hay fechas movidas, y pasar a `verificado` lo que se confirme. `check` avisa cuando la revisión está vencida, pero no
   bloquea.
2. **Siempre** que haya un cierre del Gobierno de EE. UU., una reunión extraordinaria de la Fed o un cierre extraordinario
   de NYSE. En 2025 un cierre retrasó varias publicaciones de IPC y empleo y canceló el IPC de octubre.
3. Antes del 2027-12-31: añadir 2028 (sesiones, la reunión del FOMC del 2028-01-25/26 y el calendario de BLS de 2028).
4. Si cambia la versión de `exchange_calendars`, revisar las diferencias de sesiones antes de subir el pin.

## Cómo debe leerlo el motor

1. Al arrancar y cada día antes de la primera evaluación: `check(hoy)`. Si falla, ninguna combinación abre posiciones
   (D1 y F3 del catálogo). El motor de day trading aún no existe (hueco H04): esta es la interfaz que debe usar.
2. Horas: usar `open_utc`, `close_utc` y `time_utc`. Las columnas `_et` son para leer, no para calcular.
3. Vetos: una fila de `us_events.csv` veta su día según la combinación (F4 para `FOMC`; F5 para `CPI` en cripto),
   sea cual sea su `status`.
4. `docs/daytrade/catalogo/` y las plantillas citan todavía `09_cripto/calendar_xnys.csv` y `events_us.csv`. Quien
   mantenga el catálogo debe cambiar esas referencias a esta carpeta.

## Procedencia de lo leído y descargado (2026-12-02)

| Qué | Origen | sha256 |
|---|---|---|
| Calendario del FOMC 2021-2027 (última actualización de la página: 2026-11-18) | https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm | `7b8d6f50b9071c086e9090fc69fdfa26451f77bfa2a673feb29dc97d44a54da8` |
| Reuniones del FOMC de 2020 | https://www.federalreserve.gov/monetarypolicy/fomchistorical2020.htm | `2dde871ca36b38b7fb3c15c15473ffec0e20e5cf7a432c958869d5b89d8fe4e4` |
| Calendario revisado de 2027 (2026-11-12) | https://www.federalreserve.gov/newsevents/pressreleases/monetary20261112a.htm | `96b28b7781ec27a49c16bedf05b70994ec40b52e935f7c31d8fa4d128e51518b` |
| Calendario inicial de 2027 y hora del comunicado, 14:00 ET (2025-09-05) | https://www.federalreserve.gov/newsevents/pressreleases/monetary20250905a.htm | `7a6828ba8643fae2ac4dbf10abd52c26bd58f889df79d67a6956fb12366a129e` |
| SPY 1 min (comprobación de las 08:30) | github.com/prsdro/spy @ `36c18e584a32cd3b4f119a15ef786e3a023fdcb7`, `data/candles_1m.csv.gz` | `371ed38b698322bd0119f2de34a984da524145b356c4dc8578dedc4db9406dc8` |
| QQQ 1 min (comprobación de las 08:30) | github.com/ramires666/rtharb @ `3c95880f5b9977f84e042a4076b96669f2f8f895`, normalizado (`DATOS_REGENERADOS.md`) | `4a2931526ea75c6f44eb3bc7939ed0d6106f0bf7dda0075390c0c3439d0422e0` |
| Sesiones de NYSE y de Londres | paquete `exchange_calendars==4.11.1` (PyPI) | — |

Las páginas HTML cambian con el tiempo: el sha256 identifica la versión que se leyó. No se guardan en el repo.

## Límites

- No hay eventos no programados (reuniones de urgencia, discursos de la Fed) ni datos de las 10:00 ET: siguen 🔒 en el
  catálogo. El stop en el servidor (S1) es la protección para lo no programado.
- Las fechas futuras de IPC y NFP salen del buscador: [VERIFICAR] hasta confirmarlas en bls.gov.
- Los vencimientos son por regla: si una bolsa cambia una fecha concreta, la regla no lo sabe.
- Deribit también tiene vencimientos diarios: no se listan.
