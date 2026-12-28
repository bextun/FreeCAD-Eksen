"""Texts that FreeCAD's Python code also uses as data: a list entry compared by its words. They must stay English.
language_risky.py UI_FOLDER MOD_FOLDER -> tools/language/keep.json"""
import glob
import json
import os
import re
import sys
import xml.etree.ElementTree as ET

ui, mod = sys.argv[1:3]
combos = {}         # object name -> [(context, entry)]
for f in glob.glob(ui + "/*.ui") + glob.glob(mod + "/**/*.ui", recursive=True):
    try:
        r = ET.parse(f).getroot()
    except ET.ParseError:
        continue
    context = r.findtext("class") or ""
    for w in r.iter("widget"):
        if w.get("class") in ("QComboBox", "QListWidget", "QFontComboBox", "Gui::PrefComboBox"):
            for i in w.findall("item"):
                t = i.findtext("property[@name='text']/string")
                if t:
                    combos.setdefault(w.get("name"), []).append((context, t, os.path.basename(f)))
code = {}
for f in glob.glob(mod + "/**/*.py", recursive=True):
    if "Test" not in f:
        code[f] = open(f, encoding="utf-8", errors="replace").read()
used, words = {}, set()
READ = r"(\w+)\s*\.\s*(?:currentText\(|findText\(|itemText\(|setCurrentText\(|currentTextChanged|textActivated|textHighlighted)"
for f, s in code.items():
    for m in re.finditer(READ, s):
        used.setdefault(m[1], set()).add(os.path.relpath(f, mod))
    for m in re.finditer(r"(?:currentText|text|title|tabText|itemText|windowTitle)\([^()]*\)\s*(?:==|!=|in)\s*[\[(]?\s*([\"'])(.+?)\1", s):
        words.add(m[2])
keep = [{"context": c, "source": t, "why": f"{name} in {', '.join(sorted(used[name]))[:120]}"} for name, items in combos.items() if name in used for c, t, _ in items]
keep += [{"context": "", "source": w, "why": "compared in code"} for w in sorted(words)]
os.makedirs("tools/language", exist_ok=True)
json.dump(keep, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "language", "keep.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print(len(combos), "lists,", len(keep), "texts to keep")
loose = sorted(n for n in used if n not in combos)
print("read by name but filled in code:", ", ".join(loose))
