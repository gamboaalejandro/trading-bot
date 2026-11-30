"""Verifier A (claim A21): which MetaTrader5 wheels were built against NumPy 2, and the latest PyPI release.

Downloads (never installs or imports) two official win_amd64 wheels from PyPI into a temp dir and lists the
numpy C-module names embedded in the compiled _core .pyd. 'numpy._core.*' only exists in NumPy >= 2.
Run: python3 -I docs/daytrade/catalogo/verificacion/A/verify_mt5_wheels.py   (needs pip + network to PyPI)
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path

OUT = Path(__file__).resolve().parent / "results" / "mt5_wheels.json"
WHEELS = {"5.0.4424": "3.12", "5.0.4682": "3.13"}

res: dict = {}
meta = json.load(urllib.request.urlopen("https://pypi.org/pypi/MetaTrader5/json"))
res["pypi_latest"] = meta["info"]["version"]
res["requires_dist"] = meta["info"].get("requires_dist")
res["upload_dates"] = {v: meta["releases"][v][0]["upload_time"] for v in ("5.0.4424", "5.0.4682", res["pypi_latest"])}
res["platforms_latest"] = sorted({f["filename"].rsplit("-", 1)[-1] for f in meta["releases"][res["pypi_latest"]]})
with tempfile.TemporaryDirectory() as tmp:
    for ver, py in WHEELS.items():
        subprocess.run([sys.executable, "-m", "pip", "download", "-q", f"MetaTrader5=={ver}", "--platform", "win_amd64",
                        "--python-version", py, "--only-binary=:all:", "--no-deps", "-d", tmp], check=True)
    for whl in sorted(Path(tmp).glob("*.whl")):
        with zipfile.ZipFile(whl) as z:
            for n in z.namelist():
                if n.endswith(".pyd"):
                    hits = sorted({m.decode() for m in re.findall(rb"numpy\.(?:_core|core)[\w.]*", z.read(n))})
                    res[whl.name] = hits
OUT.parent.mkdir(exist_ok=True)
OUT.write_text(json.dumps(res, indent=1) + "\n")
print(json.dumps(res, indent=1))
