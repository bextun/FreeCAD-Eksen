"""The window around FreeCAD's model area: header, ribbon, tree, time line, and the stage with everything that floats."""
import importlib
import os
import re
import sys

import FreeCADGui as Gui
from PySide6 import QtCore, QtGui, QtWidgets
from PySide6.QtCore import QEvent, Qt

from . import commands, guest, icons, layouts, preferences, state, theme, updates, words
from .core import Later, complain, guard, keys, params, path, soon, tr
from .events import bus
from .theme import T
from .widgets import Toast

shell = None    # the one shell of this program
ID = "io.github.bextun.FreeCADEksen"


class Stage(QtWidgets.QWidget):
    """FreeCAD's windows (3D view, drawing, table) and, above them, our cards."""

    def __init__(self, mdi):
        super().__init__()
        self.mdi = mdi
        mdi.setParent(self)
        self.setObjectName("eksenStage")
        self.setMinimumSize(320, 240)
        self.floating = []      # objects with place(): called whenever the room changes

    def add(self, part):
        self.floating.append(part)
        return part

    def resizeEvent(self, _):
        self.mdi.setGeometry(self.rect())
        self.place()

    def place(self):
        for part in self.floating:
            try:
                part.place()
            except Exception:
                complain(f"placing {type(part).__name__}")


