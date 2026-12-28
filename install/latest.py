"""Writes latest.json and notes.md for a release.   latest.py FOLDER VERSION
The folder holds the finished files; the news come from freecad/eksen/data/news.json."""
import hashlib
import json
import os
import sys

folder, version = sys.argv[1:3]
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(root, "freecad", "eksen", "data", "news.json"), encoding="utf-8") as f:
    news = json.load(f)
with open(os.path.join(root, "install", "freecad.json"), encoding="utf-8") as f:
    freecad = json.load(f)["version"]
if version not in news:
    sys.exit(f"data/news.json says nothing about {version}")
files = {}
for name in ("FreeCAD-Eksen-Setup.exe", "eksen.tar.gz"):
    with open(os.path.join(folder, name), "rb") as f:
        data = f.read()
    files[name] = [hashlib.sha256(data).hexdigest(), len(data)]
own = news[version]
with open(os.path.join(folder, "latest.json"), "w", encoding="utf-8") as f:
    json.dump({"version": version, "freecad": freecad, "date": own["date"], "notes": {k: own[k] for k in ("en", "tr")}, "files": files}, f, ensure_ascii=False, indent=1)
with open(os.path.join(folder, "notes.md"), "w", encoding="utf-8") as f:
    f.write("".join(f"- {x}\n" for x in own["en"]) + f"""
**You have FreeCAD {freecad}:** install Eksen as an add-on, on any system. The [steps are in the README](https://github.com/bextun/FreeCAD-Eksen#install).

**You have no FreeCAD yet:** the installers bring FreeCAD {freecad} along.

| System | Install |
|---|---|
| Windows 10 and 11 | `FreeCAD-Eksen-Setup.exe` below |
| Linux | `curl -fsSL https://bextun.github.io/FreeCAD-Eksen/linux.sh \\| bash` |
| macOS | `curl -fsSL https://bextun.github.io/FreeCAD-Eksen/mac.sh \\| bash` |

If you have Eksen already, it tells you about this version by itself.
""")
