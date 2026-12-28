#!/bin/bash
# Runs FreeCAD on a hidden screen with its own profile. Nothing appears on the real screen.
#   hidden.sh NAME SCRIPT.py [SECONDS] [WIDTHxHEIGHT]
# Environment: ADDON=1 loads Eksen, CLEAN=0 keeps the profile of the last run, X11=1 goes through Xwayland, FC=other binary, OUT=output root.
# A script that says TWICE = True is started a second time with the same profile, as soon as the first FreeCAD has ended (EKSEN_START=1, 2).
NAME=$1; SCRIPT=$(realpath "$2"); SECS=${3:-45}; SIZE=${4:-1440x900}
ROOT=$(cd "$(dirname "$0")/.." && pwd)
OUT=${OUT:-${TMPDIR:-/tmp}/eksen-hidden}; C=$OUT/$NAME; mkdir -p "$C"
FC=${FC:-$HOME/.local/opt/freecad-26.3/squashfs-root/AppRun}
if [ -z "$INSIDE" ]; then
  [ "${CLEAN:-1}" = 1 ] && rm -rf "$C/home"; mkdir -p "$C/home/cfg" "$C/home/data"
  rm -f "$C"/*.png "$C/log.txt"
  if [ "${ADDON:-0}" = 1 ]; then python3 -I "$ROOT/Eksen/freecad/eksen/profile.py" "$C/home" ${PROFILE_ARGS:---dark} ${LINK---link} ${KNOWN---known} || exit 1; fi
  export INSIDE=1 HIDDEN_RUN=$NAME-$$-$RANDOM
  timeout -k 3 $((SECS+12)) dbus-run-session --config-file="$ROOT/tools/bus.conf" -- bash "$0" "$NAME" "$SCRIPT" "$SECS" "$SIZE" >"$C/outer.txt" 2>&1 </dev/null; R=$?
  for p in $(pgrep -u "$UID"); do      # whatever this run started and did not end (known by its mark)
    [ "$p" != $$ ] && [ "$p" != "$BASHPID" ] && grep -qzx "HIDDEN_RUN=$HIDDEN_RUN" "/proc/$p/environ" 2>/dev/null && kill "$p" 2>/dev/null
  done
  exit $R
fi
S=fc-$NAME-$$
export OUTDIR=$C FREECAD_USER_HOME=$C/home
export EKSEN_PATHS="$ROOT/tools:$ROOT/tests" EKSEN_SCRIPT="$SCRIPT" C SECS FC FCARG ROOT
if [ -n "${X11:-}" ]; then       # as most people start it: through Xwayland. kwin tells its own child the number of that display
  export REAL=${DISPLAY:-none}; unset DISPLAY
  cat > "$C/inner.sh" <<'END'
[ -n "${DISPLAY:-}" ] && [ "$DISPLAY" != "$REAL" ] || { echo "no display of its own"; exit 9; }
export STARTED=$(date +%s.%N)
XDG_CONFIG_HOME=$C/home/cfg XDG_DATA_HOME=$C/home/data FREECAD_QT_QPA_PLATFORM=xcb timeout -k 2 "$SECS" "$FC" $FCARG "$ROOT/tools/boot.py" >"$C/out.txt" 2>&1
echo "exit $?" >>"$C/out.txt"
END
  exec kwin_wayland --virtual --xwayland --width "${SIZE%x*}" --height "${SIZE#*x}" --no-lockscreen --socket "$S" --exit-with-session "bash $C/inner.sh"
fi
kwin_wayland --virtual --width "${SIZE%x*}" --height "${SIZE#*x}" --no-lockscreen --socket "$S" & KW=$!
for _ in $(seq 100); do [ -S "$XDG_RUNTIME_DIR/$S" ] && break; sleep 0.05; done
: >"$C/out.txt"
for EKSEN_START in 1 $(grep -q "^TWICE = True" "$SCRIPT" && echo 2); do
  export EKSEN_START STARTED=$(date +%s.%N)
  env -u DISPLAY WAYLAND_DISPLAY="$S" XDG_CONFIG_HOME=$C/home/cfg XDG_DATA_HOME=$C/home/data FREECAD_QT_QPA_PLATFORM=wayland timeout -k 2 "$SECS" "$FC" $FCARG "$ROOT/tools/boot.py" >>"$C/out.txt" 2>&1
  R=$?; echo "exit $R" >>"$C/out.txt"; [ $R = 0 ] || break
done
kill "$KW"
