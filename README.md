# Volta

An agentic platform for hardware design — *Cursor for hardware engineers*.
Starting with PCB design: describe a circuit in natural language and an agent
designs it as code, iterating against a real electrical verifier (ERC) until it
builds clean. The product is a desktop editor where a human does manual PCB edits
alongside an integrated AI, both operating on the same design.

See [docs/product-design.md](docs/product-design.md) for the product design (the
app, KiCad integration, surfaces, roadmap) and [docs/architecture.md](docs/architecture.md)
for the engine internals.

## Monorepo layout

```
packages/engine/   the Python engine — the AI + EDA + verify core (the product today)
apps/studio/       the desktop editor (Electron) — placeholder, not built yet
docs/              architecture
scripts/           setup_symbols.sh
```

This is a [uv workspace](https://docs.astral.sh/uv/concepts/workspaces/). The
engine is headless and UI-agnostic; the CLI is just one consumer of it.

## Setup

```bash
uv sync                    # install the workspace + dev tools
./scripts/setup_symbols.sh # one-time: clone KiCad 8 symbol libraries (~50MB)
cp .env.example .env       # add your ANTHROPIC_API_KEY
```

## Run

```bash
uv run volta "design a 5V to 3.3V LDO regulator with input/output decoupling caps"
```

## Develop

```bash
uv run ruff check . && uv run ruff format .   # lint + format
uv run pytest                                  # tests (integration tests skip without symbols)
```
