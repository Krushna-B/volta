"""ERC verification: parse the skidl run into a verdict, and the integrity
guardrail that stops the agent from inventing parts to cheat the check.

These functions are pure (no subprocess), so they are cheap to unit-test.
"""

import re
from dataclasses import dataclass, field

from ..util import trim

# Anchor to ERC specifically — skidl also prints "N errors found while
# generating netlist" (missing footprints etc.), which is a different signal.
_ERC_ERRORS_RE = re.compile(r"(\d+) errors found while running ERC")
_ERC_WARNINGS_RE = re.compile(r"(\d+) warnings found while running ERC")
_ERC_CLEAN = "No errors or warnings found while running ERC"
_DONE_MARKER = "VOLTA_BUILD_DONE"

# Lines skidl emits that are benign noise but look like errors to the model.
_NOISE = (
    "SYMBOL_DIR environment variable is missing",
    "fp-lib-table file was not found",
)

# The model must use real parts from the KiCad library, never invent them.
# These patterns hollow out the verifier (self-defined pins pass ERC trivially).
_BANNED = {
    r"tool\s*=\s*SKIDL": "tool=SKIDL (defining a part by hand)",
    r"dest\s*=\s*TEMPLATE": "dest=TEMPLATE part templates",
    r"\bSchLib\b": "SchLib",
    r"\bPin\s*\(": "Pin(...) — defining pins manually",
}


@dataclass
class BuildResult:
    ok: bool
    erc_errors: int | None
    erc_warnings: int | None
    output: str
    netlist_excerpt: str = ""
    crashed: bool = False
    issues: list[str] = field(default_factory=list)

    def as_feedback(self) -> str:
        lines = []
        if self.crashed:
            lines.append("BUILD CRASHED — the skidl code raised an exception:")
        elif self.ok:
            lines.append(
                f"BUILD OK — ERC passed with 0 errors ({self.erc_warnings} warnings)."
            )
        else:
            lines.append(
                f"BUILD FAILED — ERC: {self.erc_errors} errors, "
                f"{self.erc_warnings} warnings."
            )
        lines.append("\n--- run output ---\n" + self.output.strip())
        if self.netlist_excerpt:
            lines.append("\n--- netlist (excerpt) ---\n" + self.netlist_excerpt)
        return "\n".join(lines)


def strip_noise(text: str) -> str:
    """Drop benign skidl chatter that the model otherwise misreads as failure."""
    out = []
    for ln in text.splitlines():
        if any(n in ln for n in _NOISE):
            continue
        if "Can't open file:" in ln and "/workspace/" in ln:
            continue  # skidl probing cwd before the symbol dir; not a real error
        if "Adding " in ln and ".kicad_sym" in ln:
            continue  # library-load progress chatter
        out.append(ln)
    return "\n".join(out)


def check_banned(code: str) -> str:
    """Return a rejection message if the code defines parts by hand, else ''."""
    hits = [desc for pat, desc in _BANNED.items() if re.search(pat, code)]
    if not hits:
        return ""
    return (
        "BUILD REJECTED — the design defines parts by hand: "
        + ", ".join(hits)
        + ".\nInvented parts defeat the point: their pins pass ERC trivially. "
        'Use only real parts: Part("Library", "Name") from the KiCad 8 '
        'library (e.g. Part("Regulator_Linear", "LD1117S33TR_SOT223"), '
        'Part("Device", "C")). Use search_parts to find names and '
        "part_pins to get exact pin names. Do not define Pins yourself."
    )


def evaluate(raw_output: str, netlist_excerpt: str = "") -> BuildResult:
    """Turn a raw skidl subprocess output into a structured verdict."""
    crashed = _DONE_MARKER not in raw_output
    if _ERC_CLEAN in raw_output:
        errors, warnings = 0, 0
    else:
        errors = _last_int(_ERC_ERRORS_RE, raw_output)
        warnings = _last_int(_ERC_WARNINGS_RE, raw_output)
    ok = not crashed and errors == 0
    return BuildResult(
        ok=ok,
        erc_errors=errors,
        erc_warnings=warnings,
        output=trim(strip_noise(raw_output)),
        netlist_excerpt=netlist_excerpt,
        crashed=crashed,
    )


def _last_int(pattern: re.Pattern, text: str) -> int | None:
    matches = pattern.findall(text)
    return int(matches[-1]) if matches else None
