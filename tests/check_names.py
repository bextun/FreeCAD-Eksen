"""Names that are used but come from nowhere, or are given twice: a missing import shows only when its line runs. The same for the names of our icons.
    python3 tests/check_names.py"""
import ast
import builtins
import glob
import json
import os
import symtable
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(ROOT, "freecad", "eksen", "data", "icons.json"), encoding="utf-8") as f:
    ICONS = {name for group in json.load(f).values() for name in group}
WHERE = {"add": 1, "say": 1, "draw_icon": 1, "Button": 1, "icon": 0, "pix": 0, "set_icon": 0}       # the place of the icon in a call
bad = 0


def icons(tree, file):
    n = 0
    for c in (c for c in ast.walk(tree) if isinstance(c, ast.Call)):
        name = c.func.attr if isinstance(c.func, ast.Attribute) else getattr(c.func, "id", "").replace("add", "")
        given = [k.value for k in c.keywords if k.arg == "icon"] + (c.args[WHERE[name]:WHERE[name] + 1] if name in WHERE else [])
        while given:
            x = given.pop()
            if isinstance(x, ast.IfExp):
                given += [x.body, x.orelse]
            elif isinstance(x, ast.BoolOp):
                given += x.values
            elif isinstance(x, ast.Constant) and isinstance(x.value, str) and x.value and x.value not in ICONS:
                n += 1
                print(f"{os.path.relpath(file, ROOT)}:{x.lineno}: no icon has the name {x.value!r}")
    return n


for file in sorted(glob.glob(os.path.join(ROOT, "freecad", "eksen", "*.py")) + glob.glob(os.path.join(ROOT, "tools", "*.py")) + glob.glob(os.path.join(ROOT, "tests", "*.py"))):
    with open(file, encoding="utf-8") as f:
        source = f.read()
    if "import *" in source:
        continue
    top = symtable.symtable(source, file, "exec")
    here = {s.get_name() for s in top.get_symbols() if s.is_assigned() or s.is_imported() or s.is_namespace()} | set(dir(builtins)) | {"__file__", "__name__", "__doc__", "__path__", "__class__"}
    todo, uses = [top], set()
    while todo:
        t = todo.pop()
        todo += t.get_children()
        uses |= {(s.get_name(), t.get_name(), t.get_lineno()) for s in t.get_symbols() if s.is_referenced() and not s.is_parameter() and (s.is_global() or t is top)}
        here |= {s.get_name() for s in t.get_symbols() if s.is_declared_global() and s.is_assigned()}
    for name, where, line in sorted(uses):
        if name not in here:
            bad += 1
            print(f"{os.path.relpath(file, ROOT)}:{line}: {name} in {where}")
    if os.sep + "eksen" + os.sep in file:
        bad += icons(ast.parse(source), file)
    for scope in [n for n in ast.walk(ast.parse(source)) if isinstance(n, (ast.Module, ast.ClassDef))]:      # the second of two would silently replace the first
        seen = {}
        for n in scope.body:
            if isinstance(n, (ast.FunctionDef, ast.ClassDef)):
                if n.name in seen and not n.decorator_list:
                    bad += 1
                    print(f"{os.path.relpath(file, ROOT)}:{n.lineno}: {n.name} is there already, line {seen[n.name]}")
                seen[n.name] = n.lineno
print("ok: every name is known" if not bad else f"{bad} unknown names")
sys.exit(bool(bad))
