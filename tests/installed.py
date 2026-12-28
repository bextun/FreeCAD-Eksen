"""Starts an installed FreeCAD Eksen and looks whether everything is there.   installed.py PROGRAM FOLDER [SECONDS]
PROGRAM is what the menu entry starts. It may end before FreeCAD does; the answer comes through FOLDER/log.txt."""
import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
program, folder, seconds = sys.argv[1], os.path.abspath(sys.argv[2]), int((sys.argv[3:] or [120])[0])
os.makedirs(folder, exist_ok=True)
env = {**os.environ, "OUTDIR": folder, "STARTED": repr(time.time()), "EKSEN_HOME": os.path.join(folder, "home"), "EKSEN_SCRIPT": os.path.join(ROOT, "tests", "start.py"),
       "EKSEN_PATHS": os.pathsep.join(os.path.join(ROOT, p) for p in ("tools", "tests"))}
env.pop("LD_LIBRARY_PATH", None)
log, text = os.path.join(folder, "log.txt"), ""
with open(os.path.join(folder, "out.txt"), "w", encoding="utf-8") as f:
    p = subprocess.Popen([program, os.path.join(ROOT, "tools", "boot.py")], env=env, stdout=f, stderr=f, stdin=subprocess.DEVNULL)
end = time.time() + seconds
while time.time() < end and "\nRESULT" not in text and "\nERROR" not in text:
    time.sleep(.5)
    if os.path.exists(log):
        with open(log, encoding="utf-8", errors="replace") as f:
            text = f.read()
with open(os.path.join(folder, "out.txt"), encoding="utf-8", errors="replace") as f:
    out = f.read()
good = "\nRESULT PASSED" in text
print(text or "no answer", "" if good else out[-3000:], f"exit code of the start program: {p.poll()}", sep="\n")
sys.exit(not good)
