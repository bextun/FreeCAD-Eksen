"""Names that are used but come from nowhere: a missing import shows only when its line runs.   python3 tests/check_names.py"""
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
print("ok: every name is known" if not bad else f"{bad} unknown names")
sys.exit(bool(bad))
