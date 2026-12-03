# R09 · M1-M5 de 09 con el funding corregido (BTC, ETH y SOL)

[CÁLCULO, `p10_correccion_funding.py`] Mismos ensayos, sin registro nuevo: N no cambia. Celdas: media [IC95 bootstrap por operación] (t, n), en pb del nocional. Funding: negativo = la estrategia cobra. "Antes" es el neto publicado por 09 (funding 0 por el error de unidades); "después", con el funding de cada liquidación cruzada.

| Prueba | Id | Operaciones con funding (antes → después) | Funding por operación | Neto mixto antes | Neto mixto después | Neto taker después |
|---|---|---|---|---|---|---|
| MOM M1 BTCUSDT | MOM-01 | 0 → 1497 | -0.14 [-0.26; -0.02] (t -2.29, n 1497) | +2.95 [-5.96; +12.42] (t 0.63, n 1497) | +3.09 [-5.79; +12.53] (t 0.66, n 1497) | -1.91 [-10.79; +7.53] (t -0.41, n 1497) |
| MOM M2 BTCUSDT | MOM-02 | 0 → 0 | 0 (no cruza ninguna liquidación) | -6.60 [-10.44; -2.97] (t -3.50, n 1497) | -6.60 [-10.44; -2.97] (t -3.50, n 1497) | -11.60 [-15.44; -7.97] (t -6.15, n 1497) |
| MOM M3 BTCUSDT | MOM-03 | 0 → 0 | 0 (no cruza ninguna liquidación) | -8.19 [-10.84; -5.47] (t -5.91, n 1498) | -8.19 [-10.84; -5.47] (t -5.91, n 1498) | -13.19 [-15.84; -10.47] (t -9.52, n 1498) |
| MOM M4 BTCUSDT | MOM-04 | 0 → 0 | 0 (no cruza ninguna liquidación) | -10.16 [-11.77; -8.49] (t -12.18, n 2197) | -10.16 [-11.77; -8.49] (t -12.18, n 2197) | -15.16 [-16.77; -13.49] (t -18.17, n 2197) |
| MOM M5 BTCUSDT | MOM-05 | 0 → 2197 | +0.05 [-0.13; +0.23] (t 0.59, n 2197) | -24.77 [-36.97; -12.40] (t -3.91, n 2197) | -24.82 [-37.04; -12.52] (t -3.92, n 2197) | -29.82 [-42.04; -17.52] (t -4.71, n 2197) |
| MOM M1 ETHUSDT | MOM-06 | 0 → 1498 | -0.10 [-0.25; +0.05] (t -1.28, n 1498) | +12.78 [+1.62; +24.05] (t 2.21, n 1498) | +12.88 [+1.77; +24.20] (t 2.23, n 1498) | +7.88 [-3.23; +19.20] (t 1.36, n 1498) |
| MOM M2 ETHUSDT | MOM-07 | 0 → 0 | 0 (no cruza ninguna liquidación) | -5.09 [-9.41; -0.57] (t -2.24, n 1498) | -5.09 [-9.41; -0.57] (t -2.24, n 1498) | -10.09 [-14.41; -5.57] (t -4.44, n 1498) |
| MOM M3 ETHUSDT | MOM-08 | 0 → 0 | 0 (no cruza ninguna liquidación) | -10.04 [-13.06; -6.86] (t -6.41, n 1498) | -10.04 [-13.06; -6.86] (t -6.41, n 1498) | -15.04 [-18.06; -11.86] (t -9.61, n 1498) |
| MOM M4 ETHUSDT | MOM-09 | 0 → 0 | 0 (no cruza ninguna liquidación) | -8.59 [-10.80; -6.53] (t -7.87, n 2197) | -8.59 [-10.80; -6.53] (t -7.87, n 2197) | -13.59 [-15.80; -11.53] (t -12.46, n 2197) |
| MOM M5 ETHUSDT | MOM-10 | 0 → 2197 | +0.11 [-0.11; +0.34] (t 0.98, n 2197) | -27.33 [-43.96; -11.24] (t -3.19, n 2197) | -27.44 [-44.00; -11.40] (t -3.20, n 2197) | -32.44 [-49.00; -16.40] (t -3.79, n 2197) |
| MOM M1 SOLUSDT | MOM-11 | 0 → 1489 | -0.28 [-0.68; +0.05] (t -1.53, n 1490) | -4.71 [-23.06; +12.72] (t -0.52, n 1490) | -4.43 [-22.76; +13.05] (t -0.49, n 1490) | -9.43 [-27.76; +8.05] (t -1.05, n 1490) |
| MOM M2 SOLUSDT | MOM-12 | 0 → 0 | 0 (no cruza ninguna liquidación) | -10.71 [-17.26; -4.33] (t -3.23, n 1490) | -10.71 [-17.26; -4.33] (t -3.23, n 1490) | -15.71 [-22.26; -9.33] (t -4.74, n 1490) |
| MOM M3 SOLUSDT | MOM-13 | 0 → 0 | 0 (no cruza ninguna liquidación) | -10.54 [-15.24; -5.78] (t -4.44, n 1490) | -10.54 [-15.24; -5.78] (t -4.44, n 1490) | -15.54 [-20.24; -10.78] (t -6.55, n 1490) |
| MOM M4 SOLUSDT | MOM-14 | 0 → 0 | 0 (no cruza ninguna liquidación) | -8.18 [-11.25; -5.14] (t -5.01, n 2185) | -8.18 [-11.25; -5.14] (t -5.01, n 2185) | -13.18 [-16.25; -10.14] (t -8.07, n 2185) |
| MOM M5 SOLUSDT | MOM-15 | 0 → 2185 | +0.07 [-0.41; +0.54] (t 0.27, n 2185) | -20.61 [-44.92; +2.94] (t -1.66, n 2185) | -20.68 [-44.91; +2.92] (t -1.67, n 2185) | -25.68 [-49.91; -2.08] (t -2.07, n 2185) |

- El neto "antes" reproduce `09/results/e_summary.json` en las 15 pruebas: sí. El bruto es idéntico en todas.
- M2, M3 y M4 no cruzan ninguna liquidación (00, 08 y 16 UTC): su 0 era correcto.
- En M1 (de 10:30 ET al cierre de NYSE) la estrategia cobra de media: el error era conservador. En M5 (de 01:00 a 24:00 UTC, dos liquidaciones) paga: el error era algo optimista. Ningún nivel cambia [CÁLCULO].
- Ensayos con un registro de métricas corregido en `cripto_intradia.jsonl` (añadido al final, con "nota"; ninguna línea se edita): MOM-01, MOM-05, MOM-06, MOM-10, MOM-11, MOM-15.
- Fuera de este directorio quedan por regenerar `09_cripto/results/c_momentum.{json,md}` y `e_summary.json` y las cifras de `09_cripto_intradia.md` (dueño de 09).

