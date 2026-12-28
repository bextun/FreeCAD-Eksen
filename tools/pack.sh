#!/bin/bash
# Puts what every installer needs into a folder: the add-on and the start scripts.   pack.sh FOLDER [VERSION]
# No two names may differ only in their capitals: on macOS and Windows they would be one.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd); OUT=$(mkdir -p "$1" && cd "$1" && pwd)
VERSION=${2:-$(sed -n 's/^__version__ = "\(.*\)"/\1/p' "$ROOT/freecad/eksen/__init__.py")}
rm -rf "$OUT/Eksen"; mkdir "$OUT/Eksen"; cp -R "$ROOT/freecad" "$OUT/Eksen/freecad"
find "$OUT/Eksen" -name __pycache__ -type d -prune -exec rm -rf {} +; rm -f "$OUT/Eksen/freecad/eksen/off"
# the version and a short sum of the files: a start script sees by it that there is something new
echo "$VERSION $(cd "$OUT/Eksen" && find . -type f ! -name build | LC_ALL=C sort | xargs -d '\n' sha256sum | sha256sum | cut -c1-12)" > "$OUT/Eksen/build"
cp -R "$ROOT/install/linux" "$ROOT/install/mac" "$ROOT/install/linux.sh" "$ROOT/install/mac.sh" "$OUT/"
for f in LICENSE NOTICE.md; do [ ! -f "$ROOT/$f" ] || cp "$ROOT/$f" "$OUT/"; done
