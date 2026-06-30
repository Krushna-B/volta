"""Execute LLM-authored skidl code and capture the verifier signal (ERC + netlist).

The model writes skidl Python; we run it in a subprocess with the KiCad symbol
libraries available, then `verify.erc` turns the output into a verdict.

Executing model-authored Python is a sandboxing concern. For a local dev spike on
the user's own machine this is acceptable; a hosted product would run this in an
isolated container.
"""

import subprocess

from .. import config
from ..util import trim
from ..verify import erc

config.WORKSPACE.mkdir(parents=True, exist_ok=True)

DESIGN_PATH = config.WORKSPACE / "design.py"
NETLIST_PATH = config.WORKSPACE / "design.net"

# Wrapper around the model's circuit code. The model only constructs Parts/Nets
# and writes `assert` statements; volta owns ERC and netlist generation so the
# signal is captured consistently.
_BUILD_TEMPLATE = """\
from skidl import *
set_default_tool(KICAD8)

# ===== model circuit code =====
__USER_CODE__
# ===== end model circuit code =====

ERC()
generate_netlist(file_="__NETLIST__")
print("VOLTA_BUILD_DONE")
"""


def run_script(script: str, timeout: int = 120) -> subprocess.CompletedProcess:
    """Run a skidl snippet in a subprocess with the symbol libraries on the env."""
    return subprocess.run(
        ["python", "-c", script],
        cwd=config.WORKSPACE,
        env=config.symbol_env(),
        capture_output=True,
        text=True,
        timeout=timeout,
    )


def build(code: str) -> erc.BuildResult:
    """Write the model's skidl code, run it, and capture ERC + netlist."""
    banned = erc.check_banned(code)
    if banned:
        return erc.BuildResult(
            ok=False, erc_errors=None, erc_warnings=None, crashed=True, output=banned
        )

    DESIGN_PATH.write_text(code)
    if NETLIST_PATH.exists():
        NETLIST_PATH.unlink()

    script = _BUILD_TEMPLATE.replace("__USER_CODE__", code).replace(
        "__NETLIST__", str(NETLIST_PATH)
    )
    try:
        proc = run_script(script)
    except subprocess.TimeoutExpired:
        return erc.BuildResult(
            ok=False,
            erc_errors=None,
            erc_warnings=None,
            crashed=True,
            output="Execution timed out after 120s.",
        )

    raw = (proc.stdout or "") + (proc.stderr or "")
    excerpt = ""
    if NETLIST_PATH.exists():
        excerpt = trim("\n".join(NETLIST_PATH.read_text().splitlines()[:80]), 3000)
    return erc.evaluate(raw, excerpt)
