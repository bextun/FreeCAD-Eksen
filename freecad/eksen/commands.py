"""All commands with our names, icons and keys, and the one way to start them."""
import json
import os

import FreeCAD as App
import FreeCADGui as Gui
from PySide6 import QtCore

from . import icons
from .core import command_text, complain, fold, path, turkish

# FreeCAD's commands exist only after their workbench was loaded once.
HOME = {"PartDesign": "PartDesignWorkbench", "Sketcher": "SketcherWorkbench", "Part": "PartWorkbench", "Surface": "SurfaceWorkbench",
        "Assembly": "AssemblyWorkbench", "TechDraw": "TechDrawWorkbench", "CAM": "CAMWorkbench", "Spreadsheet": "SpreadsheetWorkbench",
        "Draft": "DraftWorkbench", "Mesh": "MeshWorkbench", "MeshPart": "MeshWorkbench", "FEM": "FemWorkbench", "BIM": "BIMWorkbench", "Arch": "BIMWorkbench",
        "Points": "PointsWorkbench", "Reen": "ReverseEngineeringWorkbench", "Material": "MaterialWorkbench", "Materials": "MaterialWorkbench",
        "Inspection": "InspectionWorkbench", "OpenSCAD": "OpenSCADWorkbench", "Robot": "RobotWorkbench"}


class Command:
    __slots__ = ("id", "native", "index", "icon", "key", "name", "help", "words", "ours")

    def __init__(self, id, icon, key, name, help, words):
        self.id, self.icon, self.key, self.name, self.help, self.words = id, icon, key, name, help, words
        self.ours = id.startswith("y.")
        native, _, index = id.partition(":")
        self.native, self.index = native, int(index or 0)

    def pixmap(self, size, dpr=1.0):
        if icons.has(self.icon):
            return icons.pix(self.icon, size, dpr)
        q = native_icon(self.native, self.index)
        return q.pixmap(QtCore.QSize(size, size), dpr) if q is not None else icons.pix("parca", size, dpr)

    def qicon(self):
        return icons.icon(self.icon) if icons.has(self.icon) else (native_icon(self.native, self.index) or icons.icon("parca"))

    def actions(self):
        """What FreeCAD shows for it: one entry, or all of a tool that holds several."""
        c = Gui.Command.get(self.native)
        return c.getAction() if c is not None and ":" not in self.id else []


BY_ID = {}


def _load():
    with open(path("data", "commands.txt"), encoding="utf-8") as f:
        for line in f:
            if line.strip() and line[0] != "#":
                i, icon, key, name, help, words = (x.strip() for x in line.split("|"))
                shown, help = command_text(i, name, help)
                BY_ID[i] = Command(i, icon, key, shown, help, words if shown == name else f"{words} {name}")


_load()


def native_icon(name, index=0):
    c = Gui.Command.get(name)
    if c is not None:
        a = c.getAction()
        if len(a) > index and not a[index].icon().isNull():
            return a[index].icon()
    return None


def get(id):
    """The command with this id. FreeCAD commands we have not named get their own text."""
    c = BY_ID.get(id)
    if c is None:
        native, _, index = id.partition(":")
        n = Gui.Command.get(native)
        if n is None:
            return None
        info, acts, at = n.getInfo(), n.getAction(), int(index or 0)
        if len(acts) > at and (index or len(acts) == 1):
            text, tip = acts[at].text(), acts[at].statusTip()
        else:       # a tool that holds several has a name of its own
            text, tip = (_translated(native, info.get(k) or "") for k in ("menuText", "toolTip"))
        c = BY_ID[id] = Command(id, "", (info.get("shortcut") or "").replace(" ", ""), (text or id).replace("&", "").rstrip(".…"), tip, "")
    return c


def _translated(native, text):
    """FreeCAD keeps the words of its Python commands under the name of the command, and those of the others under the name of a class."""
    cls = "Cmd" + native.replace("_", "")
    for where in (native, cls, cls.replace("FEM", "Fem")):
        if (t := QtCore.QCoreApplication.translate(where, text)) != text:
            return t
    return text


waking = False


