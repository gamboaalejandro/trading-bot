# H32 (cripto) · Intervalos de confianza de las cifras que el catálogo daba sin IC

IC95: bootstrap por sesión u operación (percentil, 2 000 remuestreos) o Wilson para proporciones. 'consulta' = el IC ya estaba en un JSON del repo; 'recálculo' = recalculado con el código de 09 o del verificador B.

## BTC con volatilidad objetivo del 15 % (verif. B, B27)

Ventana 2022-01-01 a 2026-03-09 (1525 días). Bootstrap iid por día y por bloques de 21 días.

| Serie | Sharpe | IC95 iid | IC95 bloques | MaxDD | Rango 95 % del MaxDD iid | Rango 95 % del MaxDD bloques |
|---|---|---|---|---|---|---|
| BTC_voltarget_15pct | 0.521 | [-0.39; 1.49] | [-0.44; 1.52] | 23.5 % | [13.1; 43.9] % | [13.1; 44.4] % |
| BTC_bh | 0.441 | [-0.47; 1.42] | [-0.47; 1.41] | 66.9 % | [39.9; 90.4] % | [39.5; 90.1] % |

## Cifras del catálogo

| Sección | Cifra del catálogo | Unidad | Media | IC95 | n | t | Tipo | Fuente |
|---|---|---|---|---|---|---|---|---|
| E3 | ORB-DIR BTC con 1 vela de retraso: −0.165 R neto taker (t −2.05) | R | -0.165 | [-0.327; -0.008] | 1190 | -2.05 | consulta | verif. B |
| E3 | ORB-DIR ETH con 1 vela de retraso: −0.005 R neto mixto | R | -0.005 | [-0.155; +0.161] | 1209 | -0.06 | consulta | verif. B |
| E3 | BTC BRK en 2025: +0.075 R (t 0.65) | R | +0.075 | [-0.142; +0.294] | 250 | 0.65 | consulta | verif. B |
| E3 | BTC DIR en 2025: +0.165 R (t 0.85) | R | +0.165 | [-0.173; +0.584] | 250 | 0.85 | consulta | verif. B |
| E3 | ETH BRK en 2024: +0.084 R (t 0.65) | R | +0.084 | [-0.159; +0.342] | 252 | 0.65 | consulta | verif. B |
| E3 | ORB-DIR BTC en 2024-26: +0.197 R bruto (t 1.84) | R | +0.197 | [-0.002; +0.416] | 674 | 1.84 | consulta | 09/results/b_orb.json |
| E3 | ORB-DIR BTC en 2024-26: −0.139 R neto taker | R | -0.139 | [-0.336; +0.077] | 674 | -1.30 | consulta | 09/results/b_orb.json |
| E3 | SOL dirección: +0.078 R (t 1.08) | R | +0.078 | [-0.060; +0.228] | 1495 | 1.08 | consulta | 09/results/e_summary.json |
| E3 | SOL ruptura: +0.139 R bruto (Holm 0.871) | R | +0.139 | [+0.020; +0.249] | 1502 | 2.45 | consulta | 09/results/e_summary.json |
| E3 | Órdenes DIR no llenadas, ETH: +1.4 R de media | R | +1.429 | [+0.056; +3.104] | 29 | 1.81 | consulta | verif. B |
| E3 | Órdenes DIR no llenadas, BTC: +2.0 R de media | R | +2.026 | [+0.275; +4.171] | 41 | 1.96 | consulta | verif. B |
| E4 | M1 ETH con 1 vela de retraso: +20.2 pb (t 3.59) | pb | +20.2 | [+9.5; +31.1] | 1498 | 3.59 | consulta | verif. B |
| E4 | M1 ETH saliendo 1 vela antes: +20.5 pb | pb | +20.5 | [+9.4; +31.8] | 1498 | 3.62 | consulta | verif. B |
| E4 | M1 BTC en 2025: 0.0 pb | pb | +0.0 | [-19.5; +19.7] | 247 | 0.00 | consulta | verif. B |
| E4 | M1 BTC neto mixto: +3.0 pb (t 0.63) | pb | +3.0 | [-6.0; +12.4] | 1497 | 0.63 | consulta | 09/results/e_summary.json (sin funding por el error R09; la fila recalculada está más abajo) |
| E4 | M1 ETH 'positivo todos los años': 2020 | pb | +1.8 | [-32.3; +36.3] | 81 | 0.10 | consulta | verif. B |
| E4 | M1 ETH 'positivo todos los años': 2021 | pb | +26.3 | [-5.7; +60.7] | 251 | 1.55 | consulta | verif. B |
| E4 | M1 ETH 'positivo todos los años': 2022 | pb | +46.1 | [+14.0; +78.3] | 250 | 2.79 | consulta | verif. B |
| E4 | M1 ETH 'positivo todos los años': 2023 | pb | +5.3 | [-15.1; +26.1] | 248 | 0.50 | consulta | verif. B |
| E4 | M1 ETH 'positivo todos los años': 2024 | pb | +16.0 | [-8.2; +41.5] | 249 | 1.25 | consulta | verif. B |
| E4 | M1 ETH 'positivo todos los años': 2025 | pb | +33.0 | [+1.4; +65.5] | 247 | 2.01 | consulta | verif. B |
| E4 | M1 ETH 'positivo todos los años': 2026 | pb | +5.4 | [-18.2; +29.8] | 172 | 0.44 | consulta | verif. B |
| B2 | FOMC, ETH BRK: −0.145 R (t −0.41) | R | -0.145 | [-0.720; +0.561] | 48 | -0.41 | consulta | 09/results/b_orb.json |
| B2 | FOMC, BTC DIR: +0.331 R | R | +0.331 | [-0.795; +1.918] | 48 | 0.43 | consulta | 09/results/b_orb.json |
| B3 | IPC, M1 BTC: −23.2 pb (t −0.91) | pb | -23.2 | [-75.2; +25.4] | 71 | -0.91 | consulta | 09/results/c_momentum.json |
| B3 | IPC, M1 ETH: −43.0 pb (t −1.43) | pb | -43.0 | [-103.9; +16.7] | 71 | -1.43 | consulta | 09/results/c_momentum.json |
| B3 | IPC, ORB-DIR BTC: +0.366 R | R | +0.366 | [-0.170; +0.966] | 71 | 1.27 | consulta | 09/results/b_orb.json |
| B5/C5 | M1 BTC en días bajistas (SMA50) | pb | +19.2 | [+4.4; +34.8] | 663 | 2.45 | consulta | 09/results/c_momentum.json |
| B5/C5 | M1 BTC en días alcistas (SMA50) | pb | +6.1 | [-5.2; +16.9] | 804 | 1.04 | consulta | 09/results/c_momentum.json |
| B5/C5 | M1 ETH en días bajistas (SMA50) | pb | +36.9 | [+18.8; +55.2] | 686 | 3.97 | consulta | 09/results/c_momentum.json |
| B5/C5 | M1 ETH en días alcistas (SMA50) | pb | +8.9 | [-5.2; +23.5] | 782 | 1.21 | consulta | 09/results/c_momentum.json |
| D5 | ORB-DIR BTC, tercil bajo: +0.420 R (t 2.88) | R | +0.420 | [+0.150; +0.709] | 571 | 2.88 | consulta | 09/results/b_orb.json |
| D5 | ORB-DIR BTC, tercil alto: +0.183 R | R | +0.183 | [-0.093; +0.466] | 423 | 1.25 | consulta | 09/results/b_orb.json |
| B4 | M1 ETH, tercil alto: 19.1 pb | pb | +19.1 | [-4.2; +43.2] | 465 | 1.58 | consulta | 09/results/c_momentum.json |
| B4 | M1 ETH, tercil bajo: 16.6 pb | pb | +16.6 | [+0.6; +32.6] | 540 | 2.00 | consulta | 09/results/c_momentum.json |
| B6 | Inside day, ORB-DIR BTC: +0.546 R | R | +0.546 | [+0.036; +1.117] | 221 | 1.99 | consulta | 09/results/e_summary.json |
| B6 | Inside day, ORB-DIR ETH: +0.618 R | R | +0.618 | [+0.184; +1.096] | 231 | 2.63 | consulta | 09/results/e_summary.json |
| B7 | Sin gap, ORB-DIR BTC: +0.505 R (p de filtro 0.021) | R | +0.505 | [+0.238; +0.813] | 596 | 3.51 | consulta | 09/results/b_orb.json |
| B8 | ORB UTC en fin de semana, BTCUSDT DIR: bruto | R | -0.342 | [-0.542; -0.111] | 625 | -3.01 | consulta | 09/results/b_orb.json |
| B8 | ORB UTC en fin de semana, BTCUSDT BRK: bruto | R | -0.363 | [-0.534; -0.165] | 626 | -3.80 | consulta | 09/results/b_orb.json |
| B8 | ORB UTC en fin de semana, ETHUSDT DIR: bruto | R | -0.492 | [-0.661; -0.291] | 625 | -5.05 | consulta | 09/results/b_orb.json |
| B8 | ORB UTC en fin de semana, ETHUSDT BRK: bruto | R | -0.428 | [-0.595; -0.258] | 626 | -4.87 | consulta | 09/results/b_orb.json |
| B8 | ORB UTC en fin de semana, SOLUSDT DIR: bruto | R | -0.103 | [-0.398; +0.270] | 619 | -0.61 | consulta | 09/results/b_orb.json |
| B8 | ORB UTC en fin de semana, SOLUSDT BRK: bruto | R | -0.082 | [-0.307; +0.170] | 622 | -0.65 | consulta | 09/results/b_orb.json |
| B9 | Hora siguiente a un funding >= 0.03 %: BTC +8.1 pb (t 1.81) | pb | +8.1 | [-1.1; +16.7] | 473 | 1.81 | consulta | 09/results/d_funding_weekend.json |
| B9 | Hora siguiente a un funding >= 0.03 %: ETH +13.9 pb (t 2.49) | pb | +13.9 | [+3.3; +25.5] | 570 | 2.49 | consulta | 09/results/d_funding_weekend.json |
| B9 | Hora siguiente a un funding >= 0.03 %: SOL +22.7 pb (t 2.82) | pb | +22.7 | [+7.2; +38.3] | 498 | 2.82 | consulta | 09/results/d_funding_weekend.json |
| B10/E8 | SOL rebote a 4 h en 2024-26: +51 pb (t 2.2) | pb | +51.2 | [+5.0; +96.8] | 202 | 2.20 | consulta | 09/results/d_funding_weekend.json |
| B10/E8 | SOL rebote a 4 h en 2022-23: +18 pb (t 0.42) | pb | +18.3 | [-64.7; +105.0] | 173 | 0.42 | consulta | 09/results/d_funding_weekend.json |
| B10/E8 | SOL rebote a 24 h en 2022-23: −116 pb | pb | -115.8 | [-330.0; +70.2] | 173 | -1.14 | consulta | 09/results/d_funding_weekend.json |
| D9 | Fade de subida extrema a 24 h, BTC, 2020-21 | pb | -127.0 | [-205.1; -44.3] | 132 | -3.07 | consulta | 09/results/d_funding_weekend.json |
| D9 | Fade de subida extrema a 24 h, BTC, 2022-23 | pb | -21.1 | [-81.8; +37.3] | 207 | -0.69 | consulta | 09/results/d_funding_weekend.json |
| D9 | Fade de subida extrema a 24 h, ETH, 2020-21 | pb | -242.8 | [-365.2; -124.9] | 110 | -3.91 | consulta | 09/results/d_funding_weekend.json |
| D9 | Fade de subida extrema a 24 h, ETH, 2022-23 | pb | -21.7 | [-96.0; +56.5] | 195 | -0.57 | consulta | 09/results/d_funding_weekend.json |
| §4.7 | Efecto lunes BTCUSDT (t <= 1.07) | pb | +22.6 | [-17.7; +63.1] | 312 | 1.07 | consulta | 09/results/a_seasonality.json |
| §4.7 | Efecto lunes ETHUSDT (t <= 1.07) | pb | +19.7 | [-34.3; +70.7] | 312 | 0.73 | consulta | 09/results/a_seasonality.json |
| §4.7 | Efecto lunes SOLUSDT (t <= 1.07) | pb | +4.0 | [-62.1; +71.2] | 310 | 0.11 | consulta | 09/results/a_seasonality.json |
| S3/S5/S6 | BTCUSDT DIR salida a 1 h: +0.089 R | R | +0.089 | [-0.003; +0.192] | 1509 | 1.75 | consulta | verif. C |
| S3/S5/S6 | BTCUSDT DIR salida a 2 h: +0.146 R | R | +0.146 | [+0.037; +0.260] | 1509 | 2.51 | consulta | verif. C |
| S3/S5/S6 | BTCUSDT DIR salida a 4 h: +0.243 R | R | +0.243 | [+0.104; +0.389] | 1509 | 3.31 | consulta | verif. C |
| S3/S5/S6 | BTCUSDT DIR objetivo 10R: +0.244 R | R | +0.244 | [+0.114; +0.379] | 1509 | 3.57 | consulta | verif. C |
| S3/S5/S6 | BTCUSDT DIR objetivo 5R: +0.159 R | R | +0.159 | [+0.058; +0.265] | 1509 | 2.97 | consulta | verif. C |
| S3/S5/S6 | BTCUSDT DIR objetivo 3R: +0.085 R | R | +0.085 | [+0.003; +0.165] | 1509 | 1.98 | consulta | verif. C |
| S3/S5/S6 | BTCUSDT DIR objetivo 2R: +0.055 R | R | +0.055 | [-0.014; +0.125] | 1509 | 1.53 | consulta | verif. C |
| S3/S5/S6 | BTCUSDT DIR objetivo 1R: −0.014 R | R | -0.014 | [-0.064; +0.035] | 1509 | -0.56 | consulta | verif. C |
| S3/S5/S6 | BTCUSDT DIR breakeven: +0.257 R | R | +0.257 | [+0.117; +0.406] | 1509 | 3.49 | consulta | verif. C |
| S3/S5/S6 | ETHUSDT BRK objetivo 3R: +0.127 R | R | +0.127 | [+0.048; +0.207] | 1510 | 3.08 | consulta | verif. C |
| S3/S5/S6 | ETHUSDT BRK breakeven: +0.207 R | R | +0.207 | [+0.110; +0.316] | 1510 | 3.79 | consulta | verif. C |
| E3/B07 | BTCUSDT DIR: operaciones que salen por stop | proporción | 71.8 % | [69.5; 74.0] % | 1509 | — | Wilson | 09/results/b_orb.json |
| E3/B07 | ETHUSDT DIR: operaciones que salen por stop | proporción | 71.8 % | [69.4; 74.0] % | 1509 | — | Wilson | 09/results/b_orb.json |
| E3/B07 | BTCUSDT BRK: operaciones que salen por stop | proporción | 62.2 % | [59.7; 64.6] % | 1507 | — | Wilson | 09/results/b_orb.json |
| E3/B07 | ETHUSDT BRK: operaciones que salen por stop | proporción | 61.7 % | [59.2; 64.1] % | 1510 | — | Wilson | 09/results/b_orb.json |
| C30 | BTCUSDT NY BRK: vela ambigua contada como −1 R | proporción | 7.0 % | [5.8; 8.4] % | 1507 | — | Wilson | 09/results/b_orb.json |
| C30 | ETHUSDT NY BRK: vela ambigua contada como −1 R | proporción | 5.0 % | [4.0; 6.2] % | 1510 | — | Wilson | 09/results/b_orb.json |
| C30 | BTCUSDT UTC BRK: vela ambigua contada como −1 R | proporción | 11.4 % | [10.1; 12.8] % | 2191 | — | Wilson | 09/results/b_orb.json |
| C30 | ETHUSDT UTC BRK: vela ambigua contada como −1 R | proporción | 12.4 % | [11.1; 13.9] % | 2193 | — | Wilson | 09/results/b_orb.json |
| H2/C4b | Llenado de la DIR con límite al cierre del rango (atravesando), BTCUSDT | proporción | 97.3 % | [96.3; 98.0] % | 1509 | — | Wilson | verif. B |
| H2/C4b | Llenado de la DIR con límite al cierre del rango (tocando), BTCUSDT | proporción | 99.1 % | [98.4; 99.4] % | 1509 | — | Wilson | verif. B |
| H2/C4 | Llenado de la BRK con límite en el nivel roto (atravesando), BTCUSDT | proporción | 27.2 % | [25.0; 29.5] % | 1507 | — | Wilson | verif. B |
| H2/C4 | Órdenes BRK que se pueden colocar (el precio sigue más allá del nivel), BTCUSDT | proporción | 49.3 % | [46.8; 51.8] % | 1507 | — | Wilson | verif. B |
| H2/C4 | Llenadas de la BRK con límite que salen por stop, BTCUSDT | proporción | 60.5 % | [55.7; 65.1] % | 410 | — | Wilson | verif. B |
| H2/C4b | Llenado de la DIR con límite al cierre del rango (atravesando), ETHUSDT | proporción | 98.1 % | [97.3; 98.7] % | 1509 | — | Wilson | verif. B |
| H2/C4b | Llenado de la DIR con límite al cierre del rango (tocando), ETHUSDT | proporción | 99.1 % | [98.5; 99.5] % | 1509 | — | Wilson | verif. B |
| H2/C4 | Llenado de la BRK con límite en el nivel roto (atravesando), ETHUSDT | proporción | 26.8 % | [24.6; 29.1] % | 1510 | — | Wilson | verif. B |
| H2/C4 | Órdenes BRK que se pueden colocar (el precio sigue más allá del nivel), ETHUSDT | proporción | 47.3 % | [44.8; 49.8] % | 1510 | — | Wilson | verif. B |
| H2/C4 | Llenadas de la BRK con límite que salen por stop, ETHUSDT | proporción | 66.2 % | [61.4; 70.6] % | 405 | — | Wilson | verif. B |
| B32/D8 | Funding exactamente en 0.0100 %, BTCUSDT | proporción | 32.4 % | [31.3; 33.5] % | 6600 | — | Wilson | verif. B |
| B32/D8 | Funding exactamente en 0.0100 %, ETHUSDT | proporción | 31.2 % | [30.1; 32.3] % | 6600 | — | Wilson | verif. B |
| B32/D8 | Funding exactamente en 0.0100 %, SOLUSDT | proporción | 34.6 % | [33.5; 35.8] % | 6630 | — | Wilson | verif. B |
| P1/C13b | BTCUSDT DIR: nocional > 1x con 0.20% de riesgo sin tope | proporción | 11.9 % | [10.4; 13.7] % | 1509 | — | Wilson | verif. C |
| P1/C13b | BTCUSDT DIR: nocional > 1x con 0.25% de riesgo sin tope | proporción | 19.5 % | [17.6; 21.6] % | 1509 | — | Wilson | verif. C |
| F1/C10 | BTCUSDT DIR: sesiones que pasan F1 (coste/R <= 0.10) con coste maker | proporción | 58.3 % | [55.8; 60.8] % | 1509 | — | Wilson | verif. C |
| F1/C10 | BTCUSDT DIR: sesiones que pasan F1 (coste/R <= 0.10) con coste mixed | proporción | 15.8 % | [14.0; 17.7] % | 1509 | — | Wilson | verif. C |
| F1/C10 | BTCUSDT DIR: sesiones que pasan F1 (coste/R <= 0.10) con coste taker | proporción | 5.6 % | [4.6; 6.9] % | 1509 | — | Wilson | verif. C |
| P1/C13b | ETHUSDT DIR: nocional > 1x con 0.20% de riesgo sin tope | proporción | 7.9 % | [6.6; 9.4] % | 1509 | — | Wilson | verif. C |
| P1/C13b | ETHUSDT DIR: nocional > 1x con 0.25% de riesgo sin tope | proporción | 13.5 % | [11.9; 15.3] % | 1509 | — | Wilson | verif. C |
| F1/C10 | ETHUSDT DIR: sesiones que pasan F1 (coste/R <= 0.10) con coste maker | proporción | 68.3 % | [65.9; 70.6] % | 1509 | — | Wilson | verif. C |
| F1/C10 | ETHUSDT DIR: sesiones que pasan F1 (coste/R <= 0.10) con coste mixed | proporción | 25.7 % | [23.6; 28.0] % | 1509 | — | Wilson | verif. C |
| F1/C10 | ETHUSDT DIR: sesiones que pasan F1 (coste/R <= 0.10) con coste taker | proporción | 9.2 % | [7.9; 10.8] % | 1509 | — | Wilson | verif. C |
| §1.4/B21 | Hueco del CME de BTC < 0.25 ATR: se rellena (fin de semana) | proporción | 94.9 % | [90.3; 97.4] % | 158 | — | Wilson | 09/results/d_funding_weekend.json |
| §1.4/B21 | Hueco placebo martes-jueves de BTC < 0.25 ATR: se rellena | proporción | 94.9 % | [87.7; 98.0] % | 79 | — | Wilson | 09/results/d_funding_weekend.json |
| §1.4/B21 | Hueco del CME de BTC < 0.25 ATR: el stop simétrico salta antes | proporción | 63.3 % | [55.5; 70.4] % | 158 | — | Wilson | 09/results/d_funding_weekend.json |
| §1.4/B21 | Hueco del CME de BTC 0.25-0.5 ATR: se rellena (fin de semana) | proporción | 77.2 % | [66.8; 85.1] % | 79 | — | Wilson | 09/results/d_funding_weekend.json |
| §1.4/B21 | Hueco placebo martes-jueves de BTC 0.25-0.5 ATR: se rellena | proporción | 66.7 % | [54.1; 77.3] % | 60 | — | Wilson | 09/results/d_funding_weekend.json |
| §1.4/B21 | Hueco del CME de BTC 0.25-0.5 ATR: el stop simétrico salta antes | proporción | 65.8 % | [54.8; 75.3] % | 79 | — | Wilson | 09/results/d_funding_weekend.json |
| §1.4/B21 | Hueco del CME de BTC >= 0.5 ATR: se rellena (fin de semana) | proporción | 57.7 % | [46.2; 68.5] % | 71 | — | Wilson | 09/results/d_funding_weekend.json |
| §1.4/B21 | Hueco placebo martes-jueves de BTC >= 0.5 ATR: se rellena | proporción | 39.3 % | [32.2; 46.8] % | 168 | — | Wilson | 09/results/d_funding_weekend.json |
| §1.4/B21 | Hueco del CME de BTC >= 0.5 ATR: el stop simétrico salta antes | proporción | 59.2 % | [47.5; 69.8] % | 71 | — | Wilson | 09/results/d_funding_weekend.json |
| E3 | ORB-DIR BTCUSDT: sin el 1 % mejor de las operaciones | R | +0.097 | [-0.016; +0.223] | 1494 | 1.57 | recálculo | recálculo con b_orb.py |
| E3 | ORB-DIR BTCUSDT: media winsorizada 1-99 | R | +0.232 | [+0.108; +0.381] | 1509 | 3.30 | recálculo | recálculo con b_orb.py |
| C26 | ORB-DIR BTCUSDT: sin el 5 % mejor de las operaciones | R | -0.271 | [-0.345; -0.190] | 1434 | -6.67 | recálculo | recálculo con b_orb.py |
| E3 | ORB-BRK BTCUSDT: sin el 1 % mejor de las operaciones | R | +0.095 | [+0.004; +0.200] | 1492 | 1.94 | recálculo | recálculo con b_orb.py |
| E3 | ORB-BRK BTCUSDT: media winsorizada 1-99 | R | +0.180 | [+0.089; +0.287] | 1507 | 3.39 | recálculo | recálculo con b_orb.py |
| C26 | ORB-BRK BTCUSDT: sin el 5 % mejor de las operaciones | R | -0.166 | [-0.234; -0.090] | 1432 | -4.47 | recálculo | recálculo con b_orb.py |
| E3/C4b | C4b (verif. B) BTCUSDT: neto mixto por sesión | R | -0.002 | [-0.144; +0.145] | 1509 | -0.02 | recálculo | recálculo con verify_b_crypto.py |
| E3/C4 | C4 (verif. B) BTCUSDT: neto mixto por sesión | R | +0.001 | [-0.051; +0.056] | 1507 | 0.03 | recálculo | recálculo con verify_b_crypto.py |
| E4 | M1 BTCUSDT: sin el 1 % mejor de las sesiones | pb | +4.8 | [-3.8; +13.5] | 1482 | 1.11 | recálculo | recálculo con c_momentum.py |
| E4 | M1 BTCUSDT: media winsorizada 1-99 | pb | +11.7 | [+3.4; +20.7] | 1497 | 2.64 | recálculo | recálculo con c_momentum.py |
| E4 | M1 BTCUSDT: mediana | pb | +0.9 | [-6.8; +8.2] | 1497 | — | recálculo | recálculo con c_momentum.py (bootstrap de la mediana) |
| E4 | M1 BTCUSDT: neto mixto con el funding de cada liquidación (corrección R09) | pb | +3.1 | [-5.8; +12.5] | 1497 | 0.66 | recálculo | recálculo con c_momentum.py y common11.funding_between |
| E3 | ORB-DIR ETHUSDT: sin el 1 % mejor de las operaciones | R | +0.133 | [+0.016; +0.267] | 1494 | 2.05 | recálculo | recálculo con b_orb.py |
| E3 | ORB-DIR ETHUSDT: media winsorizada 1-99 | R | +0.273 | [+0.144; +0.430] | 1509 | 3.72 | recálculo | recálculo con b_orb.py |
| C26 | ORB-DIR ETHUSDT: sin el 5 % mejor de las operaciones | R | -0.260 | [-0.336; -0.179] | 1434 | -6.35 | recálculo | recálculo con b_orb.py |
| E3 | ORB-BRK ETHUSDT: sin el 1 % mejor de las operaciones | R | +0.119 | [+0.027; +0.228] | 1495 | 2.33 | recálculo | recálculo con b_orb.py |
| E3 | ORB-BRK ETHUSDT: media winsorizada 1-99 | R | +0.218 | [+0.114; +0.337] | 1510 | 3.85 | recálculo | recálculo con b_orb.py |
| C26 | ORB-BRK ETHUSDT: sin el 5 % mejor de las operaciones | R | -0.168 | [-0.236; -0.095] | 1434 | -4.55 | recálculo | recálculo con b_orb.py |
| E3/C4b | C4b (verif. B) ETHUSDT: neto mixto por sesión | R | +0.119 | [-0.062; +0.291] | 1509 | 1.34 | recálculo | recálculo con verify_b_crypto.py |
| E3/C4 | C4 (verif. B) ETHUSDT: neto mixto por sesión | R | -0.027 | [-0.083; +0.038] | 1510 | -0.92 | recálculo | recálculo con verify_b_crypto.py |
| E4 | M1 ETHUSDT: sin el 1 % mejor de las sesiones | pb | +13.3 | [+3.0; +24.3] | 1483 | 2.46 | recálculo | recálculo con c_momentum.py |
| E4 | M1 ETHUSDT: media winsorizada 1-99 | pb | +22.3 | [+12.0; +33.2] | 1498 | 4.06 | recálculo | recálculo con c_momentum.py |
| E4 | M1 ETHUSDT: mediana | pb | +6.2 | [-3.0; +14.7] | 1498 | — | recálculo | recálculo con c_momentum.py (bootstrap de la mediana) |
| E4 | M1 ETHUSDT: neto mixto con el funding de cada liquidación (corrección R09) | pb | +12.9 | [+1.8; +24.2] | 1498 | 2.23 | recálculo | recálculo con c_momentum.py y common11.funding_between |
