# Log de ensayos de day trading

Fecha: 2026-12-02. Cierra el hueco H07 de `docs/daytrade/catalogo/CRITICA_v02.md`.

## 1. Para qué sirve

- Un **ensayo** es cada configuración distinta (reglas de entrada, salida, filtro de tipo de día e instrumento) cuyo
  resultado se llega a calcular sobre datos reales.
- Cuantos más ensayos se hacen, más fácil es que el azar fabrique un ganador. El **Deflated Sharpe Ratio (DSR)**
  descuenta ese efecto: necesita **N**, el número total de ensayos de la búsqueda. Este log es la fuente de N para las
  combinaciones de day trading (C11, C13, C4b y las que vengan).
- El log es **append-only** (solo se añaden líneas): nada se borra ni se reescribe.

## 2. Archivos y quién escribe cada uno

Cada archivo lo escribe **un solo agente**. Nadie edita a mano una línea ya escrita.

| Archivo | Área | Escribe |
|---|---|---|
| `cripto_intradia.jsonl` | Cripto intradía en Binance (perpetuos USDT-M) | pruebas-cripto |
| `us100_acciones.jsonl` | US100, SPY, QQQ y acciones megacap (relleno retroactivo) | pruebas-cripto |
| `indices_intradia.jsonl` | Índices intradía (estrategias nuevas) | indices-intradia |
| `ta_minorista.jsonl` | Análisis técnico minorista | basura-minorista |

El cripto **diario** (TREND, BRK4H, CARRY…) sigue en `data/trials/trials.jsonl`, con su propio presupuesto
(`config/research.yml`).

## 3. Formato

Es el formato de `apps/research/validation/trials_log.py` (clase `TrialsLog`), abierto con
`TrialsLog(path=..., quotas=..., total=..., seed_debate=False)`.

- **JSONL**: un objeto JSON por línea.
- **Encadenado por hash**: cada línea guarda el SHA-256 de la anterior (`prev_hash`) y el suyo (`hash`). Si alguien
  edita, borra o reordena una línea, `TrialsLog.verify()` falla.
- Dos tipos de registro:
  - `trial`: la configuración. Campos: `id` (`FAMILIA-NN`), `ts` (hora de registro, UTC), `agent`, `family`,
    `params` (reglas, datos y procedencia), `tag`, `data_commit`, `git_sha` y `metrics: null`.
  - `metrics`: las cifras de un ensayo ya registrado (`trial_id`, `ts`, `metrics`). Las métricas nunca reescriben la
    línea del ensayo: se añaden aparte.
- Etiquetas (`tag`):
  - `retroactivo`: ensayo calculado **antes** de que existiera este log (investigación 09 de cripto y verificadores
    A, B y C del catálogo). Sus `params` dicen de qué archivo, commit y fecha salen las cifras. El `ts` es la hora del
    relleno, no la del cálculo.
  - `preregistrado`: ensayo nuevo. Su preregistro (reglas, parámetros, datos y criterio) está escrito y subido a git
    en el script **antes** de calcular nada, y el ensayo se registra en el log antes de leer los datos.
  - `perdido-aprox`: registro resumen de una investigación cuyos scripts se perdieron. Lleva su N aproximado en
    `params.n_equivalente` (ver §6).
- Métricas: cada cifra va con su `n` y su IC95 (bootstrap por sesión, o Wilson para proporciones). La métrica
  primaria lleva además `p` (bilateral) y `sharpe` = media / desviación por operación o por sesión
  (`sharpe_unidad`), que es lo que usa el DSR para estimar la varianza de los Sharpe entre ensayos.

## 4. Qué cuenta como ensayo y qué no

[OPINIÓN, argumentada] El criterio busca contar todo lo que pudo producir un falso ganador, y nada más.

**Cuenta como ensayo (un registro `trial`):**
- cada combinación distinta de setup, instrumento, contexto (tipo de día como filtro), salida o modelo de entrada que
  produce una cifra propia. Por ejemplo, cada moneda extra es un ensayo (decisión del usuario, 2026-11-30);
- cada variante que se usó para decidir algo en el catálogo, aunque su autor la llamara "diagnóstico". Ejemplo: los
  objetivos de 1-10R, el breakeven y las salidas a 1, 2 y 4 h del verificador C decidieron S3, S5 y S6;
- los cortes por tipo de día que el propio estudio metió en su familia de Holm (en 09: `inside` y `gap`).

