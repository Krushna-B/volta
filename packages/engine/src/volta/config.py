"""Central configuration: paths, model, API key, KiCad symbol libraries.

The engine is self-contained: its symbol libraries and scratch workspace live
inside the package so it can be shipped as a local sidecar to the desktop app.
"""

import os
from pathlib import Path

ENGINE_ROOT = Path(__file__).resolve().parents[2]  # packages/engine
REPO_ROOT = ENGINE_ROOT.parents[1]  # monorepo root
WORKSPACE = ENGINE_ROOT / "workspace"
SYMBOL_DIR = ENGINE_ROOT / "vendor" / "kicad-symbols"

# Default loop model. Override with VOLTA_MODEL. Opus (claude-opus-4-8) is the
# most capable; Sonnet is the cheaper default for the many iterations of a loop.
MODEL = os.environ.get("VOLTA_MODEL", "claude-sonnet-4-6")
MAX_ITERATIONS = int(os.environ.get("VOLTA_MAX_ITERATIONS", "12"))


def _load_dotenv() -> None:
    """Minimal .env loader so ANTHROPIC_API_KEY can live in a file."""
    for env_file in (REPO_ROOT / ".env", ENGINE_ROOT / ".env"):
        if not env_file.exists():
            continue
        for line in env_file.read_text().splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, value = line.partition("=")
            os.environ.setdefault(key.strip(), value.strip().strip("'\""))


def api_key() -> str:
    _load_dotenv()
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        raise SystemExit(
            "ANTHROPIC_API_KEY is not set. Add it to a .env file "
            "(see .env.example) or export it in your shell."
        )
    return key


def symbol_env() -> dict[str, str]:
    """Environment for skidl subprocesses so it can find KiCad 8 symbols."""
    env = dict(os.environ)
    env["KICAD8_SYMBOL_DIR"] = str(SYMBOL_DIR)
    return env
