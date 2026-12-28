"""New versions. Once a day GitHub is asked for the newest release. What is new is fetched, checked and made ready while one goes on working, and put in
place while the program is closed for a moment. Then the same designs are open again, seen from the same side.

A release of Eksen names the FreeCAD it was tried with and brings it along when that is a new one: the two always fit each other."""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import time

import FreeCAD as App
import FreeCADGui as Gui
from PySide6 import QtCore
from PySide6.QtCore import Signal

from . import __version__, guest
from .core import complain, guard, outside, path, pref, set_pref, tr, turkish

PAGE = "https://github.com/bextun/FreeCAD-Eksen/releases"
SOURCE = os.environ.get("EKSEN_RELEASE", PAGE + "/latest/download").rstrip("/")
FREECAD = "https://github.com/FreeCAD/FreeCAD/releases/latest"
WINDOWS, MAC = sys.platform == "win32", sys.platform == "darwin"
FILE = "FreeCAD-Eksen-Setup.exe" if WINDOWS else "eksen.tar.gz"
DAY = 20 * 60       # minutes between two questions


def place(*parts):
    return os.path.join(App.getUserAppDataDir(), "update", *parts)


# ---------------------------------------------------------------- versions
def own():
    """The version of this copy and the short sum of its files. Without a sum it runs from its source."""
    try:
        with open(path("..", "..", "build"), encoding="ascii") as f:
            version, mark = f.read().split()[:2]
            return version, mark
    except (OSError, ValueError):
        return __version__, ""


def freecad():
    return ".".join(App.Version()[:3])


def order(version):
    """ "0.10.2" → (0, 10, 2, 0): made to be compared."""
    n = [int(x) for x in re.findall(r"\d+", version)[:4]]
    return tuple(n + [0] * (4 - len(n)))


def newer(a, b):
    return order(a) > order(b)


def notes(version=None):
    """What is new in a version of this copy, as short sentences."""
    try:
        with open(path("data", "news.json"), encoding="utf-8") as f:
            return json.load(f).get(version or own()[0], {}).get("tr" if turkish() else "en", [])
    except (OSError, ValueError):
        return []


# ---------------------------------------------------------------- closing and starting again
def starter():
    """What starts this program again: the start scripts say so. In somebody's own FreeCAD it is that FreeCAD."""
    if guest.here:
        return _itself()
    s = os.environ.get("EKSEN_START", "")
    return s if s and os.path.exists(s) else ""


def _image():
    """The AppImage this FreeCAD runs from, if it does. (Another program that is one may have started it.)"""
    file, home = os.environ.get("APPIMAGE", ""), os.environ.get("APPDIR", "")
    return file if file and home and os.path.exists(file) and QtCore.QCoreApplication.applicationFilePath().startswith(home.rstrip("/") + "/") else ""


def _itself():
    if os.path.exists("/.flatpak-info"):        # when FreeCAD ends there, whatever it has started ends as well
        return ""
    file = QtCore.QCoreApplication.applicationFilePath()
    if MAC and ".app/" in file:
        first = os.path.join(file.split(".app/")[0] + ".app", "Contents", "MacOS", "FreeCAD")
        file = first if os.path.exists(first) else file
    return _image() or (file if os.path.exists(file) else "")


class _Open:
    """The open designs: their files and how one looks at them. Also hears of those that get a file while the program closes."""

    def __init__(self):
        active = App.ActiveDocument
        self.files = {}
        for name, d in App.listDocuments().items():
            g = Gui.getDocument(name)
            views = g.mdiViewsOfType("Gui::View3DInventor") if g else ()
            self.files[name] = {"file": d.FileName, "camera": views[0].getCamera() if views else "", "active": d is active or bool(active) and active.Name == name}

    def slotFinishSaveDocument(self, d, file):
        if d.Name in self.files:
            self.files[d.Name]["file"] = file

    def saved(self):
        return [x for x in self.files.values() if x["file"] and os.path.exists(x["file"])]


