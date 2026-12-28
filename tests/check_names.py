"""Names that are used but come from nowhere, or are given twice: a missing import shows only when its line runs.   python3 tests/check_names.py"""
import ast
import builtins
import glob
import os
import symtable
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bad = 0
for file in sorted(glob.glob(os.path.join(ROOT, "Eksen", "freecad", "eksen", "*.py")) + glob.glob(os.path.join(ROOT, "tools", "*.py")) + glob.glob(os.path.join(ROOT, "tests", "*.py"))):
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
