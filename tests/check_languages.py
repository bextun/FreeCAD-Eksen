"""Every file in data/languages against data/en.json: no texts that nobody asks for, and all marks where they belong. What is missing is shown in English."""
import glob
import json
import os
import re
import sys

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Eksen", "freecad", "eksen", "data")
read = lambda f: json.load(open(f, encoding="utf-8"))
marks = lambda s: (sorted(re.findall(r"\{[^}]*\}", s)), re.findall(r"<[^>]+>", s), s.count("\n"))
en, bad = read(os.path.join(DATA, "en.json")), []
files = sorted(glob.glob(os.path.join(DATA, "languages", "*.json")))
for f in files:
    lang, t = os.path.basename(f)[:-5], read(f)
    for part in ("texts", "commands"):
        bad += [f"{lang}: nobody asks for {k!r}" for k in t[part] if k not in en[part]]
        if missing := [k for k in en[part] if k not in t[part]]:
            print(f"{lang}: {len(missing)} {part} still in English: {missing[:3]}")
    bad += [f"{lang}: marks of {k!r}: {x!r}" for k, x in t["texts"].items() if k in en["texts"] and (marks(x) != marks(en["texts"][k]) or not x.strip())]
    bad += [f"{lang}: command {k}: {x}" for k, x in t["commands"].items() if k in en["commands"] and (len(x) != 2 or not x[0].strip() or bool(x[1].strip()) != bool(en["commands"][k][1].strip()))]
print("\n".join(bad) or f"ok: {len(files)} languages beside English and Turkish")
sys.exit(bool(bad))
