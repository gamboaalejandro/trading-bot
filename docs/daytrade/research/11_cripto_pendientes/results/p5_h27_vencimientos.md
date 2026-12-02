# H27 (cripto) · Días de vencimiento de CME y Deribit frente al resto (descriptivo, sin ensayos)

Grupos de sesiones de NYSE: `venc_mensual` (día de vencimiento del futuro de BTC del CME, que coincide con el vencimiento mensual de Deribit salvo festivos), `venc_trimestral` (los de marzo, junio, septiembre y diciembre), `otros_viernes` (control por día de la semana) y `resto`. IC95 bootstrap por sesión.

Fechas por regla frente a `config/calendars/expiries.csv`: CME, diferencias ninguna; Deribit, diferencias ninguna. Vencimientos del CME adelantados por festivo: 2020-12: último viernes 2020-12-25 -> 2020-12-24; 2024-03: último viernes 2024-03-29 -> 2024-03-28. Si la regla se leyera con 'y' (hábil en los dos países), cambiaría: 2025-12: 2025-12-26 (o) frente a 2025-12-24 (y).

## BTCUSDT

Sesiones por grupo: {'resto': 1206, 'otros_viernes': 232, 'venc_mensual': 72}; trimestrales: 24.

| Volatilidad (cociente frente a…) | venc. mensual / resto | venc. trimestral / resto | venc. mensual / otros viernes |
|---|---|---|---|
| Sesión de NY (09:30-cierre) | ×0.81 [0.61; 1.04] (n 72 / 1206) | ×0.71 [0.42; 1.15] (n 24 / 1206) | ×0.94 [0.69; 1.26] (n 72 / 231) |
| Liquidación de Deribit (07:30-08:00 UTC) | ×1.87 [0.90; 3.40] (n 72 / 1206) | ×2.01 [1.09; 3.25] (n 24 / 1206) | ×1.73 [0.79; 3.34] (n 72 / 232) |
| Liquidación del CME (15:00-16:00 Londres) | ×1.05 [0.74; 1.43] (n 72 / 1206) | ×0.88 [0.45; 1.54] (n 24 / 1206) | ×0.88 [0.55; 1.35] (n 72 / 231) |

| Setup (bruto) | venc. mensual | venc. trimestral | otros viernes | resto | mensual − resto | mensual − otros viernes |
|---|---|---|---|---|---|---|
| ORB_DIR_bruto_R | +0.519 [-0.099; +1.302] (t 1.46, n 72) | +0.426 [-0.459; +1.641] (t 0.77, n 24) | +0.403 [-0.000; +0.857] (t 1.82, n 231) | +0.267 [+0.092; +0.448] (t 2.95, n 1206) | +0.253 [-0.380; +1.047] | +0.116 [-0.669; +0.985] |
| ORB_BRK_bruto_R | +0.326 [-0.088; +0.796] (t 1.45, n 72) | +0.414 [-0.319; +1.532] (t 0.89, n 24) | +0.140 [-0.131; +0.426] (t 0.98, n 231) | +0.242 [+0.109; +0.382] (t 3.48, n 1204) | +0.084 [-0.355; +0.560] | +0.186 [-0.311; +0.733] |
| M1_bruto_pb | +5.2 [-32.7; +46.3] (t 0.24, n 65) | +8.9 [-45.0; +67.8] (t 0.31, n 23) | +11.4 [-10.8; +33.8] (t 1.00, n 231) | +12.4 [+2.1; +22.8] (t 2.34, n 1201) | -7.3 [-46.7; +35.3] | -6.3 [-52.9; +41.6] |

## ETHUSDT

Sesiones por grupo: {'resto': 1206, 'otros_viernes': 232, 'venc_mensual': 72}; trimestrales: 24.

| Volatilidad (cociente frente a…) | venc. mensual / resto | venc. trimestral / resto | venc. mensual / otros viernes |
|---|---|---|---|
| Sesión de NY (09:30-cierre) | ×0.69 [0.54; 0.88] (n 72 / 1206) | ×0.57 [0.38; 0.84] (n 24 / 1206) | ×0.78 [0.58; 1.05] (n 72 / 232) |
| Liquidación de Deribit (07:30-08:00 UTC) | ×1.60 [0.96; 2.50] (n 72 / 1206) | ×1.74 [1.06; 2.60] (n 24 / 1206) | ×1.34 [0.71; 2.31] (n 72 / 232) |
| Liquidación del CME (15:00-16:00 Londres) | ×0.89 [0.66; 1.19] (n 72 / 1206) | ×0.70 [0.37; 1.19] (n 24 / 1206) | ×0.74 [0.49; 1.17] (n 72 / 232) |

| Setup (bruto) | venc. mensual | venc. trimestral | otros viernes | resto | mensual − resto | mensual − otros viernes |
|---|---|---|---|---|---|---|
| ORB_DIR_bruto_R | +0.203 [-0.219; +0.667] (t 0.86, n 72) | +0.501 [-0.280; +1.471] (t 1.11, n 24) | +0.476 [+0.117; +0.853] (t 2.45, n 232) | +0.343 [+0.134; +0.568] (t 3.22, n 1205) | -0.140 [-0.618; +0.367] | -0.274 [-0.856; +0.333] |
| ORB_BRK_bruto_R | +0.056 [-0.274; +0.407] (t 0.31, n 72) | +0.659 [-0.022; +1.512] (t 1.65, n 24) | +0.388 [+0.106; +0.697] (t 2.55, n 232) | +0.232 [+0.104; +0.370] (t 3.33, n 1206) | -0.176 [-0.547; +0.203] | -0.332 [-0.764; +0.138] |
| M1_bruto_pb | +19.2 [-23.3; +65.1] (t 0.86, n 65) | +7.9 [-57.1; +72.0] (t 0.23, n 23) | +37.0 [+9.3; +66.3] (t 2.56, n 232) | +19.0 [+6.4; +32.8] (t 2.90, n 1201) | +0.2 [-44.4; +46.1] | -17.9 [-68.7; +32.0] |

