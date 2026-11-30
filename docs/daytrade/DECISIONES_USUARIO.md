# Decisiones del usuario

Registro de las decisiones que solo puede tomar el usuario. Specs, planes y agentes las leen
como datos y **no vuelven a preguntarlas**. Si una decisión cambia, se añade una fila nueva con
fecha; las anteriores se conservan como historial.

| fecha | tema | decisión |
|---|---|---|
| 2026-10-15 | Capital | Menos de 10 000 USD en total. |
| 2026-10-15 | Apalancamiento | Máximo aceptado 3x, siempre en margen aislado. |
| 2026-10-15 | Pérdidas toleradas | Drawdown máximo del 20 % total y del 5 % diario. Kill-switch: -2 % diario bloquea entradas, -5 % cierra y bloquea; DD 10 % mitad de riesgo, DD 20 % parada. |
| 2026-10-15 | Universo cripto (diario) | ~10 monedas más líquidas. |
| 2026-11-13 | MetaTrader 5 | En el **PC Windows** del usuario, con el paquete oficial `MetaTrader5` y Claude Code en la misma máquina. |
| 2026-11-13 | Broker MT5 | Aún no tiene; se empieza en **demo**, que es gratis y no requiere fondear. |
| 2026-11-13 | Autonomía | **Automático con límites duros**: gate determinista en código y kill-switch. En real exige además confirmación explícita por variable de entorno. |
| 2026-11-13 | Capital MT5 | Solo demo por ahora. |
| 2026-11-13 | Constitución, principio I | Innegociable para estrategias, con una **excepción acotada**: hasta 100 USD reales por mercado, sin apalancamiento, solo para validar la ejecución y tras 4 semanas de demo (constitución 1.1.0). |
| 2026-11-13 | Claves versionadas | Quitadas del repo (hotfix 2.2.1). **El usuario debe rotarlas en Binance.** |
| 2026-11-13 | Alcance de SDD | Línea base del código existente y spec de limpieza; lo nuevo nace con SDD completo. |
| 2026-11-13 | Método de diseño | El usuario diseña combinaciones con un argumento sólido. Se prueban primero con datos reales históricos y después en demo. Los grupos ("tipo de día → combinación") se definen con reglas ex-ante, no por el resultado del día. |
| 2026-11-30 | Plataforma | **Bot multiplataforma**: Binance como plataforma principal (fondeo viable) y MT5 en **demo en paralelo**. |
| 2026-11-30 | Mercados de Binance | **Spot y Futuros USDT-M** habilitados. |
| 2026-11-30 | Entorno de pruebas de Binance | **Binance Demo Trading** (precios reales, fondos virtuales). |
| 2026-11-30 | Universo cripto (day trading) | **Top 10** criptomonedas. Se recomendó empezar con BTC y ETH por coste y liquidez; el usuario prefiere el universo amplio. Cada moneda adicional cuenta como ensayo en el log y pasa el mismo gate. |
| 2026-11-30 | Mercado inicial | **Por ahora solo Binance** (spot y futuros USDT-M), con pruebas en Binance Demo Trading. MT5 queda en demo en paralelo solo para pruebas. Hay que **evaluar los activos TradFi que ofrece Binance**. |
| 2026-11-30 | TradingAgents | El fork del usuario (`gamboaalejandro/TradingAgents`, v0.7.1 en Python) está como submódulo en `vendor/TradingAgents`, para usar sus agentes en la construcción del sistema. No se ejecuta hasta pasar la auditoría y la spec de integración (constitución, principio III: los agentes no dimensionan ni saltan límites). |
