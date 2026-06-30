"""CLI consumer: `volta "design a 5V to 3.3V regulator"`.

One thin renderer over the engine's event stream — proof that the engine is
UI-agnostic. The desktop app will render the same events in its chat panel.
"""

import sys

from .engine import Engine


def _render(event: dict) -> None:
    kind = event["kind"]
    match kind:
        case "iteration":
            print(f"\n[iteration {event['n']}]")
        case "assistant_text":
            print(f"  {event['text']}")
        case "tool_call":
            print(f"  -> {event['name']}({event['preview']})")
        case "build_result":
            status = "OK" if event["ok"] else ("CRASH" if event["crashed"] else "FAIL")
            errs, warns = event["errors"], event["warnings"]
            print(f"    build -> {status}  (errors={errs}, warnings={warns})")
        case "submitted":
            result = event["result"]
            print("\n=== DESIGN SUBMITTED ===")
            print(result.get("summary", ""))
            if result.get("bom"):
                print("\nBOM:\n" + result["bom"])
        case "max_iterations":
            print("\n[stopped: hit max iterations without submitting]")


"""Entry point for CLI, with command line arguments"""


def main() -> None:
    if len(sys.argv) < 2:
        print('usage: volta "<what to design>"')
        raise SystemExit(1)
    request = " ".join(sys.argv[1:])
    print(f"volta: {request}")
    Engine().design(request, on_event=_render)


if __name__ == "__main__":
    main()
