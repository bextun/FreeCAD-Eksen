"""Eksen and the normal FreeCAD side by side.

As an add-on Eksen is a guest in somebody's own FreeCAD. What it changes in FreeCAD's settings by itself (presets.borrowed) is theirs: it is put aside
when Eksen starts and put back when FreeCAD closes, to the last entry. So nothing has to be cleaned up when the add-on is taken away. Both sides are
kept in the one file that FreeCAD writes itself. "Theirs" is in it only while Eksen runs. If it is there at the start, FreeCAD did not close the last
time (a crash, no power); then theirs is what stands in it, and not what stands around it.

With our installers FreeCAD and its settings belong to Eksen, and there is nothing to give back. But there, too, one can change to the normal FreeCAD:
as long as that is open, what is Eksen's lies in "Ours"."""
import json
import os
import re
import shutil
import sys
from contextlib import suppress

import FreeCAD as App
import FreeCADGui as Gui
from PySide6 import QtCore, QtGui, QtWidgets

from . import presets
from .core import complain, entries, guard, params, path, pref, set_pref, soon, tr

ROOT = "User parameter:BaseApp/"
KEPT = "Mod/Eksen/Guest"
TESTED = (26, 3)        # the newest FreeCAD that went through all of our tests
here = not os.path.exists(os.path.join(App.getUserAppDataDir(), "eksen.stamp"))     # our installers stamp the settings folder they make; any other belongs to somebody
closing = []        # called before everything goes back: whoever watches these settings stops watching
ASIDE = r"\.backup[\d.]+"      # what the Addon Manager adds to the name of a folder that it puts aside
_theirs = _lock = _before = None
_told = set()       # add-ons that the person has told the Addon Manager to remove


# ---------------------------------------------------------------- taking and putting: {group: [[name, kind, value], …]}
def _walk(group, names):
    p = App.ParamGet(ROOT + group)
    rows = [[name, kind, value] for name, kind, value in entries(p) if names is None or name in names]
    if rows:
        yield group, rows
    if names is None:
        for sub in p.GetGroups():
            yield from _walk(f"{group}/{sub}", None)


def take():
    """Everything that is borrowed, as it is now."""
    return {group: rows for top, names in presets.borrowed().items() for group, rows in _walk(top, names)}


def _all():
    """Everything that is there, but for our own."""
    for top in App.ParamGet(ROOT.rstrip("/")).GetGroups():
        yield from (x for x in _walk(top, None) if x[0] != "Preferences/Mod/Eksen" and not x[0].startswith("Preferences/Mod/Eksen/"))


def put(table, only=None):
    """From now on these count. What is borrowed and not in the table goes."""
    now = take()
    if only:
        now, table = ({group: rows for group, rows in x.items() if group in only} for x in (now, table))
    for group, rows in now.items():
        wanted, p = {(name, kind) for name, kind, _ in table.get(group, ())}, App.ParamGet(ROOT + group)
        for name, kind, _ in rows:
            if (name, kind) not in wanted:
                getattr(p, "Rem" + kind)(name)
    for group, rows in table.items():
        have, p = {(name, kind): value for name, kind, value in now.get(group, ())}, App.ParamGet(ROOT + group)
        for name, kind, value in rows:
            if (name, kind) not in have or have[name, kind] != value:
                getattr(p, "Set" + kind)(name, value)


def _columns(theirs):
    """FreeCAD has measured the columns of its tree anew by now, while it made its window. What the person had is still in the file."""
    group = "Preferences/TreeView"
    try:
        with open(App.ConfigGet("UserParameter"), encoding="utf-8") as f:
            was = re.findall(r'<FCInt Name="(ColumnSize\d)" Value="(-?\d+)"', f.read())
    except FileNotFoundError:       # a FreeCAD that was never opened: they had none
        was = []
    except (OSError, UnicodeDecodeError):
        return
    theirs[group] = [r for r in theirs.get(group, ()) if not r[0].startswith("ColumnSize")] + [[name, "Int", int(value)] for name, value in was]


