"""The Turkish that FreeCAD itself is missing.

language.py missing TS_FOLDER      lists every text without Turkish in FreeCAD's own .ts files -> tools/language/missing.json
language_risky.py                  texts FreeCAD also compares in its code -> tools/language/keep.json; these stay English
language.py build                  tools/language/tr.json -> Eksen/freecad/eksen/translations/Eksen_tr.qm

FreeCAD loads the .qm like the language file of any add-on; its own files stay as they are."""
import glob
import json
import os
import struct
import sys
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.join(ROOT, "tools", "language")
OUT = os.path.join(ROOT, "Eksen", "freecad", "eksen", "translations", "Eksen_tr.qm")


def missing(folder):
    out, seen = [], set()
    for f in sorted(glob.glob(os.path.join(folder, "*_tr.ts"))):
        for c in ET.parse(f).getroot().iter("context"):
            for m in c.iter("message"):
                t = m.find("translation")
                source, comment = m.findtext("source") or "", m.findtext("comment") or ""
                kind = t.get("type") if t is not None else ""
                if kind in ("vanished", "obsolete") or not any(x.isalpha() for x in source):
                    continue
                now = "".join(t.itertext()).strip() if t is not None else ""
                key = (c.findtext("name") or "", source, comment)
                if (not now or kind == "unfinished" or now == source) and key not in seen:
                    seen.add(key)
                    out.append({"module": os.path.basename(f)[:-6], "context": key[0], "source": source, "comment": comment, "same": bool(now) and kind != "unfinished"})
    return out


def _hash(data):
    h = 0
    for b in data:
        h = (h << 4) + b & 0xffffffff
        g = h & 0xf0000000
        if g:
            h ^= g >> 24
        h &= ~g & 0xffffffff
    return h or 1


def compile_qm(entries):
    """entries = [(context, source, comment, translation)]; the format of Qt's lrelease."""
    messages, index = bytearray(), []
    for context, source, comment, text in entries:
        s, c, t = source.encode(), comment.encode(), text.encode("utf-16-be")
        index.append((_hash(s + c), len(messages)))
        messages += b"\x03" + struct.pack(">I", len(t)) + t
        for tag, data in ((8, c), (6, s), (7, context.encode())):
            messages += bytes([tag]) + struct.pack(">I", len(data)) + data
        messages += b"\x01"
    hashes = b"".join(struct.pack(">II", *x) for x in sorted(index))
    out = bytes.fromhex("3cb86418caef9c95cd211cbf60a1bddd")
    for tag, data in ((0x42, hashes), (0x69, bytes(messages))):
        out += bytes([tag]) + struct.pack(">I", len(data)) + data
    return out


def build():
    with open(os.path.join(HERE, "tr.json"), encoding="utf-8") as f:
        rows = json.load(f)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(os.path.join(HERE, "keep.json"), encoding="utf-8") as f:
        keep = {(k["context"], k["source"]) for k in json.load(f)}
    raw = {}        # for a field by its name, "*": words that FreeCAD's code writes there itself
    for r in rows:
        if r["context"] == "*":
            raw.setdefault(r["module"], {})[r["source"]] = r["tr"]
    rows = [r for r in rows if r["context"] != "*" and r.get("tr") and r["tr"] != r["source"] and (r["context"], r["source"]) not in keep and ("", r["source"]) not in keep]
    data = compile_qm([(r["context"], r["source"], r.get("comment", ""), r["tr"]) for r in rows])
    with open(os.path.join(os.path.dirname(OUT), "raw_tr.json"), "w", encoding="utf-8") as f:
        json.dump(dict(sorted(raw.items())), f, ensure_ascii=False, indent=0)
    with open(OUT + ".new", "wb") as f:
        f.write(data)
    os.replace(OUT + ".new", OUT)
    print(len(rows), "texts,", len(data), "bytes")


if __name__ == "__main__":
    if sys.argv[1:2] == ["missing"]:
        rows = missing(sys.argv[2])
        os.makedirs(HERE, exist_ok=True)
        with open(os.path.join(HERE, "missing.json"), "w", encoding="utf-8") as f:
            json.dump(rows, f, ensure_ascii=False, indent=0)
        print(len(rows), "texts,", sum(len(r["source"]) for r in rows), "letters")
    else:
        build()
