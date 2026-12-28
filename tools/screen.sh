#!/bin/bash
# Runs a command on a hidden screen of its own (Linux with kwin_wayland).   screen.sh SECONDS COMMAND …      SIZE=1600x900
SECS=$1; shift; ROOT=$(cd "$(dirname "$0")/.." && pwd); SIZE=${SIZE:-1600x900}
if [ -z "$ON_SCREEN" ]; then
  export ON_SCREEN=1 HIDDEN_RUN=screen-$$-$RANDOM
  timeout -k 3 $((SECS+8)) dbus-run-session --config-file="$ROOT/tools/bus.conf" -- bash "$0" "$SECS" "$@" </dev/null; R=$?
  for p in $(pgrep -u "$UID"); do      # whatever this run started and did not end (known by its mark)
    [ "$p" != $$ ] && [ "$p" != "$BASHPID" ] && grep -qzx "HIDDEN_RUN=$HIDDEN_RUN" "/proc/$p/environ" 2>/dev/null && kill "$p" 2>/dev/null
  done
  exit $R
fi
S=screen-$$
kwin_wayland --virtual --width "${SIZE%x*}" --height "${SIZE#*x}" --no-lockscreen --socket "$S" >/dev/null 2>&1 & KW=$!
for _ in $(seq 100); do [ -S "$XDG_RUNTIME_DIR/$S" ] && break; sleep 0.05; done
env -u DISPLAY WAYLAND_DISPLAY="$S" FREECAD_QT_QPA_PLATFORM=wayland timeout -k 2 "$SECS" "$@"; R=$?
kill "$KW"; exit $R
