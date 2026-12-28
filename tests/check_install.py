"""The installers must name the same FreeCAD files as install/freecad.json."""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
read = lambda *p: open(os.path.join(ROOT, *p), encoding="utf-8").read()
known = json.loads(read("install", "freecad.json"))
bad = []


def same(what, a, b):
    if a != b:
        bad.append(f"{what}: {a!r} instead of {b!r}")


for script in ("linux", "mac"):
    text = read("install", script + ".sh")
    value = lambda name: (re.search(rf"^{name}=(.*)$", text, re.M) or [None, None])[1]
    same(f"{script}.sh, version of FreeCAD", value("FREECAD"), known["version"])
    for system, (name, total, _) in known["files"].items():
        if system.startswith(script):
            machine = system.split("-", 1)[1]
            same(f"{script}.sh, sum for {machine}", value("SUM_" + machine), total)
            if script == "mac":
                same(f"{script}.sh, file for {machine}", value("FILE_" + machine), name)
version = re.search(r'^__version__ = "(.*)"', read("Eksen", "freecad", "eksen", "__init__.py"), re.M)[1]
print("\n".join(bad) or f"ok: the installers agree, Eksen {version} on FreeCAD {known['version']}")
sys.exit(bool(bad))
