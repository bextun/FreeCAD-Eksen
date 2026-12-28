#!/bin/bash
# Puts what every installer needs into a folder: the add-on, the start scripts and the icon.   pack.sh FOLDER [VERSION]
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd); OUT=$(mkdir -p "$1" && cd "$1" && pwd)
VERSION=${2:-$(sed -n 's/^__version__ = "\(.*\)"/\1/p' "$ROOT/Eksen/freecad/eksen/__init__.py")}
rm -rf "$OUT/Eksen"; cp -R "$ROOT/Eksen" "$OUT/Eksen"
find "$OUT/Eksen" -name __pycache__ -type d -prune -exec rm -rf {} +
# the version and a short sum of the files: a start script sees by it that there is something new
echo "$VERSION $(cd "$OUT/Eksen" && find . -type f ! -name build | LC_ALL=C sort | xargs -d '\n' sha256sum | sha256sum | cut -c1-12)" > "$OUT/Eksen/build"
cp "$ROOT/install/linux/eksen" "$ROOT/Eksen/freecad/eksen/brand/eksen.svg" "$OUT/"; chmod +x "$OUT/eksen"
cp -R "$ROOT/install/mac" "$OUT/"
for f in LICENSE NOTICE.md; do [ ! -f "$ROOT/$f" ] || cp "$ROOT/$f" "$OUT/"; done
