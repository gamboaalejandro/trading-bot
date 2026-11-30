"""The bot image never receives secrets (constitution, principle VI).

deploy/docker-compose.yml builds deploy/Dockerfile with the repository root as build context and
the Dockerfile runs ``COPY . .``. Without a .dockerignore, a local ``.env`` holding the Binance
keys would be baked into the image. These tests apply Docker's matching rules to the real
.dockerignore (moby/patternmatcher, used by both the legacy builder and BuildKit):

- patterns are cleaned like ``filepath.Clean``; ``!`` re-includes;
- a pattern matches the path itself or any of its parent directories;
- the last matching pattern wins;
- ``*`` and ``?`` never cross ``/``; ``**`` matches any number of directories, including none.
"""
from __future__ import annotations

import ast
import posixpath
import re
from pathlib import Path, PurePosixPath

import pytest

ROOT = Path(__file__).resolve().parents[2]
DOCKERIGNORE = ROOT / ".dockerignore"
DOCKERFILE = ROOT / "deploy" / "Dockerfile"


def _compile(pattern: str) -> re.Pattern[str]:
    regex, i = "^", 0
    while i < len(pattern):
        ch = pattern[i]
        if ch == "*":
            if i + 1 < len(pattern) and pattern[i + 1] == "*":
                i += 2
                if i < len(pattern) and pattern[i] == "/":
                    i += 1  # "**/" behaves like "**"
                regex += ".*" if i >= len(pattern) else "(.*/)?"
                continue
            regex += "[^/]*"
        elif ch == "?":
            regex += "[^/]"
        elif ch in "[]":
            regex += ch  # character class, as in filepath.Match
        else:
            regex += re.escape(ch)
        i += 1
    return re.compile(regex + "$")


def _patterns() -> list[tuple[re.Pattern[str], bool, str]]:
    out = []
    for raw in DOCKERIGNORE.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        reinclude = line.startswith("!")
        cleaned = posixpath.normpath(line[1:] if reinclude else line)
        out.append((_compile(cleaned), reinclude, cleaned))
    return out


def excluded(path: str) -> bool:
    """True if Docker leaves ``path`` (relative to the context root) out of the build context."""
    parts = PurePosixPath(path).parts
    parents = ["/".join(parts[:i]) for i in range(1, len(parts))]
    matched = False
    for regex, reinclude, _ in _patterns():
        if reinclude != matched:  # same short-circuit as moby/patternmatcher
            continue
        if regex.match(path) or any(regex.match(p) for p in parents):
            matched = not reinclude
    return matched


def test_dockerignore_denies_everything_by_default():
    patterns = _patterns()
    assert patterns, ".dockerignore is missing or empty"
    first_regex, first_reinclude, first = patterns[0]
    assert (first, first_reinclude) == ("*", False), "the first pattern must exclude everything"


@pytest.mark.parametrize(
    "path",
    [
        ".env",
        ".env.local",
        ".env.futures.backup",
        ".env.advisor",
        "apps/.env",
        "apps/live/.env.prod",
        "core/.env",
        "config/.env",
        "config/binance.pem",
        "config/api.key",
        "core/id_rsa",
        ".git/config",
        "data/live/journal.jsonl",
        "data/trials/trials.jsonl",
        "vendor/TradingAgents/.env",
        "vendor/TradingAgents/tradingagents/default_config.py",
        "pruebita.ipynb",
        "orchestrator_output.txt",
        "docs/research/FINAL_REPORT.md",
        "apps/live/__pycache__/kill_switch.cpython-313.pyc",
    ],
)
def test_secrets_and_extras_stay_out_of_the_image(path):
    assert excluded(path), f"{path} would be copied into the bot image"


@pytest.mark.parametrize(
    "path",
    [
        "requirements.txt",
        "requirements-research.txt",
        "apps/live/portfolio_executor.py",
        "apps/live/recorders.py",
        "core/secrets.py",
        "core/binance_futures_client.py",
        "config/risk_limits.yml",
        "config/research.yml",
        "config/safe_list.py",
    ],
)
def test_runtime_files_enter_the_image(path):
    assert not excluded(path), f"{path} is needed by the bot but excluded"


def test_every_source_file_of_the_allowed_packages_is_included():
    for top in ("apps", "core", "config"):
        for path in (ROOT / top).rglob("*"):
            rel = path.relative_to(ROOT).as_posix()
            if path.is_dir() or "__pycache__" in rel or rel.endswith((".pyc", ".pyo", ".pyd")):
                continue
            assert not excluded(rel), f"{rel} is excluded from the image"


def test_first_party_imports_of_the_bot_are_in_the_image():
    """Any repo-root module imported by apps/, core/ or config/ must be in the context."""
    first_party = {p.name for p in ROOT.iterdir() if p.is_dir()} | {
        p.stem for p in ROOT.glob("*.py")
    }
    imported: set[str] = set()
    for top in ("apps", "core", "config"):
        for path in (ROOT / top).rglob("*.py"):
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    imported.update(alias.name.split(".")[0] for alias in node.names)
                elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                    imported.add(node.module.split(".")[0])
    for name in sorted(imported & first_party):
        target = f"{name}/__init__.py" if (ROOT / name).is_dir() else f"{name}.py"
        assert not excluded(target), f"the bot imports '{name}' but {target} is excluded"


def test_files_copied_by_the_dockerfile_are_included():
    for line in DOCKERFILE.read_text(encoding="utf-8").splitlines():
        tokens = line.split()
        if not tokens or tokens[0].upper() != "COPY":
            continue
        sources = [t for t in tokens[1:-1] if not t.startswith("--")]
        for src in sources:
            if src == ".":
                continue
            assert not excluded(src), f"deploy/Dockerfile copies {src} but .dockerignore excludes it"
