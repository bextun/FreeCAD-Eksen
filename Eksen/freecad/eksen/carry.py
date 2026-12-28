"""All settings in one file: for another computer, or to give to someone. Names, folders and files of the person stay out of it, on the way out
and on the way in: a file from someone else can change how the program looks and works, but not what it starts or where it writes."""
import json
import os
import re

import FreeCAD as App
import FreeCADGui as Gui
from PySide6 import QtCore, QtWidgets

from . import __version__, layouts, measures, state, theme
from .core import params, pref, soon, tr
from .events import bus
from .presets import view_colors

MARK = "eksen_settings"
OURS = "Mod/Eksen"
# What of our own belongs to this computer or to this moment
HERE = {"Recent", "TreeFolds", "TreeWidth", "ExportFolder", "Slicer", "LastVersion", "NewFreeCAD", "UpdateAsked", "UpdateFound", "Welcomed", "BedBack"}
# FreeCAD's settings that travel along: whole groups, or single names of a group
GROUPS = ("View", "Units", "Document", "TreeView", "Mod/PartDesign", "Mod/Part", "Mod/Sketcher", "Mod/Assembly", "Mod/Measure", "Mod/TechDraw", "Mod/Import", "Mod/Mesh",
          "Mod/Draft", "Mod/BIM", "Mod/CAM")
SINGLE = {"General": {"Language"}, "RecentFiles": {"RecentFiles"}}
PERSON = re.compile(r"author|company|path$|folder|directory|file$|username|email|password|token|executable|command|macro|script|url|proxy", re.I)
PLACE = re.compile(r"^\s*(~|/|\\|[A-Za-z]:[\\/]|[a-z]+://|file:)")
KINDS = {"Boolean": "Bool", "Integer": "Int", "Unsigned Long": "Unsigned", "Float": "Float", "String": "String"}


def _allowed(group, name, value):
    """Is this one of the settings that travel?"""
    if group == OURS and name in HERE or group in SINGLE and name not in SINGLE[group]:
        return False
    if not (group in SINGLE or any(group == g or group.startswith(g + "/") for g in (OURS, *GROUPS))) or ".." in group:
        return False
    if name in view_colors(True).get(group, ()) or name == "PickRadius":        # the theme sets these, and hands.reach() for each screen
        return False
    if group not in (OURS, OURS + "/Keys") and group not in SINGLE and PERSON.search(name):
        return False
    return not (isinstance(value, str) and PLACE.match(value) and group != OURS + "/Keys")


def _walk(group):
    p = params(group)
    for kind, name, value in p.GetContents() or ():
        if kind in KINDS:
            yield group, name, KINDS[kind], value
    for sub in p.GetGroups():
        yield from _walk(f"{group}/{sub}")


def collect():
    """{group: {name: [kind, value]}} of everything that differs from nothing at all."""
    out = {}
    for top in (OURS, *GROUPS, *SINGLE):
        for group, name, kind, value in _walk(top):
            if _allowed(group, name, value):
                out.setdefault(group, {})[name] = [kind, value]
    return out