def wake(native):
    """Makes sure FreeCAD knows the command, loading its workbench if needed."""
    global waking
    if Gui.Command.get(native) is not None:
        return True
    wb = HOME.get(native.split("_")[0])
    if wb and wb in Gui.listWorkbenches():
        waking = True
        try:
            Gui.activateWorkbench(wb)
        finally:
            waking = False
    return Gui.Command.get(native) is not None


def run_native(native, index=0):
    if not wake(native):
        return False
    Gui.runCommand(native, index)
    return True


# ---- search
_others = None
_index = None
# Commands of FreeCAD that do not fit into our window. These take the 3D view out of it, where our cards could not follow
# (for a large view the whole window grows: y.fullscreen), or lay FreeCAD's panels, of which there are none here, over the model.
OFF, OFF_ALL = {"Std_ViewDockUndockFullscreen", "Std_ViewDock", "Std_ViewUndock", "Std_ViewFullscreen", "Std_MainFullscreen"}, ("Std_DockOverlay",)


def usable(id):
    return id not in OFF and not id.startswith(OFF_ALL)


def everything():
    """[(command, words)] for the search: ours first, then every other FreeCAD command."""
    global _index, _others
    if _index is None:
        _index = [(c, _words(c.name, c.words, c.help)) for c in list(BY_ID.values())]
        file = path("data", "others.json")
        if _others is None:
            _others = {}
            if os.path.exists(file):
                with open(file, encoding="utf-8") as f:
                    _others = json.load(f)
        for id, (name, help, words) in _others.items():
            if not turkish():
                name, help, words = words, "", name
            if id not in BY_ID and usable(id):
                c = Command(id, "", "", name, help, words)
                _index.append((c, _words(name, words, help)))
    return _index


def learn(cmds):
    """Tools of a workbench that was just loaded, perhaps from an add-on: from now on the search knows them, too."""
    known = {c.id for c, _ in everything()}
    _index.extend((c, _words(c.name, c.words, c.help)) for c in cmds if c.id not in known and usable(c.id))


def _words(name, words, help):
    return fold(name), fold(words), fold(help)


def score(query, name, words, help):
    """0 = no match; higher is better. Every word of the query has to be found."""
    total = 0
    for q in query.split():
        if name == q:
            s = 100
        elif name.startswith(q):
            s = 80 - min(len(name) - len(q), 20)
        elif any(w.startswith(q) for w in name.split()):
            s = 58
        elif any(w == q for w in words.split()):
            s = 56
        elif any(w.startswith(q) for w in words.split()):
            s = 44
        elif len(q) > 2 and q in name:
            s = 34
        elif len(q) > 2 and any(w.startswith(q) for w in help.split()):
            s = 16
        elif len(q) > 2 and _loose(q, name):
            s = 10
        else:
            return 0
        total += s
    return total


def _loose(q, name):
    """Letters in order, starting with the first: "dkdrtgn" finds "dikdortgen"."""
    if not name or q[0] != name[0]:
        return False
    i = 0
    for ch in name:
        if ch == q[i]:
            i += 1
            if i == len(q):
                return True
    return False


def search(text, limit=8, boost=None, usable=None):
    q = fold(text).strip()
    if not q:
        return []
    found = []
    for n, (c, w) in enumerate(everything()):
        s = score(q, *w)
        if s:
            if c.icon:
                s += 14
            elif s < 40:    # FreeCAD's other commands only when their name fits well
                continue
            else:
                s -= 40
            s += boost(c.id) if boost else 0
            found.append((-s, n, c))
    found.sort(key=lambda t: t[:2])
    out, names = [], set()
    for _, _, c in found:
        if usable is not None and not usable(c):
            continue
        if c.icon or fold(c.name) not in names:     # the same name twice only among our own
            names.add(fold(c.name))
            out.append(c)
            if len(out) == limit:
                break
    return out


_hook = None


def trigger(id, value=None):
    """Starts a command. `value` is the number typed after its name in the search ("yuvarla 3")."""
    try:
        return _hook(id, value)
    except Exception:
        complain(f"command {id}")


def set_hook(fn):
    global _hook
    _hook = fn
