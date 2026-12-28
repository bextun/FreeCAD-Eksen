#!/bin/bash
# FreeCAD Eksen for Linux. Install, or bring up to date:
#   curl -fsSL https://bextun.github.io/FreeCAD-Eksen/linux.sh | bash
# Take out again (your designs and settings stay; add --all to delete the settings as well):
#   curl -fsSL https://bextun.github.io/FreeCAD-Eksen/linux.sh | bash -s -- remove
# The program itself runs it with `prepare` while you work (a new FreeCAD is fetched and unpacked, nothing is changed), and once more when it is closed.
# Everything goes into your home folder. No root, and a FreeCAD you already use stays as it is.
set -euo pipefail

FREECAD=26.3
SUM_x86_64=e2028091b1e4168ce75f62f49e9a6694932f7865911a712efed1368ee96c39b2
SUM_aarch64=6615a77b55c613bb5b9faeff87c37ef74cd6c67458b3c2af619fa1ebdfe8c181
SIZE_x86_64=767343096
SIZE_aarch64=697035272
RELEASE=${EKSEN_RELEASE:-https://github.com/bextun/FreeCAD-Eksen/releases/latest/download}
PAGE=${EKSEN_FREECAD_PAGE:-https://github.com/FreeCAD/FreeCAD/releases/download/$FREECAD}
ID=io.github.bextun.FreeCADEksen

case ${LC_ALL:-${LC_MESSAGES:-${LANG:-}}} in tr*) TR=1;; *) TR=;; esac
QUIET=; [ "${1:-}" != prepare ] || QUIET=1
say() { [ -n "$TR" ] && printf '%s\n' "$2" || printf '%s\n' "$1"; }
stop() { say "$@" >&2; exit 1; }
get() {     # URL FILE [SIZE]      (prepare: the program watches the file grow)
  if [ -n "$QUIET" ]; then
    [ -z "${3:-}" ] || echo "@fetch $3 $2"
    if command -v curl >/dev/null; then curl -fsSL --retry 3 -o "$2" "$1"; else wget -q -O "$2" "$1"; fi
  elif command -v curl >/dev/null; then curl -fL --retry 3 --progress-bar -o "$2" "$1"
  elif command -v wget >/dev/null; then wget -q --show-progress -O "$2" "$1"
  else stop "curl or wget is needed." "curl ya da wget gerekli."; fi
}
same() { [ "$(sha256sum "$1" | cut -d' ' -f1)" = "$2" ]; }

