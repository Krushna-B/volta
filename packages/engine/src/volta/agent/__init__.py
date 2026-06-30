"""The agentic loop: prompt -> reason -> call tools -> feed results back -> repeat.

The loop is UI-agnostic: it emits JSON-serializable events via an `on_event`
callback rather than printing, so a CLI, a desktop sidecar, or a test can each
render them however they like.
"""

from .loop import design

__all__ = ["design"]
