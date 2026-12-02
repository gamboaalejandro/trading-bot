# t3 · Heikin-Ashi, velas normales, Ichimoku y Keltner (BTCUSDT)

| Ensayo | Operaciones | Exposición | Sharpe bruto [IC95] | Placebo: p (Sharpe) | Sharpe neto taker [IC95] | Neto taker x2 | 1 vela de retraso, neto | Bruto por operación, pb |
|---|---|---|---|---|---|---|---|---|
| HEIKIN-ASHI (VELAS-01) | 3294 | 100 % | +0.51 [-0.29; +1.28] | 0.126 | -0.81 [-1.63; -0.06] | -2.05 | -0.77 | +5.5 [-3.0; +13.8] (n 3294) |
| VELAS-NORMALES (VELAS-02) | 7181 | 100 % | -0.99 [-1.82; -0.18] | 0.990 | -3.75 [-4.57; -2.95] | -6.33 | -2.31 | -4.8 [-8.7; -1.1] (n 7181) |
| ICHIMOKU (CANALES-01) | 102 | 80 % | +0.83 [+0.09; +1.62] | 0.040 | +0.65 [-0.11; +1.43] | +0.61 | +0.51 | +256.4 [-14.1; +640.0] (n 102) |
| KELTNER (CANALES-02) | 994 | 36 % | +0.45 [-0.35; +1.23] | 0.203 | -0.20 [-1.03; +0.61] | -0.79 | -0.27 | +10.4 [-6.5; +28.5] (n 994) |

Backtest ingenuo de Heikin-Ashi llenado a precios HA: Sharpe bruto +18.10 [+17.35; +18.86], neto taker +15.46 [+14.81; +16.12], bruto por operación +120.3 [+112.0; +128.6] (n 3294).
HA menos velas normales (neto taker, pb por día): +48.43 [+33.34; +62.85] (n 2200).
Ichimoku frente a comprar y mantener: Sharpe neto B&H +0.65 [-0.15; +1.45]; pata larga sola +0.94 [+0.18; +1.71].

Subperiodos (Sharpe bruto):

- HEIKIN-ASHI: 2020-21 +0.48 [-1.22; +2.26]; 2022-23 +0.55 [-0.89; +1.88]; 2024-26 +0.54 [-0.65; +1.71]
- VELAS-NORMALES: 2020-21 -2.37 [-4.09; -0.69]; 2022-23 +0.06 [-1.30; +1.38]; 2024-26 -0.77 [-1.91; +0.38]
- ICHIMOKU: 2020-21 +1.76 [+0.09; +3.44]; 2022-23 +0.55 [-0.85; +1.90]; 2024-26 +0.40 [-0.77; +1.57]
- KELTNER: 2020-21 +0.62 [-1.05; +2.17]; 2022-23 +0.74 [-0.64; +2.02]; 2024-26 +0.07 [-1.18; +1.27]
