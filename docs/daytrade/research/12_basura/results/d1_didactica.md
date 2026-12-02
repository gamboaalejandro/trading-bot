# d1 · Aritmética para reconocer un bot o un método que vacía la cuenta

## Martingala de doblar tras cada pérdida (apuesta base 1)

| P(ganar) | Dobles | Capital | P(ruina) por ciclo | Ganancia esperada por ciclo | P(ruina) en 100 ciclos | en 1 000 |
|---|---|---|---|---|---|---|
| 0.5 | 5 | 31 | 0.0312 | +0.000 | 95.8 % | 100.0 % |
| 0.5 | 7 | 127 | 0.0078 | +0.000 | 54.4 % | 100.0 % |
| 0.5 | 10 | 1023 | 0.0010 | +0.000 | 9.3 % | 62.4 % |
| 0.49 | 5 | 31 | 0.0345 | -0.104 | 97.0 % | 100.0 % |
| 0.49 | 7 | 127 | 0.0090 | -0.149 | 59.4 % | 100.0 % |
| 0.49 | 10 | 1023 | 0.0012 | -0.219 | 11.2 % | 69.6 % |
| 0.486 | 5 | 31 | 0.0359 | -0.148 | 97.4 % | 100.0 % |
| 0.486 | 7 | 127 | 0.0095 | -0.213 | 61.4 % | 100.0 % |
| 0.486 | 10 | 1023 | 0.0013 | -0.318 | 12.1 % | 72.4 % |

## Bot DCA con multiplicador 2 (el de prereg.py)

| Órdenes llenas | Precio frente a la 1.ª | Invertido (de 32) | Precio medio | Precio de la toma de beneficio | Pérdida si cae un 20 % | si cae un 50 % |
|---|---|---|---|---|---|---|
| 1 | -0 % | 1 (3 %) | +0.00 % | +1.50 % | -0.6 % | -1.6 % |
| 2 | -2 % | 2 (6 %) | -1.01 % | +0.47 % | -1.2 % | -3.1 % |
| 3 | -4 % | 4 (12 %) | -2.53 % | -1.07 % | -2.2 % | -6.1 % |
| 4 | -6 % | 8 (25 %) | -4.30 % | -2.86 % | -4.1 % | -11.9 % |
| 5 | -8 % | 16 (50 %) | -6.18 % | -4.78 % | -7.4 % | -23.4 % |
| 6 | -10 % | 32 (100 %) | -8.13 % | -6.75 % | -12.9 % | -45.6 % |

## Grid ±15 %, 50 rejillas: separación 0.606 %, beneficio por ida y vuelta 0.406 % de la rejilla; BTC al inicio 43 %

| Escenario | Grid | BTC | Asignación inicial sin tocar | % en BTC al final |
|---|---|---|---|---|
| falls_to_0.85 | -10.6 % | -15.0 % | -6.5 % | 100 % |
| falls_to_0.70 | -25.9 % | -30.0 % | -13.0 % | 100 % |
| falls_to_0.50 | -46.2 % | -50.0 % | -21.6 % | 100 % |
| rises_to_1.15 | +3.1 % | +15.0 % | +6.4 % | 0 % |
| rises_to_1.30 | +3.1 % | +30.0 % | +12.9 % | 0 % |
| rises_to_1.50 | +3.1 % | +50.0 % | +21.5 % | 0 % |

Idas y vueltas completas necesarias para recuperar la pérdida de bajar al suelo del rango: 1302.

## Placebo del ranking de copy trading (BTC diario real)

- sin comisiones (70 ventanas): liquidados en 30 días +0.460 [+0.434; +0.487] (n 70); top 10 en la ventana de ranking +74.51 [+53.17; +99.43] (n 70) (apalancamiento medio 15x); copiarlos los 30 días siguientes -0.063 [-0.560; +0.582] (n 70); liquidados en esos 30 días +0.607 [+0.523; +0.690] (n 70).
- con comisiones y 10 % de reparto (70 ventanas): liquidados en 30 días +0.460 [+0.435; +0.487] (n 70); top 10 en la ventana de ranking +59.61 [+43.71; +77.95] (n 70) (apalancamiento medio 15x); copiarlos los 30 días siguientes -0.540 [-0.671; -0.394] (n 70); liquidados en esos 30 días +0.616 [+0.526; +0.703] (n 70).

## Front-running de un canal de señales

| Empuje | Residuo | Seguidor medio | Seguidores que pierden | Primer 10 % | Último 10 % | Administrador |
|---|---|---|---|---|---|---|
| 5 % | 0.0 % | -2.6 % | 100 % | -0.5 % | -4.7 % | +4.8 % |
| 5 % | 1.2 % | -1.4 % | 79 % | +0.8 % | -3.5 % | +4.8 % |
| 10 % | 0.0 % | -4.9 % | 100 % | -0.7 % | -8.9 % | +9.8 % |
| 10 % | 2.5 % | -2.5 % | 77 % | +1.8 % | -6.6 % | +9.8 % |
| 20 % | 0.0 % | -9.0 % | 100 % | -1.2 % | -16.2 % | +19.8 % |
| 20 % | 5.0 % | -4.5 % | 76 % | +3.8 % | -12.0 % | +19.8 % |
| 50 % | 0.0 % | -19.1 % | 100 % | -2.6 % | -32.4 % | +49.8 % |
| 50 % | 12.5 % | -9.0 % | 76 % | +9.6 % | -23.9 % | +49.8 % |
