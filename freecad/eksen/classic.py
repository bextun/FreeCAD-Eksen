"""FreeCAD's own bars and panels. They stay out of sight, whatever brings them back: a workbench, FreeCAD's settings window, a saved
window. What a person asks for by name or key is shown, and stays until they close it. The task panel lives in our card."""
import sys

import FreeCADGui as Gui
from PySide6 import QtCore, QtWidgets
from PySide6.QtCore import QEvent, Qt

from . import commands
from .core import Later, guard, params, tr

DIRECT = Qt.FindChildOption.FindDirectChildrenOnly
KEEP, MET = "eksenKeep", "eksenMet"      # properties of these parts: a person wants it; we listen to it


class Classic(QtCore.QObject):
    def __init__(self, shell):
        super().__init__(shell)
        self.shell, self.mw, self.before = shell, shell.mw, None
        self.again = Later(self.hide, 0, self)
        self.gliding, self.twice, self.over = QtCore.QTimer(self), False, False
        self.gliding.setSingleShot(True)
        self.gliding.setInterval(1800)
        self.gliding.timeout.connect(guard(self._arrived))
        self.way_back = QtCore.QTimer(self)
        self.way_back.setInterval(350)
        self.way_back.timeout.connect(guard(self._back))
        # Where FreeCAD's panels were when it was closed. It would put its task panel back there, out of our card, to the edge of the window.
        params("MainWindow").RemString("MainWindowState")
        self.mw.installEventFilter(self)

    def stop(self):
        """FreeCAD's own window again."""
        self.over = True
        self.again.stop()
        self.mw.removeEventFilter(self)

    def eventFilter(self, w, e):
        t = e.type()
        if w is not self.mw:
            if t in (QEvent.Type.Show, QEvent.Type.ParentChange) or t == QEvent.Type.HideToParent and w is self.shell.card.host.dock:
                self.again()
        elif t == QEvent.Type.ChildAdded:
            self.again()
        elif t == QEvent.Type.WindowStateChange and self.mw.isFullScreen() and not e.oldState() & Qt.WindowState.WindowFullScreen:
            self.shell.say(tr("Tam ekran. F11 ile geri dönersin."), "ekran", ms=5000)
        return False

    def hide(self):
        """Everything that nobody asked for."""
        if self.over:
            return
        card = self.shell.card
        card.attach(self.mw)
        for part in self._parts() + [card.host.dock]:
            if part is None:
                continue
            if not part.property(MET):
                self._meet(part)
            if not part.isHidden() and not part.property(KEEP):
                part.hide()
        self.mw.menuBar().setFixedHeight(0)     # still there, so that every shortcut keeps working
        self.mw.statusBar().hide()

    def _parts(self):
        return [w for c in (QtWidgets.QToolBar, QtWidgets.QDockWidget) for w in self.mw.findChildren(c, options=DIRECT)]

    def _meet(self, part):
        """Seen for the first time: from now on we hear when it shows up."""
        part.setProperty(MET, True)
        part.installEventFilter(self)

    def chosen(self, action):
        """A person picked something in FreeCAD's menus: one of its panels or bars, perhaps."""
        for part in self._parts():
            if part.toggleViewAction() == action:
                part.setProperty(KEEP, action.isChecked())
        self.again()

    def quiet(self):
        """Takes away what does not fit into our window. Called when FreeCAD's commands are there."""
        for id in Gui.listCommands():
            if not commands.usable(id):
                for a in Gui.Command.get(id).getAction() or ():
                    a.setVisible(False)     # gone from the menus, and its keys with it
        c = Gui.Command.get("Std_ToggleBottomPanels")
        for a in c.getAction() or () if c is not None else ():
            a.triggered.connect(guard(lambda *_: self._bottom()))

    def _bottom(self):
        """Ctrl+0 shows or hides what is below; that is a wish as well."""
        for d in self.mw.findChildren(QtWidgets.QDockWidget, options=DIRECT):
            if self.mw.dockWidgetArea(d) == Qt.DockWidgetArea.BottomDockWidgetArea:
                d.setProperty(KEEP, not d.isHidden())

    def _arrived(self):
        if self.twice:
            self.large()

    def _back(self):
        """macOS gives the window another size than it had, and does not listen before it has arrived: asked for until it is so."""
        now, was = self.mw.geometry(), self.before
        near = max(abs(now.x() - was.x()), abs(now.y() - was.y()), abs(now.width() - was.width()), abs(now.height() - was.height())) < 4
        self.rounds += 1
        self.calm = self.calm + 1 if near else 0
        if self.calm > 3 or self.rounds > 16:
            self.way_back.stop()
        elif not near and self.rounds > 2:
            self.mw.setGeometry(was)

    def large(self):
        """The whole window on the whole screen, and back to what it was."""
        W, now = Qt.WindowState, self.mw.windowState()
        if sys.platform != "darwin":
            self.mw.setWindowState(now ^ W.WindowFullScreen)
            return
        if self.gliding.isActive():     # macOS does not listen while the window is on its way: then once it has arrived
            self.twice = not self.twice
            return
        self.twice = False
        self.gliding.start()
        if now & W.WindowFullScreen:
            self.mw.setWindowState(W.WindowNoState)
            if self.before is not None:
                self.rounds = self.calm = 0
                self.way_back.start()
        else:
            if not self.way_back.isActive():
                self.before = QtCore.QRect(self.mw.geometry())
            self.way_back.stop()
            self.mw.setWindowState(W.WindowFullScreen)
