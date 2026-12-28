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
    for system, (name, total, size) in known["files"].items():
        if system.startswith(script):
            machine = system.split("-", 1)[1]
            same(f"{script}.sh, sum for {machine}", value("SUM_" + machine), total)
            same(f"{script}.sh, size for {machine}", value("SIZE_" + machine), str(size))
            if script == "mac":
                same(f"{script}.sh, file for {machine}", value("FILE_" + machine), name)
news = json.loads(read("Eksen", "freecad", "eksen", "data", "news.json"))
version = re.search(r'^__version__ = "(.*)"', read("Eksen", "freecad", "eksen", "__init__.py"), re.M)[1]
if version not in news or len(news[version]["en"]) != len(news[version]["tr"]):
    bad.append(f"data/news.json does not tell in both languages what is new in {version}")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import setup_words      # noqa: E402
bad += ["words of the Windows setup, " + x for x in setup_words.faults()]
print("\n".join(bad) or f"ok: the installers agree, Eksen {version} on FreeCAD {known['version']}")
sys.exit(bool(bad))
