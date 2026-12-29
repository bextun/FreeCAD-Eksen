"""Mouse and keys the way people know them from the program they come from. One choice changes all of it together: which button
turns and moves the view, what the left button does on empty space, the direction of the wheel, and the keys.

Mouse: M, L, R are the buttons, held keys stand before them ("Shift+M"), two buttons together are "M+L"; gestures.py has all the rest.
Keys:  KEY=command; a key without a command takes one away that would be there otherwise."""
import copy
import functools
import json
import os
import sys

import FreeCADGui as Gui
from PySide6 import QtCore, QtGui
from PySide6.QtCore import Qt

from . import commands, gestures, guest
from .core import guard, params, path, pref, set_pref
from .events import bus
from .gestures import DRAG, HELD

B, M, K = Qt.MouseButton, Qt.KeyboardModifier, Qt.Key
ALWAYS = "S=search Ctrl+K=search F6=Std_ViewFitAll F11=y.fullscreen Ctrl+Z=Std_Undo Ctrl+Y=Std_Redo Left=turn:-15:0 Right=turn:15:0 Up=turn:0:-15 Down=turn:0:15"
SOLID = "E=y.extrude H=PartDesign_Hole F=PartDesign_Fillet C=PartDesign_Chamfer M=y.move K=y.sketch I=Std_Measure V=y.visible A=Std_SetAppearance"
DRAW = ("L=y.line R=Sketcher_CreateRectangle C=Sketcher_CreateCircle A=Sketcher_Create3PointArc D=Sketcher_Dimension T=Sketcher_Trimming O=Sketcher_Offset "
        "M=Sketcher_Translate P=Sketcher_Projection X=Sketcher_ToggleConstruction I=Std_Measure")


BAR = "O=y.orbit P=y.pan W=y.look G=y.grid"     # the buttons under the model, where the program leaves these letters free


class Layout:
    def __init__(self, id, name, text, mouse, left="box", both="", solid=SOLID, sketch=DRAW, forward="in", native="Gui::RevitNavigationStyle"):
        self.id, self.name, self.text, self.mouse, self.left, self.forward, self.native = id, name, text, mouse, left, forward, native
        self.base = id      # whose keys these are
        self.solid, self.sketch = (self._keys(f"{ALWAYS} {both} {t}") for t in (solid, sketch))
        for table, shift in ((self.solid, "Shift+" if id == "freecad" else ""), (self.sketch, "Shift+")):
            for key, command in self._keys(BAR).items():
                if command not in table.values():
                    table.setdefault(shift + key, command)

    @staticmethod
    def _keys(text):
        found = {}
        for pair in text.split():
            key, _, id = pair.rpartition("=")
            found.pop(key, None)
            if id:
                found[key] = id
        return found


