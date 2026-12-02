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
| 2026-12-02 | TradFi en Binance | **"Aún no".** El bot solo ejecuta cripto: rechaza por metadatos todo contrato `TRADIFI_PERPETUAL`. Para TradFi solo hay registro de datos de solo lectura (QQQUSDT, megacaps y XAUUSDT) y una sombra determinista del ORB-5 en QQQUSDT frente a US100 en MT5 demo, sin órdenes. No se firma el acuerdo TradFi-Perps. Revisiones preregistradas hacia el 2027-04-02 (costes y base) y el 2028-03-29 (edge) (`docs/daytrade/10_binance_tradfi.md` §9). |
| 2026-12-02 | Binance tras el hackeo de 2026-10-29 | **Binance sigue como plataforma principal.** El usuario opera fuera del EEE y confirmó el acceso desde la app. Sigue vigente la recomendación (no la decisión) de mantener en el exchange solo el capital necesario. |
| 2026-12-02 | Comité TradingAgents | **Aplazado.** Sin gasto en LLM por ahora. Primero van el registro de datos y el motor determinista; el comité espera a una estrategia consumidora más madura. La spec 009 queda en borrador (`docs/agents/04_diseno_integracion.md` §6). |
| 2026-12-02 | Adaptación de TradingAgents (cuando se retome) | **Rama `bot/0.7.x`** en el fork `gamboaalejandro/TradingAgents`, desde v0.7.1, con un proveedor `local_snapshot` sin red que cubra también el snapshot de mercado y la identidad del instrumento. El submódulo apuntará a ese commit. En su momento, el usuario dará permiso de escritura sobre el fork. |
| 2026-12-02 | Kill-switch a -5 % diario (aclara la fila de 2026-10-15) | **FLATTEN cierra lo apalancado (L > 1), los cortos y TODAS las posiciones intradía**, y bloquea las órdenes nuevas (salvo reduce-only) hasta el día UTC siguiente. Los largos de spot 1x del motor diario siguen abiertos con su stop en el exchange, que es el diseño del PLAN (§7.6) y el que ya implementa `apps/live/kill_switch.py`. Motivo: tras caídas extremas en cripto suele haber rebote, y vender en pánico fija la pérdida. El cierre de lo intradía es un requisito del motor de sesión (spec 006); el motor diario actual no cambia. Sustituye la redacción "-5 % cierra y bloquea". |
