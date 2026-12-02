# DSR ilustrativo de C13 con el N de los logs de ensayos (en muestra; no es el gate)

V empírica = varianza del Sharpe por observación de la métrica primaria de 126 ensayos de cripto intradía = 0.00508. V nula = 1/T = 0.00073 (varianza de un Sharpe estimado con T sesiones si no hay efecto).

| N usado | N | V | SR* por sesión | SR de C13 neto mixto | DSR neto mixto | SR de C13 bruto | DSR bruto |
|---|---|---|---|---|---|---|---|
| solo_cripto_intradia | 126 | empírica | 0.1861 | 0.0655 | 0.000 | 0.1066 | 0.001 |
| solo_cripto_intradia | 126 | nula | 0.0705 | 0.0655 | 0.424 | 0.1066 | 0.915 |
| daytrade | 231 | empírica | 0.2005 | 0.0655 | 0.000 | 0.1066 | 0.000 |
| daytrade | 231 | nula | 0.0760 | 0.0655 | 0.346 | 0.1066 | 0.878 |
| daytrade_alto | 266 | empírica | 0.2037 | 0.0655 | 0.000 | 0.1066 | 0.000 |
| daytrade_alto | 266 | nula | 0.0772 | 0.0655 | 0.330 | 0.1066 | 0.868 |
| proyecto | 252 | empírica | 0.2025 | 0.0655 | 0.000 | 0.1066 | 0.000 |
| proyecto | 252 | nula | 0.0767 | 0.0655 | 0.336 | 0.1066 | 0.872 |

El gate de la constitución pide DSR >= 0.95 sobre un Sharpe fuera de muestra (walk-forward); esto es solo la cuenta en muestra con el N de hoy.
