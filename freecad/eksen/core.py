"""Small things every module needs."""
import functools
import json
import os
import shutil
import sys
import traceback
import unicodedata

import FreeCAD as App
import shiboken6
from PySide6 import QtCore, QtGui

HERE = os.path.dirname(os.path.abspath(__file__))
PREFS = "User parameter:BaseApp/Preferences/"
MAC = sys.platform == "darwin"


def path(*parts):
    return os.path.join(HERE, *parts).replace("\\", "/")


def params(group="Mod/Eksen"):
    return App.ParamGet(PREFS + group)


def pref(name, default):
    """One of our own settings; the type of the default decides how it is read."""
    p = params()
    if isinstance(default, bool):
        return p.GetBool(name, default)
    if isinstance(default, int):
        return p.GetInt(name, default)
    if isinstance(default, float):
        return p.GetFloat(name, default)
    return p.GetString(name, default)


def set_pref(name, value):
    p = params()
    if isinstance(value, bool):
        p.SetBool(name, value)
    elif isinstance(value, int):
        p.SetInt(name, value)
    elif isinstance(value, float):
        p.SetFloat(name, value)
    else:
        p.SetString(name, value)


KINDS = {"Boolean": "Bool", "Integer": "Int", "Unsigned Long": "Unsigned", "Float": "Float", "String": "String"}


def entries(group):
    """[(name, kind, value)] of one of FreeCAD's groups; the kind is what follows Get, Set and Rem."""
    return [(name, KINDS[kind], value) for kind, name, value in group.GetContents() or () if kind in KINDS]


def start_picture(folder, dark):
    """The picture that FreeCAD shows while it loads."""
    place = os.path.join(folder, "Gui", "images")
    os.makedirs(place, exist_ok=True)
    shutil.copyfile(path("brand", "splash_dark.png" if dark else "splash_light.png"), os.path.join(place, "splash_image.png"))


_said = set()


def complain(where):
    """Logs the current exception once per place, so a fault in a paint or an observer cannot flood the log."""
    text = traceback.format_exc()
    if (where, text) not in _said:
        _said.add((where, text))
        App.Console.PrintError(f"FreeCAD Eksen, {where}:\n{text}\n")


def guard(fn):
    """For callbacks from Qt, Coin and FreeCAD: an error must never reach the C++ side."""
    @functools.wraps(fn)
    def inner(*a, **k):
        try:
            return fn(*a, **k)
        except Exception:
            complain(fn.__qualname__)
    return inner


def paints(fn):
    """For paintEvent: a fault costs one picture of one widget. A painter left open would spoil the whole window from then on."""
    @functools.wraps(fn)
    def inner(*a):
        try:
            return fn(*a)
        except Exception as fault:
            step = fault.__traceback__
            while step is not None:
                for v in list(step.tb_frame.f_locals.values()):
                    if isinstance(v, QtGui.QPainter) and v.isActive():
                        v.end()
                step = step.tb_next
            complain(fn.__qualname__)
    return inner


class Later(QtCore.QTimer):
    """Runs a function once, soon, however often it is asked for."""

    def __init__(self, fn, ms=0, parent=None):
        super().__init__(parent)
        self.setSingleShot(True)
        self.setInterval(ms)
        self.timeout.connect(guard(fn))

    def __call__(self, *_):
        if shiboken6.isValid(self) and not self.isActive():     # signals may outlive the widget that waits
            self.start()

    def again(self, *_):
        """Like a call, but starts counting anew: for things that wait until the user pauses."""
        if shiboken6.isValid(self):
            self.start()


def outside():
    """The surroundings for another program: without what FreeCAD's start has put there for itself."""
    root = os.path.realpath(App.getHomePath()).rstrip("/\\")
    if os.path.basename(root) == "usr":     # an AppImage, or one that is unpacked
        root = os.path.dirname(root)
    out = {}
    for k, v in os.environ.items():
        if k in ("PYTHONHOME", "PYTHONPATH", "FREECAD_USER_HOME", "QT_QPA_PLATFORM", "APPDIR", "APPIMAGE", "ARGV0", "OWD"):
            continue
        if root and root in v:
            v = os.pathsep.join(x for x in v.split(os.pathsep) if root not in x)
            if not v:
                continue
        out[k] = v
    return out


