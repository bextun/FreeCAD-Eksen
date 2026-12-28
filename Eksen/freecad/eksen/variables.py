"""Measures with names. They live in FreeCAD's variable set; in our fields one writes just the name."""
import re

from . import state
from .core import tr

_word = re.compile(r"(?<![\w.<>#])([A-Za-z_ıİşŞğĞüÜöÖçÇ][\wıİşŞğĞüÜöÖçÇ]*)(?![\w(.])")
UNITS = {"mm", "cm", "m", "km", "um", "nm", "in", "ft", "yd", "mil", "deg", "rad", "gon", "kg", "g", "s", "min", "h", "pi", "e", "N", "Pa"}


def sets(d=None):
    d = d or state.doc()
    return [o for o in d.Objects if o.TypeId == "App::VarSet"] if d else []


def names(d=None):
    """{name: (variable set, property)} of everything one can write in a field."""
    out = {}
    for s in sets(d):
        for p in s.PropertiesList:
            if p in _own(s):
                out.setdefault(p, (s, p))
    return out


def _own(s):
    base = {"ExpressionEngine", "Label", "Label2", "Visibility", "ExposedVarSet", "_ElementMapVersion", "Proxy"}
    return [p for p in s.PropertiesList if p not in base]


def text(s, prop):
    """The value of a variable the way people read it."""
    from .widgets import shown
    v = getattr(s, prop)
    if hasattr(v, "Value"):
        unit = {"Length": " mm", "Angle": "°", "Area": " mm²", "Volume": " mm³"}.get(v.Unit.Type, "")
        return shown(v.Value, 3) + unit
    return shown(v, 3) if isinstance(v, float) else str(v)


def expand(text):
    """genislik/2 → VarSet.genislik/2, and 24,5 → 24.5"""
    known = names()
    text = re.sub(r"(?<=\d),(?=\d)", ".", text.lstrip("= "))

    def one(m):
        n = m[1]
        return f"{known[n][0].Name}.{n}" if n in known else n
    return _word.sub(one, text)


def pretty(expression):
    """The other way round, for showing."""
    for s in sets():
        expression = expression.replace(f"{s.Name}.", "").replace(f"<<{s.Label}>>.", "")
    return expression
