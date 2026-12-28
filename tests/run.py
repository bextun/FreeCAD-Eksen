"""Runs the tests with any FreeCAD 26.3 on any system, on the screen that is there (tests/run.sh hides them on Linux).
    run.py FREECAD OUTPUT [--light] [--jobs N] [name …]
FREECAD is the folder of FreeCAD (Windows), FreeCAD.app (macOS), or AppRun or the AppImage (Linux)."""
import argparse
import glob
import os
import queue
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def programs(place):
    """How to start FreeCAD and the Python that comes with it."""
    if place.endswith(".app"):
        return [os.path.join(place, "Contents", "MacOS", "FreeCAD")], [os.path.join(place, "Contents", "Resources", "bin", "python")]
    if os.path.isdir(place):
        return [os.path.join(place, "bin", "freecad.exe")], [os.path.join(place, "bin", "python.exe")]
    return [place], [place, "python"]


def run(name, freecad, python, out, light, seconds, screen=None):
    folder = os.path.join(out, name)
    home = os.path.join(folder, "home")
    os.makedirs(folder, exist_ok=True)
    env = {**os.environ, "OUTDIR": folder, "STARTED": repr(time.time()), "FREECAD_USER_HOME": home, "EKSEN_SCRIPT": os.path.join(ROOT, "tests", f"test_{name}.py"),
           "EKSEN_PATHS": os.pathsep.join(os.path.join(ROOT, p) for p in ("tools", "tests"))}
    if screen:
        env["DISPLAY"] = screen
    env.pop("LD_LIBRARY_PATH", None)        # on GitHub's machines it points to another Python, whose parts do not fit FreeCAD's
    with open(os.path.join(folder, "out.txt"), "w", encoding="utf-8") as f:
        subprocess.run([*python, "-I", os.path.join(ROOT, "freecad", "eksen", "profile.py"), home, "--light" if light else "--dark", "--known"], stdout=f, stderr=f, env=env, check=True)
        cfg = os.path.join(home, "user.cfg")        # the tests read Turkish texts
        tree = ET.parse(cfg)
        ET.SubElement(tree.find("./FCParamGroup/*[@Name='BaseApp']/*[@Name='Preferences']/*[@Name='General']"), "FCText", Name="Language").text = "Turkish"
        tree.write(cfg, encoding="UTF-8", xml_declaration=True)
        with open(env["EKSEN_SCRIPT"], encoding="utf-8") as s:
            starts = "12" if "\nTWICE = True" in s.read() else "1"      # a second start with the same settings
        for n in starts:
            try:
                code = subprocess.run([*freecad, os.path.join(ROOT, "tools", "boot.py")], env={**env, "EKSEN_START": n}, stdout=f, stderr=f, stdin=subprocess.DEVNULL, timeout=seconds).returncode
            except subprocess.TimeoutExpired:
                code = "no answer"
            if code:
                break
    try:
        with open(os.path.join(folder, "log.txt"), encoding="utf-8", errors="replace") as f:
            log = f.read()
    except OSError:
        log = ""
    good = "\nRESULT PASSED" in log and "\nFAIL" not in log and "\nERROR" not in log        # there may have been two starts
    lines = [f"{'PASSED' if good else 'FAILED'}  {name}  ({log.count(chr(10) + 'ok ') + log.startswith('ok ')} checks, {time.time() - float(env['STARTED']):.0f} s)" + ("" if good else f"  [{code}]")]
    if not good:
        with open(os.path.join(folder, "out.txt"), encoding="utf-8", errors="replace") as f:
            tail = f.read()[-1500:]
        lines += ["    " + l[:400] for l in log.splitlines() if not l.startswith("ok")][:30] + ["    | " + l[:300] for l in tail.splitlines()]
    return good, "\n".join(lines)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("freecad")
    p.add_argument("out")
    p.add_argument("names", nargs="*")
    p.add_argument("--light", action="store_true")
    p.add_argument("--jobs", type=int, default=2)
    p.add_argument("--seconds", type=int, default=150)
    a = p.parse_args()
    freecad, python = programs(os.path.abspath(a.freecad))
    names = a.names or sorted(os.path.basename(f)[5:-3] for f in glob.glob(os.path.join(ROOT, "tests", "test_*.py")))
    ok = True
    screens = queue.SimpleQueue()       # two programs on one screen take the keyboard from each other
    for s in os.environ.get("EKSEN_SCREENS", "").split() or [None] * a.jobs:
        screens.put(s)

    def one(n):
        s = screens.get()
        try:
            return run(n, freecad, python, os.path.abspath(a.out), a.light, a.seconds, s)
        finally:
            screens.put(s)
    with ThreadPoolExecutor(a.jobs) as pool:
        for good, text in pool.map(one, names):
            print(text, flush=True)
            ok = ok and good
    sys.exit(not ok)


if __name__ == "__main__":
    main()