WAIT = 'n=0; while kill -0 "$1" 2>/dev/null && [ $n -lt 900 ]; do sleep .1; n=$((n + 1)); done\n'
BEGIN = 'exec "$2"\n' if guest.here or not MAC else 'open "$2"\n'
# the same for Windows, with the Python that FreeCAD brings: wait until the program has ended, then begin
WINDOWS_WAIT = ("import ctypes, subprocess, sys; k = ctypes.windll.kernel32; k.OpenProcess.restype = ctypes.c_void_p; h = k.OpenProcess(0x100000, 0, int(sys.argv[1])); "
                "h and k.WaitForSingleObject(ctypes.c_void_p(h), 90000); subprocess.Popen(sys.argv[2:])")
PUT = 'bash "$3" >"$4" 2>&1; echo "exit $?" >>"$4"\n'


def restart(installer=None):
    """Closes the program and starts it again; `installer` works in between. FreeCAD asks about designs that are not saved: whoever says no there, stays."""
    start, me = starter(), str(os.getpid())
    if not start:
        return False
    designs = _Open()
    App.addDocumentObserver(designs)
    try:
        closed = Gui.getMainWindow().close()
    finally:
        App.removeDocumentObserver(designs)
    if not closed:
        return False
    files = designs.saved()
    set_pref("Reopen", json.dumps({"at": int(time.time()), "files": files}) if files else "")
    guest.leave()
    App.saveParameter()
    if guest.here:
        python = os.path.join(os.path.dirname(start), "python.exe")
        run = ["/bin/sh", "-c", WAIT + BEGIN, "eksen", me, start] if not WINDOWS else [python, "-I", "-c", WINDOWS_WAIT, me, start] if os.path.exists(python) else [start]
        env = {**outside(), **{k: v for k, v in os.environ.items() if k.startswith("FREECAD_")}} if _image() else dict(os.environ)
        launch(run, env)
        return True
    if WINDOWS:
        run = [installer, f"/update={me}"] if installer else [start, f"/wait={me}"]
    else:
        run = ["/bin/sh", "-c", WAIT + (PUT if installer else "") + BEGIN, "eksen", me, start] + ([installer, place("result.txt")] if installer else [])
    launch(run)
    return True


def launch(words, env=None):
    more = {"creationflags": subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP} if WINDOWS else {"start_new_session": True}
    subprocess.Popen(words, env=env or outside(), stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, close_fds=True, cwd=os.path.expanduser("~"), **more)


def reopen():
    """After a restart of our own: the designs that were open, seen as before."""
    text = pref("Reopen", "")
    if not text:
        return
    set_pref("Reopen", "")
    try:
        was = json.loads(text)
        if abs(time.time() - was["at"]) > 3600:
            return
        front = None
        for x in was["files"]:
            if not os.path.exists(x["file"]):
                continue
            d = App.openDocument(x["file"])
            views = Gui.getDocument(d.Name).mdiViewsOfType("Gui::View3DInventor")
            if views and x["camera"]:
                views[0].setCamera(x["camera"])
            front = d if x["active"] else front
        if front is not None:
            App.setActiveDocument(front.Name)
            Gui.activateView("Gui::View3DInventor", False)
    except Exception:
        complain("opening the designs again")