**No cuenta como ensayo nuevo:**
- la robustez de la misma configuración: costes ×2, entrada taker en vez de maker, una vela de retraso, salir una vela
  antes, llenado "tocando" frente a "atravesando", funding ×0.5 o ×2, sin el 1 % mejor, por subperiodo o por año. Va
  como registro `metrics` del ensayo al que pertenece;
- repetir la misma configuración con **datos nuevos** fuera de muestra: es la prueba del ensayo ya registrado;
- benchmarks nulos y placebos: comprar y mantener, volatilidad objetivo, entradas o días al azar. No se pueden
  "elegir" como ganador de la búsqueda;
- aritmética sobre ensayos ya registrados: coste de equilibrio, potencia, techo de Kelly, tamaño mínimo;
- cortes descriptivos que no se convirtieron en regla (terciles, SMA50, quintiles de stop, años, vencimientos). Son
  parte de la multiplicidad de contexto (§7). Si un corte se convierte en regla, necesita su propio preregistro y
  cuenta como ensayo.

## 5. Familias y cuotas

Una **familia** agrupa variantes de una misma idea. Su **cuota** es el máximo de ensayos que puede gastar. Si la cuota
se agota, `TrialsLog.register()` lanza `BudgetExceeded` y no se registra nada.

[OPINIÓN] Cómo se fijaron, antes de correr los ensayos nuevos de 2026-12-02:
- **Familias retroactivas** (ya gastadas antes de este log): cuota = lo gastado. Quedan **cerradas**: para probar
  otra variante hay que ampliar la cuota primero (ver abajo).
- **Familias con ensayos nuevos en este ciclo**: cuota = lo gastado + lo que este ciclo preregistra (BNB y XRP, C13 y
  mantener ganadoras de M1), sin margen.
- **Una sola reserva**: 1 ensayo en `MOM` para la hipótesis C5 (M1 en días bajistas), que solo se puede probar con
  datos posteriores a 2026-09-09. Es la única hipótesis pendiente con preregistro previsto.
- Cuotas estrechas a propósito: cada ensayo extra sube el listón del DSR para todas las combinaciones, y una cuota que
  sobra invita a seguir probando variantes hasta que una salga bien.

**Ampliar una cuota** exige añadir antes una fila al historial de abajo, con fecha y motivo, y nunca después de haber
visto el resultado que la motiva. La ampliación no borra nada: N sigue contando todo lo registrado.

### Cuotas vigentes de los archivos de pruebas-cripto

Este bloque es la **fuente única** de las cuotas: `docs/daytrade/research/11_cripto_pendientes/trials_daytrade.py` lo
lee tal cual.

<!-- cuotas:inicio -->
```json
{
  "cripto_intradia": {
    "total": 127,
    "cuotas": {
      "ORB_NY": 22,
      "ORB_NY_EJEC": 4,
      "ORB_NY_SALIDAS": 36,
      "ORB_UTC": 18,
      "MOM": 18,
      "M1_OPER": 2,
      "FUND": 6,
      "CME": 3,
      "SHOCK": 18
    }
  },
  "us100_acciones": {
    "total": 79,
    "cuotas": {
      "ORB_INDICE": 28,
      "OPEN_DRIVE": 4,
      "NIVELES": 4,
      "ORB_ACCION": 38,
      "EVENTO_FOMC": 4,
      "PERDIDO": 1
    }
  }
}
```
<!-- cuotas:fin -->

