# Avisos de terceros

Este repositorio incorpora material de terceros bajo licencias permisivas. Se conserva el aviso de copyright y la licencia de cada uno.

## Spec Kit (github/spec-kit) v1.4.0

- Origen: https://github.com/github/spec-kit (tag v1.4.0, commit 0019fa14d12f45edabc2cc3176c9168a68bd0f97).
- Archivos: `.specify/templates/*`, `.specify/scripts/bash/*` (copiados sin cambios) y `.claude/skills/speckit-*/SKILL.md` (generados a partir de `templates/commands/*.md` con la misma transformación que `specify init --integration claude --script sh`; ver `docs/sdd/README.md`).
- Licencia:

```text
MIT License

Copyright GitHub, Inc.

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## TradingAgents (TauricResearch) — submódulo `vendor/TradingAgents`

- Origen: fork del usuario https://github.com/gamboaalejandro/TradingAgents (del original https://github.com/TauricResearch/TradingAgents), fijado en el commit `c4544913a14ed3df5f1ed7b9e8483270ce20682a` (tag v0.7.1, la última versión en Python; desde v1.0.0 el proyecto es una aplicación TypeScript distinta).
- Se incluye como **submódulo de git**: su código no se copia en este repositorio y conserva su propia licencia en `vendor/TradingAgents/LICENSE`.
- Licencia: **Apache License 2.0** (https://www.apache.org/licenses/LICENSE-2.0). El repositorio no incluye archivo NOTICE.
- Estado: **pendiente de auditoría**. No se ejecuta ni se importa desde el código del bot hasta que su integración pase por una spec (`specs/`) y la auditoría de seguridad (constitución, principios III y VI).
