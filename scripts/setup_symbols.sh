#!/usr/bin/env bash
# Clone the KiCad 8 symbol libraries the engine resolves parts against.
set -euo pipefail

DEST="packages/engine/vendor/kicad-symbols"
if [ -d "$DEST" ]; then
  echo "Symbol libraries already present at $DEST"
  exit 0
fi

git clone --depth 1 --branch 8.0.0 \
  https://gitlab.com/kicad/libraries/kicad-symbols.git "$DEST"
echo "Installed KiCad 8 symbol libraries to $DEST"
