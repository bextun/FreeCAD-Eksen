"""Our drawings under the names of FreeCAD's icons, so that its own menus and panels speak the same language: data/native.json says which, and
freecad/eksen/native holds the finished files. Also the small signs in the title of a panel.   native.py [--check]"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOME = os.path.join(ROOT, "freecad", "eksen")
sys.path.insert(0, HOME)
import presets      # noqa: E402

sys.path.pop(0)


def files():
    """{place: text}"""
    with open(os.path.join(HOME, "data", "native.json"), encoding="utf-8") as f:
        names = json.load(f)
    with open(os.path.join(HOME, "data", "icons.json"), encoding="utf-8") as f:
        tools = json.load(f)["tools"]
    colors = presets.SEMANTIC[True] | {"n": ("#D3DAE4", "#9AA6B6", "#6C7889"), "ln": ("#8792A0",)}     # readable on dark and on white
    out = {}
    for native, ours in names.items():
        body = re.sub(r"\{([a-z]+)(\d?)\}", lambda m: colors[m[1]][int(m[2] or 0)], tools[ours])
        out[os.path.join("native", native + ".svg")] = f'<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 24 24">{body}</svg>\n'
    # FreeCAD's are black. One grey that can be seen on dark and on white.
    for name, d in (("close", "M3 3l6 6M9 3l-6 6"), ("float", "M4.5 4.500V2.500h5v5h-2M2.500 4.500h5v5h-5z"), ("overlay", "M2 2.500h8v7H2zM7 2.500v7")):
        out[os.path.join("style", "overlay", "icons", name + ".svg")] = (
            '<svg xmlns="http://www.w3.org/2000/svg" width="12" height="12" viewBox="0 0 12 12">'
            f'<path d="{d}" fill="none" stroke="#8A9299" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/></svg>\n')
    return out


def main():
    want, bad = files(), []
    there = {os.path.join(d, n) for d in ("native", os.path.join("style", "overlay", "icons")) if os.path.isdir(os.path.join(HOME, d)) for n in os.listdir(os.path.join(HOME, d))}
    for place in sorted(there - set(want)):
        bad.append(f"{place} is not needed any more")
        if "--check" not in sys.argv:
            os.remove(os.path.join(HOME, place))
    for place, text in want.items():
        file = os.path.join(HOME, place)
        now = open(file, encoding="utf-8").read() if place in there else None
        if now != text:
            bad.append(f"{place} is not as data/icons.json has it")
            if "--check" not in sys.argv:
                os.makedirs(os.path.dirname(file), exist_ok=True)
                with open(file, "w", encoding="utf-8", newline="\n") as f:
                    f.write(text)
    if "--check" in sys.argv and bad:
        print("\n".join(bad[:10]), "run tools/native.py", sep="\n")
        sys.exit(1)
    print(f"ok: {len(want)} icons under FreeCAD's names")


if __name__ == "__main__":
    main()