# The keys are the default keys of these programs (their own help pages, December 2026). Where a program has none for a tool, ours stay.
LAYOUTS = {x.id: x for x in (
    Layout("easy", "İlk kez 3B", "Boşluğu sol tuşla tutup sürükle, model döner.", {"M": "pan", "Shift+M": "orbit"}, left="orbit"),
    Layout("fusion", "Fusion", "Orta tuş kaydırır, Shift ile döndürür.", {"M": "pan", "Shift+M": "orbit"},
           both="V=y.visible Ctrl+B=Std_Refresh",
           solid=f"{SOLID} Q=y.extrude J=Assembly_CreateJointRevolute L=y.line R=Sketcher_CreateRectangle C=Sketcher_CreateCircle D=Sketcher_Dimension",
           sketch=f"{DRAW} E=y.extrude"),
    Layout("solidworks", "SolidWorks", "Orta tuş döndürür, Ctrl ile kaydırır.", {"M": "orbit", "Ctrl+M": "pan", "Shift+M": "zoom", "Alt+M": "roll"}, forward="out",
           both="F=Std_ViewFitAll Z=zoom:1.25 Shift+Z=zoom:.8 Space=y.views Ctrl+1=Std_ViewFront Ctrl+2=Std_ViewRear Ctrl+3=Std_ViewLeft Ctrl+4=Std_ViewRight Ctrl+5=Std_ViewTop "
                "Ctrl+6=Std_ViewBottom Ctrl+7=y.home Ctrl+8=Std_AlignToSelection Ctrl+B=Std_Refresh Enter=y.repeat W=search Tab=y.visible",
           solid="E=y.extrude H=PartDesign_Hole C=PartDesign_Chamfer M=y.move K=y.sketch I=Std_Measure A=Std_SetAppearance L=y.line", native="Gui::SolidWorksNavigationStyle"),
    Layout("inventor", "Inventor", "Orta tuş kaydırır, Shift ile döndürür.", {"M": "pan", "Shift+M": "orbit"}, forward="out",
           both="F2=y.pan F4=y.orbit F6=y.home Home=Std_ViewFitAll F7=y.section S=",
           solid="S=y.sketch E=y.extrude R=y.revolve H=PartDesign_Hole F=PartDesign_Fillet C=PartDesign_Chamfer M=Std_Measure L=y.line V=y.visible",
           sketch="S=y.finish L=y.line D=Sketcher_Dimension X=Sketcher_Trimming C=Sketcher_CreateCircle R=Sketcher_CreateRectangle A=Sketcher_Create3PointArc O=Sketcher_Offset "
                  "P=Sketcher_Projection M=Std_Measure E=y.extrude"),
    Layout("onshape", "Onshape", "Sağ tuş döndürür, orta tuş kaydırır.", {"R": "orbit", "M": "pan", "Ctrl+R": "pan"},
           both="F=Std_ViewFitAll Z=zoom:1.25 Shift+Z=zoom:.8 Shift+1=Std_ViewFront Shift+2=Std_ViewRear Shift+3=Std_ViewLeft Shift+4=Std_ViewRight Shift+5=Std_ViewTop "
                "Shift+6=Std_ViewBottom Shift+7=y.home N=Std_AlignToSelection Shift+X=y.section [=Std_Measure Y=y.visible P=y.origin Shift+H=y.sketches Alt+C=search "
                "Shift+E=y.extrude Shift+W=y.revolve",
           solid="Shift+S=y.sketch Shift+F=PartDesign_Fillet H=PartDesign_Hole M=y.move",
           sketch="L=y.line G=Sketcher_CreateRectangle R=Sketcher_CreateRectangle_Center C=Sketcher_CreateCircle A=Sketcher_Create3PointArc D=Sketcher_Dimension M=Sketcher_Trimming "
                  "O=Sketcher_Offset U=Sketcher_Projection Q=Sketcher_ToggleConstruction X=Sketcher_Extend Shift+F=Sketcher_CreateFillet E=Sketcher_ConstrainEqual "
                  "H=Sketcher_ConstrainHorizontal V=Sketcher_ConstrainVertical T=Sketcher_ConstrainTangent I=Sketcher_ConstrainCoincidentUnified B=Sketcher_ConstrainParallel "
                  "Shift+L=Sketcher_ConstrainPerpendicular Shift+Q=Sketcher_ConstrainSymmetric Shift+S=Sketcher_CreatePoint Shift+J=Sketcher_ConstrainBlock",
           native="Gui::TinkerCADNavigationStyle"),
    Layout("blender", "Blender", "Orta tuş döndürür, Shift ile kaydırır.", {"M": "orbit", "Shift+M": "pan", "Ctrl+M": "zoom", "Alt+M": "step"},
           both="Home=Std_ViewFitAll Num+.=Std_ViewFitSelection Num+1=Std_ViewFront Num+3=Std_ViewRight Num+7=Std_ViewTop Ctrl+Num+1=Std_ViewRear Ctrl+Num+3=Std_ViewLeft "
                "Ctrl+Num+7=Std_ViewBottom Num+0=y.home Num+5=y.projection Z=y.look F3=search H=y.visible X=Std_Delete Tab=y.edit A=Std_SelectAll",
           solid="E=y.extrude G=y.move R=y.turn Ctrl+B=PartDesign_Fillet Ctrl+M=PartDesign_Mirrored Shift+A=y.shapes K=y.sketch I=Std_Measure",
           sketch="E=y.extrude L=y.line R=Sketcher_CreateRectangle C=Sketcher_CreateCircle D=Sketcher_Dimension T=Sketcher_Trimming O=Sketcher_Offset G=Sketcher_Translate P=Sketcher_Projection "
                  "I=Std_Measure", native="Gui::BlenderNavigationStyle"),
    Layout("sketchup", "SketchUp", "Orta tuş döndürür, Shift ile kaydırır.", {"M": "orbit", "Shift+M": "pan"},
           both="Shift+Z=Std_ViewFitAll O=y.orbit H=y.pan T=Std_Measure E=Std_Delete B=Std_SetAppearance P=y.extrude L=y.line R=Sketcher_CreateRectangle C=Sketcher_CreateCircle "
                "A=Sketcher_Create3PointArc",
           solid="M=y.move Q=y.turn K=y.sketch V=y.visible F=PartDesign_Fillet", sketch="S=Sketcher_Scale M=Sketcher_Translate Q=Sketcher_Rotate F=Sketcher_Offset D=Sketcher_Dimension X=Sketcher_ToggleConstruction",
           native="Gui::BlenderNavigationStyle"),
    Layout("tinkercad", "Tinkercad", "Sağ tuş döndürür, orta tuş kaydırır.", {"R": "orbit", "M": "pan", "Shift+R": "pan", "Ctrl+L": "orbit"},
           both="F=Std_ViewFitAll R=Std_Measure",
           solid="D=y.laydown W=PartDesign_Plane M=PartDesign_Mirrored A=y.shapes E=y.extrude H=PartDesign_Hole K=y.sketch V=y.visible Ctrl+D=PartDesign_Clone",
           sketch=f"{DRAW} R=Sketcher_CreateRectangle", native="Gui::TinkerCADNavigationStyle"),
    Layout("slicer", "Bambu, PrusaSlicer", "Boşlukta sol tuş döndürür, sağ tuş kaydırır.", {"R": "pan", "M": "pan"}, left="orbit",
           both="0=y.home", solid=f"{SOLID} Shift+A=y.shapes", native="Gui::GestureNavigationStyle"),
    Layout("freecad", "FreeCAD", "Fare ve tuşlar FreeCAD'deki gibi.", {}, both="F6= Alt+F11=y.fullscreen Space=y.visible Ctrl+D=Std_SetAppearance F5=Std_Refresh Home=y.home Left= Right= Up= Down=",
           solid="E=y.extrude H=PartDesign_Hole F=PartDesign_Fillet C=PartDesign_Chamfer M=y.move K=y.sketch I=Std_Measure", sketch="S= Space=", native="Gui::CADNavigationStyle"),
)}
# FreeCAD's own mouse styles, by the names of its settings: (mouse, left button on empty space). Measured in FreeCAD 26.3 itself, movement by movement.
FREECAD = {
    "CAD": ({"M": "pan", "M+L": "orbit", "M+R": "orbit", "Shift+R": "orbit", "Ctrl+R": "pan"}, "box"), "Blender": ({"M": "orbit", "Shift+M": "pan"}, "box"),
    "Gesture": ({"R": "pan", "M": "pan", "L+R": "roll"}, "orbit"), "MayaGesture": ({"M": "pan", "Alt+L": "orbit", "Alt+R": "zoom"}, "box"),
    "OpenCascade": ({"M": "pan", "Ctrl+R": "orbit", "Ctrl+L": "zoom"}, "box"), "Inventor": ({"M": "pan", "M+L": "zoom"}, "orbit"),
    "OpenSCAD": ({"R": "pan", "M": "zoom", "Shift+R": "zoom"}, "orbit"), "Revit": ({"M": "pan", "Shift+M": "orbit", "M+L": "orbit"}, "box"),
    "SiemensNX": ({"M": "orbit", "M+R": "pan", "Shift+M": "pan", "M+L": "zoom"}, "box"), "SolidWorks": ({"M": "orbit", "Ctrl+M": "pan", "Shift+M": "zoom"}, "box"),
    "TinkerCAD": ({"R": "orbit", "M": "pan"}, "box"), "Touchpad": ({"Shift": "pan", "Alt": "orbit", "Ctrl+Shift": "zoom"}, "box"),
}
# What they do besides. It works as well, but a list of it all would help nobody.
ALSO = {style: dict(pair.rsplit("=", 1) for pair in text.split()) for style, text in {
    "CAD": "Alt+M=pan Ctrl+Shift+R=zoom", "Blender": "Ctrl+M=zoom Alt+M=orbit Ctrl+Shift+R=zoom",
    "Gesture": "Shift+M=pan Ctrl+M=pan Alt+M=pan Ctrl+Shift+M=pan Shift+R=pan Ctrl+R=pan Alt+R=pan Ctrl+Shift+R=pan Ctrl+L=orbit M+L=pan M+R=pan",
    "MayaGesture": "Shift+M=pan Ctrl+M=pan Alt+M=pan Ctrl+Shift+M=pan M+L=pan M+R=pan", "OpenCascade": "Ctrl+M=pan Alt+M=pan M+L=pan M+R=orbit",
    "Inventor": "Ctrl+M=zoom Alt+M=pan Alt+L=orbit Ctrl+Shift=pan Ctrl+Shift+R=zoom M+R=pan", "OpenSCAD": "Shift+M=zoom Alt+M=zoom Alt+R=pan Alt+L=orbit M+L=zoom M+R=orbit L+R=orbit",
    "Revit": "Ctrl+M=zoom Alt+M=pan Ctrl+Shift+R=zoom M+R=orbit", "SiemensNX": "Ctrl+M=orbit Alt+M=orbit Ctrl+Shift+M=pan", "SolidWorks": "Alt+M=orbit M+L=orbit M+R=orbit",
    "TinkerCAD": "Alt+M=pan Alt+R=orbit M+L=pan M+R=pan", "Touchpad": "Shift+M=pan Alt+M=orbit Ctrl+Shift+M=zoom"}.items()}
