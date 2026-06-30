"""The design artifact backend: produce and inspect electronic designs.

Today this is skidl -> KiCad netlist. A layout backend or an atopile backend
would be added alongside without touching the agent or the verifier.
"""

from .library import part_pins, search_parts
from .skidl_backend import build

__all__ = ["build", "search_parts", "part_pins"]
