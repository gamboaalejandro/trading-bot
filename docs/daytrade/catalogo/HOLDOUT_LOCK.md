# Muestras intactas bloqueadas (H16)

Fecha: 2026-12-02. Agente: datos-oficiales. Cierra la parte de datos del hueco **H16** de `CRITICA_v02.md`.

Etiquetas: [EVIDENCIA] = dato de una fuente citada. [CÁLCULO] = sale de
`docs/research/data_scripts/contrast_official_binance.py holdout` o de `exchange_calendars`. [OPINIÓN] = juicio propio.
[VERIFICAR] = sin confirmar.

Una **muestra intacta** (en inglés, *holdout*) es un trozo de datos que nadie ha mirado con ninguna estrategia. Sirve
para comprobar una sola vez, al final, una regla que ya está fijada. Si alguien la mira antes, deja de servir: cualquier
ajuste posterior estaría hecho "viendo el examen".

## La regla

> **Nadie calcula nada sobre estas muestras hasta que una especificación preregistrada lo diga.** La especificación
> nombra la muestra, la regla exacta, los parámetros congelados, la métrica y el criterio de aprobado **antes** de
> abrirla. La muestra se abre **una sola vez** y la apertura queda registrada (quién, cuándo, para qué, commit).

- Ningún script del repo lee `/home/user/harness/data/holdout/`. Esto incluye los verificadores, los notebooks y los
  agentes. Hay dos excepciones: el control de integridad (`sha256sum -c`), que no interpreta el contenido, y el propio
  comando de bloqueo (`contrast_official_binance.py holdout`), que lee los zips una sola vez para el control estructural
  y se niega a volver a correr si ya existe `MANIFEST.json`.
- Lo que se hizo al descargar es **solo control estructural**: filas, duplicados, alineación con la rejilla de 15 min,
  coherencia de OHLC (cuántas velas la incumplen), velas sin operaciones y huecos. **No** se calcularon precios medios,
  rentabilidades, rangos, volatilidades ni nada de una estrategia. No es un ensayo.
- Los archivos están en modo solo lectura (0444; carpetas 0555). Es un freno técnico, no una protección: el usuario root
  puede saltárselo. Lo que protege la muestra es la regla y el registro.
- Si el contenedor se recicla, se vuelven a descargar con el mismo comando y se comprueban contra los sha256 del anexo.
  Binance publica un `.CHECKSUM` por archivo; el script rechaza cualquier zip que no coincida.

## Qué está bloqueado [CÁLCULO]

| Muestra | Fuente oficial | Rango (UTC) | Velas de 15 min | Sesiones de NYSE en el rango | Control estructural |
|---|---|---|---|---|---|
| **Spot ETHUSDT** | data.binance.vision `spot/monthly/klines/ETHUSDT/15m/`, 2017-08 a 2020-08 (37 zips) | 2017-08-17 04:00 → 2020-08-31 23:45 | 106 171 | 765 | 0 duplicados, 0 NaN, 0 OHLC incoherentes; 550 velas faltan en 15 ventanas de mantenimiento; 81 desalineadas; 10 con cierre irregular; 141 sin operaciones |
| **Spot BTCUSDT** | ídem, `BTCUSDT` (37 zips) | 2017-08-17 04:00 → 2020-08-31 23:45 | 106 171 | 765 | igual que ETH, con 47 velas sin operaciones |
| **Perpetuo BTCUSDT** (adelante) | `futures/um/monthly/klines/BTCUSDT/15m/` 2026-09 a 2026-11 y `futures/um/daily/klines/BTCUSDT/15m/` 2026-12-01 | 2026-09-11 00:00 → 2026-12-01 23:45 | 7 872 | 57 | rejilla completa: 0 huecos, 0 duplicados, 0 desalineadas, 0 velas sin operaciones |
| **Perpetuo ETHUSDT** (adelante) | ídem, `ETHUSDT` | 2026-09-11 00:00 → 2026-12-01 23:45 | 7 872 | 57 | igual que BTC |