def _kept(name):
    try:
        return json.loads(params(KEPT).GetString(name)) or None
    except ValueError:
        return None


def had(group, name):
    """What the person had chosen here before Eksen came, or None. Our own installation knows no such time."""
    return next((value for n, _, value in (_theirs or {}).get(group, ()) if n == name), None)


# ---------------------------------------------------------------- what Eksen starts with
def _dark(theirs):
    """As FreeCAD looked until now; where that says nothing, like the rest of the desktop."""
    look = " ".join(str(value) for name, _, value in theirs.get("Preferences/MainWindow", ()) if name in ("Theme", "StyleSheet")).lower()
    return "dark" in look or "light" not in look and QtGui.QGuiApplication.styleHints().colorScheme() != QtGui.Qt.ColorScheme.Light


def _first(theirs):
    """The very first time: our look, and the habits of the person."""
    out, borrowed, dark = {}, presets.borrowed(), _dark(theirs)

    def add(group, name, value, kind=None):
        if borrowed.get(group, ()) is None or name in borrowed.get(group, ()) or group.startswith("MainWindow"):
            out.setdefault(group, {})[name] = [kind or {bool: "Bool", int: "Int", float: "Float", str: "String"}[type(value)], value]
    for group, values in presets.FIRST.items():
        for name, value in values.items():
            add("Preferences/" + group, name, value)
    for group, values in presets.CLASSIC_OFF.items():
        for name, value in values.items():
            add(group, name, value)
    for group, colors in presets.view_colors(dark).items():
        for name, value in colors.items():
            add("Preferences/" + group, name, presets.packed(value), "Unsigned")
    for group, names in presets.HABITS.items():
        for name, kind, value in theirs.get(group, ()):
            if name in names:
                add(group, name, value, kind)
    for name, _, _ in theirs.get("MainWindow/Toolbars", ()):       # FreeCAD would show them for a moment
        add("MainWindow/Toolbars", name, False)
    for name, _, value in theirs.get("Preferences/General", ()):
        if name == "AutoloadModule" and value in Gui.listWorkbenches() and value not in ("StartWorkbench", "NoneWorkbench"):
            add("Preferences/General", name, value)
    set_pref("Dark", dark)
    if not pref("Layout", ""):
        set_pref("Layout", presets.FIRST["Mod/Eksen"]["Layout"])
    return {group: [[name, *x] for name, x in values.items()] for group, values in out.items()}


def _today(ours):
    """The add-on may lie somewhere else than the last time; and where FreeCAD's panels were is nothing that Eksen needs."""
    dark = pref("Dark", True)
    fixed = {"StyleSheet": path("style", "eksen.qss"), "Theme": "Eksen Dark" if dark else "Eksen Light", "ThemeStyleParametersFile": path("style", "dark.yaml" if dark else "light.yaml")}
    rows = [r for r in ours.get("Preferences/MainWindow", ()) if r[0] not in fixed and r[0] != "MainWindowState"]
    return {**ours, "Preferences/MainWindow": rows + [[name, "String", value] for name, value in fixed.items()]}


def _pictures(ours=True):
    """Where FreeCAD looks for pictures: with us first. Nothing is written into the person's folders."""
    for kind, place in (("icons", path("native")), ("qss", path("style"))):
        QtCore.QDir.setSearchPaths(kind, [place] * ours + [x for x in QtCore.QDir.searchPaths(kind) if x != place])


# ---------------------------------------------------------------- coming and going
def _version():
    return tuple(int(x) for x in App.Version()[:2])


def _name():
    return "FreeCAD " + ".".join(App.Version()[:2])


def _broke_off():
    """Did FreeCAD fall over the last time while Eksen was starting? A file is locked from the first line until the window has stood for a while."""
    global _lock
    folder = App.getUserCachePath()
    os.makedirs(folder, exist_ok=True)
    file = os.path.join(folder, "eksen-start.lock")
    _lock = QtCore.QLockFile(file)
    _lock.setStaleLockTime(0)
    left = os.path.exists(file) and _lock.removeStaleLockFile()     # it goes only if whoever made it is gone
    _lock.tryLock(0)
    return left


