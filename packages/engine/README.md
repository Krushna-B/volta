# volta-engine

The headless engine behind Volta: the agent loop, the EDA artifact backend, and
the verifier. UI-agnostic — consumed by the CLI today and the desktop sidecar
later via `volta.engine.Engine` and the loop's event stream.

```
src/volta/
  agent/    loop (emits events), prompts, tools
  eda/      skidl_backend (build), library (search_parts, part_pins)
  verify/   erc — ERC parsing + the integrity guardrail
  llm/      provider boundary (Anthropic)
  engine.py public API facade
  cli.py    one consumer
```

## API

```python
from volta.engine import Engine

eng = Engine()
eng.search_parts("LDO 3.3")                  # -> "Regulator_Linear: LD1117S33TR_SOT223 ..."
eng.part_pins("Regulator_Linear", "LD1117S33TR_SOT223")
result = eng.build(skidl_code)               # -> BuildResult (ok, erc_errors, ...)
eng.design("design a 3.3V LDO", on_event=print)  # runs the agent loop, streams events
```

Events are JSON-serializable dicts (`{"kind": ...}`) so the loop can be driven
over an IPC boundary without change.
