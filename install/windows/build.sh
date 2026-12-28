#!/bin/bash
# Builds FreeCAD-Eksen-Setup.exe on Linux.   build.sh FOLDER [VERSION]      (the numbers of the build are in the add-on's `build` file)
# Needs mingw-w64 (g++, windres), python3, 7z and curl. SEVENZIP can name a 7zr.exe that is here already, WORDS a finished words.h.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$HERE/../.." && pwd); OUT=$(mkdir -p "$1" && cd "$1" && pwd)
W=$OUT/setup.tmp; CC=x86_64-w64-mingw32
# 7-Zip's own small program for .7z files, from its release page; public domain and LGPL
SEVENZIP_PAGE=https://github.com/ip7z/7zip/releases/download/26.06/7zr.exe
SEVENZIP_SUM=e80db2dad715a6c5adabe292d31ed54e11f4e9b99ca349827b50573b175891bc

rm -rf "$W"; mkdir "$W"; "$ROOT/tools/pack.sh" "$W/pack" ${2:+"$2"}
if [ -n "${SEVENZIP:-}" ]; then cp "$SEVENZIP" "$W/7zr.exe"; else curl -fsSL --retry 3 -o "$W/7zr.exe" "$SEVENZIP_PAGE"; fi
echo "$SEVENZIP_SUM  $W/7zr.exe" | sha256sum -c --quiet
(cd "$W/pack" && 7z a -bso0 -bsp0 -mx=9 "$W/eksen.7z" Eksen LICENSE NOTICE.md)
cp "$HERE"/{launcher.c,setup.cpp,language.h,app.rc,app.manifest,setup.png,cube.png} "$ROOT/Eksen/freecad/eksen/brand/eksen.ico" "$ROOT"/Eksen/freecad/eksen/fonts/Inter-{Regular,SemiBold}.ttf "$W/"
J=$ROOT/install/freecad.json
known() { sed -n "s/.*\"$1\": \"\([^\"]*\)\".*/\1/p" "$J"; }
read -r FILE SUM SIZE <<< "$(sed -n 's/.*"windows-x86_64": \["\([^"]*\)", "\([^"]*\)", \([0-9]*\)\].*/\1 \2 \3/p' "$J")"
read -r BUILD _ < "$W/pack/Eksen/build"; IFS=.- read -r A B C _ <<< "$BUILD"; IFS=. read -r MAJOR MINOR _ <<< "$(known version)"
[ -n "$SIZE" ] && [ -n "$MINOR" ] || { echo "$J cannot be read" >&2; exit 1; }
cat > "$W/freecad.h" <<END
#define FREECAD_VERSION L"$MAJOR.$MINOR"
#define FREECAD_MAJOR $MAJOR
#define FREECAD_MINOR $MINOR
#define FREECAD_PAGE L"$(known page)"
#define FREECAD_FILE L"$FILE"
#define FREECAD_SUM "$SUM"
#define FREECAD_SIZE ${SIZE}ULL
#define EKSEN_VERSION L"$BUILD"
#define EKSEN_TEXT "$BUILD"
#define EKSEN_NUMBERS $A,$B,${C:-0},0
END
if [ -n "${WORDS:-}" ]; then cp "$WORDS" "$W/words.h"; else python3 "$ROOT/tools/setup_words.py" > "$W/words.h"; fi
cd "$W"
part() { printf '#define APP_TITLE "%s"\n#define APP_FILE "%s"\n%s\n#include "app.rc"\n' "$2" "$3" "${4:-}" > "$1.rc"; $CC-windres "$1.rc" "$1.o"; }
part launcher "FreeCAD Eksen" "FreeCAD Eksen.exe"
$CC-gcc -std=c11 -Wall -Wextra -Os -municode -mwindows -static -s -o launcher.exe launcher.c launcher.o -lole32 -lshell32 -luuid
part setup "FreeCAD Eksen Setup" FreeCAD-Eksen-Setup.exe "#define SETUP"
$CC-g++ -std=c++17 -Wall -Wextra -Wno-missing-field-initializers -Wno-cast-function-type -Os -fno-exceptions -fno-rtti -municode -mwindows -static -s -o "$OUT/FreeCAD-Eksen-Setup.exe" setup.cpp setup.o \
  -lgdiplus -lwinhttp -lbcrypt -lversion -lcomctl32 -lshlwapi -lole32 -lshell32 -luuid -lgdi32 -luser32 -ladvapi32
cd "$OUT"; [ -n "${KEEP:-}" ] || rm -rf "$W"; ls -l FreeCAD-Eksen-Setup.exe