def arrived():
    """The window stands: from here on a crash has other reasons."""
    global _lock
    if _lock is not None:
        _lock.unlock()
        _lock = None


def enter():
    """Called before anything else of Eksen. False: this time it is the normal FreeCAD."""
    if here:
        QtWidgets.QApplication.instance().aboutToQuit.connect(guard(_tidy))
        guard(_listen)()
    why = "off" if pref("Off", False) else "fell" if _broke_off() else "newer" if here and _version() > TESTED and pref("Tried", "") != _name() else ""
    if why:
        arrived()       # Eksen does not start this time, so nothing that happens now is its fault
        _normal()
        _offer(why)
        return False
    (_guest if here else _program)()
    QtWidgets.QApplication.instance().aboutToQuit.connect(guard(leave))
    return True


def _guest():
    global _theirs, _before
    p, theirs, ours = params(KEPT), _kept("Theirs"), _kept("Ours")
    if theirs is None:
        theirs = take()
        _columns(theirs)
    if ours is None:
        _copy()
        ours = _first(theirs)
    _theirs, _before = theirs, (QtWidgets.QApplication.font(), QtWidgets.QApplication.palette())
    p.SetString("Theirs", json.dumps(theirs))
    put(_today(ours))
    _pictures()


def _program():
    """Only after the normal FreeCAD there is something to do. What that one has added to the settings goes with it."""
    p, ours, had = params(KEPT), _kept("Ours"), {tuple(x) for x in _kept("Had") or ()}
    if ours is None:
        return
    theirs = take()
    for group, rows in [(group, [r for r in rows if (group, r[0]) not in had]) for group, rows in _all()] if had else ():
        theirs.setdefault(group, []).extend(r for r in rows if r not in theirs[group])
        for name, kind, _ in rows:
            getattr(App.ParamGet(ROOT + group), "Rem" + kind)(name)
    p.SetString("Theirs", json.dumps({group: rows for group, rows in theirs.items() if rows}))
    put(_today(ours))
    p.RemString("Ours")
    p.RemString("Had")


def _normal():
    p, theirs = params(KEPT), _kept("Theirs")
    if here:
        if theirs is not None:
            _give_back(theirs)
        return
    own = os.path.normpath(os.path.join(App.getUserAppDataDir(), "icons"))      # our drawings; the normal FreeCAD has its own
    QtCore.QDir.setSearchPaths("icons", [x for x in QtCore.QDir.searchPaths("icons") if os.path.normpath(x) != own])
    if _kept("Ours") is None:
        p.SetString("Had", json.dumps([(group, r[0]) for group, rows in _all() for r in rows]))
        p.SetString("Ours", json.dumps(take()))
        _give_back(theirs or {})


def _copy():
    """Before the first time: the whole settings file as it was, beside it."""
    file = App.ConfigGet("UserParameter")
    try:
        if file and os.path.exists(file):
            shutil.copyfile(file, file + ".before-eksen")
    except OSError:
        complain("copying the settings")


def leave():
    """FreeCAD has closed its window and writes its settings next: from here on they are theirs again."""
    global _theirs
    arrived()
    if _theirs is None:
        return
    _apart()
    p = params(KEPT)
    p.SetString("Ours", json.dumps(take()))
    put(_theirs)
    p.RemString("Theirs")
    _theirs = None


def _listen():
    """The Addon Manager keeps no note of it when it was told to remove an add-on and could not. For us that is a note worth keeping."""
    manager = getattr(sys.modules.get("AddonManager"), "INSTANCE", None)
    if manager is None:
        return
    does = manager.remove

    @guard
    def note(addon):
        box = manager.installer_gui
        if getattr(box, "addon_to_remove", None) is addon and (box.worker_thread.isRunning() or box.worker_thread.isFinished()):       # the person said yes
            _told.add(addon.name)

    def remove(addon):
        does(addon)
        note(addon)
    manager.remove = remove     # its window connects to this one when it is made


