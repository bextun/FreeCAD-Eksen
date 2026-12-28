"""Mouse and keys over the model: choosing a plane, turning with the left button, touch pad, ring, one-letter commands."""
from PySide6 import QtCore, QtGui, QtWidgets
from PySide6.QtCore import QEvent, Qt

import FreeCADGui as Gui

from . import commands, state
from .camera import camera
from .core import Later, complain, pref, soon
from .events import bus

E, B, M = QEvent.Type, Qt.MouseButton, Qt.KeyboardModifier
SOLID = ("y.sketch", "y.extrude", "PartDesign_Hole", "PartDesign_Fillet", "PartDesign_Chamfer", "y.move", "Std_Measure", "Std_SetAppearance", "y.visible", "Std_ViewFitAll")
SKETCH = ("y.line", "Sketcher_CreateRectangle", "Sketcher_CreateCircle", "Sketcher_Create3PointArc", "Sketcher_Dimension", "Sketcher_Trimming", "Sketcher_Offset",
          "Sketcher_Translate", "Sketcher_Projection", "Sketcher_ToggleConstruction")
WHILE_DRAWING = "LCDTX"     # the other letters belong to the tool that is drawing (M changes its way of working, …)


class SheetKeys(QtCore.QObject):
    def eventFilter(self, w, e):
        if e.type() in (E.ShortcutOverride, E.KeyPress) and e.key() == Qt.Key.Key_S and not e.modifiers() and pref("Letters", True):
            e.accept()
            if e.type() == E.KeyPress and not e.isAutoRepeat():
                self.parent().shell.search_here()
            return True
        return False


