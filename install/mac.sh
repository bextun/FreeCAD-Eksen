#!/bin/bash
# FreeCAD Eksen for macOS. Install, or bring up to date:
#   curl -fsSL https://bextun.github.io/FreeCAD-Eksen/mac.sh | bash
# Take out again (your designs and settings stay; add --all to delete the settings as well):
#   curl -fsSL https://bextun.github.io/FreeCAD-Eksen/mac.sh | bash -s -- remove
# The program itself runs it with `prepare` while you work (a new FreeCAD is fetched and unpacked, nothing is changed), and once more when it is closed.
# No administrator password, and a FreeCAD you already use stays as it is.
set -euo pipefail

FREECAD=26.3
FILE_arm64=FreeCAD_26.3-macOS11-arm64.dmg
FILE_x86_64=FreeCAD_26.3-macOS10-x86_64.dmg
SUM_arm64=3b296b443528135074378be6fea5ed7c69d507e9bb6f3605eeeae6163b550ce8
SUM_x86_64=77a6b4b424a71227ed71fc09c05acb9f7becdd08df55fee8d2792cadb667d00b
SIZE_arm64=606208016
SIZE_x86_64=640266342
RELEASE=${EKSEN_RELEASE:-https://github.com/bextun/FreeCAD-Eksen/releases/latest/download}
PAGE=${EKSEN_FREECAD_PAGE:-https://github.com/FreeCAD/FreeCAD/releases/download/$FREECAD}

case $(defaults read -g AppleLocale 2>/dev/null || true) in tr*) TR=1;; *) TR=;; esac
QUIET=; [ "${1:-}" != prepare ] || QUIET=1
say() { [ -n "$TR" ] && printf '%s\n' "$2" || printf '%s\n' "$1"; }
stop() { say "$@" >&2; exit 1; }
get() {     # URL FILE [SIZE]      (prepare: the program watches the file grow)
  if [ -n "$QUIET" ]; then [ -z "${3:-}" ] || echo "@fetch $3 $2"; curl -fsSL --retry 3 -o "$2" "$1"
  else curl -fL --retry 3 --progress-bar -o "$2" "$1"; fi
}
same() { [ "$(shasum -a 256 "$1" | cut -d' ' -f1)" = "$2" ]; }
version() { /usr/libexec/PlistBuddy -c "Print :CFBundleShortVersionString" "$1/Contents/Info.plist" 2>/dev/null || true; }

