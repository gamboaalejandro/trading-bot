# H13 · BNB y XRP en la apertura de NY con las reglas de 09

Celdas: media [IC95 bootstrap por operación] (t, n). R en el ORB, pb en M1. Neto = tras coste de ida y vuelta y funding. Corregido en la revisión v0.3 (R09): hasta entonces el neto de M1 tenía funding 0 por un error de unidades de tiempo; el bruto no cambia.

| Prueba | Símbolo | Bruto | Neto mixto | Neto taker | Placebo de hora (percentil) | Placebo de dirección o permutación | Signo 2020-21 / 2022-23 / 2024-26 |
|---|---|---|---|---|---|---|---|
| ORB-DIR NY | BNBUSDT | +0.105 [-0.044; +0.267] (t 1.35, n 1504) | -0.176 [-0.324; -0.019] (t -2.25, n 1504) | -0.333 [-0.483; -0.175] (t -4.22, n 1504) | 64 | p 0.352 | +/+/+ |
| ORB-BRK NY | BNBUSDT | +0.087 [-0.018; +0.195] (t 1.59, n 1510) | -0.082 [-0.186; +0.028] (t -1.49, n 1510) | -0.177 [-0.281; -0.067] (t -3.22, n 1510) | 57 | — | +/+/+ |
| M1 | BNBUSDT | +13.8 [+4.4; +23.8] (t 2.85, n 1498) | +4.9 [-4.3; +14.8] (t 1.01, n 1498) | -0.1 [-9.3; +9.8] (t -0.02, n 1498) | 100 | perm. p 0.003 | +/+/+ |
| ORB-DIR NY | XRPUSDT | +0.118 [-0.021; +0.261] (t 1.64, n 1486) | -0.097 [-0.238; +0.046] (t -1.34, n 1486) | -0.218 [-0.360; -0.075] (t -2.99, n 1486) | 94 | p 0.167 | +/+/+ |
| ORB-BRK NY | XRPUSDT | +0.082 [-0.022; +0.189] (t 1.48, n 1509) | -0.048 [-0.153; +0.058] (t -0.86, n 1509) | -0.122 [-0.227; -0.015] (t -2.19, n 1509) | 86 | — | +/+/+ |
| M1 | XRPUSDT | -2.9 [-18.5; +11.9] (t -0.38, n 1498) | -11.5 [-27.0; +3.3] (t -1.50, n 1498) | -16.5 [-32.0; -1.7] (t -2.15, n 1498) | 52 | perm. p 0.575 | −/−/+ |

Stop mediano del ORB (pb): BNBUSDT DIR 44, BRK 62; XRPUSDT DIR 55, BRK 79

Funding de M1 por operación (pb; negativo = la estrategia cobra): BNBUSDT -0.11 [-0.31; +0.09] (t -1.01, n 1498); XRPUSDT -0.39 [-0.59; -0.20] (t -3.98, n 1498)

Placebo de hora: como en 09, se compara con los 96 inicios de cuarto de hora del día, incluidos los reales (13:30 y 14:30 UTC, según el horario de verano) y sus vecinos. Sin ellos (90 inicios, GATE_INTRADIA.md §6.6), el percentil es: BNBUSDT ORB-DIR 62, ORB-BRK 57, M1 100; XRPUSDT ORB-DIR 94, ORB-BRK 88, M1 52.

