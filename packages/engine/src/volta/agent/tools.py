"""Tool schemas exposed to the model, and dispatch to the engine backends."""

from collections.abc import Callable

from ..eda import build, part_pins, search_parts

SCHEMAS = [
    {
        "name": "search_parts",
        "description": "Search KiCad symbol libraries for valid lib:part names. "
        "Use before guessing a part name.",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "e.g. 'LDO 3.3' or 'regulator'",
                }
            },
            "required": ["query"],
        },
    },
    {
        "name": "part_pins",
        "description": "Get the real pin numbers and names of a library part "
        "before connecting it.",
        "input_schema": {
            "type": "object",
            "properties": {
                "lib": {"type": "string", "description": "e.g. 'Regulator_Linear'"},
                "name": {"type": "string", "description": "e.g. 'LD1117S33TR_SOT223'"},
            },
            "required": ["lib", "name"],
        },
    },
    {
        "name": "build_design",
        "description": "Run your skidl Python: compiles, runs ERC, generates a "
        "netlist. Returns the ERC result and netlist excerpt.",
        "input_schema": {
            "type": "object",
            "properties": {
                "code": {"type": "string", "description": "Complete skidl circuit code."}
            },
            "required": ["code"],
        },
    },
    {
        "name": "submit_design",
        "description": "Finalize the design once ERC passes and it meets the spec.",
        "input_schema": {
            "type": "object",
            "properties": {
                "summary": {"type": "string"},
                "bom": {
                    "type": "string",
                    "description": "Bill of materials, one line per part.",
                },
            },
            "required": ["summary"],
        },
    },
]


def dispatch(name: str, args: dict, on_event: Callable[[dict], None]) -> tuple[str, bool]:
    """Run a tool. Returns (result_text, is_terminal)."""
    if name == "search_parts":
        return search_parts(args["query"]), False
    if name == "part_pins":
        return part_pins(args["lib"], args["name"]), False
    if name == "build_design":
        result = build(args["code"])
        on_event(
            {
                "kind": "build_result",
                "ok": result.ok,
                "crashed": result.crashed,
                "errors": result.erc_errors,
                "warnings": result.erc_warnings,
            }
        )
        return result.as_feedback(), False
    if name == "submit_design":
        return args.get("summary", ""), True
    return f"Unknown tool: {name}", False


def preview(inp: dict) -> str:
    for k in ("query", "summary"):
        if k in inp:
            return f"{k}={inp[k]!r}"
    if "code" in inp:
        return f"code=<{len(inp['code'])} chars>"
    return ""