def write(file):
    with open(file, "w", encoding="utf-8") as f:
        json.dump({MARK: 1, "version": __version__, "settings": collect()}, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")


def read(file):
    """The settings in this file, or None if it is another kind of file. What does not belong there is left out."""
    try:
        if os.path.getsize(file) > 5_000_000:
            return None
        with open(file, encoding="utf-8") as f:
            data = json.load(f)
        if data[MARK] != 1:
            return None
        out = {}
        good = {"Bool": bool, "Int": int, "Unsigned": int, "Float": (int, float), "String": str}
        for group, table in data["settings"].items():
            for name, (kind, value) in table.items():
                if kind not in good or not isinstance(value, good[kind]) or isinstance(value, bool) != (kind == "Bool") or not _allowed(group, name, value):
                    continue
                if isinstance(value, int) and not isinstance(value, bool) and not (0 if kind == "Unsigned" else -2 ** 31) <= value < 2 ** (32 if kind == "Unsigned" else 31):
                    continue
                out.setdefault(group, {})[name] = [kind, value]
        return out
    except (OSError, ValueError, KeyError, TypeError, AttributeError, RecursionError):
        return None


def _forget(group, name, kind):
    getattr(params(group), {"Bool": "RemBool", "Int": "RemInt", "Unsigned": "RemUnsigned", "Float": "RemFloat", "String": "RemString"}[kind])(name)


def put(new, instead_of=None):
    """Sets everything and lets it work at once. `instead_of`: settings that were taken from a file before and shall go again."""
    now = collect()
    for group, table in now.items():
        for name, (kind, _) in table.items():
            ours = group == OURS or group.startswith(OURS + "/")
            if name not in new.get(group, {}) and name != "Dark" and (ours or name in (instead_of or {}).get(group, {})):
                _forget(group, name, kind)
    for group, table in new.items():
        p = params(group)
        for name, (kind, value) in table.items():
            if now.get(group, {}).get(name) != [kind, value] and name != "NavigationStyle":     # that one tells layouts.py that someone wants FreeCAD's mouse
                getattr(p, "Set" + kind)(name, float(value) if kind == "Float" else value)
    _work(new)


def _work(new):
    """What does not look at its setting by itself."""
    from . import hands, settings, viewport
    from .shell import shell
    theme.choose("system" if pref("FollowSystem", False) else "dark" if pref("Dark", theme.T.dark) else "light")
    layouts.follow(new.get("View", {}).get("NavigationStyle", ["String", ""])[1])
    u = params("Units")
    digits = u.GetInt("Decimals", 2)
    measures.choose(u.GetInt("UserSchema", App.Units.getSchema()))
    u.SetInt("Decimals", digits)
    bus.purpose.emit()
    shell.ribbon.names()
    hands.reach()
    settings.show_grid(pref("Grid", True))
    settings.show_cube()
    wide, v = params("View").GetBool("Perspective", False), state.view()
    if v is not None and state.parallel(v) == wide:
        viewport.set_projection(wide)
    shell.plate.update()


# ---------------------------------------------------------------- the two buttons
def _folder():
    return QtCore.QStandardPaths.writableLocation(QtCore.QStandardPaths.StandardLocation.DocumentsLocation)


def _kinds():
    return f"{tr('Eksen ayarları')} (*.json)"


def send():
    from .shell import shell
    file, _ = QtWidgets.QFileDialog.getSaveFileName(Gui.getMainWindow(), tr("Ayarları dışa aktar"), os.path.join(_folder(), tr("Eksen ayarları") + ".json"), _kinds())
    if not file:
        return
    if not os.path.splitext(file)[1]:
        file += ".json"
    try:
        write(file)
    except OSError as e:
        shell.say(tr("Dosya yazılamadı: {}").format(e.strerror or e), "uyari", ms=7000)
        return
    shell.say(tr("Ayarların kaydedildi: {}").format(os.path.basename(file)), "tamam", ms=6000)


def fetch():
    file, _ = QtWidgets.QFileDialog.getOpenFileName(Gui.getMainWindow(), tr("Ayarları içe aktar"), _folder(), _kinds())
    if file:
        take(file)


def take(file):
    """The settings in this file count from now on. One click brings the old ones back."""
    from . import settings, updates
    from .shell import shell
    new = read(file)
    if not new:
        shell.say(tr("Bu dosyada Eksen ayarı yok."), "uyari", ms=6000)
        return
    before = collect()

    def again(*a, **k):
        """The page shows what counts now, and the notice lies on it."""
        if settings._open:
            settings.close()
            settings.Settings(shell.box).open("files")
        shell.say(*a, **k)

    def back():
        put(before, instead_of=new)
        soon(lambda: again(tr("Eski ayarların geri geldi."), "tamam"))
    put(new)
    other = lambda s: s.get("General", {}).get("Language", ["String", ""])[1]      # noqa: E731
    text = tr("Ayarlar alındı.")
    if other(new) != other(before) and updates.starter():
        text += " " + tr("Dil, programı kapatıp açınca değişir.")
    soon(lambda: again(text, "tamam", action=tr("Geri al"), run=back, ms=15000))