main() {
  local arch sum size data program menu icon bin work here free image= next
  data=${XDG_DATA_HOME:-$HOME/.local/share}; program=$data/FreeCAD-Eksen/program; next=$data/FreeCAD-Eksen/next
  menu=$data/applications/$ID.desktop; icon=$data/icons/hicolor/scalable/apps/$ID; bin=$HOME/.local/bin/freecad-eksen

  if [ "${1:-}" = remove ]; then
    rm -rf "$program" "$next" "$menu" "$icon"*.svg
    [ -L "$bin" ] && rm "$bin"
    [ "${2:-}" = --all ] && rm -rf "$data/FreeCAD-Eksen"
    update-desktop-database "$data/applications" 2>/dev/null || true
    say "FreeCAD Eksen is gone. Your designs are where you saved them." "FreeCAD Eksen kaldırıldı. Tasarımların kaydettiğin yerde duruyor."
    return
  fi

  [ "$(uname -s)" = Linux ] || stop "This is the installer for Linux." "Bu, Linux kurucusu."
  arch=$(uname -m); sum=SUM_$arch; sum=${!sum:-}; size=SIZE_$arch; size=${!size:-}
  [ -n "$sum" ] || stop "FreeCAD $FREECAD is made for x86_64 and aarch64, this computer is $arch." "FreeCAD $FREECAD x86_64 ve aarch64 için var, bu bilgisayar $arch."
  mkdir -p "$program"; work=$(mktemp -d "$data/FreeCAD-Eksen/install.XXXXXX"); trap 'rm -rf "'"$work"'"' EXIT

  # Eksen itself: from the folder this script lies in, else the newest release
  here=$(cd "$(dirname "${BASH_SOURCE[0]:-/}")" 2>/dev/null && pwd || true)
  if [ -n "$QUIET" ]; then :
  elif [ -f "$here/Eksen/build" ] && [ -f "$here/linux/freecad-eksen" ]; then cp -R "$here" "$work/eksen"
  elif [ -f "$here/linux/freecad-eksen" ] && [ -d "$here/../Eksen" ]; then
    mkdir "$work/eksen"; "$here/../tools/pack.sh" "$work/eksen"
  else
    say "Getting FreeCAD Eksen …" "FreeCAD Eksen indiriliyor …"
    get "$RELEASE/eksen.tar.gz" "$work/eksen.tar.gz"; get "$RELEASE/SHA256SUMS" "$work/SHA256SUMS"
    same "$work/eksen.tar.gz" "$(awk '$2 == "eksen.tar.gz" {print $1}' "$work/SHA256SUMS")" || stop "The download is damaged. Please try again." "İnen dosya bozuk. Yeniden dener misin?"
    mkdir "$work/eksen"; tar -xzf "$work/eksen.tar.gz" -C "$work/eksen"
  fi

  # FreeCAD, exactly as its makers publish it
  if [ -n "${EKSEN_FREECAD:-}" ]; then
    [ -n "$QUIET" ] || { rm -rf "$program/freecad"; ln -s "$(dirname "$(readlink -f "$EKSEN_FREECAD")")" "$program/freecad"; }
  elif [ "$(cat "$program/freecad.version" 2>/dev/null)" = "$sum" ] && [ -x "$program/freecad/AppRun" ]; then :
  elif [ -L "$program/freecad" ] && [[ $(FREECAD_USER_HOME=$work "$program/freecad/AppRun" freecadcmd --version 2>/dev/null) == "FreeCAD $FREECAD"[.\ ]* ]]; then :    # someone's own, and the right one
  elif [ "$(cat "$next/version" 2>/dev/null)" = "$sum" ] && [ -x "$next/freecad/AppRun" ]; then       # made ready while the program was in use
    [ -n "$QUIET" ] || { rm -rf "$program/freecad"; mv "$next/freecad" "$program/freecad"; echo "$sum" > "$program/freecad.version"; rm -rf "$next"; }
  else
    free=$(df -Pk "$program" | awk 'NR == 2 {print int($4 / 1048576)}')
    [ "$free" -ge 5 ] || stop "5 GB of free space is needed, there is $free GB." "5 GB boş yer gerekli, $free GB var."
    for f in "$HOME"/{Applications,Downloads,AppImages,.local/bin,bin,Desktop}/*.AppImage "$(command -v xdg-user-dir >/dev/null && xdg-user-dir DOWNLOAD || true)"/*.AppImage; do
      case $f in *[Ff]ree[Cc][Aa][Dd]*) [ -f "$f" ] && same "$f" "$sum" && { image=$f; break; };; esac
    done
    if [ -n "$image" ]; then [ -n "$QUIET" ] || say "FreeCAD $FREECAD is here already: $image" "FreeCAD $FREECAD zaten var: $image"
    else
      [ -n "$QUIET" ] || say "Getting FreeCAD $FREECAD from its own page (about 750 MB) …" "FreeCAD $FREECAD kendi sayfasından indiriliyor (750 MB kadar) …"
      image=$work/FreeCAD.AppImage; get "$PAGE/FreeCAD_$FREECAD-Linux-$arch.AppImage" "$image" "$size"
      same "$image" "$sum" || stop "The download is damaged. Please try again." "İnen dosya bozuk. Yeniden dener misin?"
    fi
    [ -z "$QUIET" ] && say "Unpacking …" "Açılıyor …" || echo "@unpack"
    if [ ! -x "$image" ]; then      # someone's own file stays as it is: a copy is made to run
      [ "$image" = "$work/FreeCAD.AppImage" ] || cp "$image" "$work/FreeCAD.AppImage"
      image=$work/FreeCAD.AppImage; chmod +x "$image"
    fi
    (cd "$work" && "$image" --appimage-extract >/dev/null)
    if [ -n "$QUIET" ]; then rm -rf "$next"; mkdir "$next"; mv "$work/squashfs-root" "$next/freecad"; echo "$sum" > "$next/version"
    else rm -rf "$program/freecad"; mv "$work/squashfs-root" "$program/freecad"; echo "$sum" > "$program/freecad.version"; fi
  fi
  [ -z "$QUIET" ] || return 0

  rm -rf "$program/Eksen"; mv "$work/eksen/Eksen" "$program/Eksen"
  cp "$work/eksen/linux/freecad-eksen" "$work/eksen/LICENSE" "$work/eksen/NOTICE.md" "$program/"; chmod +x "$program/freecad-eksen"
  mkdir -p "$(dirname "$menu")" "$(dirname "$icon")" "$(dirname "$bin")"
  # The desktop remembers a picture by its name: a new logo gets a new one, or the old logo would stay in sight until the next login.
  rm -f "$icon"*.svg; icon=$icon-$(cksum < "$program/Eksen/freecad/eksen/brand/eksen.svg" | cut -d' ' -f1)
  cp "$program/Eksen/freecad/eksen/brand/eksen.svg" "$icon.svg"
  [ ! -e "$bin" ] || [ -L "$bin" ] && ln -sfn "$program/freecad-eksen" "$bin"
  cat > "$menu" <<END
[Desktop Entry]
Type=Application
Name=FreeCAD Eksen
GenericName=3D design
GenericName[tr]=3B tasarım
Comment=FreeCAD with a clear, modern interface
Comment[tr]=Sade ve modern arayüzlü FreeCAD
Exec="$program/freecad-eksen" %F
Icon=${icon##*/}
Terminal=false
StartupNotify=true
StartupWMClass=$ID
Categories=Graphics;Engineering;
Keywords=cad;freecad;eksen;3d;design;tasarım;çizim;
MimeType=application/x-extension-fcstd;model/step;model/iges;model/stl;
END
  update-desktop-database "$data/applications" 2>/dev/null || true
  touch "$data/icons/hicolor"; gtk-update-icon-cache -q "$data/icons/hicolor" 2>/dev/null || true
  dbus-send --session --type=signal /KIconLoader org.kde.KIconLoader.iconChanged int32:0 2>/dev/null || true
  say "Done. FreeCAD Eksen is in your menu now." "Bitti. FreeCAD Eksen artık menünde."
}
main "$@"
