#!/bin/bash
# Builds everything a release carries, on Linux.   build.sh FOLDER [VERSION]
#   FreeCAD-Eksen-Setup.exe  for Windows
#   eksen.tar.gz             for linux.sh and mac.sh
#   FreeCAD-Eksen-addon.zip  the add-on alone, for the Mod folder of a FreeCAD that cannot reach GitHub
#   SHA256SUMS
#   latest.json              what the program asks for once a day: version, news, sums
#   notes.md                 the text for the release page
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd); OUT=$(mkdir -p "$1" && cd "$1" && pwd); W=$(mktemp -d); trap 'rm -rf "$W"' EXIT
"$HERE/../tools/pack.sh" "$W/pack" ${2:+"$2"}
[ -z "$(cd "$W/pack" && find . | tr A-Z a-z | sort | uniq -d)" ] || { echo "two names differ only in their capitals" >&2; exit 1; }
tar -C "$W/pack" --sort=name --owner=0 --group=0 --numeric-owner -czf "$OUT/eksen.tar.gz" .
"$HERE/windows/build.sh" "$OUT" ${2:+"$2"} >/dev/null
A=$W/addon/FreeCAD-Eksen; mkdir -p "$A"; cp -R "$W/pack/Eksen/freecad" "$HERE/../package.xml" "$HERE/../LICENSE" "$HERE/../NOTICE.md" "$HERE/../README.md" "$A/"
rm -f "$OUT/FreeCAD-Eksen-addon.zip"; (cd "$W/addon" && python3 -m zipfile -c "$OUT/FreeCAD-Eksen-addon.zip" FreeCAD-Eksen)
cd "$OUT"; sha256sum FreeCAD-Eksen-Setup.exe eksen.tar.gz FreeCAD-Eksen-addon.zip | tee SHA256SUMS
python3 "$HERE/latest.py" "$OUT" "$(cut -d' ' -f1 "$W/pack/Eksen/build")"