def _whole(folder):
    """Git writes the index last."""
    git = os.path.join(folder, ".git")
    return all(os.path.exists(os.path.join(folder, *x)) for x in (("package.xml",), ("freecad", "eksen", "guest.py"))) and (
        not os.path.exists(git) or os.path.exists(os.path.join(git, "index")) and not os.path.exists(os.path.join(git, "index.lock")))


def _away(folder):
    """Also what nobody may read any more (the Addon Manager leaves such folders when it could not delete them) or write (the files of git)."""
    def free(x):
        if not os.path.islink(x):
            with suppress(OSError):
                os.chmod(x, 0o700)
    if os.path.islink(folder):
        return
    free(folder)
    for top, folders, files in os.walk(folder):
        for x in (*folders, *(files if os.name == "nt" else ())):
            free(os.path.join(top, x))
    shutil.rmtree(folder, ignore_errors=True)


def _tidy():
    """Where there is git, the Addon Manager puts our folder aside and fetches it anew when it looks for updates, and gives up after ten seconds. Then the
    old folder stays under another name, FreeCAD loads it from there, and Uninstall takes away only the half that has come. So: uninstalled, all of it
    goes; broken off, the old folder gets its name back."""
    mod, name = os.path.split(os.path.normpath(path("..", "..")))
    name = re.sub(ASIDE + "$", "", name)
    root, own = os.path.join(mod, name), os.path.join(App.getUserAppDataDir(), "Mod")
    if not os.path.isdir(own) or not os.path.samefile(mod, own):
        return
    aside = sorted(os.path.join(mod, d) for d in os.listdir(mod) if re.fullmatch(re.escape(name) + ASIDE, d) and _whole(os.path.join(mod, d)))
    repos = getattr(getattr(getattr(sys.modules.get("AddonManager"), "INSTANCE", None), "item_model", None), "repos", None) or ()
    status = next((r.status().name for r in repos if r.name == name), "")
    if status == "NOT_INSTALLED" or name in _told and status != "PENDING_RESTART":      # that one: installed again after it
        olds = [root, *aside]
    elif _whole(root):
        olds = aside
    elif aside:
        _away(root)
        os.rename(aside.pop(), root)
        olds = aside
    else:
        olds = ()
    for d in olds:
        _away(d)


def _apart():
    while closing:
        closing.pop()()


def _give_back(theirs):
    """The same while FreeCAD goes on running. Its consoles hear of the other style only when the window runs, and write the colour down then."""
    late = [("Preferences/Editor", "Preferences/OutputWindow")]

    def consoles():
        while late:
            put(theirs, late.pop())
    put(theirs)
    params(KEPT).RemString("Theirs")
    if not any(name == "QtStyle" and value for name, _, value in theirs.get("Preferences/MainWindow", ())):
        proxy = QtWidgets.QProxyStyle()     # without a style of its own it takes that of the desktop. FreeCAD would keep ours until the next start
        QtWidgets.QApplication.setStyle(proxy.baseStyle().name())
    soon(consoles, 1500)
    QtWidgets.QApplication.instance().aboutToQuit.connect(guard(consoles))      # closed before that


def give_up():
    """Eksen has a fault and could not start. Then this is the normal FreeCAD."""
    global _theirs
    arrived()
    _apart()
    if here:
        _pictures(False)
    _normal()
    _theirs = None
    if _before is not None:
        QtWidgets.QApplication.setFont(_before[0])
        QtWidgets.QApplication.setPalette(_before[1])
    _offer("fault")