with open(path("data", "freecad_keys.json"), encoding="utf-8") as _f:
    NATIVE = json.load(_f)      # the keys FreeCAD gives to its commands
_ASSEMBLY = {k for id, k in NATIVE.items() if id.startswith("Assembly_")}


OWN = "own"      # a mouse one has put together oneself


def current():
    id = pref("Layout", "fusion")
    return _own() if id == OWN else LAYOUTS.get(id) or LAYOUTS["fusion"]


def _own():
    """What every button does was chosen one by one. The keys stay those of the program one began with."""
    x = copy.copy(LAYOUTS.get(pref("OwnBase", "")) or LAYOUTS["fusion"])
    x.id, x.name = OWN, "Kendi ayarım"
    return x


@functools.lru_cache(8)
def _read(text):
    """{way: what} as it was written down; empty if nothing in it can be used."""
    try:
        return {k: v for k, v in json.loads(text).items() if gestures.fits(k, v, commands.BY_ID)}
    except (ValueError, AttributeError):
        return {}


def style():
    """The name of FreeCAD's mouse style, for those who keep FreeCAD's mouse."""
    n = params("View").GetString("NavigationStyle", "Gui::CADNavigationStyle").removeprefix("Gui::").removesuffix("NavigationStyle")
    return n if n in FREECAD else "CAD"


