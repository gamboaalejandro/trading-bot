# H35 · Mantener las ganadoras de M1 más allá del cierre de NY (chandelier de 3 ATR de 1 h)

Ensayo `M1_OPER-02`. Diferencia H1 − B0 en pb del nocional; celdas: media [IC95 bootstrap por sesión] (t, n).

| Métrica (ETH + BTC, por sesión de NYSE) | Valor |
|---|---|
| Diferencia bruta | +4.2 [-12.2; +20.6] (t 0.50, n 1498) |
| Diferencia neta maker | +4.4 [-11.8; +21.0] (t 0.54, n 1498) |
| Diferencia neta mixta (primaria) | +5.7 [-10.7; +22.4] (t 0.68, n 1498) |
| Diferencia neta taker | +6.9 [-9.5; +23.7] (t 0.83, n 1498) |
| Mixta con costes x2 | +8.0 [-8.5; +24.8] (t 0.95, n 1498) |
| Mixta con funding x2 | +5.0 [-11.4; +21.5] (t 0.60, n 1498) |
| Mixta sin el 1 % mejor de las sesiones | -12.5 [-25.4; +1.0] (t -1.82, n 1483) |
| B0 (M1 de 09) neto mixto por sesión | +16.0 [-2.1; +33.9] (t 1.69, n 1498) |
| H1 neto mixto por sesión | +21.7 [-2.3; +46.9] (t 1.74, n 1498) |

| Subperiodo | Diferencia bruta | Diferencia mixta |
|---|---|---|
| 2020-21 | +12.9 [-31.1; +58.0] (t 0.58, n 332) | +12.9 [-31.4; +57.3] (t 0.58, n 332) |
| 2022-23 | -6.6 [-31.8; +18.6] (t -0.49, n 498) | -4.9 [-30.3; +20.5] (t -0.37, n 498) |
| 2024-26 | +7.8 [-11.7; +30.1] (t 0.70, n 668) | +10.0 [-9.5; +32.5] (t 0.89, n 668) |

| Moneda | Ganadoras al cierre | Extendidas | Horas (mediana / p90) | Salida | M1 bloqueadas | Diferencia mixta por ganadora |
|---|---|---|---|---|---|---|
| ETHUSDT | 676 | 674 | 16.0 / 36.2 | {'trailing': 674} | 199 | +11.2 [-12.6; +35.0] (t 0.92, n 676) |
| BTCUSDT | 675 | 669 | 15.8 / 37.8 | {'trailing': 669} | 178 | +1.4 [-17.1; +20.0] (t 0.14, n 675) |
