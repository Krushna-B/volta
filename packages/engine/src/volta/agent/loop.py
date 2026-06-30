"""The design loop. Emits JSON-serializable events; consumers render them."""

from collections.abc import Callable

from .. import config
from ..llm import LLMClient
from . import prompts, tools

Event = dict
OnEvent = Callable[[Event], None]


def _noop(event: Event) -> None:
    pass


def design(request: str, on_event: OnEvent = _noop) -> dict:
    """Run the agent loop until the design is submitted or iterations run out.

    Events emitted (all JSON-serializable):
      {"kind": "iteration", "n": int}
      {"kind": "assistant_text", "text": str}
      {"kind": "tool_call", "name": str, "preview": str}
      {"kind": "build_result", "ok": bool, "crashed": bool, "errors", "warnings"}
      {"kind": "submitted", "result": {...}}
      {"kind": "stopped" | "max_iterations"}
    """
    client = LLMClient()
    messages: list[dict] = [{"role": "user", "content": request}]

    for i in range(config.MAX_ITERATIONS):
        on_event({"kind": "iteration", "n": i + 1})
        resp = client.complete(
            system=prompts.SYSTEM, tools=tools.SCHEMAS, messages=messages
        )
        messages.append({"role": "assistant", "content": resp.content})

        for block in resp.content:
            if block.type == "text" and block.text.strip():
                on_event({"kind": "assistant_text", "text": block.text.strip()})

        if resp.stop_reason != "tool_use":
            on_event({"kind": "stopped"})
            return {"status": "stopped", "messages": messages}

        tool_results = []
        for block in resp.content:
            if block.type != "tool_use":
                continue
            on_event(
                {
                    "kind": "tool_call",
                    "name": block.name,
                    "preview": tools.preview(block.input),
                }
            )
            result_text, terminal = tools.dispatch(block.name, block.input, on_event)
            tool_results.append(
                {"type": "tool_result", "tool_use_id": block.id, "content": result_text}
            )
            if terminal:
                on_event({"kind": "submitted", "result": block.input})
                return {
                    "status": "submitted",
                    "result": block.input,
                    "messages": messages,
                }

        messages.append({"role": "user", "content": tool_results})

    on_event({"kind": "max_iterations"})
    return {"status": "max_iterations", "messages": messages}
