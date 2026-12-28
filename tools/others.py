"""The commands of FreeCAD's other workbenches, so that the search finds them before their workbench was opened. Adds what is missing to
freecad/eksen/data/others.json: {command: [Turkish name, Turkish help, English name]}. Two hidden runs of FreeCAD (Linux).
    others.py [FILE]        FILE gets what is new with its English help, for a translator"""
import json
import os
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

LANGUAGES = ("Turkish", "English")


def inside():
    """In FreeCAD: opens every workbench and writes down what its commands are called."""
    import FreeCADGui as Gui
    from freecad.eksen import commands
    for bench in sorted(Gui.listWorkbenches()):
        if bench not in ("NoneWorkbench", "StartWorkbench", "TestWorkbench"):
            Gui.activateWorkbench(bench)
    with open(os.path.join(os.environ["OUTDIR"], "commands.json"), "w", encoding="utf-8") as f:
        json.dump({i: [c.name, c.help.split("\n")[0]] for i in Gui.listCommands() if not i.startswith("Test") for c in (commands.get(i),) if c}, f, ensure_ascii=False)
    os._exit(0)     # nobody needs this profile again


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    addon = os.path.join(root, "freecad", "eksen")
    sys.path.insert(0, addon)
    import profile as settings
    with tempfile.TemporaryDirectory() as out:
        runs = []
        for lang in LANGUAGES:
            home = os.path.join(out, lang, "home")
            os.makedirs(os.path.join(home, "cfg")); os.makedirs(os.path.join(home, "data"))
            settings.make(home, True, True, True)
            doc = ET.parse(os.path.join(home, "user.cfg"))
            settings.put(doc.getroot().find("FCParamGroup"), "BaseApp/Preferences/General", "Language", lang)
            doc.write(os.path.join(home, "user.cfg"), encoding="UTF-8", xml_declaration=True)
            runs.append(subprocess.Popen(["bash", os.path.join(root, "tools", "hidden.sh"), lang, os.path.abspath(__file__), "80", "1200x800"], env={**os.environ, "OUT": out, "CLEAN": "0", "ADDON": "0"}))
        for r in runs:
            r.wait()
        got = []
        for lang in LANGUAGES:
            with open(os.path.join(out, lang, "commands.json"), encoding="utf-8") as f:
                got.append(json.load(f))
    file = os.path.join(addon, "data", "others.json")
    with open(file, encoding="utf-8") as f:
        have = json.load(f)
    with open(os.path.join(addon, "data", "commands.txt"), encoding="utf-8") as f:
        ours = {line.split("|")[0].strip().partition(":")[0] for line in f if line.strip() and line[0] != "#"}
    new = {i: [got[0][i][0], got[0][i][1], got[1][i][0]] for i in got[0] if i in got[1] and i not in have and i not in ours and got[1][i][0]}
    print(len(new), "new:", " ".join(sorted(new)))
    if len(sys.argv) > 1:
        with open(sys.argv[1], "w", encoding="utf-8") as f:
            json.dump({i: {"en": got[1][i], "tr": got[0][i]} for i in new}, f, ensure_ascii=False, indent=0)
    with open(file, "w", encoding="utf-8") as f:
        json.dump(dict(sorted({**have, **new}.items())), f, ensure_ascii=False, separators=(",", ":"))


if __name__ == "__main__":
    main()
elif __name__ == "__probe__":
    from PySide6 import QtCore as _q
    _q.QTimer.singleShot(1500, inside)