- Datos: `/home/user/harness/data/holdout/` (fuera de git; 82 zips, 12.1 MB), con la misma estructura de rutas que el
  archivo de Binance.
- `MANIFEST.json`: URL, sha256, tamaño y estado de cada zip, más el control estructural de cada muestra.
  sha256 = `2e1c4e3f82889347ea87d1b52c660b4f83fa12fdd7f4adc6636aa071410a137f` (lleva la hora de descarga).
- `SHA256SUMS`: una línea por zip, para `sha256sum -c`.
  sha256 = `28054d9a41aecc0353ee5b6ce183266ed457590f943d06dab75fbcb31e86938f`.
- El archivo mensual de 2026-09 también trae del 1 al 10 de septiembre. Esos días **no** forman parte de la muestra
  adelante (empieza el 2026-09-11), pero van dentro del mismo zip bloqueado: tampoco se usan.

**Detalle del spot 2017-2020** [CÁLCULO, solo fechas]. Los huecos son ventanas de mantenimiento del exchange, iguales en
BTC y ETH. Los de 2 h o más: 2017-09-06 16:00-22:45; **2018-02-08 00:30 → 2018-02-10 06:00** (215 velas); 2018-06-26
02:00-11:45; 2018-07-04 00:30-07:45; 2018-10-19 06:00-09:15; 2018-11-14 02:00-08:45; 2019-03-12 02:00-07:45; 2019-05-15
03:00-12:45; 2019-08-15 02:00-09:45; 2019-11-13 02:00-04:00; 2019-11-25 02:00-03:45; 2020-02-19 11:45-17:15 (cubre la
apertura de NY); 2020-03-04 09:30-11:15; 2020-04-25 02:00-04:15; 2020-06-28 02:00-05:15. Las 81 velas desalineadas son
del reinicio del 2018-02-09/10, que arrancó fuera de la rejilla de 15 min. La especificación que abra la muestra debe
decir de antemano qué hace con ellas. Lo coherente con el catálogo es: quitar las desalineadas y no operar una sesión si
falta alguna vela de su ventana [OPINIÓN].

## Por qué estas y no otras

- **Spot 2017-2020 en 15 min.** Es anterior a los perpetuos (que empiezan en 2020-09) y ninguna investigación intradía
  lo ha usado: en `docs/daytrade/` solo lo menciona la crítica [CÁLCULO: búsqueda en el repo]. Es la candidata natural
  para comprobar la **señal** de M1 (E4) fuera de muestra. Ojo: es spot, no perpetuo; es el régimen anterior a los ETF
  de 2024; y el coste del spot de Binance hace basura el day trading en spot (§4.7 del catálogo). Sirve para comprobar
  si la señal bruta existe, no para operar [OPINIÓN].
- **Perpetuos desde el 2026-09-11.** Es el fuera de muestra genuino hacia delante: la investigación intradía usó datos
  hasta el 2026-09-09/10 (`DATOS_REGENERADOS.md`). Crece cada día. Toda vela posterior al 2026-09-10 de BTCUSDT y
  ETHUSDT queda bloqueada por esta regla, también la que se descargue en el futuro. [OPINIÓN] Conviene extender la regla
  a todas las monedas: las altcoins de H13 también se evaluarían mejor con datos que nadie ha mirado.

## Relación con los otros holdouts del repo

- **Holdout diario de futuros, 2026-03-10 a 2026-09-10** (`config/research.yml`, `splits.holdout.futures`). La
  investigación intradía de cripto ya usó esos meses: sus datos llegan al 2026-09-09 [EVIDENCIA: `DATOS_REGENERADOS.md`
  §3; `09_cripto_intradia.md`, 1 509 sesiones de 2020-09 a 2026-09]. Para estrategias intradía **no** está intacto. Para el
  motor diario, el PLAN ya lo daba por contaminado en parte (PLAN, línea 99).