class Shell(QtCore.QObject):
    def __init__(self, mw):
        super().__init__(mw)
        self.mw, self.box, self.mdi, self.classic, self.ready = mw, None, None, None, False
        self.last_command, self._hint, self._tool, self._assembly = None, None, None, None

    # ---- building
    def build(self):
        from .header import Header
        from .ribbon import Ribbon
        from .timeline import Timeline
        from .tree import Tree
        layouts.start()
        self.updates = updates.begin(self)
        mw = self.mw
        mdi = self.mdi = mw.takeCentralWidget()
        self.stage = Stage(mdi)
        self.header, self.ribbon, self.tree, self.timeline = Header(mdi), Ribbon(), Tree(), Timeline()
        self.box = QtWidgets.QWidget()
        self.box.setObjectName("eksenShell")
        grid = QtWidgets.QGridLayout(self.box)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setSpacing(0)
        grid.addWidget(self.header, 0, 0, 1, 2)
        grid.addWidget(self.ribbon, 1, 0, 1, 2)
        grid.addWidget(self.tree, 2, 0)
        grid.addWidget(self.stage, 2, 1)
        grid.addWidget(self.timeline, 3, 0, 1, 2)
        grid.setColumnStretch(1, 1)
        grid.setRowStretch(2, 1)
        mw.setCentralWidget(self.box)
        self.box.show()     # without this FreeCAD's area does not notice which of its windows is active
        mdi.show()
        self._thin_tabs()
        self.toast = self.stage.add(Toast(self.stage))
        self.parts()
        self.hear()
        mdi.subWindowActivated.connect(guard(lambda *_: bus.view.emit()))
        mdi.subWindowActivated.connect(lambda sub: self.flows.jobs.fit_page(sub))
        bus.theme.connect(self._thin_tabs)
        bus.listen()
        self.ready = True

    def fold(self):
        """Building it did not work out: FreeCAD's window as it was."""
        if self.classic is not None:
            self.classic.stop()
        if self.mdi is not None and self.mw.centralWidget() is not self.mdi:
            self.mw.setCentralWidget(self.mdi)
            self.mdi.show()
            bar = self.mdi.findChild(QtWidgets.QTabBar, "mdiAreaTabBar") or self.mdi.findChild(QtWidgets.QTabBar)
            if bar is not None:
                bar.setStyleSheet("")

    def parts(self):
        """Everything that floats over the model."""
        from . import cards, chooser, classic, flows, handles, hands, palette, place, printing, ring, sheets, start, valuebox, viewport, voice
        self.flows, self.classic = flows, classic.Classic(self)
        self.cube, self.nav = viewport.begin(self.stage)
        self.plate = printing.Plate()
        self.prompt = self.stage.add(chooser.Prompt(self.stage))
        self.planes, self.faces = chooser.PlaneChooser(self.stage), chooser.FaceChooser(self.stage)
        self.place = place.Place(self.stage)
        self.card = self.stage.add(cards.TaskCard(self.stage))
        self.value = self.stage.add(valuebox.ValueBox(self.stage, self.card))
        self.ring, self.palette = ring.Ring(self.stage), self.stage.add(palette.Palette(self.stage))
        self.hints = self.stage.add(chooser.Hint(self.stage))
        self.start = self.stage.add(start.Start(self.stage, self.mdi))
        self.sheets = {}
        self.hands, self.voice = hands.Hands(self), voice.Voice(self)
        self.arrows = handles.begin(self)
        self.header.menu_wanted.connect(guard(sheets.main_menu))
        self.header.search_wanted.connect(guard(self.search_top))
        bus.editing.connect(guard(self._editing))
        bus.task.connect(guard(self._task))

    def _thin_tabs(self):
        """The tabs of the open designs are in our header; FreeCAD's own row of tabs shrinks to nothing."""
        bar = self.mdi.findChild(QtWidgets.QTabBar, "mdiAreaTabBar") or self.mdi.findChild(QtWidgets.QTabBar)
        if bar is not None:
            bar.setFocusPolicy(Qt.FocusPolicy.NoFocus)      # nobody sees it, so it must not get the keys
            bar.setStyleSheet("QTabBar{max-height:0;min-height:0;border:0} QTabBar::tab{max-height:0;min-height:0;height:0;padding:0;margin:0;border:0}")
            self.mdi.setTabPosition(QtWidgets.QTabWidget.TabPosition.North)     # makes the area lay itself out anew
            self.mdi.setTabPosition(QtWidgets.QTabWidget.TabPosition.South)

    def greet(self):
        """The window is there: the first time a welcome, after a restart of our own the designs that were open."""
        from . import welcome
        self.classic.quiet()
        updates.reopen()
        welcome.first()
        soon(self.updates.begin, 4000)
        soon(guest.arrived, 4000)
        if guest.here:
            self.learn = _Learn(self)

    def hear(self):
        """Tells us when another workbench is there. Every time an assembly was open, FreeCAD 26.3 leaves a listener of its own behind, which outlives
        the assembly and then crashes FreeCAD; so this is called again whenever one was closed. Apart from us only FreeCAD's menu of workbenches
        listens, and that we keep right ourselves."""
        QtCore.QObject.disconnect(self.mw, QtCore.SIGNAL("workbenchActivated(QString)"), None, None)
        self.mw.workbenchActivated.connect(guard(self._workbench))

    def _workbench(self, name):
        c = Gui.Command.get("Std_Workbench")
        for a in c.getAction() or () if c is not None else ():
            if a.objectName() == name:
                a.setChecked(True)
        self.classic.hide()
        self.classic.again()    # once more when FreeCAD is done: some bars come late
        bus.workbench.emit(name)

    # ---- small services for the commands
    def recent(self, command):
        """Remembers what is used: for the ring, the search and the highlight in the ribbon."""
        if command.id == "Std_Measure" or not command.id.startswith("Std_") and command.id not in (
                "y.finish", "y.home", "y.fullscreen", "y.visible", "y.settings", "y.keys", "y.theme", "y.params", "y.classictree", "y.views", "y.orbit", "y.pan", "y.look", "y.grid", "y.projection", "y.origin", "y.sketches",
                "y.edit", "y.repeat", "y.shapes", "y.bed", "y.printcheck", "y.slicer", "y.stl", "y.3mf", "y.facedxf", "y.facesvg", "y.welcome", "y.update"):       # worth doing once more
            self.last_command = command
        if not command.id.startswith(("Std_View", "Std_Undo", "Std_Redo")):
            self.palette.used(command.id)

    def then_in_sketch(self, id):
        """The tool to start as soon as the sketch is open."""
        self._tool = id

    def sketch_left(self, sketch):
        """A sketch was closed: what comes next is one click away."""
        if sketch.GeometryCount and not state.users(sketch):
            Gui.Selection.addSelection(sketch)
            if self.flows.closed(sketch):
                c = commands.get("y.extrude")
                self.say(tr("Eskiz hazır."), "tamam", action=f"{c.name} ({keys(c.key)})" if c.key else c.name, run=lambda: self.flows.run("y.extrude"), ms=6000)

    def _task(self):
        self.flows.card_opened(self.card.panel)
        if not state.in_sketch():
            d = self.card.dialog
            self.ribbon.mark("" if d is None else d.command.id if d.command is not None else self.card.icon)
        if self.card.dialog is not None:
            self.toast.hide()
        else:
            soon(self.flows.card_closed)

    def _editing(self, vp):
        if vp is None and self._assembly is not None:
            self.hear()
            state.assembly_left(self._assembly)
        self._assembly = state.open_object() if vp is not None and vp.TypeId == "AssemblyGui::ViewProviderAssembly" else None
        if state.in_sketch():
            soon(self.flows.show_modes)
        if vp is None:
            self._tool = None
        elif self._tool and state.in_sketch():
            id, self._tool = self._tool, None
            soon(lambda: self.flows.run(id), 60)

    def hint(self):
        """FreeCAD's hints for the tool that is drawing; empty when no tool is active."""
        if self._hint is None:
            self._hint = self.mw.statusBar().findChild(QtWidgets.QLabel, "hintLabel")
        return self._hint.text() if self._hint is not None else ""

    def show_hint(self):
        text = self.hint() if state.in_sketch() else ""
        self.hints.show_text(text)
        if state.in_sketch():
            self.ribbon.mark(self.last_command.id if text and self.last_command is not None else "")

    def search_here(self):
        p = self.stage.mapFromGlobal(QtGui.QCursor.pos())
        self.palette.open(p if self.stage.rect().contains(p) else None)

    def search_top(self, box):
        p = box.mapTo(self.box, QtCore.QPoint(box.width(), 0)).x() - self.stage.x()
        self.palette.open(QtCore.QPoint(p - 420, 36))

    def window(self, name):
        from . import settings, sheets
        if name == "classictree":
            sheets.dock("Model")
            return
        if name in ("settings", "keys"):
            settings.close() or settings.Settings(self.box).open("keys" if name == "keys" else None)
            return
        if name not in self.sheets:
            self.sheets[name] = self.stage.add(sheets.SHEETS[name](self.stage))
        self.sheets[name].toggle()

    def say(self, *a, **k):
        from .pages import Page
        self.toast.over(Page.front[-1] if Page.front else self.stage)
        self.toast.say(*a, **k)