class Hands(QtCore.QObject):
    def __init__(self, shell):
        super().__init__(shell)
        self.shell, self.viewer, self.gl, self.last, self.press, self.right = shell, None, None, None, None, None
        self.passing = False
        self.solid, self.drawing = ({commands.get(i).key: i for i in ids if commands.get(i) and len(commands.get(i).key) == 1} for ids in (SOLID, SKETCH))
        self.sheet = SheetKeys(self)
        shell.tree.rows.installEventFilter(self)
        self.hint = Later(shell.show_hint, 60, self)
        bus.editing.connect(self.hint)
        bus.view.connect(self.attach)
        bus.document.connect(self.attach)
        self.attach()

    def attach(self):
        """Listens to the 3D view that is in front."""
        s = self.shell.mdi.currentSubWindow()       # also while another program is in front: then none is active
        page = s.widget().findChild(QtWidgets.QGraphicsView) if s is not None and s.widget() is not None and state.view() is None else None
        if page is not None and not page.property("eksenHands"):       # on a drawing sheet: S for the search; the other keys are FreeCAD's
            page.setProperty("eksenHands", True)
            page.installEventFilter(self.sheet)
            page.viewport().installEventFilter(self.sheet)
        viewer = s.widget().findChild(QtWidgets.QGraphicsView) if s is not None and s.widget() is not None and state.view() is not None else None
        if viewer is self.viewer:
            return
        self.viewer, self.gl = viewer, viewer.viewport() if viewer is not None else None
        if viewer is not None and not viewer.property("eksenHands"):
            viewer.setProperty("eksenHands", True)
            viewer.installEventFilter(self)
            viewer.viewport().installEventFilter(self)
            viewer.viewport().setMouseTracking(True)
            state.view().setPopupMenuEnabled(False)

    def eventFilter(self, w, e):
        t = e.type()
        try:
            if self.passing and t in (E.MouseButtonPress, E.MouseButtonRelease):
                self.passing = t == E.MouseButtonPress
                return False
            if t in (E.MouseMove, E.MouseButtonPress, E.MouseButtonRelease):
                return self._mouse(t, e)
            if t == E.Wheel:
                return self._wheel(e)
            if t == E.NativeGesture:
                return self._pinch(e)
            if t == E.ShortcutOverride:
                if self._letter(e) is not None or self._digit(e):
                    e.accept()
                    return True
            elif t == E.KeyPress:
                return self._key(e) if w is self.viewer or w is self.gl else self._start(e)
        except Exception:
            complain("mouse and keys")
        return False

    # ---- mouse
    def _mouse(self, t, e):
        pos, sh = e.position(), self.shell
        if t != E.MouseMove and state.in_sketch():
            self.hint.again()
        if t == E.MouseButtonPress:
            sh.ring.close()
            sh.palette.close()
        mode = sh.nav.active
        if mode and (e.button() == B.LeftButton or e.buttons() & B.LeftButton):
            if t == E.MouseButtonPress:
                self.last = pos
            elif t == E.MouseMove and self.last is not None:
                d, self.last = pos - self.last, pos
                camera.orbit(d.x() * .5, d.y() * .5) if mode == "orbit" else camera.pan(d.x(), d.y())
            else:
                self.last = None
            return True
        if sh.planes.active:
            if t == E.MouseMove and not e.buttons():
                return sh.planes.move(pos)
            if e.button() == B.LeftButton:
                if t == E.MouseButtonPress:
                    self.press = pos
                elif self.press is not None and (pos - self.press).manhattanLength() < 6:
                    self.press = None
                    sh.planes.click(pos)
                return True
            if t == E.MouseButtonPress and e.button() == B.RightButton:
                sh.planes.stop()
                return True
        if (e.button() == B.RightButton or self.right is not None and t == E.MouseMove) and self._right(t, e):
            return True
        if t == E.MouseButtonRelease and e.button() == B.LeftButton and sh.value.isVisible():
            QtCore.QTimer.singleShot(0, sh.value.take_focus)
        return False

    def _drop_ring(self):
        if self.shell.ring.pulling:
            self.right = False
        self.shell.ring.close()

    def native_menu(self, at):
        """FreeCAD's own right button menu, whole: it gets the click that we keep from it otherwise. `at` is a point of the stage."""
        view, pos = state.view(), QtCore.QPointF(self.gl.mapFrom(self.shell.stage, at.toPoint()))
        view.setPopupMenuEnabled(True)
        self.passing = True
        try:
            for t, held in ((E.MouseButtonPress, B.RightButton), (E.MouseButtonRelease, B.NoButton)):
                QtWidgets.QApplication.sendEvent(self.gl, QtGui.QMouseEvent(t, pos, QtCore.QPointF(self.gl.mapToGlobal(pos.toPoint())), B.RightButton, held, Qt.KeyboardModifier.NoModifier))
        finally:
            self.passing = False
            view.setPopupMenuEnabled(False)

    def _right(self, t, e):
        """Right button: the ring. While a tool is drawing it ends the tool, as FreeCAD does it."""
        ring, at = self.shell.ring, QtCore.QPointF(self.gl.mapTo(self.shell.stage, e.position().toPoint()))
        if t == E.MouseButtonPress:
            if e.buttons() != B.RightButton or self.shell.flows.tool_active():
                return False
            self.right = at
        elif self.right is None:
            return False
        elif self.right is False:       # given up with a key: letting go must not open anything any more
            if t == E.MouseButtonRelease:
                self.right = None
        elif t == E.MouseMove:
            if not ring.pulling and (at - self.right).manhattanLength() > 14:
                ring.open(self.right, pulling=True)
            if ring.pulling:
                ring.track(at)
        else:
            self.right = None
            ring.release() if ring.pulling else ring.open(at)
        return True

    def _wheel(self, e):
        """Two fingers on a touch pad move the picture, with Shift they turn it; a mouse wheel zooms as always."""
        if e.phase() == Qt.ScrollPhase.NoScrollPhase or e.pixelDelta().isNull() or not pref("TouchPad", True):
            return False
        d = e.pixelDelta()
        if e.modifiers() & M.ControlModifier:
            camera.zoom(1.0 - max(-.5, min(.5, d.y() * .006)), e.position())
        elif e.modifiers() & M.ShiftModifier:
            camera.orbit((d.x() or 0) * .5, d.y() * .5)
        else:
            camera.pan(d.x(), d.y())
        return True

    def _pinch(self, e):
        if e.gestureType() == Qt.NativeGestureType.ZoomNativeGesture:
            camera.zoom(1.0 / max(.2, 1.0 + e.value()), self.gl.mapFromGlobal(e.globalPosition().toPoint()))
            return True
        return False

    # ---- letters
    def _letter(self, e):
        """The command behind a single letter, or None."""
        if e.modifiers() & ~M.KeypadModifier & ~M.ShiftModifier or not pref("Letters", True):
            return None
        k = e.key()
        if k == Qt.Key.Key_S and not self.shell.flows.tool_active():
            return "search"
        if not Qt.Key.Key_A <= k <= Qt.Key.Key_Z:
            return None
        k = chr(k)
        if not state.in_sketch():
            return self.solid.get(k)
        return self.drawing.get(k) if k in WHILE_DRAWING or not self.shell.flows.tool_active() else None

    def _digit(self, e):
        """Numbers go into the value box while a step is open, not to FreeCAD's keys 1 to 6 for the views."""
        return self.shell.value.isVisible() and bool(e.text()) and e.text() in "0123456789.,-+"

    def _start(self, e):
        id = self._letter(e)
        if id is None or e.isAutoRepeat():
            return id is not None
        self._drop_ring()
        if id == "search":
            self.shell.search_here()
        else:
            soon(lambda: commands.trigger(id))
        return True

    # ---- keys that reach the view
    def _key(self, e):
        k, sh = e.key(), self.shell
        if self._start(e):
            return True
        if k == Qt.Key.Key_Escape:
            if sh.ring.isVisible():
                self._drop_ring()
                return True
            for c in (sh.planes, sh.faces):
                if c.active:
                    c.stop()
                    return True
            if sh.flows.regions().sketch is not None:
                sh.flows.regions().stop()
                return True
            if sh.nav.active:
                sh.nav.mode(sh.nav.active)
                return True
            if sh.card.dialog is not None and not state.in_sketch():
                sh.card.reject()
                return True
            if state.in_sketch():
                if not sh.flows.tool_active():      # FreeCAD would leave the sketch here; that surprises people
                    Gui.Selection.clearSelection()
                    return True
                self.hint.again()
                return False
            Gui.Selection.clearSelection()
            return True
        elif k in (Qt.Key.Key_Return, Qt.Key.Key_Enter) and sh.card.dialog is not None and not state.in_sketch():
            sh.card.accept()
            return True
        elif self._digit(e):
            sh.value.field.setFocus()
            sh.value.field.selectAll()
            sh.value.field.insert(e.text())
            sh.value.field.setModified(True)
            sh.value.field.textEdited.emit(sh.value.field.text())
            return True
        return False
