"""Every text of the interface has its English twin in data/en.json. Needs no FreeCAD:  python3 tests/check_texts.py"""
import ast
import glob
import json
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Eksen", "freecad", "eksen")
TURKISH = "ıİşŞğĞüÜöÖçÇ"
NOT_SHOWN = {"FreeCAD Eksen, ", "FreeCAD Eksen could not start:\n", "ıİşŞğĞüÜöÖçÇâÂîÎûÛ"}


def texts():
    out = {}
    for f in sorted(glob.glob(ROOT + "/*.py")):
        t = ast.parse(open(f, encoding="utf-8").read())
        quiet = {id(n.body[0].value) for n in ast.walk(t) if isinstance(n, (ast.Module, ast.FunctionDef, ast.ClassDef)) and n.body and isinstance(n.body[0], ast.Expr)}
        for n in ast.walk(t):
            if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "tr" and n.args and isinstance(n.args[0], ast.Constant):
                out[n.args[0].value] = f
            elif isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in quiet and any(c in n.value for c in TURKISH) and "\\" not in n.value:
                out.setdefault(n.value, f)
    return {k: os.path.basename(v) for k, v in out.items() if k not in NOT_SHOWN}


def commands():
    with open(ROOT + "/data/commands.txt", encoding="utf-8") as f:
        return [line.split("|")[0].strip() for line in f if line.strip() and line[0] != "#"]


if __name__ == "__main__":
    table = json.load(open(ROOT + "/data/en.json", encoding="utf-8"))
    bad = [f"no English: {f}: {t!r}" for t, f in texts().items() if t not in table["texts"]]
    bad += [f"no English: command {c}" for c in commands() if c not in table["commands"]]
    bad += [f"placeholders differ: {t!r}" for t, e in table["texts"].items() if re.findall(r"\{\w*\}", t) != re.findall(r"\{\w*\}", e)]
    print("\n".join(bad) or f"ok: {len(texts())} texts, {len(commands())} commands")
    sys.exit(bool(bad))
