# studio (placeholder)

The Volta desktop editor — the aesthetic PCB design app where a human does manual
edits and drives the AI, both operating on the same design artifact.

**Not built yet.** Planned: an Electron (or Tauri) + React app that spawns the
Python engine (`packages/engine`) as a local sidecar and renders the engine's
event stream in a chat panel alongside a schematic/PCB canvas.

The engine is already UI-agnostic (see `packages/engine/src/volta/engine.py` and
the event stream from `agent/loop.py`), so this app consumes a stable API rather
than reaching into engine internals.
