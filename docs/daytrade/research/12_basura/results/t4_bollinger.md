# t4 · Reversión con Bollinger en 1 h (BTCUSDT)

| Ensayo | Operaciones | Bruto por operación, pb [IC95] | Placebo: media y p | Neto taker, pb [IC95] | Neto mixto, pb | 1 vela de retraso, neto taker | Acierto bruto |
|---|---|---|---|---|---|---|---|
| BB-SIMPLE-1H (BB_1H-01) | 2118 | -5.9 [-15.9; +4.0] (n 2118) | -0.2; p = 0.850 | -19.6 [-29.5; -9.6] (n 2118) | -14.6 [-24.5; -4.6] (n 2118) | -16.5 [-26.8; -6.6] (n 2047) | 64.8 % [62.8; 66.8] (1373/2118) |
| MR-RANGE-1H (BB_1H-02) | 19 | -11.3 [-62.3; +36.7] (n 19) | -1.8; p = 0.691 | -24.5 [-75.4; +24.2] (n 19) | -19.5 [-70.4; +29.2] (n 19) | -3.8 [-63.6; +54.5] (n 19) | 42.1 % [23.1; 63.7] (8/19) |

Subperiodos (bruto, pb):

- BB-SIMPLE-1H 2020-21: -8.6 [-37.4; +20.7] (n 476)
- BB-SIMPLE-1H 2022-23: -6.8 [-23.8; +10.5] (n 711)
- BB-SIMPLE-1H 2024-26: -3.9 [-15.4; +7.1] (n 931)
- MR-RANGE-1H 2020-21: n 4
- MR-RANGE-1H 2022-23: n 2
- MR-RANGE-1H 2024-26: -21.3 [-75.6; +40.2] (n 13)

MR-Range: el filtro de régimen se cumple en el 11.3 % de las velas; salidas: {'stop': 10, 'regla_cierre': 8, 'tiempo': 1}.