- **OOS congelado de spot diario, 2017-08-17 a 2020-08-31** (`splits.frozen_oos_spot`). Es el mismo periodo que el spot
  de 15 min bloqueado aquí. Ya se usó a diario para TREND: T4 dio SR −0.196 en 2017-2020 [EVIDENCIA:
  `docs/research/results/FINAL_REPORT.md`, línea 88]. Para tendencia diaria ya no está intacto. Para señales intradía de
  15 min sí: nadie las ha calculado ahí. Abrir el spot de 15 min deja ver también su versión diaria, así que la apertura
  debe coordinarse con la investigación diaria [OPINIÓN].

## Cómo se abrirá (cuando una especificación lo pida)

`apps/research/validation/holdout.py` **no encaja tal cual** [CÁLCULO: lectura del código]:
- `holdout_window()` solo conoce las ventanas `futures` y `spot` de `config/research.yml` (`splits.holdout`);
- `HoldoutLock.open()` escribe en el registro esas dos ventanas del motor diario, no las de estas muestras;
- `check_outside_holdout()` protegería mal: el perpetuo adelante empieza el 2026-09-11 y el spot bloqueado es anterior
  a 2020-09.

Propuesta [OPINIÓN], para quien mantenga `config/research.yml` y `apps/research/` (este agente no los edita):
1. Añadir en `config/research.yml` una sección `splits.holdout_intraday` con `spot_15m_2017_2020` (2017-08-17 →
   2020-08-31) y `futures_15m_forward` (2026-09-11 → abierto).
2. Generalizar `HoldoutLock` para que reciba la clave de la muestra y registre su ventana, con tests.
3. Hasta entonces, la apertura se registra con `HoldoutLock(path="data/trials/daytrade/holdout_<muestra>.lock")`,
   que es de un solo uso y queda sellado con sha256, y se anota en este documento. El campo `windows` de ese registro
   mostrará las ventanas diarias: hay que leerlo junto con este documento.

Pasos el día de la apertura:
1. Preregistrar la especificación y registrarla como ensayo en el log de day trading (`data/trials/daytrade/`).
2. Comprobar la integridad: `cd /home/user/harness/data/holdout && sha256sum -c SHA256SUMS`.
3. Abrir con el registro de un solo uso. Calcular **una vez**. Publicar el resultado, sea el que sea.

## ¿Hay forma de conseguir US100 posterior a 2023-09?

Desde este contenedor, **no hay ningún CFD de US100 posterior a 2023-09**: Dukascopy está bloqueado en la red. Opciones:

| Vía | Qué da | Dónde se hace | Valoración |
|---|---|---|---|
| **Exportar M1 del CFD desde la demo de MT5** (`copy_rates_range`) | Velas del broker donde se operará: es el dato correcto para C11/C2/C12 | PC Windows del usuario | La mejor. La profundidad del histórico M1 depende del broker [VERIFICAR al elegir broker] |
| **Dukascopy desde la máquina del usuario** (web de datos históricos o `dukascopy-node`) | US100 (`USATECHIDXUSD`) en 1 min desde 2013 sin el tope de 200 000 filas | PC del usuario | Buena para extender el CFD de investigación. Licencia de uso a revisar [VERIFICAR] |
| **QQQ 1 min SIP (rtharb)**, 2024-08-22 a 2026-08-21 | ETF del Nasdaq-100, no el CFD | Ya está en local | **No es fuera de muestra:** la investigación de US100 ya lo usó |
| **Perpetuos TradFi QQQUSDT y SPYUSDT** de Binance | Velas de 1 min desde 2026-04 en data.binance.vision [CÁLCULO: existen los `.CHECKSUM` de 2026-04 en adelante] | Este contenedor | Proxy hacia delante que nadie ha mirado. Es un perpetuo 24/7 sobre el ETF, no el CFD; solo serviría la parte de horario regular. Decisión del usuario 2026-12-02: solo registro de datos de lectura |
| Repos de GitHub | Solo `forexdata3/usatechidxusd` (135 KB, sin descripción ni licencia) | — | No sirve: 135 KB no caben años de velas intradía, y la procedencia es desconocida |

