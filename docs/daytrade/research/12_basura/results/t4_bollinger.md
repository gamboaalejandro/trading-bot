# t4 · Reversión con Bollinger en 1 h (BTCUSDT)

| Ensayo | Operaciones | Bruto por operación, pb [IC95] | Placebo: media y p | Neto taker, pb [IC95] | Neto mixto, pb | 1 vela de retraso, neto taker | Acierto bruto |
|---|---|---|---|---|---|---|---|
| BB-SIMPLE-1H (BB_1H-01) | 2118 | -5.9 [-15.9; +4.0] (n 2118) | -0.2; p = 0.850 | -19.6 [-29.5; -9.6] (n 2118) | -14.6 [-24.5; -4.6] (n 2118) | -16.5 [-26.8; -6.6] (n 2047) | 64.8 % [62.8; 66.8] (1373/2118) |
| MR-RANGE-1H (BB_1H-02) | 18 | -3.3 [-54.8; +47.3] (n 18) | -3.2; p = 0.525 | -16.5 [-68.2; +34.5] (n 18) | -11.5 [-63.2; +39.5] (n 18) | +5.5 [-55.2; +67.1] (n 18) | 44.4 % [24.6; 66.3] (8/18) |

Subperiodos (bruto, pb):

- BB-SIMPLE-1H 2020-21: -8.6 [-37.4; +20.7] (n 476)
- BB-SIMPLE-1H 2022-23: -6.8 [-23.8; +10.5] (n 711)
- BB-SIMPLE-1H 2024-26: -3.9 [-15.4; +7.1] (n 931)
- MR-RANGE-1H 2020-21: n 4
- MR-RANGE-1H 2022-23: n 2
- MR-RANGE-1H 2024-26: -10.1 [-69.0; +50.9] (n 12)

MR-Range: el filtro de régimen se cumple en el 11.3 % de las velas; salidas: {'stop': 9, 'regla_cierre': 8, 'tiempo': 1}.