def plain(layout, freecad=None):
    """What the buttons do in this program, without any change of one's own."""
    x = LAYOUTS[layout.base]
    table, left = FREECAD[freecad or style()] if x.id == "freecad" else (x.mouse, x.left)
    return {"R": "ring", **table, "L": left}


def _where(id=None):
    """(group, name) of the setting that keeps what was changed: every program has its own, and each mouse style of FreeCAD, too."""
    id = id or current().id
    return ("Mod/Eksen", "OwnMouse") if id == OWN else ("Mod/Eksen/Mice", f"freecad.{style()}" if id == "freecad" else id)


def changed(id=None):
    """Does the mouse do something here that was chosen by oneself?"""
    group, name = _where(id)
    return bool(_read(params(group).GetString(name)))


def mouse(layout=None, freecad=None):
    """What the buttons do: {"M": "pan", …}; "L" is the left button on empty space, "R" always there. Without a layout: what counts now."""
    if layout is not None:
        return plain(layout, freecad)
    x = current()
    group, name = _where(x.id)
    table, first = _read(params(group).GetString(name)), plain(x)
    return {"R": "ring", "L": first["L"], **table} if table else first


# ---------------------------------------------------------------- choosing
def choose(id, freecad=None):
    """Mouse, wheel and keys of another program."""
    if id == OWN:
        if not pref("OwnMouse", ""):        # begins with what one has
            table, base = mouse(), current().base
            set_pref("OwnMouse", json.dumps(table))
            set_pref("OwnBase", base)
        set_pref("Layout", OWN)
        _write(_own().native)
        apply()
        return
    x, was, view = LAYOUTS[id], current().id, params("View")
    near = view.GetBool("InvertZoom", True)
    if was == "freecad" and id != was:      # one may only be looking around; whoever comes back finds the mouse as it was in FreeCAD
        set_pref("FreecadMouse", f"{style()} {int(near)}")
    if id != "freecad":
        near = x.forward == "in"
    elif id != was:
        kept, _, forward = pref("FreecadMouse", "").partition(" ")
        freecad, near = freecad or (kept if kept in FREECAD else "CAD"), forward != "0"
    else:
        freecad = freecad or style()
    set_pref("Layout", id)
    params().RemString("Orbit")     # how the view turns belongs to the program, too
    _write(f"Gui::{freecad}NavigationStyle" if freecad else x.native)
    view.SetBool("InvertZoom", near)
    apply()


