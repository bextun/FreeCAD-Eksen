#!/bin/bash
# Takes all pictures for the README and the web page, dark and light, with Eksen and with plain FreeCAD.   pictures.sh FOLDER
HERE=$(cd "$(dirname "$0")" && pwd); OUT=$(mkdir -p "$1" && cd "$1" && pwd); export OUT QT_SCALE_FACTOR=2 LC_ALL=en_US.UTF-8
FREECAD=${FC:-$HOME/.local/opt/freecad-26.3/squashfs-root/AppRun}
for look in dark light; do
  ADDON=1 PROFILE_ARGS=--$look "$HERE/hidden.sh" "$look" "$HERE/pictures.py" 60 3200x1800 &
  (   # FreeCAD's own look of that kind, as its start page would set it
    home=$OUT/before-$look/home; rm -rf "$home"; mkdir -p "$home"
    cp "$(dirname "$FREECAD")/usr/share/Gui/PreferencePacks/FreeCAD ${look^}/FreeCAD ${look^}.cfg" "$home/user.cfg"
    CLEAN=0 WHAT=before ADDON=0 "$HERE/hidden.sh" "before-$look" "$HERE/pictures.py" 30 3200x1800 ) &
done
wait
! grep -H "ERROR\|FAIL" "$OUT"/*/log.txt
