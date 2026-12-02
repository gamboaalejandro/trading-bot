# t7 · Bots de la app: grid de spot y DCA con martingala (BTC, ruta de 15 min)

## GRID-SPOT (BOTS-01): 71 ventanas de 30 días

- Valor añadido frente a mantener la asignación inicial: -210.4 [-345.4; -90.3] (n 71) pb por ventana.
- Retorno del grid: +6.7 [-189.8; +164.1] (n 71) pb; pasivo: +217.0 [+33.8; +397.0] (n 71) pb; BTC: +514.2 [+88.6; +932.4] (n 71) pb.
- 'Beneficio de grid' realizado (lo que la app destaca): +380.8 [+339.7; +423.8] (n 71) pb; positivo en 100.0 % [94.9; 100.0] (71/71) de las ventanas, mientras el retorno total es negativo en 33.8 % [23.9; 45.4] (24/71).
- Acaba fuera del rango: 35.2 % [25.1; 46.8] (25/71); peor ventana -3216 pb.
- Mitad tranquila (|BTC| bajo la mediana): +142.2 [+95.1; +193.7] (n 35); mitad con tendencia: -553.2 [-749.1; -373.4] (n 36) pb.
- Comisión x2: valor añadido -311.1 [-442.8; -196.8] (n 71) pb.

## DCA-MARTINGALA (BOTS-02): 6.0 años continuos

- Rondas cerradas: 921; ganadoras 100.0 % [99.6; 100.0] (921/921); beneficio medio por ronda 0.150 % del capital.
- Retorno total +106.0 % (CAGR +12.7 %), drawdown máximo -39.6 %, peor pérdida latente -71.2 % del capital; 1433 días atascado con todas las DCA llenas.
- Exposición media a BTC 28.7 %; Sharpe del bot +0.68 frente a +0.83 de la exposición constante: diferencia -0.15 [-0.62; +0.35] (p 0.570).
- Comisión x2: retorno total +84.5 %.
- Referencia (no es ensayo): DCA semanal simple de las mismas 32 unidades = 2.04 veces el capital al final.
- Por año: 2020 +18.8 %; 2021 +38.3 %; 2022 -34.5 %; 2023 +43.4 %; 2024 +34.6 %; 2025 -1.1 %; 2026 -4.3 %