def follow(style):
    """The settings came from a file: they stand in their places already, now they count. `style` is FreeCAD's own, for those who use its mouse."""
    x = current()
    _write(style if x.id == "freecad" and style else x.native)
    _older()
    apply()


def _keep(table):
    """This is what the mouse does from now on, in the program that is chosen."""
    x = current()
    group, name = _where(x.id)
    if x.id != OWN and table == plain(x):
        params(group).RemString(name)
    else:
        params(group).SetString(name, json.dumps(table))
    apply()


def change(way, what, instead_of=None):
    """One thing of the mouse is to be different ("none": nothing at all), all the rest stays. `instead_of`: the button that did it until now."""
    table = {}
    for k, v in mouse().items():
        if k == instead_of and k != way and k not in ("L", "R"):      # the new one takes its place in the list
            table[way] = what
        elif k not in table:
            table[k] = v
    _keep({**table, way: what})


def remove(way):
    """This shall do nothing any more. The left and the right button always do something."""
    if way not in ("L", "R"):
        _keep({k: v for k, v in mouse().items() if k != way})


def begin_again():
    """The mouse is again that of the program."""
    _keep(plain(current()))


def kept():
    """What was changed here, to be brought back after a step too many."""
    group, name = _where()
    return group, name, params(group).GetString(name)


def bring_back(was):
    group, name, text = was
    if text:
        params(group).SetString(name, text)
    else:
        params(group).RemString(name)
    apply()


def forget():
    """All changes of the mouse, in every program."""
    p = params("Mod/Eksen/Mice")
    for name in p.GetStrings():
        p.RemString(name)


def set_left(what):
    """What the left button does on empty space: "box", "orbit" or "pan"."""
    change("L", what)


def _older():
    """Before there were changes for each program, the left button had a setting of its own."""
    what = pref("LeftDrag", "")
    if what:
        params().RemString("LeftDrag")
        if gestures.fits("L", what, commands.BY_ID):
            change("L", what)


_writing, _known = [False], [None]


def _write(style):
    _writing[0] = True
    try:
        params("View").SetString("NavigationStyle", style)     # drawings follow it; the 3D view has our own hands
    finally:
        _writing[0] = False
        _known[0] = style


class _Watch:
    """Someone chose a mouse style in FreeCAD's own settings: then that one counts."""

    @guard
    def onChange(self, group, name):
        if name == "NavigationStyle" and not _writing[0] and group.GetString(name) != _known[0]:      # FreeCAD's settings window writes everything, changed or not
            _known[0] = group.GetString(name)
            set_pref("Layout", "freecad")
            QtCore.QTimer.singleShot(0, guard(apply))


_watch, _group = _Watch(), []     # FreeCAD forgets who listens as soon as the group it was told through is gone


def start():
    _group[:] = [params("View")]
    _known[0] = _group[0].GetString("NavigationStyle")
    _group[0].Attach(_watch)
    guest.closing.append(stop)
    _older()
    apply()


def stop():
    if _group:
        _group.pop().Detach(_watch)


# ---------------------------------------------------------------- keys
_tables = ({}, {})
FILE_KEYS = {}      # what data/commands.txt says: keys that are the same everywhere


