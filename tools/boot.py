"""Started by hidden.sh or tests/run.py inside FreeCAD: finds our helpers, runs the real script and ends at once if it fails."""
import os, sys, traceback
sys.path[:0] = [p for p in os.environ["EKSEN_PATHS"].split(os.pathsep) if p]
try:
    exec(compile(open(os.environ["EKSEN_SCRIPT"], encoding="utf-8").read(), os.environ["EKSEN_SCRIPT"], "exec"), {"__name__": "__probe__"})
except Exception:
    with open(os.environ["OUTDIR"] + "/log.txt", "a", encoding="utf-8") as f:
        f.write("ERROR " + traceback.format_exc())
    os._exit(3)