# ---------------------------------------------------------------- asking, fetching, making ready
class Updates(QtCore.QObject):
    """state: "" nothing known, "asking", "newest" this is the newest, "new" there is one, "fetching", "ready" to be put in place, "trouble"."""
    changed = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.state, self.found, self.part, self.trouble, self.quiet = "", {}, -1.0, "", True
        self.net = self.reply = self.work = None
        self.after = {"freecad": pref("NewFreeCAD", "")}
        self.clock = QtCore.QTimer(self)
        self.clock.setInterval(6 * 3600 * 1000)
        self.clock.timeout.connect(guard(self.daily))
        self.look = QtCore.QTimer(self)
        self.look.setInterval(250)
        self.look.timeout.connect(guard(self._grown))
        self.growing = None

    def _set(self, state, trouble=""):
        self.state, self.trouble = state, trouble
        self.changed.emit()

    def possible(self):
        """Whether this copy was put here by our installer, so that a new one can take its place."""
        return bool(own()[1] and not guest.here and starter())

    @property
    def freecad(self):
        """A FreeCAD that is newer than the one at work, or nothing."""
        n = self.after["freecad"]
        return n if n and newer(n, ".".join(App.Version()[:2])) else ""

    # ---- once a day
    def begin(self):
        """A moment after the start: what is known from the last time, how an update went, and the daily question."""
        version, mark = own()
        last = pref("LastVersion", "")
        if version != last:
            set_pref("LastVersion", version)
        self._result(version, last)
        if mark or guest.here:
            self.clock.start()
            self.daily()

    def _result(self, version, last):
        from .shell import shell
        text = ""
        try:
            with open(place("result.txt"), encoding="utf-8", errors="replace") as f:
                text = f.read()
        except OSError:
            pass
        if self.state not in ("fetching", "ready"):      # someone was quicker than this first look: that one is needed
            shutil.rmtree(place(), ignore_errors=True)
        lines = [x.strip() for x in text.splitlines() if x.strip()]
        if lines and lines[-1] != "exit 0":
            App.Console.PrintWarning("The update of FreeCAD Eksen did not work out:\n" + text + "\n")
            shell.say(tr("Güncelleme olmadı, önceki sürümle devam ediyorsun."), "uyari", action=tr("Ayrıntı"), run=lambda: self._trouble(lines[-2] if len(lines) > 1 else ""), ms=12000)
        elif last and newer(version, last):
            shell.say(tr("Artık {} sürümündesin.").format(version), "tamam", action=tr("Yenilikler"), run=show, ms=12000)

    def _trouble(self, text):
        self._set("trouble", text)
        show()

    def daily(self):
        if not pref("UpdateCheck", True) or not pref("Welcomed", False) or self.state in ("asking", "fetching", "ready"):
            return
        try:
            known = json.loads(pref("UpdateFound", "") or "{}")
        except ValueError:
            known = {}
        if known and newer(known.get("version", ""), own()[0]):
            self.found = known
            self._set("new")
        if abs(time.time() / 60 - pref("UpdateAsked", 0)) > DAY:
            self.ask(quiet=True)

    def ask(self, quiet=False):
        if self.state in ("asking", "fetching", "ready"):
            return
        self.quiet, self.was = quiet, self.state
        if not quiet:
            self._set("asking")
        self._get(SOURCE + "/latest.json", self._answer)
        self._get(FREECAD, self._freecad, follow=False)

    def _get(self, url, done, follow=True):
        from PySide6 import QtNetwork
        N = QtNetwork.QNetworkRequest
        if self.net is None:
            self.net = QtNetwork.QNetworkAccessManager(self)
        r = N(QtCore.QUrl(url))
        r.setHeader(N.KnownHeaders.UserAgentHeader, "FreeCAD-Eksen")        # nothing else is told
        r.setAttribute(N.Attribute.RedirectPolicyAttribute, N.RedirectPolicy.NoLessSafeRedirectPolicy if follow else N.RedirectPolicy.ManualRedirectPolicy)
        r.setTransferTimeout(30000)
        reply = self.net.get(r)
        reply.finished.connect(guard(lambda: (done(reply), reply.deleteLater())))
        return reply

    def _error(self, reply):
        E = type(reply.error())
        return "" if reply.error() == E.NoError else tr("Henüz yayımlanmış bir sürüm yok.") if reply.error() == E.ContentNotFoundError else tr("GitHub'a ulaşılamadı. İnternet bağlantısı var mı?")

    def _answer(self, reply):
        trouble = self._error(reply)
        if not trouble:
            try:
                found = json.loads(bytes(reply.readAll()))
                version, (total, size) = found["version"], found["files"][FILE]
                if not re.fullmatch(r"\d+(\.\d+){1,3}", version) or not re.fullmatch(r"[0-9a-f]{64}", total) or not 0 < size < 1 << 30:
                    raise ValueError(version)
            except (ValueError, KeyError, TypeError):
                trouble = tr("GitHub'dan beklenmedik bir yanıt geldi.")
        if trouble:
            if not self.quiet:
                self._set("trouble", trouble)
            return
        set_pref("UpdateAsked", int(time.time() / 60))
        if newer(version, own()[0]):
            self.found = found
            set_pref("UpdateFound", json.dumps(found))
            self._set("new")
        else:
            set_pref("UpdateFound", "")
            self._set("newest")

    def _freecad(self, reply):
        """The page of the newest release leads to its number: .../releases/tag/26.3"""
        from PySide6 import QtNetwork
        to = reply.attribute(QtNetwork.QNetworkRequest.Attribute.RedirectionTargetAttribute)
        m = re.search(r"/tag/v?(\d+(\.\d+)+)$", to.toString() if to is not None else "")
        if m and m[1] != self.after["freecad"]:
            self.after["freecad"] = m[1]
            set_pref("NewFreeCAD", m[1])
            self.changed.emit()

    # ---- the new version
    def fetch(self):
        if self.state not in ("new", "trouble") or not self.found or not self.possible():
            return
        self.quiet, self.part = False, 0.0
        self._set("fetching")
        shutil.rmtree(place(), ignore_errors=True)
        os.makedirs(place())
        self.sum, self.have = hashlib.sha256(), 0
        self.file = open(place(FILE), "wb")
        self.reply = self._get(f"{SOURCE}/{FILE}", self._fetched)
        self.reply.readyRead.connect(guard(self._more))

    def _more(self):
        data = bytes(self.reply.readAll())
        self.file.write(data)
        self.sum.update(data)
        self.have += len(data)
        self.part = min(1.0, self.have / self.found["files"][FILE][1]) * (.98 if WINDOWS else .3)
        self.changed.emit()

    def _fetched(self, reply):
        if reply.isOpen():
            self._more()
        self.file.close()
        trouble = self._error(reply)
        if not trouble and self.sum.hexdigest() != self.found["files"][FILE][0]:
            trouble = tr("İnen dosya bozuk. Yeniden dener misin?")
        if trouble:
            return self._set("trouble", trouble)
        if WINDOWS:
            return self._ready()        # the setup shows itself how far it is
        with tarfile.open(place(FILE)) as t:
            t.extractall(place("pack"), filter="data")
        self.said = ""
        self.work = QtCore.QProcess(self)
        env = QtCore.QProcessEnvironment()
        for k, v in outside().items():
            env.insert(k, v)
        self.work.setProcessEnvironment(env)
        self.work.readyReadStandardOutput.connect(guard(self._heard))
        self.work.finished.connect(guard(self._prepared))
        self.work.errorOccurred.connect(guard(lambda e: self._set("trouble", tr("Kurucu başlatılamadı.")) if e == QtCore.QProcess.ProcessError.FailedToStart else None))
        self.work.start("bash", [self.script(), "prepare"])

    @staticmethod
    def script():
        return place("pack", "mac.sh" if MAC else "linux.sh")

    def _heard(self):
        """The installer tells which file grows, and how large it will be: "@fetch 767343096 /…/FreeCAD.AppImage"."""
        for line in bytes(self.work.readAllStandardOutput()).decode(errors="replace").splitlines():
            m = re.match(r"@fetch (\d+) (.+)", line)
            if m:
                self.growing = m[2], int(m[1])
                self.look.start()
            elif line.startswith("@unpack"):
                self.growing, self.part = None, .92
                self.look.stop()
                self.changed.emit()

    def _grown(self):
        if self.growing and os.path.exists(self.growing[0]):
            self.part = .3 + .6 * min(1.0, os.path.getsize(self.growing[0]) / self.growing[1])
            self.changed.emit()

    def _prepared(self, code, _status):
        self.look.stop()
        self.growing = None
        if code == 0:
            return self._ready()
        lines = [x for x in bytes(self.work.readAllStandardError()).decode(errors="replace").splitlines() if x.strip()]
        self._set("trouble", lines[-1].strip() if lines else tr("Kurucu başlatılamadı."))

    def _ready(self):
        from .shell import shell
        self.part = 1.0
        self._set("ready")
        shell.say(tr("{} hazır.").format(self.found["version"]), "tamam", action=tr("Yeniden başlat"), run=self.install, ms=15000)

    def install(self):
        return self.state == "ready" and restart(place(FILE) if WINDOWS else self.script())


updates = None


def begin(parent):
    global updates
    updates = Updates(parent)
    return updates


def show():
    """The page with everything about versions."""
    from . import settings
    from .shell import shell
    settings.close()
    settings.Settings(shell.box).open("update")