def soon(fn, ms=0):
    QtCore.QTimer.singleShot(ms, guard(fn))


# ---- texts: the source is Turkish; other languages come from data/en.json, and from data/languages/*.json on top of it
# FreeCAD's names of the languages we have, and what the system calls them
LANGUAGES = {"German": "de", "French": "fr", "Spanish": "es", "Spanish (Argentina)": "es", "Portuguese (Brazilian)": "pt-BR", "Portuguese": "pt-BR",
             "Italian": "it", "Polish": "pl", "Russian": "ru", "Chinese (Simplified)": "zh-CN", "Japanese": "ja"}
_table, misses = None, set()        # texts that were asked for and have no English (the tests look here)


def turkish():
    _load_table()
    return _table is _TURKISH


def language():
    """Which of our languages the user reads: FreeCAD's setting, or without one the language of the system."""
    name = App.ParamGet(PREFS + "General").GetString("Language", "")
    if name:
        return "tr" if name == "Turkish" else LANGUAGES.get(name, "en")
    system = QtCore.QLocale.system().name().replace("_", "-")       # de-AT, zh-TW …
    short = system.split("-")[0]
    if short == "zh":
        return "zh-CN" if system in ("zh-CN", "zh-SG") else "en"
    return {"tr": "tr", "pt": "pt-BR"}.get(short, short if short in LANGUAGES.values() else "en")


def tr(text):
    """The text in the user's language: Turkish as it is written here, English where we do not have theirs.
    What stands behind a "|" tells two meanings of one Turkish word apart and is never shown."""
    _load_table()
    if text not in _table["texts"] and _table is not _TURKISH:
        misses.add(text)
    text = _table["texts"].get(text) or text.partition("|")[0]
    return text.replace("Ctrl", "⌘") if MAC else text


MANY = {"kenar": "kenar|çok", "yüz": "yüz|çok", "köşe": "köşe|çok", "nokta": "nokta|çok", "bölge": "bölge|çok", "çizgi": "çizgi|çok"}


def several(n, word):
    """ "3 kenar": the same word in Turkish, "1 edge" and "3 edges" in other languages."""
    return f"{n} {tr(word if n == 1 else MANY[word])}"


def command_text(id, name, help):
    """The same for commands; by id, because "Uzat" is Extrude in one place and Extend in another."""
    _load_table()
    return _table["commands"].get(id, (name, help))


def keys(text):
    """A shortcut the way the system writes it: Ctrl+Shift+S is ⇧⌘S on a Mac."""
    if not MAC:
        return text
    *held, last = text.split("+") if len(text) > 1 else [text]
    return "".join(s for k, s in (("Alt", "⌥"), ("Shift", "⇧"), ("Ctrl", "⌘")) if k in held) + {"Del": "⌫", "Esc": "esc", "Enter": "↩"}.get(last, last)


_TURKISH = {"texts": {}, "commands": {}}


def _load_table():
    global _table
    if _table is None:
        _table = _TURKISH
        lang = language()
        if lang != "tr":
            with open(path("data", "en.json"), encoding="utf-8") as f:
                _table = json.load(f)
        if lang not in ("tr", "en"):
            with open(path("data", "languages", lang + ".json"), encoding="utf-8") as f:
                for part, texts in json.load(f).items():
                    _table[part].update(texts)


_FOLD = str.maketrans("ıİşŞğĞüÜöÖçÇâÂîÎûÛ", "iissgguuooccaaiiuu")


def fold(text):
    """Lower case without marks, so that 'yarıçap', 'yaricap' and 'YARIÇAP' are the same word."""
    text = text.translate(_FOLD).lower()
    return text if text.isascii() else "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c))
