# Fuentes de datos intradía y diarios (acciones tecnológicas e índices)

Datos reales descargados el 2026-11-13 de repositorios públicos de GitHub. El contenedor donde se
normalizaron se recicló, así que hay que volver a descargarlos con el mismo commit de cada fuente.
No hay datos sintéticos. Formato normalizado: `timestamp,open,high,low,close,volume`, donde
`timestamp` es la apertura de la vela en milisegundos UTC.

| # | contenido | fuente (commit) | licencia | notas de calidad |
|---|---|---|---|---|
| 1 | **1 min SIP** de QQQ, NVDA, AAPL, MSFT, AMZN, GOOGL, META, TSLA, AMD y AVGO, de 2024-08-22 a 2026-08-21, con pre y post-market | github.com/ramires666/rtharb (`3c95880f5b9977f84e042a4076b96669f2f8f895`) | no declarada | 501/501 sesiones con el 100 % de los minutos RTH (a META le falta 1). Coincide por sha256 con su manifest. Máximo/mínimo RTH frente al diario oficial: mediana 0-0.5 pb. |
| 2 | **SPY 1 min** 2000-01-03 → 2026-04-09 (4.62 M filas) | github.com/prsdro/spy (`36c18e584a32cd3b4f119a15ef786e3a023fdcb7`) | no declarada | Falta agosto de 2016. Había 15 318 duplicados exactos (se eliminaron). Hay velas fuera de 04:00-20:00 en 2018-19: filtrar por sesión. Proveedor sin documentar hasta 2025-10-21 [VERIFICAR]. |
| 3 | Yahoo 1 y 5 min de 2023 (megacaps + NFLX), solo RTH | github.com/MapleFrogStudio/DATASETS (`bfaa75e40059220b55469c354a43c6add6d603ba`) | MIT | 218/218 sesiones. Precios sin ajustar por splits. |
| 4 | CFD Dukascopy US100 y US500 en 1, 5 y 15 min; NFLX CFD | github.com/TheSnowGuru/Financial-Time-Series-Data-Features (`5fa48d39…`) | MIT | US100 en 15 min desde 2013-09; todo termina en 2023-09. La columna `volume` es un artefacto. Correlación diaria US100/QQQ 0.9984. |
| 5 | Diarios de 24 símbolos (ajustados por splits, no por dividendos) | github.com/Pubmarks/datasets (`5e827b99…`), github.com/yennanliu/finance_data (`147f817d…`), release `data-v1` de lambdaclass/options_portfolio_backtester (SPY) | varias | Sin sesiones faltantes desde 1999 frente al calendario NYSE. QQQ hasta 2026-11-12. |

Cripto (Binance, spot y perpetuos USDT-M): ver `docs/research/DATA.md` y `docs/research/data_scripts/`.

**Falta:**
- NFLX intradía 2024-26.
- SPY intradía después de 2026-04.
- Todo intradía posterior a 2026-08-21.
- US100 intradía después de 2023-09.
- Bid/ask, para medir el spread.

**Datos del CFD del broker:** se exportan desde el MT5 del usuario (gratis, en demo).
