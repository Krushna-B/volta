"""Query the KiCad symbol libraries: find part names and inspect their pins."""

import re
import subprocess

from ..util import trim
from ..verify.erc import strip_noise
from .skidl_backend import run_script

_SEARCH_TEMPLATE = """\
from skidl import *
set_default_tool(KICAD8)
search("__QUERY__")
"""

_PINS_TEMPLATE = """\
from skidl import *
set_default_tool(KICAD8)
p = Part("__LIB__", "__NAME__")
print("PART", p.name)
for pin in p.pins:
    print(f"  pin {pin.num}: {pin.name} ({pin.func})")
"""


def search_parts(query: str) -> str:
    """Search the KiCad symbol libraries for valid lib:part names."""
    script = _SEARCH_TEMPLATE.replace("__QUERY__", query.replace('"', ""))
    try:
        proc = run_script(script, timeout=180)
    except subprocess.TimeoutExpired:
        return "Search timed out."
    output = strip_noise((proc.stdout or "") + (proc.stderr or ""))
    # Result lines look like "Library: PartName (description)".
    hits = [ln.strip() for ln in output.splitlines() if re.match(r"\s*\w+:\s+\S", ln)]
    return trim("\n".join(hits) if hits else "No matches found.", 4000)


def part_pins(lib: str, name: str) -> str:
    """Return the real pin numbers/names of a library part."""
    script = _PINS_TEMPLATE.replace("__LIB__", lib).replace("__NAME__", name)
    try:
        proc = run_script(script, timeout=60)
    except subprocess.TimeoutExpired:
        return "Lookup timed out."
    output = strip_noise((proc.stdout or "") + (proc.stderr or ""))
    if "PART" not in output:
        return f"Could not load {lib}:{name}. Check the name with search_parts.\n{output.strip()}"
    return trim(output, 2000)