class _FirstShow(QtCore.QObject):
    """Waits for the main window to appear, so that nothing of the classic window is ever seen."""

    def eventFilter(self, w, e):
        if e.type() == QEvent.Type.Show and not e.spontaneous():
            w.removeEventFilter(self)
            shell.classic.hide()
            shell.classic.again()
            soon(shell.greet, 60)
            self.deleteLater()
        return False


class _Questions(QtCore.QObject):
    """FreeCAD asks before it closes a design. The answer that throws the work away carries a red trash."""

    def eventFilter(self, _, e):
        if e.type() == QEvent.Type.WindowBlocked:
            self.dress()
            soon(self.dress)
        return False

    @guard
    def dress(self):
        box = QtWidgets.QApplication.activeModalWidget()
        for b in box.buttons() if isinstance(box, QtWidgets.QMessageBox) else ():
            if box.buttonRole(b) == QtWidgets.QMessageBox.ButtonRole.DestructiveRole and b.icon().isNull():
                b.setIcon(icons.icon("cop", theme.SEMANTIC[T.dark]["cut"][1]))


class _Learn(QtCore.QObject):
    """FreeCAD's add-on manager puts a new version in place while the old one runs. So all of this one is read soon after the start, a file at a time;
    what is opened later then still fits together."""

    def __init__(self, parent):
        super().__init__(parent)
        self.names = sorted(f[:-3] for f in os.listdir(path()) if f.endswith(".py") and f not in ("__init__.py", "init_gui.py", "profile.py") and f"{__package__}.{f[:-3]}" not in sys.modules)
        self.clock = QtCore.QTimer(self)
        self.clock.setInterval(120)
        self.clock.timeout.connect(guard(self.next))
        soon(self.clock.start, 2000)

    def next(self):
        if self.names:
            importlib.import_module("." + self.names.pop(0), __package__)
        else:
            self.clock.stop()


class _Title(QtCore.QObject):
    """FreeCAD writes its own name behind the name of the design; the window should carry ours."""

    def eventFilter(self, w, e):
        if e.type() == QtCore.QEvent.Type.WindowTitleChange:
            self.put(w)
        return False

    @staticmethod
    def put(w):
        title = re.sub(r"FreeCAD(?! Eksen)( \d[\w.]*)?", "FreeCAD Eksen", w.windowTitle())
        if title != w.windowTitle():
            w.setWindowTitle(title)


def begin():
    """Called once by init_gui.py, before the main window is shown."""
    for name in ("Colors", "Decorations", "Dimensions", "Files", "General", "Labels", "PAT", "Standards", "debug"):
        params("Mod/TechDraw/" + name)      # FreeCAD computes drawings beside the program and would make these groups there; two at once make it crash
    global shell
    mw = Gui.getMainWindow()
    if not guest.here:      # a program of its own, with its own icon in the task bar
        QtGui.QGuiApplication.setDesktopFileName(ID)
        if sys.platform == "win32":
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(ID)
        QtWidgets.QApplication.setWindowIcon(QtGui.QIcon(path("brand", "eksen.ico" if sys.platform == "win32" else "eksen.svg")))
    theme.follow()
    QtGui.QGuiApplication.styleHints().colorSchemeChanged.connect(guard(lambda _: theme.follow()))
    theme.apply_app(T.dark)
    words.Words(mw)
    preferences.watch()
    shell = Shell(mw)
    try:
        shell.build()
    except Exception:
        shell.fold()
        raise
    shell.first = _FirstShow(mw)
    mw.installEventFilter(shell.first)
    shell.title = _Title(mw)
    mw.installEventFilter(shell.title)
    shell.title.put(mw)
    shell.questions = _Questions(mw)
    mw.installEventFilter(shell.questions)