def in_sketch(id):
    return id.startswith("Sketcher_") or id in ("y.line", "y.finish")


def own_keys():
    """{command: key} the user has chosen; "" means none."""
    g = params("Mod/Eksen/Keys")
    return {id: g.GetString(id) for id in g.GetStrings()}


def set_key(id, key):
    """Gives a command a key of its own; the command that had it loses it. key=None: back to what the layout says."""
    g = params("Mod/Eksen/Keys")
    if key is None:
        g.RemString(id)
    else:
        for other in clash(id, key):
            g.SetString(other, "")
        g.SetString(id, key)
    apply()


def clash(id, key):
    """The commands that have this key at the same place."""
    where = (True, False) if not in_sketch(id) else (True,)
    return {x for s in where for k, x in _tables[s].items() if k == key and x != id} if key else set()


def reset_keys():
    g = params("Mod/Eksen/Keys")
    for id in g.GetStrings():
        g.RemString(id)
    apply()


def _build(layout, own):
    solid, sketch = dict(layout.solid), dict(layout.sketch)
    for id, key in own.items():
        for table in (solid, sketch):
            for k in [k for k, x in table.items() if x == id]:
                del table[k]
        if key and (id in commands.BY_ID or ":" in id or id == "search"):
            sketch[key] = id
            if not in_sketch(id):
                solid[key] = id
    return solid, sketch


def apply():
    """Puts the keys where they are shown and where they are read."""
    global _tables
    if not FILE_KEYS:
        FILE_KEYS.update({i: c.key for i, c in commands.BY_ID.items()})
    x, own = current(), own_keys()
    _tables = _build(x, own)
    for i, c in commands.BY_ID.items():
        c.key = shown(i, own=own)
    if state_ready():
        for v in views():
            v.setNavigationType("Gui::RevitNavigationStyle")
    bus.keys.emit()


def state_ready():
    return hasattr(Gui, "getMainWindow") and Gui.getMainWindow() is not None


def views():
    """All open 3D views. Under our hands they all have the same style of FreeCAD: one where the left button only selects."""
    import FreeCAD as App
    found = []
    for name in App.listDocuments():
        d = Gui.getDocument(name)
        if d is not None:
            found += d.mdiViewsOfType("Gui::View3DInventor")
    return found


def shown(id, tables=None, layout=None, own=None):
    """The key of a command as it is written beside its name."""
    solid, sketch = tables or _tables
    for table in ((sketch, solid) if in_sketch(id) else (solid, sketch)):
        for k, x in table.items():
            if x == id:
                return k
    if own and own.get(id) == "":
        return ""
    k = NATIVE.get(id, "")
    if (layout or current()).base == "freecad":
        return k or FILE_KEYS.get(id, "")
    if FILE_KEYS.get(id):
        return "" if FILE_KEYS[id] in solid else FILE_KEYS[id]
    return k if k and "," not in k and k not in (sketch if in_sketch(id) else solid) and k != "S" else ""      # FreeCAD's own key works as well, where ours leave it free


def table(sketch):
    """{key: command} for what is open."""
    return _tables[1 if sketch else 0]


def search_key(sketch=False):
    return next((k for k, x in _tables[1 if sketch else 0].items() if x == "search"), "Ctrl+K")


# ---- reading events
# Where the keys lie on a keyboard, for people whose keyboard writes other letters there: numbers of Linux and Windows, then of macOS.
_ROWS = {2: "1234567890", 16: "QWERTYUIOP[]", 30: "ASDFGHJKL", 44: "ZXCVBNM"}
PLACES = {n + i: ch for n, row in _ROWS.items() for i, ch in enumerate(row)}
MAC_PLACES = dict(zip((18, 19, 20, 21, 23, 22, 26, 28, 25, 29, 12, 13, 14, 15, 17, 16, 32, 34, 31, 35, 33, 30, 0, 1, 2, 3, 5, 4, 38, 40, 37, 6, 7, 8, 9, 11, 45, 46), "".join(_ROWS.values())))
SILENT = {K.Key_Shift, K.Key_Control, K.Key_Alt, K.Key_AltGr, K.Key_Meta, K.Key_CapsLock, K.Key_NumLock, K.Key_unknown, 0}


