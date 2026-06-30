"""Volta — an agentic platform for hardware design.

Layout mirrors the core abstraction (Design = Intent + Constraints + Artifact +
Verifier):

    agent/   the agentic loop (orchestration)
    eda/     the design ARTIFACT backend (skidl -> KiCad netlist)
    verify/  the VERIFIER(s) (ERC today; SPICE/DRC later)
    llm/     the model-provider boundary
"""

__version__ = "0.1.0"