| Archivo | Familia | Qué agrupa | Retroactivos | Nuevos (2026-12-02) | Reserva |
|---|---|---|---|---|---|
| cripto_intradia | `ORB_NY` | ORB de dirección (DIR) y de ruptura (BRK) en la apertura de NY, por moneda y contexto (todos, inside day, gap) | 18 (09) | 4 (BNB y XRP) | 0 |
| cripto_intradia | `ORB_NY_EJEC` | Modelos de entrada maker del ORB de NY: C4b (límite al cierre del rango) y C4 (límite en el nivel roto) | 4 (verif. B) | 0 | 0 |
| cripto_intradia | `ORB_NY_SALIDAS` | Salidas alternativas del ORB de NY: objetivos de 1, 2, 3, 5 y 10R, salidas a 1, 2 y 4 h y breakeven | 36 (verif. C) | 0 | 0 |
| cripto_intradia | `ORB_UTC` | ORB de las 00:00 UTC | 18 (09) | 0 | 0 |
| cripto_intradia | `MOM` | Momentum intradía M1-M5 por moneda | 15 (09) | 2 (M1 en BNB y XRP) | 1 (C5) |
| cripto_intradia | `M1_OPER` | Versiones operables de M1: stop de catástrofe y modelo de llenado (C13), mantener ganadoras (H35) | 0 | 2 | 0 |
| cripto_intradia | `FUND` | Ventanas de liquidación del funding | 6 (09) | 0 | 0 |
| cripto_intradia | `CME` | Fade del hueco del CME | 3 (09) | 0 | 0 |
| cripto_intradia | `SHOCK` | Rebote o continuación tras un shock ≥ 4σ | 18 (09) | 0 | 0 |
| us100_acciones | `ORB_INDICE` | ORB-5 (SPY, QQQ) y ORB-15 (CFD US100), DIR y BRK, por contexto | 28 (verif. A) | 0 | 0 |
| us100_acciones | `OPEN_DRIVE` | Open drive (todos los días y sin contexto) en SPY y QQQ | 4 (verif. A) | 0 | 0 |
| us100_acciones | `NIVELES` | Fade de máximo/mínimo del día previo y del pre-market | 4 (verif. A) | 0 | 0 |
| us100_acciones | `ORB_ACCION` | ORB-5 por acción megacap (9 acciones × DIR/BRK × todos/gap) y cartera | 38 (verif. A) | 0 | 0 |
| us100_acciones | `EVENTO_FOMC` | ORB-5 de SPY en días de FOMC: salida al cierre y plano a las 13:55 | 4 (verif. C) | 0 | 0 |
| us100_acciones | `PERDIDO` | Resumen de la investigación de acciones perdida (`perdido-aprox`) | 1 registro | 0 | 0 |

Las variantes de salida del verificador C (objetivos, breakeven y salidas a 1, 2 y 4 h) se midieron sobre el ORB de
**cripto** (BTC y ETH), no sobre US100: por eso están en `cripto_intradia.jsonl`.

### Otras áreas

`indices_intradia.jsonl` y `ta_minorista.jsonl` los escriben sus agentes, que fijan sus familias y cuotas en el
preregistro de sus scripts. Este README no las fija; la suma de N (§6) las incluye igual.

### Historial de cuotas

| Fecha | Archivo | Cambio | Motivo |
|---|---|---|---|
| 2026-12-02 | cripto_intradia, us100_acciones | Creación con las cuotas del bloque de arriba | H07: relleno retroactivo y ensayos de 11_cripto_pendientes |

## 6. Cómo se suma N para el DSR

- **N de day trading** = suma, sobre **todos** los registros `trial` de `data/trials/daytrade/*.jsonl`, de un peso:
  - 1 por registro;
  - salvo en los registros `perdido-aprox`, que pesan `params.n_equivalente` (el N aproximado de la investigación
    perdida).
- Antes de sumar se verifica la cadena de hash de cada archivo. Si un archivo no verifica, no hay N.
- Sensibilidades que se publican junto al DSR [OPINIÓN]:
  - **N alto**: con `params.n_cota_superior` en lugar de `n_equivalente`;
  - **N del proyecto**: N de day trading más los registros `trial` de `data/trials/trials.jsonl` (cripto diario).
- Los ensayos de la investigación perdida y los del verificador A se solapan (A repitió algunas ideas). Se cuentan dos
  veces a propósito: un N mayor solo hace el DSR más exigente.
- Cálculo reproducible: `python3 docs/daytrade/research/11_cripto_pendientes/trials_daytrade.py` verifica todos los
  archivos e imprime N y sus sensibilidades.
- En el DSR (Bailey y López de Prado 2014), N fija el Sharpe máximo esperado por azar,
  SR* = √V · [(1 − γ)·Φ⁻¹(1 − 1/N) + γ·Φ⁻¹(1 − 1/(N·e))], donde V es la varianza de los Sharpe de los ensayos (campo
  `sharpe` de las métricas) y γ ≈ 0.5772. Los Sharpe deben estar en la misma unidad que el de la combinación evaluada.

## 7. Multiplicidad de contexto (no es N)

Los informes de la investigación 09 de cripto publican unos **2 781 estadísticos t**, frente a las 78 pruebas de su
familia de Holm [CÁLCULO, verif. B, `count_tstats`]. La mayoría son cortes descriptivos (tipo de día, subperiodo,
año). No entran en N: se citan como contexto de que la multiplicidad real es mayor que N, y como motivo para no usar
ningún corte descriptivo sin su propio preregistro.

