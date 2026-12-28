#!/bin/bash
# Runs the tests in a hidden FreeCAD, JOBS at a time (4).   run.sh [--light] [name …]
cd "$(dirname "$0")/.." || exit 1
[ "$1" = --light ] && { export PROFILE_ARGS=--light; T=-acik; shift; }
export ADDON=1 OUT=${OUT:-${TMPDIR:-/tmp}/eksen-test}; mkdir -p "$OUT"
[ $# = 0 ] && set -- $(ls tests/test_*.py | sed 's/.*test_//;s/\.py//')
printf '%s\n' "$@" | xargs -P ${JOBS:-4} -I{} tools/hidden.sh "{}$T" "tests/test_{}.py" 90 1600x900
r=0
for n in "$@"; do
  l=$OUT/$n$T/log.txt; e=$(tail -1 "$OUT/$n$T/out.txt")
  if grep -q "^RESULT PASSED" "$l" 2>/dev/null && ! grep -q "^FAIL\|^ERROR" "$l"; then echo "PASSED  $n  ($(grep -c '^ok' "$l") checks)"
  else r=1; echo "FAILED  $n  [$e]"; grep -A14 "^FAIL\|^ERROR" "$l" 2>/dev/null | head -30; fi
done
exit $r
