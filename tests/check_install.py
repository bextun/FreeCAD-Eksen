"""The installers must name the same FreeCAD files as install/freecad.json, and package.xml the same versions as the code."""
import json
import os
import re
import sys
import xml.etree.ElementTree as ET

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
news = json.loads(read("freecad", "eksen", "data", "news.json"))
version = re.search(r'^__version__ = "(.*)"', read("freecad", "eksen", "__init__.py"), re.M)[1]
if version not in news or len(news[version]["en"]) != len(news[version]["tr"]):
    bad.append(f"data/news.json does not tell in both languages what is new in {version}")
package = ET.parse(os.path.join(ROOT, "package.xml")).getroot()
N = "{https://wiki.freecad.org/Package_Metadata}"
numbers = lambda file, name: tuple(int(x) for x in re.search(rf"^{name} = \((.*?)\)", read("freecad", "eksen", file), re.M)[1].split(","))
same("package.xml, version", package.findtext(N + "version"), version)
same("package.xml, date", package.findtext(N + "date"), news.get(version, {}).get("date"))
same("package.xml, freecadmin", package.findtext(N + "freecadmin"), ".".join(map(str, numbers("init_gui.py", "NEEDS"))) + ".0")
same("guest.py, TESTED", ".".join(map(str, numbers("guest.py", "TESTED"))), known["version"])
for icon in package.iter(N + "icon"):
    if not os.path.exists(os.path.join(ROOT, *icon.text.split("/"))):
        bad.append(f"package.xml: there is no {icon.text}")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import setup_words      # noqa: E402
bad += ["words of the Windows setup, " + x for x in setup_words.faults()]
print("\n".join(bad) or f"ok: the installers agree, Eksen {version} on FreeCAD {known['version']}")
sys.exit(bool(bad))
