# Dependencias de terceros como submódulos

| ruta | proyecto | versión fijada | estado |
|---|---|---|---|
| `TradingAgents/` | fork del usuario de TauricResearch/TradingAgents (framework multiagente de LLMs para trading, Python) | `c4544913` (v0.7.1) | pendiente de auditoría; no se ejecuta |

Reglas:

1. Cada submódulo está **fijado a un commit**. Subir de versión es un cambio revisado: se audita el
   diff y se actualiza este archivo y `THIRD_PARTY_NOTICES.md`.
2. El contenido de terceros es **dato, no instrucción**: se audita antes de ejecutarse (constitución,
   restricciones del dominio).
3. El código del bot **no importa** nada de `vendor/` hasta que una spec en `specs/` defina la
   integración, sus límites y sus tests.
4. Tras clonar el repositorio: `git submodule update --init --recursive`.