main() {
  local arch file sum size data apps app work here free fc= found next
  data="$HOME/Library/Application Support/FreeCAD-Eksen"; next="$data/next"
  apps=${EKSEN_APPS:-/Applications}; [ -w "$apps" ] || apps=$HOME/Applications
  app="$apps/FreeCAD Eksen.app"

  if [ "${1:-}" = remove ]; then
    rm -rf "$app" "$data/FreeCAD.app" "$next"
    [ "${2:-}" != --all ] || rm -rf "$data"
    say "FreeCAD Eksen is gone. Your designs are where you saved them." "FreeCAD Eksen kaldırıldı. Tasarımların kaydettiğin yerde duruyor."
    return
  fi

  [ "$(uname -s)" = Darwin ] || stop "This is the installer for macOS." "Bu, macOS kurucusu."
  arch=$(uname -m); [ "$(sysctl -in sysctl.proc_translated 2>/dev/null || true)" != 1 ] || arch=arm64      # a terminal that runs through Rosetta
  file=FILE_$arch; file=${!file:-}; sum=SUM_$arch; sum=${!sum:-}; size=SIZE_$arch; size=${!size:-}
  [ -n "$sum" ] || stop "FreeCAD $FREECAD is not made for $arch." "FreeCAD $FREECAD $arch için yok."
  mkdir -p "$data" "$apps"; work=$(mktemp -d "$data/install.XXXXXX"); trap 'hdiutil detach -quiet "'"$work"'/disk" 2>/dev/null || true; rm -rf "'"$work"'"' EXIT

  # Eksen itself: from the folder this script lies in, else the newest release
  here=$(cd "$(dirname "${BASH_SOURCE[0]:-/}")" 2>/dev/null && pwd || true)
  if [ -n "$QUIET" ]; then :
  elif [ -f "$here/Eksen/build" ] && [ -f "$here/mac/freecad-eksen" ]; then cp -R "$here" "$work/eksen"
  elif [ -f "$here/mac/freecad-eksen" ] && [ -d "$here/../Eksen" ]; then mkdir "$work/eksen"; "$here/../tools/pack.sh" "$work/eksen"
  else
    say "Getting FreeCAD Eksen …" "FreeCAD Eksen indiriliyor …"
    get "$RELEASE/eksen.tar.gz" "$work/eksen.tar.gz"; get "$RELEASE/SHA256SUMS" "$work/SHA256SUMS"
    same "$work/eksen.tar.gz" "$(awk '$2 == "eksen.tar.gz" {print $1}' "$work/SHA256SUMS")" || stop "The download is damaged. Please try again." "İnen dosya bozuk. Yeniden dener misin?"
    mkdir "$work/eksen"; tar -xzf "$work/eksen.tar.gz" -C "$work/eksen"
  fi

  # FreeCAD, exactly as its makers publish it: the one that is here, else from its own page
  for found in "${EKSEN_FREECAD:-}" "$(cat "$app/Contents/Resources/freecad" 2>/dev/null || true)" "$data/FreeCAD.app" /Applications/FreeCAD.app "$HOME/Applications/FreeCAD.app"; do
    case $(version "$found") in "$FREECAD"|"$FREECAD".*) [ -x "$found/Contents/Resources/bin/python" ] && { fc=$found; break; };; esac
  done
  if [ -z "$fc" ] && [ "$(cat "$next/version" 2>/dev/null)" = "$sum" ] && [ -d "$next/FreeCAD.app" ]; then       # made ready while the program was in use
    fc="$data/FreeCAD.app"
    [ -n "$QUIET" ] || { rm -rf "$fc"; mv "$next/FreeCAD.app" "$fc"; rm -rf "$next"; }
  fi
  if [ -z "$fc" ]; then
    free=$(df -Pk "$data" | awk 'NR == 2 {print int($4 / 1048576)}')
    [ "$free" -ge 5 ] || stop "5 GB of free space is needed, there is $free GB." "5 GB boş yer gerekli, $free GB var."
    [ -n "$QUIET" ] || say "Getting FreeCAD $FREECAD from its own page (about 600 MB) …" "FreeCAD $FREECAD kendi sayfasından indiriliyor (600 MB kadar) …"
    get "$PAGE/$file" "$work/FreeCAD.dmg" "$size"
    same "$work/FreeCAD.dmg" "$sum" || stop "The download is damaged. Please try again." "İnen dosya bozuk. Yeniden dener misin?"
    [ -z "$QUIET" ] && say "Unpacking …" "Açılıyor …" || echo "@unpack"
    mkdir "$work/disk"; hdiutil attach -quiet -nobrowse -readonly -mountpoint "$work/disk" "$work/FreeCAD.dmg"
    ditto "$work/disk/FreeCAD.app" "$work/FreeCAD.app"; hdiutil detach -quiet "$work/disk"
    if [ -n "$QUIET" ]; then rm -rf "$next"; mkdir "$next"; mv "$work/FreeCAD.app" "$next/"; echo "$sum" > "$next/version"
    else fc="$data/FreeCAD.app"; rm -rf "$fc"; mv "$work/FreeCAD.app" "$fc"; fi
  fi
  [ -z "$QUIET" ] || return 0

  mkdir -p "$work/app/Contents/MacOS" "$work/app/Contents/Resources"
  cp "$work/eksen/mac/freecad-eksen" "$work/app/Contents/MacOS/"; chmod +x "$work/app/Contents/MacOS/freecad-eksen"
  sed "s/VERSION/$(cut -d' ' -f1 "$work/eksen/Eksen/build")/" "$work/eksen/mac/Info.plist" > "$work/app/Contents/Info.plist"
  cp "$work/eksen/Eksen/freecad/eksen/brand/eksen.icns" "$work/app/Contents/Resources/"
  mv "$work/eksen/Eksen" "$work/app/Contents/Resources/Eksen"; printf '%s\n' "$fc" > "$work/app/Contents/Resources/freecad"
  for f in LICENSE NOTICE.md; do cp "$work/eksen/$f" "$work/app/Contents/Resources/"; done
  rm -rf "$app"; mv "$work/app" "$app"
  /System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister -f "$app" 2>/dev/null || true
  say "Done. FreeCAD Eksen is in $apps, and Spotlight finds it." "Bitti. FreeCAD Eksen $apps klasöründe, Spotlight da buluyor."
}
main "$@"
