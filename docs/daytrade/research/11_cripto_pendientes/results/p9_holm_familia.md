# Holm sobre la familia ampliada de cripto intradía (126 ensayos con p)

Familia ampliada: todos los ensayos de `cripto_intradia.jsonl` (126). Familia de 09 más los nuevos: 86. p = p bilateral de la métrica primaria de cada ensayo (bruto).

El p es bilateral: un ensayo puede sobrevivir a Holm porque **pierde**. Por eso se separan los que sobreviven con efecto positivo de los que sobreviven con efecto negativo (signo del t de la métrica primaria).

Sobreviven (Holm < 0.05) en la ampliada, con efecto positivo: ORB_NY_SALIDAS-32, ORB_NY_SALIDAS-27, ORB_NY-07, M1_OPER-01, ORB_NY-10, ORB_NY_SALIDAS-18, ORB_NY_SALIDAS-23, ORB_NY_SALIDAS-13, ORB_NY_SALIDAS-14, ORB_NY-01, ORB_NY_SALIDAS-36, MOM-06, ORB_NY_EJEC-02, ORB_NY-04, ORB_NY_SALIDAS-22, ORB_NY_SALIDAS-35, SHOCK-15, ORB_NY_SALIDAS-05, ORB_NY_SALIDAS-31; con efecto negativo (pierden): ninguno.
En la de 09 más los nuevos, con efecto positivo: ORB_NY-07, M1_OPER-01, ORB_NY-10, ORB_NY-01, MOM-06, ORB_NY-04, SHOCK-15; con efecto negativo (pierden): SHOCK-12, CME-01.

## Ensayos nuevos (preregistrados el 2026-12-02)

| Id | Prueba | Símbolo | p | Holm ampliada | Holm 09 + nuevos |
|---|---|---|---|---|---|
| M1_OPER-01 | C13-historico-H12 | ETHUSDT | 7.9e-05 | 0.010 | 0.007 |
| MOM-16 | MOM M1 | BNBUSDT | 0.0044 | 0.404 | 0.330 |
| ORB_NY-21 | ORB-DIR NY | XRPUSDT | 0.1 | 1.000 | 1.000 |
| ORB_NY-20 | ORB-BRK NY | BNBUSDT | 0.11 | 1.000 | 1.000 |
| ORB_NY-22 | ORB-BRK NY | XRPUSDT | 0.14 | 1.000 | 1.000 |
| ORB_NY-19 | ORB-DIR NY | BNBUSDT | 0.18 | 1.000 | 1.000 |
| M1_OPER-02 | H35-mantener-ganadoras-M1 | ETHUSDT+BTCUSDT | 0.62 | 1.000 | 1.000 |
| MOM-17 | MOM M1 | XRPUSDT | 0.7 | 1.000 | 1.000 |

## Los 25 ensayos con menor p

| Id | Familia | Prueba | Símbolo | Signo del efecto | p | Holm ampliada | Holm 09 + nuevos |
|---|---|---|---|---|---|---|---|
| ORB_NY_SALIDAS-32 | ORB_NY_SALIDAS | ORB-BRK NY con objetivo fijo de 10R | ETHUSDT | + | 3.6e-05 | 0.005 | — |
| ORB_NY_SALIDAS-27 | ORB_NY_SALIDAS | ORB-DIR NY con stop a la entrada (breakeven) al tocar +1R | ETHUSDT | + | 4e-05 | 0.005 | — |
| ORB_NY-07 | ORB_NY | ORB-BRK NY | ETHUSDT | + | 5e-05 | 0.006 | 0.004 |
| M1_OPER-01 | M1_OPER | C13-historico-H12 | ETHUSDT | + | 7.9e-05 | 0.010 | 0.007 |
| ORB_NY-10 | ORB_NY | ORB-DIR NY | ETHUSDT | + | 8.4e-05 | 0.010 | 0.007 |
| ORB_NY_SALIDAS-18 | ORB_NY_SALIDAS | ORB-BRK NY con stop a la entrada (breakeven) al tocar +1R | BTCUSDT | + | 8.6e-05 | 0.010 | — |
| ORB_NY_SALIDAS-23 | ORB_NY_SALIDAS | ORB-DIR NY con objetivo fijo de 10R | ETHUSDT | + | 9e-05 | 0.011 | — |
| ORB_NY_SALIDAS-13 | ORB_NY_SALIDAS | ORB-BRK NY con objetivo fijo de 5R | BTCUSDT | + | 0.0001 | 0.012 | — |
| ORB_NY_SALIDAS-14 | ORB_NY_SALIDAS | ORB-BRK NY con objetivo fijo de 10R | BTCUSDT | + | 0.00014 | 0.017 | — |
| ORB_NY-01 | ORB_NY | ORB-BRK NY | BTCUSDT | + | 0.00015 | 0.017 | 0.012 |
| ORB_NY_SALIDAS-36 | ORB_NY_SALIDAS | ORB-BRK NY con stop a la entrada (breakeven) al tocar +1R | ETHUSDT | + | 0.00015 | 0.017 | — |
| MOM-06 | MOM | MOM M1 | ETHUSDT | + | 0.00017 | 0.019 | 0.014 |
| ORB_NY_EJEC-02 | ORB_NY_EJEC | C4b: ORB-DIR NY con límite post-only al cierre del rango | ETHUSDT | + | 0.00023 | 0.026 | — |
| ORB_NY-04 | ORB_NY | ORB-DIR NY | BTCUSDT | + | 0.00024 | 0.027 | 0.020 |
| ORB_NY_SALIDAS-22 | ORB_NY_SALIDAS | ORB-DIR NY con objetivo fijo de 5R | ETHUSDT | + | 0.00026 | 0.029 | — |
| ORB_NY_SALIDAS-35 | ORB_NY_SALIDAS | ORB-BRK NY con salida por tiempo 4 h tras la entrada | ETHUSDT | + | 0.00027 | 0.030 | — |
| SHOCK-15 | SHOCK | SHOCK rebote 4h tras down | SOLUSDT | + | 0.00031 | 0.034 | 0.025 |
| ORB_NY_SALIDAS-05 | ORB_NY_SALIDAS | ORB-DIR NY con objetivo fijo de 10R | BTCUSDT | + | 0.00036 | 0.039 | — |
| ORB_NY_SALIDAS-31 | ORB_NY_SALIDAS | ORB-BRK NY con objetivo fijo de 5R | ETHUSDT | + | 0.00041 | 0.045 | — |
| ORB_NY_SALIDAS-09 | ORB_NY_SALIDAS | ORB-DIR NY con stop a la entrada (breakeven) al tocar +1R | BTCUSDT | + | 0.00047 | 0.051 | — |
| SHOCK-12 | SHOCK | SHOCK rebote 24h tras up | ETHUSDT | − (pierde) | 0.00053 | 0.057 | 0.042 |
| ORB_NY_SALIDAS-26 | ORB_NY_SALIDAS | ORB-DIR NY con salida por tiempo 4 h tras la entrada | ETHUSDT | + | 0.00056 | 0.058 | — |
| ORB_NY_SALIDAS-34 | ORB_NY_SALIDAS | ORB-BRK NY con salida por tiempo 2 h tras la entrada | ETHUSDT | + | 0.00058 | 0.060 | — |
| CME-01 | CME | CME FADE | BTCUSDT | − (pierde) | 0.00061 | 0.063 | 0.048 |
| SHOCK-13 | SHOCK | SHOCK rebote 1h tras down | SOLUSDT | + | 0.0008 | 0.082 | 0.062 |
