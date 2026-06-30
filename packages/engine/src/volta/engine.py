"""Public programmatic API for the Volta engine.

This is the surface every consumer uses — the CLI today, the desktop sidecar
tomorrow. Keep it UI-agnostic and JSON-friendly so it can be driven over an IPC
boundary (e.g. JSONL over stdio) without change.
"""

from collections.abc import Callable

from .agent import design as _design
from .eda import build, part_pins, search_parts
from .verify import BuildResult


class Engine:
    def search_parts(self, query: str) -> str:
        return search_parts(query)

    def part_pins(self, lib: str, name: str) -> str:
        return part_pins(lib, name)

    def build(self, code: str) -> BuildResult:
        return build(code)

    def design(
        self, request: str, on_event: Callable[[dict], None] | None = None
    ) -> dict:
        return _design(request, on_event or (lambda event: None))