## 8. Cómo registrar un ensayo nuevo

```python
from trials_daytrade import open_log          # docs/daytrade/research/11_cripto_pendientes/
log = open_log("cripto_intradia")             # lee las cuotas de este README
tid = log.register("M1_OPER", params, agent="pruebas-cripto", tag="preregistrado")  # ANTES de calcular
...                                           # cálculo
log.record_metrics(tid, metrics)              # después
log.verify()
```

Volver a registrar exactamente la misma `(familia, params)` devuelve el mismo `id` y no gasta cuota.

## 9. Correcciones de registros ya escritos

Un registro con un error **no se edita ni se borra**: la cadena de hash lo impide y el log es append-only.
[OPINIÓN, la regla] Si el error es de código y la configuración es la misma:
- se corrige el script, se vuelve a ejecutar el **mismo** ensayo y se añade al final un registro `metrics` del mismo
  `trial_id`, con las cifras corregidas y un campo `nota` que dice qué sustituye y por qué;
- **no es un ensayo nuevo**: no hay registro `trial` y N no cambia;
- `TrialsLog.trials()` y el DSR leen el **último** registro de métricas de cada ensayo; el Holm de
  `p9_holm_familia.py` usa el **primero** con `p` (el p primario, que en estas correcciones no cambia);
- el informe del área deja el antes y el después.

| Fecha | Archivo | Ensayos | Error | Qué cambia | Script |
|---|---|---|---|---|---|
| 2026-12-03 | `cripto_intradia.jsonl` | `MOM-01`, `MOM-05`, `MOM-06`, `MOM-10`, `MOM-11`, `MOM-15` (M1 y M5 de 09 en BTC, ETH y SOL), `MOM-16`, `MOM-17` (M1 en BNB y XRP) | R09 de la revisión v0.3: con pandas 3, `09_cripto/c_momentum.funding_between` compara enteros de un índice en ms con un calendario en us y el funding salía 0 | Solo los netos (maker, mixto y taker) y el nuevo campo `funding_pb_por_operacion`. Ej.: M1 BNB mixto +4.79 → +4.90 pb; XRP −11.92 → −11.54; ETH +12.78 → +12.88. El bruto, su `p` y el `sharpe` no cambian | `p10_correccion_funding.py`, `p2_bnb_xrp.py` |
| 2026-12-03 | `cripto_intradia.jsonl` | `M1_OPER-02` (H35) | R09: la base B0 (M1 de 09) no pagaba funding y la extensión sí | Diferencia neta mixta +5.72 → +5.69 pb por sesión; B0 +15.73 → +15.97. La diferencia bruta y su `p` no cambian | `p3_h35_hold_winners.py` |
| 2026-12-03 | `cripto_intradia.jsonl` | `ORB_NY-19`, `ORB_NY-21` (ORB-DIR en BNB y XRP) | R40: el p del placebo de dirección no llevaba el +1 | `placebo_direccion_p` 0.3515 → 0.3518 y 0.1665 → 0.1669 | `p2_bnb_xrp.py` |
| 2026-12-03 | `ta_minorista.jsonl` | `BB_1H-02` (MR-Range en BTCUSDT 1 h) | R10: `t4_bollinger.py` comparaba el funding (ms) con las velas (us); todas usaban el funding del 2026-09-09 16:00 (un dato del final de la muestra) y el filtro preregistrado del corto nunca actuaba | Dos registros con nota: el de `t4` (19 → 18 operaciones; bruto −11.29 → −3.29 pb; p del placebo 0.691 → 0.525) y el resumen de `s0` (p primario 0.525; Holm 1.0 y nivel sin cambios) | `t4_bollinger.py`, `s0_resumen.py` |

Detalle, antes y después: `docs/daytrade/research/11_cripto_pendientes.md` (§4 y §5),
`docs/daytrade/research/11_cripto_pendientes/results/p10_correccion_funding.md` y
`docs/daytrade/research/12_basura_minorista.md` (§1.4).

Un script que escribe métricas debe ser **idempotente**: re-ejecutarlo sin cambios no añade líneas. `s0_resumen.py` no
lo era (R14 de la revisión v0.3: añadía copias que solo cambiaban en la `nota`); ahora compara sin la nota, y
`docs/daytrade/research/12_basura/test_basura12.py` lo comprueba sobre una copia del log.