def place(e):
    """The letter or digit that stands on this key of an American keyboard."""
    if sys.platform == "darwin":
        return MAC_PLACES.get(e.nativeVirtualKey(), "") if e.nativeVirtualKey() or e.nativeScanCode() else ""
    n = e.nativeScanCode()
    return PLACES.get(n - 8 if sys.platform.startswith("linux") else n, "") if n else ""


def pressed(e):
    """The key of an event the way it stands in the tables: E, Shift+E, Ctrl+1, F6, Num+7, Home. "" for a held key alone."""
    name = "" if e.modifiers() & M.MetaModifier else key_name(e)
    return "+".join([n for m, n in HELD if e.modifiers() & m] + [name]) if name else ""


def key_name(e):
    """The key alone, whatever is held with it."""
    k, held = e.key(), e.modifiers()
    if k in SILENT:
        return ""
    pad = bool(held & M.KeypadModifier) and (K.Key_0 <= k <= K.Key_9 or k in (K.Key_Period, K.Key_Comma))
    if pad:
        name = "." if k == K.Key_Comma else chr(k)
    elif k in (K.Key_Return, K.Key_Enter):
        name = "Enter"
    elif K.Key_A <= k <= K.Key_Z or K.Key_0 <= k <= K.Key_9:
        name = chr(k)
    elif k > 0x7f and k < 0x01000000 or held & M.ShiftModifier and k < 0x7f and k != K.Key_Space:       # another alphabet, or a digit with Shift
        name = place(e) or QtGui.QKeySequence(k).toString()
    else:
        name = {K.Key_Backtab: "Tab"}.get(k) or QtGui.QKeySequence(k).toString(QtGui.QKeySequence.SequenceFormat.PortableText)
    return ("Num+" if pad else "") + name if name else ""


def holds(e):
    """The key of this event if the mouse uses it: held down, it changes what the buttons do."""
    name = key_name(e)
    if not name or e.modifiers() & M.MetaModifier:
        return ""
    now = {n for m, n in HELD if e.modifiers() & m}
    return name if any(key == name and now <= set(mods) for mods, key, _, _ in map(gestures.split, mouse())) else ""


# ---- reading the mouse
_wheels = []


def middle_scrolls():
    """KDE can turn a mouse that is moved with its middle button down into a wheel; then the button itself never arrives here."""
    if not _wheels:
        found = False
        if sys.platform.startswith("linux"):
            try:
                with open(os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config"), "kcminputrc"), encoding="utf-8") as f:
                    found = "\nScrollMethod=4" in f.read()
            except OSError:
                pass
        _wheels.append(found)
    return _wheels[0]


def taken():
    """The buttons that KDE has given to something else ("X2"): they never arrive here."""
    found = []
    if sys.platform.startswith("linux"):
        try:
            with open(os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config"), "kcminputrc"), encoding="utf-8") as f:
                inside = False
                for line in map(str.strip, f):
                    if line.startswith("["):
                        inside = line.startswith("[ButtonRebinds][Mouse]")
                    elif inside and line.startswith("ExtraButton") and "=" in line and not line.endswith("="):
                        found.append("X" + line.partition("=")[0].removeprefix("ExtraButton"))
        except OSError:
            pass
    return [x for x in gestures.NAMES if x in found]


def action(buttons, modifiers, key="", kind=DRAG):
    """What this does with the view: "orbit", "pan", "zoom", "roll", "step", "ring", "box"; "none" if it shall do nothing, None if nobody said.
    A click answers with a command."""
    way = gestures.name(buttons, modifiers, key, kind)
    what = mouse().get(way)
    return ALSO[style()].get(way) if what is None and current().id == "freecad" else what


def free():
    """Does the view turn to every side, or does the bottom of the model stay at the bottom? FreeCAD turns freely unless one has chosen otherwise there."""
    way = pref("Orbit", "")
    return way == "free" if way else current().base == "freecad" and guest.had("Preferences/View", "OrbitStyle") not in (0, 2)


def gives_way(key, assembly):
    """With the keys of FreeCAD, those of an open assembly are FreeCAD's as well, unless one has given the key to something oneself."""
    return assembly and current().base == "freecad" and key in _ASSEMBLY and key not in own_keys().values()