# ---------------------------------------------------------------- the normal FreeCAD, and the way back
def _ask(text, more, yes):
    m = QtWidgets.QMessageBox(QtWidgets.QMessageBox.Icon.Question, "FreeCAD Eksen", text, QtWidgets.QMessageBox.StandardButton.Ok | QtWidgets.QMessageBox.StandardButton.Cancel, Gui.getMainWindow())
    m.setInformativeText(more)
    m.button(QtWidgets.QMessageBox.StandardButton.Ok).setText(yes)
    m.button(QtWidgets.QMessageBox.StandardButton.Cancel).setText(tr("Vazgeç"))
    m.setDefaultButton(QtWidgets.QMessageBox.StandardButton.Ok)
    return m.exec() == QtWidgets.QMessageBox.StandardButton.Ok


def _set(off):
    """The choice is a setting, and an empty file beside our own ones. Without that file the add-on has been put here anew since."""
    set_pref("Off", off)
    try:
        if off:
            open(path("off"), "w").close()
        elif os.path.exists(path("off")):
            os.remove(path("off"))
        set_pref("OffHere", off)
    except OSError:         # a folder that is only read
        set_pref("OffHere", False)


def _turn(off):
    from . import updates
    was = pref("Off", False)
    _set(off)
    if not off:
        set_pref("Tried", _name())
    if not updates.starter():       # inside a Flatpak, for instance, nothing can start it again
        QtWidgets.QMessageBox.information(Gui.getMainWindow(), "FreeCAD Eksen", tr("Bir sonraki açılışta böyle olacak. Şimdi istersen programı kapatıp yeniden aç."))
    elif not updates.restart():     # a design was not saved, and the person wants to stay
        _set(was)


def off():
    """From Eksen to the normal FreeCAD."""
    if _ask(tr("Normal FreeCAD'e dönülsün mü?"), tr("Program kapanıp FreeCAD'in kendi görünümü ve ayarlarıyla açılır. Açık tasarımların yine açık olur.\n\nEksen'e dönmek için: Görünüm menüsü > FreeCAD Eksen."), tr("Dön")):
        _turn(True)


def back():
    """From the normal FreeCAD to Eksen."""
    if _ask(tr("FreeCAD Eksen açılsın mı?"), tr("Program kapanıp Eksen'le açılır. Açık tasarımların yine açık olur."), tr("Aç")):
        _turn(False)


class _Open:
    def GetResources(self):
        return {"MenuText": "FreeCAD Eksen", "ToolTip": tr("Program kapanıp Eksen'le açılır. Açık tasarımların yine açık olur."), "Pixmap": path("brand", "eksen.svg")}

    def IsActive(self):
        return True

    @guard
    def Activated(self, *_):
        soon(back)


class _Way:
    def modifyMenuBar(self):
        return [{"insert": "Eksen_Open", "menuItem": "Std_Workbench"}]


_way = _Way()


def _offer(why):
    """One entry in FreeCAD's View menu, and a question where one is due."""
    Gui.addCommand("Eksen_Open", _Open())
    Gui.addWorkbenchManipulator(_way)
    from . import updates
    soon(updates.reopen, 300)
    if why in ("fell", "newer"):
        soon(lambda: _once(why), 1500)
    elif why == "off" and pref("OffHere", False) and not os.path.exists(path("off")):
        _set(True)          # taken away and installed again: that is somebody who wants to see it, so we ask, once
        soon(back, 1500)


def _once(why):
    if why == "fell":
        text, more, yes = tr("Eksen geçen sefer açılırken FreeCAD kapandı."), tr("Bu yüzden şimdi normal FreeCAD açıldı. Eksen yeniden denensin mi?"), tr("Yeniden dene")
    else:
        text, more, yes = tr("Bu FreeCAD, Eksen'in denendiği sürümden yeni."), tr("Eksen {tested} ile denendi, bu {now}. Yine de açılsın mı?").format(tested="FreeCAD " + ".".join(map(str, TESTED)), now=_name()), tr("Aç")
    if _ask(text, more + "\n\n" + tr("Sonra denemek için: Görünüm menüsü > FreeCAD Eksen."), yes):
        _turn(False)
    else:
        _set(True)