[OPINIÓN] Para C11, el fuera de muestra útil es el CFD del broker exportado desde la demo. Conviene exportarlo
**ya**, guardarlo con su sha256 y bloquearlo con esta misma regla antes de mirarlo.

## Cómo se reproduce

```bash
python3 -I docs/research/data_scripts/contrast_official_binance.py holdout   # se niega si ya existe MANIFEST.json
cd /home/user/harness/data/holdout && sha256sum -c SHA256SUMS                # integridad, sin leer el contenido
```

Si el contenedor se recicló, el comando vuelve a descargar los mismos zips. El mes en curso cambia la lista de archivos
diarios de la muestra adelante; los de este anexo siguen siendo verificables por su sha256.

## Anexo: sha256 de los 82 zips bloqueados

| Archivo (relativo a `/home/user/harness/data/holdout/` y a `https://data.binance.vision/data/`) | sha256 |
|---|---|
| `futures/um/daily/klines/BTCUSDT/15m/BTCUSDT-15m-2026-12-01.zip` | `2779291069aafd8b535ce607fdf24be40c47e49e8da6e64a1c894634ea481dc5` |
| `futures/um/daily/klines/ETHUSDT/15m/ETHUSDT-15m-2026-12-01.zip` | `d05fb33a6a21e69a6b7395d80e0d6f7ab5725e7172b84dcc2b7264e7d099ea11` |
| `futures/um/monthly/klines/BTCUSDT/15m/BTCUSDT-15m-2026-09.zip` | `e879fa6903fd905201bd1f59e456773638cdf8c13848da79331cee89b0046964` |
| `futures/um/monthly/klines/BTCUSDT/15m/BTCUSDT-15m-2026-10.zip` | `4c146566bbff66b73f4058120be7d2188d7cef4d2fd7c0deab8308233de80b85` |
| `futures/um/monthly/klines/BTCUSDT/15m/BTCUSDT-15m-2026-11.zip` | `28017f066ac5368b77ad8773a6516ad648c52ec3752d7ba4e0014acec491e9f0` |
| `futures/um/monthly/klines/ETHUSDT/15m/ETHUSDT-15m-2026-09.zip` | `1dc572ea53979b37c55d950b2a8ad337eb3846cdcfd85864a609c70c526d934a` |
| `futures/um/monthly/klines/ETHUSDT/15m/ETHUSDT-15m-2026-10.zip` | `364819225740c57472bace9e2199ad02a581c9dad815994efaac1df10cfe19d2` |
| `futures/um/monthly/klines/ETHUSDT/15m/ETHUSDT-15m-2026-11.zip` | `728a097b83370d36c3c286e3d8f8211e791b79c9939bfcce780adfe41bbe95fb` |
| `spot/monthly/klines/BTCUSDT/15m/BTCUSDT-15m-2017-08.zip` | `119638682394012f715cccec421effeddf321dfd497cdace16fb6745f63716d1` |
| `spot/monthly/klines/BTCUSDT/15m/BTCUSDT-15m-2017-09.zip` | `3f2aef6a924c4a5c392e632ddd86789a1dacebf96b4f66ed51762b8bcd46693f` |
| `spot/monthly/klines/BTCUSDT/15m/BTCUSDT-15m-2017-10.zip` | `f44f3a8ba520a4d9badfb8baf5057ca8dc39bb352be20e5d47074ff43a05e612` |
| `spot/monthly/klines/BTCUSDT/15m/BTCUSDT-15m-2017-11.zip` | `e381bb68b9a1b5f51399bcce2300cf1ddd48929d16946334db958b6befb6e2e1` |
| `spot/monthly/klines/BTCUSDT/15m/BTCUSDT-15m-2017-12.zip` | `a737d013096403196346f6297fe21fce7e3e8f7b6366e517535d9835eeb2fdf4` |
| `spot/monthly/klines/BTCUSDT/15m/BTCUSDT-15m-2018-01.zip` | `26a667bcead0cee1b67262fab643b792675da828157c048f0ab2a55b7a0c647c` |
| `spot/monthly/klines/BTCUSDT/15m/BTCUSDT-15m-2018-02.zip` | `9b7f75cef2aefea621bfedb0f136f15fc60aed5e6f4da1c521765a4c267123e0` |
| `spot/monthly/klines/BTCUSDT/15m/BTCUSDT-15m-2018-03.zip` | `52982e2c0ceb520365cf320c631fd0603aff6d0b0b0a81d06e2c23f5a81e8be2` |
| `spot/monthly/klines/BTCUSDT/15m/BTCUSDT-15m-2018-04.zip` | `d8ca1f9035eb38d4dcc0d3090217b91469a7759b971fe358b2ee94f0f9efe8c8` |
| `spot/monthly/klines/BTCUSDT/15m/BTCUSDT-15m-2018-05.zip` | `64f1de1e421254e6c797ccd922c83a797fdfa0ff54211216cbe0f1c00c4d2f75` |
| `spot/monthly/klines/BTCUSDT/15m/BTCUSDT-15m-2018-06.zip` | `a80442581d5ac478c283158bc754b62c90cb45bac2081126b2a5f3400ddd74bc` |
| `spot/monthly/klines/BTCUSDT/15m/BTCUSDT-15m-2018-07.zip` | `51f265dad76b5d1223495a7d7516f8f4aef989b9804c883a48927ae507786aef` |
| `spot/monthly/klines/BTCUSDT/15m/BTCUSDT-15m-2018-08.zip` | `b140dbc7b630a466d962c11f192975b1f274f650a6e55ddeea8d9874fcd8add0` |
| `spot/monthly/klines/BTCUSDT/15m/BTCUSDT-15m-2018-09.zip` | `17c6956d455bcba50c83a17fb04f5c84feddfd3f217cbb117c3f6fe8fe366667` |
| `spot/monthly/klines/BTCUSDT/15m/BTCUSDT-15m-2018-10.zip` | `11cbfe947954b0b3abfa3ccac9c5223112584143ccc7aef11fbfbd1fb81d0227` |
| `spot/monthly/klines/BTCUSDT/15m/BTCUSDT-15m-2018-11.zip` | `d496a440162faab404184cce0b3a3230c2d03816688b82a899222e23e86beef6` |
| `spot/monthly/klines/BTCUSDT/15m/BTCUSDT-15m-2018-12.zip` | `c40b6684abd9680124a9b9c5ddf5d77ebc00a732f26a75547d18fd6ae24eb177` |
| `spot/monthly/klines/BTCUSDT/15m/BTCUSDT-15m-2019-01.zip` | `ca05832be5e1e4b5e527976fa295017721146f5ee8591f6c8a654eb190a6086d` |
| `spot/monthly/klines/BTCUSDT/15m/BTCUSDT-15m-2019-02.zip` | `a1ee18d725e22e40e4f8332abdcf253d3d28d60ef258a516e3bd45e6564994c2` |
| `spot/monthly/klines/BTCUSDT/15m/BTCUSDT-15m-2019-03.zip` | `a5a0e2d00439088327fd67aaf5879feab702199c2cbc2b9a68c65a2d088479a2` |
| `spot/monthly/klines/BTCUSDT/15m/BTCUSDT-15m-2019-04.zip` | `5e66fadf52ddff776d1653c2c3964d01bf35e685006ff9dd5eb01e8b3c49a7a5` |
| `spot/monthly/klines/BTCUSDT/15m/BTCUSDT-15m-2019-05.zip` | `dbb74d304f9e7335950e55ba1f6f2df34eae8b9b2b6451cdf98d6ae5691d88c6` |
| `spot/monthly/klines/BTCUSDT/15m/BTCUSDT-15m-2019-06.zip` | `c01a2fd88d423dce6379c26e6b61e6b77b37f2b32b4c2f4e321566fe826b56d5` |
| `spot/monthly/klines/BTCUSDT/15m/BTCUSDT-15m-2019-07.zip` | `6afeec7968c1071d8ffb7a9349f4e04ee0240049bf96a8ae4ba22fb04552dc7e` |
| `spot/monthly/klines/BTCUSDT/15m/BTCUSDT-15m-2019-08.zip` | `af37942d6d6dcfa8cca23ba87cf0da704bdc816b812463c8f19b7a8a0d5aa54a` |
| `spot/monthly/klines/BTCUSDT/15m/BTCUSDT-15m-2019-09.zip` | `e26624f88f3836be3ae845ed5966f6db52c866c4c934522a98d893ccddb2f012` |
| `spot/monthly/klines/BTCUSDT/15m/BTCUSDT-15m-2019-10.zip` | `d51c02da9e1ed8f33e615a5cfc5b707843861c23a734382a48e341c18e66921e` |
| `spot/monthly/klines/BTCUSDT/15m/BTCUSDT-15m-2019-11.zip` | `6a7dd7fa45811f4f9fcaf55a1e6f9b534714e4eb05a36f0cb9e05d550360d91d` |
| `spot/monthly/klines/BTCUSDT/15m/BTCUSDT-15m-2019-12.zip` | `c51a7436f0b220005d2fd3279431384b7a08166ad5ed6c114e217dc811b16fe5` |
| `spot/monthly/klines/BTCUSDT/15m/BTCUSDT-15m-2020-01.zip` | `f3e6e57450b4e947aa34a0fd075ccf36be79e469a481eb08f63b1a6b299d3bdf` |
| `spot/monthly/klines/BTCUSDT/15m/BTCUSDT-15m-2020-02.zip` | `3986551ecbf7078c607f10199cec630c46e9b5919fb2541ef1b3abeea31eb406` |
| `spot/monthly/klines/BTCUSDT/15m/BTCUSDT-15m-2020-03.zip` | `0ace9004d2a636f6cf43104ac6e862513b643576b5d94335a4342988dfbfc8be` |
| `spot/monthly/klines/BTCUSDT/15m/BTCUSDT-15m-2020-04.zip` | `ba17900695e5857989877662b62f890de40074c138e8c91e05a2dbe37daa94d1` |
| `spot/monthly/klines/BTCUSDT/15m/BTCUSDT-15m-2020-05.zip` | `474b584a088f210e6406a65402caa0e98b3c040264db93bb2cdb2d7b1ff0e350` |
| `spot/monthly/klines/BTCUSDT/15m/BTCUSDT-15m-2020-06.zip` | `b0c0c5d0ceeeda7619e7c014873d7b48d2b883facc591b2b4f753aa3f438c0a6` |
| `spot/monthly/klines/BTCUSDT/15m/BTCUSDT-15m-2020-07.zip` | `608fe9683436c46bde2400a9389337a528e9df505010f64b26e5300ba48e0294` |
| `spot/monthly/klines/BTCUSDT/15m/BTCUSDT-15m-2020-08.zip` | `dde79916f0d46941f4d2e8a2726ba1b9a3089361ba1f2d45360609a8d098decc` |
| `spot/monthly/klines/ETHUSDT/15m/ETHUSDT-15m-2017-08.zip` | `5e3dce8f43ad6e8fbd27b1a342506b8724e7a174ead1b2eb752e39f0bee5e4d7` |
| `spot/monthly/klines/ETHUSDT/15m/ETHUSDT-15m-2017-09.zip` | `563cfb82fdb1a627bdfb7e1e9ccefd203c5f2a7570493419d1292a3e9a9359b0` |
| `spot/monthly/klines/ETHUSDT/15m/ETHUSDT-15m-2017-10.zip` | `be1663aa1144064097157d5699589aa8a6444de146c1bfee5edbcd5d234cc1f7` |
| `spot/monthly/klines/ETHUSDT/15m/ETHUSDT-15m-2017-11.zip` | `b14c03f1a6a2b3aa8239abd8b41e282001b5cc5d93b80019d5f38b47e0c98de3` |
| `spot/monthly/klines/ETHUSDT/15m/ETHUSDT-15m-2017-12.zip` | `5d7d040105cf556093f51712f9f307fe824e3f82ec79af9d197f71448e13a193` |
| `spot/monthly/klines/ETHUSDT/15m/ETHUSDT-15m-2018-01.zip` | `dd0e77d9fd0c50a724eb4a1d77810cd8626879f8243f31380bccf7329f0ea42a` |
| `spot/monthly/klines/ETHUSDT/15m/ETHUSDT-15m-2018-02.zip` | `5b33f85cccf38fb1f08c437bfafc1fe7ebf1abda4ca6271b8cf4718c9338dc25` |
| `spot/monthly/klines/ETHUSDT/15m/ETHUSDT-15m-2018-03.zip` | `16337d9a57130adb1cc33d9fc1927f63805dfe0c29ea09384343f7e8a4dc788f` |
| `spot/monthly/klines/ETHUSDT/15m/ETHUSDT-15m-2018-04.zip` | `c59dc84ecef8354b68d1250ce7005534a0fa2b4ea72e84874fbfda8a7e04e508` |
| `spot/monthly/klines/ETHUSDT/15m/ETHUSDT-15m-2018-05.zip` | `d4e838ffeb87cd662ef1044a9dd86c1df6c3d577e45d036f7c17f26c2543eca3` |
| `spot/monthly/klines/ETHUSDT/15m/ETHUSDT-15m-2018-06.zip` | `68d6cec34f798cb475a2f8d1c70f5b40f98ebe9c7557b157ac1f26584c92971f` |
| `spot/monthly/klines/ETHUSDT/15m/ETHUSDT-15m-2018-07.zip` | `28b4a610f56e1a898dfe7c1807ed13bb3d9722bf992def17da800ffc19bec677` |
| `spot/monthly/klines/ETHUSDT/15m/ETHUSDT-15m-2018-08.zip` | `f7f3f5ac853a8182064ce722f129050ca5918a6aefeb53bf0d6bd67554acb1bf` |
| `spot/monthly/klines/ETHUSDT/15m/ETHUSDT-15m-2018-09.zip` | `a079916d052b38ead44c7d8fac833c33cef78b295150ee5e48c7e5517b7dcc5b` |
| `spot/monthly/klines/ETHUSDT/15m/ETHUSDT-15m-2018-10.zip` | `189b7f09f258c07417ee235dabe08b540deca01648f3f3c7f0de7d2d3b1d142c` |
| `spot/monthly/klines/ETHUSDT/15m/ETHUSDT-15m-2018-11.zip` | `03ac27d070f10e93a8075ff726e00d8ff6e938988867c80e77e705cea8567d10` |
| `spot/monthly/klines/ETHUSDT/15m/ETHUSDT-15m-2018-12.zip` | `a5d605ed8322934f7d33c22490de395c7b63efa89242475edf5872eea35305dc` |
| `spot/monthly/klines/ETHUSDT/15m/ETHUSDT-15m-2019-01.zip` | `6ddd90e05d9f337fabfe32b7502ac609e231ca474a1a42b1abf97fed2bc3a636` |
| `spot/monthly/klines/ETHUSDT/15m/ETHUSDT-15m-2019-02.zip` | `d49fdf616a1d2ff57dbe60de6ceb6b8857653680f0505a9f0e0b4ae84303d5b1` |
| `spot/monthly/klines/ETHUSDT/15m/ETHUSDT-15m-2019-03.zip` | `2019a0beb78123fec7165cb21a23ba87faef86b71003e3d91c9c99f72b616cab` |
| `spot/monthly/klines/ETHUSDT/15m/ETHUSDT-15m-2019-04.zip` | `ae5356b6928f160d821918a91b3dd94595f8f9e9e066f89631a3425218562731` |
| `spot/monthly/klines/ETHUSDT/15m/ETHUSDT-15m-2019-05.zip` | `789877a8c37499f999f4619e55dff2e6cd508ae8bb97d27e39fb3a4544737e10` |
| `spot/monthly/klines/ETHUSDT/15m/ETHUSDT-15m-2019-06.zip` | `8fa1376664631ca01229c0e8d5bdc728a86b30ad1ac197da5ba6aae6a1ef201f` |
| `spot/monthly/klines/ETHUSDT/15m/ETHUSDT-15m-2019-07.zip` | `11ead9bf834b2e92d5c1fe57b46c9bdd4fc4531c865e7a57bac1aba518e3a4ee` |
| `spot/monthly/klines/ETHUSDT/15m/ETHUSDT-15m-2019-08.zip` | `cf7bdc7a8063603c43d2fdf448affcd44518c2f41f885bdaf9fb0101e2ceb76c` |
| `spot/monthly/klines/ETHUSDT/15m/ETHUSDT-15m-2019-09.zip` | `db7356e8543484bb347d486d3525d1afcaef93b4667e49194341c333f0baf166` |
| `spot/monthly/klines/ETHUSDT/15m/ETHUSDT-15m-2019-10.zip` | `77df0079a9e1dc32e18427374b603a541bb48407798785fc7cec16e6f43002d0` |
| `spot/monthly/klines/ETHUSDT/15m/ETHUSDT-15m-2019-11.zip` | `0cd2f66b328b6769fce508924732a6c31f24d934eca30d2eaa8a958e52020662` |
| `spot/monthly/klines/ETHUSDT/15m/ETHUSDT-15m-2019-12.zip` | `b4f6449fdcfc823b5f454cac4ecd2ae7c4aaa0f946faee914880f2388e986dad` |
| `spot/monthly/klines/ETHUSDT/15m/ETHUSDT-15m-2020-01.zip` | `29bd369f073f5b31720d3a5d34f6b03edf5440fa1069a3ef2bb0fa0b7941471d` |
| `spot/monthly/klines/ETHUSDT/15m/ETHUSDT-15m-2020-02.zip` | `0b3d30806c4bb5e61880d006fd3ec8eeaa8da413fc6e158b1f6bafcd8feb0cc5` |
| `spot/monthly/klines/ETHUSDT/15m/ETHUSDT-15m-2020-03.zip` | `01698aaf54e78df4f41701571abb5907128524c684de4ca95d9855a74bf360f0` |
| `spot/monthly/klines/ETHUSDT/15m/ETHUSDT-15m-2020-04.zip` | `b72c9f2a6b4a6d52b4dc688639b83cb023d44415ec19e75f9107188eca40a53a` |
| `spot/monthly/klines/ETHUSDT/15m/ETHUSDT-15m-2020-05.zip` | `f0883d2159492e9285c74a0245b054aea393a35bc5590d6a55f9190e8a81fd7d` |
| `spot/monthly/klines/ETHUSDT/15m/ETHUSDT-15m-2020-06.zip` | `232ff520baa375b6fb5c92dbfa07612104c3b1bf62063ba2ff9e4c10149058be` |
| `spot/monthly/klines/ETHUSDT/15m/ETHUSDT-15m-2020-07.zip` | `397a07dfb7cb8d5ace27b074abe47a73bf74c7cd82bcdcf4d5241a2b3389607e` |
| `spot/monthly/klines/ETHUSDT/15m/ETHUSDT-15m-2020-08.zip` | `658dfdbeb68a7c691cc253a97aa275fede546159e0b2815e300606b2617308cc` |
