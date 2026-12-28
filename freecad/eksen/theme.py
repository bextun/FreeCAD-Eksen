"""The black-and-white colours of draft B, dark and light, for our widgets, for FreeCAD's own and for the 3D view."""
import os

import FreeCAD as App
from PySide6 import QtGui, QtWidgets

from . import core, guest
from .core import params, path
from .presets import DARK, LIGHT, SEMANTIC, packed, view_colors  # noqa: F401 (SEMANTIC is used by icons)

class Theme:
    """Current colours as attributes: T.tx, T.bar, … (QColor)."""
    dark = True

    def load(self, dark):
        self.dark = dark
        for name, value in (DARK if dark else LIGHT).items():
            setattr(self, name, QtGui.QColor(value))

    def soft(self, name, alpha):
        c = QtGui.QColor(getattr(self, name))
        c.setAlphaF(alpha)
        return c


T = Theme()
T.load(core.pref("Dark", True))

FAMILY = "Inter"


def font(px=13, weight=400):
    f = QtGui.QFont(FAMILY)
    f.setPixelSize(px)
    f.setWeight(QtGui.QFont.Weight(weight))
    f.setHintingPreference(QtGui.QFont.HintingPreference.PreferNoHinting)
    return f


_metrics = {}


def text_width(text, px=13, weight=400):
    m = _metrics.get((px, weight))
    if m is None:
        m = _metrics[px, weight] = QtGui.QFontMetricsF(font(px, weight))
    return m.horizontalAdvance(text)


def elide(text, width, px=13, weight=400):
    if text_width(text, px, weight) <= width:
        return text
    return _metrics[px, weight].elidedText(text, QtGui.Qt.TextElideMode.ElideRight, width)


def apply_view(dark):
    """Background, sketch, drawing and selection colours."""
    for group, colors in view_colors(dark).items():
        p = params(group)
        for name, value in colors.items():
            p.SetUnsigned(name, packed(value))


def apply_app(dark):
    """Font and palette of the whole program: the parts a style sheet does not reach."""
    app = QtWidgets.QApplication.instance()
    if not QtGui.QFontDatabase.hasFamily(FAMILY):
        for f in os.listdir(path("fonts")):
            if f.endswith(".ttf"):      # not by its name: Windows would keep the file, and FreeCAD's add-on manager could not replace it
                with open(path("fonts", f), "rb") as file:
                    QtGui.QFontDatabase.addApplicationFontFromData(file.read())
    app.setFont(font(13))
    c, P = (DARK if dark else LIGHT), QtGui.QPalette
    pal = P()
    for role, name in ((P.ColorRole.Window, "bar"), (P.ColorRole.WindowText, "tx"), (P.ColorRole.Base, "fld"), (P.ColorRole.AlternateBase, "hov"),
                       (P.ColorRole.Text, "tx"), (P.ColorRole.Button, "fld"), (P.ColorRole.ButtonText, "tx"), (P.ColorRole.ToolTipBase, "bar"),
                       (P.ColorRole.ToolTipText, "tx"), (P.ColorRole.Highlight, "sel"), (P.ColorRole.HighlightedText, "tx"),
                       (P.ColorRole.PlaceholderText, "mu"), (P.ColorRole.Link, "focus"), (P.ColorRole.Mid, "ln"), (P.ColorRole.Dark, "ln")):
        pal.setColor(role, QtGui.QColor(c[name]))
    for role in (P.ColorRole.WindowText, P.ColorRole.Text, P.ColorRole.ButtonText):
        q = QtGui.QColor(c["mu"])
        q.setAlphaF(.55)
        pal.setColor(P.ColorGroup.Disabled, role, q)
    app.setPalette(pal)
    icon_theme(dark)


_themes = []


def icon_theme(dark):
    """The desktop's own icons (in message boxes, in FreeCAD's windows) come as a black set and a white one. Takes the one that can be seen here."""
    I = QtGui.QIcon
    if not _themes:
        _themes.append(I.themeName())
    own = _themes[0]
    bare = own[:-5] if own.lower().endswith("-dark") else own
    there = {n.lower(): n for folder in I.themeSearchPaths() if os.path.isdir(folder) for n in os.listdir(folder) if os.path.exists(os.path.join(folder, n, "index.theme"))}
    for name in (bare + "-dark", "breeze-dark") if dark else (bare, "breeze"):
        if name.lower() in there:
            I.setThemeName(there[name.lower()])
            break


def choice():
    """What was chosen: "dark", "light", or "system" for whatever the rest of the desktop has."""
    return "system" if core.pref("FollowSystem", False) else "dark" if T.dark else "light"


def system_dark():
    return QtGui.QGuiApplication.styleHints().colorScheme() != QtGui.Qt.ColorScheme.Light


def choose(which):
    core.set_pref("FollowSystem", which == "system")
    follow(system_dark() if which == "system" else which == "dark")


def follow(dark=None):
    """Without an argument: the desktop has changed, or the program has just started."""
    from .events import bus
    if dark is None:
        if not core.pref("FollowSystem", False):
            return
        dark = system_dark()
    if dark != T.dark:
        switch(dark, bus)


def switch(dark, bus):
    """Changes the theme everywhere at once."""
    core.set_pref("Dark", dark)
    T.load(dark)
    apply_app(dark)
    apply_view(dark)
    m = params("MainWindow")
    m.SetString("ThemeStyleParametersFile", path("style", "dark.yaml" if dark else "light.yaml"))
    m.SetString("Theme", "Eksen Dark" if dark else "Eksen Light")  # FreeCAD watches this one and restyles itself
    bus.theme.emit()
    if not guest.here:
        core.start_picture(App.getUserAppDataDir(), dark)
