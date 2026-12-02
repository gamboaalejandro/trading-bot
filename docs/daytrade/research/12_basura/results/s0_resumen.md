# s0 · Resumen de los 17 ensayos de análisis técnico minorista

Log `data/trials/daytrade/ta_minorista.jsonl`: 17 ensayos, cadena de hash verificada.

| Ensayo | Id | Métrica primaria | Valor [IC95] | p primario | Holm (17) | IC95 neto realista | Nivel por la regla |
|---|---|---|---|---|---|---|---|
| FIB-RET | FIB-01 | R6 (ATR) | +0.134 [-0.051; +0.325] | 0.651 | 1.000 | — | 🗑️ basura medida: no se distingue del placebo o del benchmark |
| FIB-EXT | FIB-02 | R6 (ATR) | -0.076 [-0.445; +0.282] | 0.824 | 1.000 | — | 🗑️ basura medida: no se distingue del placebo o del benchmark |
| HCH | FIGURAS-01 | bruto 24 velas (pb) | -23.151 [-76.485; +31.734] | 0.754 | 1.000 | [-91.03; +16.77] | 🗑️ basura medida: no se distingue del placebo o del benchmark |
| DOBLE | FIGURAS-02 | bruto 24 velas (pb) | +5.313 [-40.502; +54.214] | 0.395 | 1.000 | [-55.26; +39.76] | 🗑️ basura medida: no se distingue del placebo o del benchmark |
| HEIKIN-ASHI | VELAS-01 | Sharpe bruto | +0.514 [-0.288; +1.277] | 0.126 | 1.000 | [-1.63; -0.06] | 🗑️ basura medida: pierde (IC95 neto entero bajo 0) |
| VELAS-NORMALES | VELAS-02 | Sharpe bruto | -0.986 [-1.815; -0.178] | 0.990 | 1.000 | [-4.57; -2.95] | 🗑️ basura medida: pierde (IC95 neto entero bajo 0) |
| ICHIMOKU | CANALES-01 | Sharpe bruto | +0.835 [+0.086; +1.618] | 0.040 | 0.518 | [-0.11; +1.43] | ⚠️ débil |
| KELTNER | CANALES-02 | Sharpe bruto | +0.450 [-0.350; +1.233] | 0.203 | 1.000 | [-1.03; +0.61] | 🗑️ basura medida: no se distingue del placebo o del benchmark |
| BB-SIMPLE-1H | BB_1H-01 | bruto por operación (pb) | -5.923 [-15.901; +4.036] | 0.850 | 1.000 | [-29.54; -9.64] | 🗑️ basura medida: pierde (IC95 neto entero bajo 0) |
| MR-RANGE-1H | BB_1H-02 | bruto por operación (pb) | -11.288 [-62.250; +36.682] | 0.691 | 1.000 | [-75.40; +24.25] | 🗑️ basura medida: no se distingue del placebo o del benchmark |
| BBRSI-1M-SPY | UN_MINUTO-01 | bruto por operación (pb) | +0.585 [+0.384; +0.782] | 0.003 | 0.053 | [-1.62; -1.22] | 🗑️ basura medida: supera al placebo en bruto pero pierde neto |
| BBRSI-1M-BTC | UN_MINUTO-02 | bruto por operación (pb) | +0.972 [+0.548; +1.378] | 0.003 | 0.053 | [-13.45; -12.62] | 🗑️ basura medida: supera al placebo en bruto pero pierde neto |
| XS-TOPK | TRANSVERSAL-01 | bruto pb/semana | +186.398 [+51.312; +314.390] | 0.074 | 0.886 | [+30.66; +292.50] | 🗑️ basura medida: no se distingue del placebo o del benchmark |
| XS-LS | TRANSVERSAL-02 | bruto pb/semana | +126.856 [+25.091; +226.181] | 0.012 | 0.168 | [+16.36; +217.85] | ⚠️ débil |
| XS-REV | TRANSVERSAL-03 | bruto pb/semana | -117.969 [-236.643; -4.512] | 0.992 | 1.000 | [-256.79; -26.68] | 🗑️ basura medida: pierde (IC95 neto entero bajo 0) |
| GRID-SPOT | BOTS-01 | valor añadido pb/ventana | -210.390 [-345.448; -90.256] | 0.001 | 0.022 | [-345.45; -90.26] | 🗑️ basura medida: pierde (IC95 neto entero bajo 0) |
| DCA-MARTINGALA | BOTS-02 | Sharpe bot - pasivo | -0.153 [-0.623; +0.346] | 0.570 | 1.000 | [-0.62; +0.35] | 🗑️ basura medida: no se distingue del placebo o del benchmark |
