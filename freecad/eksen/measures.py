"""The unit that lengths are read and written in. Inside, FreeCAD and we count in millimetres, whatever is shown."""
import FreeCAD as App
from PySide6 import QtCore


class Unit:
    """name, millimetres in it, digits after the comma compared with mm, and what one step of an arrow key is worth."""

    def __init__(self, name, mm, more, step):
        self.name, self.mm, self.more, self.step = name, mm, more, step


MM, CM, M = Unit("mm", 1.0, 0, 1.0), Unit("cm", 10.0, 1, .1), Unit("m", 1000.0, 3, .01)
IN, FT = Unit("in", 25.4, 2, .05), Unit("ft", 304.8, 2, .05)
# FreeCAD's unit systems by their number
SYSTEMS = (MM, MM, IN, IN, CM, IN, MM, FT, MM, M)
# The ones worth a line of their own in the settings: (number, name)
COMMON = ((0, "Milimetre"), (4, "Santimetre"), (9, "Metre"), (3, "İnç"), (2, "İnç, kesirli"), (6, "Milimetre, CNC için mm/dk"))
# Round numbers in inches for the round numbers in millimetres a new step begins with
NICE = {.5: .02, 1: .04, 2: .08, 3: .125, 5: .2, 6: .25, 10: .5, 20: .75, 25: 1, 50: 2, 100: 4}


def now():
    n = App.Units.getSchema()
    return SYSTEMS[n] if 0 <= n < len(SYSTEMS) else MM


def choose(number):
    """For everything new, and for the design that is open: FreeCAD keeps the unit in each file."""
    p = App.ParamGet("User parameter:BaseApp/Preferences/Units")
    p.SetInt("UserSchema", number)
    p.SetInt("Decimals", {"mm": 2, "cm": 2}.get(SYSTEMS[number].name, 3))
    App.Units.setSchema(number)
    d = App.ActiveDocument
    if d is not None:
        d.UnitSystem = number


def number(value, digits=2):
    """24.0 → 24, 9.50 → 9,5 (decimal sign of the language)."""
    s = f"{value:.{digits}f}"
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    if s in ("-0", ""):
        s = "0"
    return s.replace(".", QtCore.QLocale().decimalPoint())


def length(mm, digits=2, unit=True):
    u = now()
    return number(mm / u.mm, digits + u.more) + (f" {u.name}" if unit else "")


def area(mm2, digits=1):
    u = now()
    return f"{number(mm2 / u.mm ** 2, digits + u.more)} {u.name}²"


def volume(mm3):
    """In the unit people read it in: cm³ for what one can hold."""
    u = now()
    if u is MM:
        return f"{number(mm3 / 1000, 1)} cm³" if abs(mm3) >= 1000 else f"{number(mm3, 1)} mm³"
    return f"{number(mm3 / u.mm ** 3, 1 + u.more)} {u.name}³"


def rounded(mm):
    """A new step begins with a round number in the unit that is shown: 0.5 in, not 0.3937 in."""
    u = now()
    if u not in (IN, FT):
        return mm
    n = NICE.get(round(abs(mm), 6))
    return mm if n is None else n * 25.4 * (1 if mm >= 0 else -1)
