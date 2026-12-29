"""Mouse and keys over the model: turning and moving the view the way the chosen program does it, the ring, picking a plane, one-key commands."""
import math
import time

import FreeCADGui as Gui
import shiboken6
from pivy import coin
from PySide6 import QtCore, QtGui, QtWidgets
from PySide6.QtCore import QEvent, Qt

from . import commands, handles, layouts, state
from .camera import V, camera, dpr
from .core import Later, complain, guard, params, pref, soon
from .events import bus
from .gestures import CLICK, DRAG, WHEEL
from .widgets import NumberField

E, B, M, K = QEvent.Type, Qt.MouseButton, Qt.KeyboardModifier, Qt.Key
WHILE_DRAWING = "LCDTX"     # the other letters belong to the tool that is drawing (M changes its way of working, …)
DOWN = (E.MouseButtonPress, E.MouseButtonDblClick)
OURS = DOWN + (E.MouseButtonRelease, E.MouseMove, E.Wheel, E.NativeGesture, E.ShortcutOverride, E.KeyPress, E.KeyRelease)
STILL, WAIT = 4, 220        # pixels a hand may shake; ms until a button held still means the ring
FAR = 60                    # how much of a wheel (120 is a notch) two fingers may have gone up or down and still turn to moving the picture
SLOW = .15                  # seconds for a new shape of the part from which the arrow goes on in larger steps
SPEED = {"slow": .6, "even": 1, "fast": 1.5}


def reach(v=None):
    """How near the mouse has to come to an edge to get it. FreeCAD's 5 are few, and it counts the fine dots of a sharp screen."""
    v = v or state.view()
    p, want = params("View"), float(pref("Reach", 7)) * (dpr(v) if v is not None else 1)
    if abs(p.GetFloat("PickRadius", 5) - want) > .01:
        p.SetFloat("PickRadius", want)


def speed():
    """Degrees that the view turns for a pixel of the hand. FreeCAD itself turns .1 to .35, by the size of the window and the direction; Blender .4."""
    return (.25 if layouts.current().base == "freecad" else .4) * SPEED.get(pref("TurnSpeed", "even"), 1)


class SheetKeys(QtCore.QObject):
    """On a drawing sheet and on the start page only the search and the full screen are ours."""

    def eventFilter(self, w, e):
        s = self.parent().shell
        if w is s.mw and not s.start.isVisible():       # the whole window counts only while no design is open
            return False
        if e.type() in (E.ShortcutOverride, E.KeyPress) and pref("Letters", True):
            id = layouts.table(False).get(layouts.pressed(e))
            if id in ("search", "y.fullscreen"):
                e.accept()      # the sheet keeps the key itself for its own use, so the question before it has to do
                if e.type() == E.ShortcutOverride and not e.isAutoRepeat():
                    soon(self.parent().shell.search_here if id == "search" else lambda: commands.trigger(id))
                return True
        return False


class Hold:
    """A mouse button that is down and belongs to us until it is let go."""

    def __init__(self, button, what, pos, held, twice, key=""):
        self.button, self.what, self.start, self.last, self.held, self.twice, self.key = button, what, QtCore.QPointF(pos), QtCore.QPointF(pos), held, twice, key
        self.moved, self.wheeled, self.ringed, self.around = False, False, False, None
        self.free, self.shown, self.far, self.need = None, None, QtCore.QPointF(), 45     # a turn that keeps to the straight views: where the hand is, what is shown


class Hands(QtCore.QObject):
    def __init__(self, shell):
        super().__init__(shell)
        self.shell, self.viewer, self.gl, self.press, self.right, self.hold = shell, None, None, None, None, None
        self.passing, self.bare, self.rolling, self.pulls = False, None, None, False
        self.mover = None       # the handle of the card that moves a part
        self.key, self.used, self.late, self.handing = "", False, None, False       # a key that one's own mouse uses: is it down, did the mouse use it, what it does alone
        NumberField.keeper = guard(self._number_key)
        self.sheet = SheetKeys(self)
        self.wait = QtCore.QTimer(self)
        self.wait.setSingleShot(True)
        self.wait.setInterval(WAIT)
        self.wait.timeout.connect(guard(self._held_still))
        shell.tree.rows.installEventFilter(self)
        self.hint = Later(shell.show_hint, 60, self)
        bus.editing.connect(self.hint)
        bus.view.connect(self.attach)
        bus.document.connect(self.attach)
        shell.mw.installEventFilter(self.sheet)
        self.settle, self.settled = Later(self.attach, 25, self), Later(self.attach, 400, self)
        self.attach()

    def attach(self):
        """Listens to the 3D view that is in front."""
        view = state.view()
        if view is None:
            s = self.shell.mdi.currentSubWindow()       # also while another program is in front: then none is active
            w = s.widget() if s is not None else None
            if w is not None and not w.property("eksenHands"):
                w.setProperty("eksenHands", True)       # a drawing sheet: the search; the other keys are FreeCAD's
                w.installEventFilter(self.sheet)
        # FreeCAD hands these out itself and lets go of them when the view closes. Looking for them with findChild leaves dead entries behind in
        # PySide, and the next widget that lies at the same place in memory brings the program down.
        viewer = state.page(view)
        if viewer is None and view is not None:     # still the entry of a design that closed a moment ago; FreeCAD drops it in its next round, if we do not hold it
            self._let_go()
            self.viewer = self.gl = None
            self.settle()
            return
        if viewer is None and self.viewer is None:
            return
        # A new view may lie where the old one lay, and Python then sees no difference: only our mark on the widget itself tells them apart.
        if viewer is not None and viewer is self.viewer and shiboken6.isValid(self.gl) and viewer.property("eksenHands"):
            return
        self._let_go()
        self.viewer, self.gl = viewer, viewer.viewport() if viewer is not None else None
        if viewer is not None:
            reach()
            self.settle()       # an old entry may still be dropped under our hands: then take the new one
            self.settled.again()
        if viewer is not None and not viewer.property("eksenHands"):
            viewer.setProperty("eksenHands", True)
            viewer.installEventFilter(self)
            self.gl.installEventFilter(self)
            self.gl.setMouseTracking(True)
            view.setPopupMenuEnabled(False)
            view.setNavigationType("Gui::RevitNavigationStyle")     # what we leave to FreeCAD: clicks, dragging things, the selection box

    def keyboard(self, *leaving):
        """Takes the keyboard to the model before the box that has it goes away. Left alone, Qt hands it to whatever comes next;
        on macOS that is the view of another open design, which then comes to the front. Answers who had it."""
        w = QtWidgets.QApplication.focusWidget()
        if w is None or self.viewer is None or not shiboken6.isValid(self.viewer) or not any(b is w or b.isAncestorOf(w) for b in leaving):
            return None
        self.viewer.setFocus()
        return w

    def eventFilter(self, w, e):
        t = e.type()
        try:
            if t in OURS and w is not self.shell.tree.rows and not (self.gl is not None and shiboken6.isValid(self.gl) and shiboken6.isValid(self.viewer)):
                self.attach()       # nobody may ever notice that the entry of the view was dropped
            if self.handing:
                return False
            if self.passing and (t in DOWN or t == E.MouseButtonRelease):
                self.passing = t in DOWN
                return False
            if t == E.MouseMove or t in DOWN or t == E.MouseButtonRelease:
                return self._mouse(t, e)
            if t == E.Wheel:
                return self._wheel(e)
            if t == E.Resize:
                bus.resized.emit()
            if t == E.NativeGesture:
                return self._pinch(e)
            if t == E.ShortcutOverride:
                if self._digit(e) or self._command(e) is not None or layouts.holds(e):
                    e.accept()
                    return True
            elif t == E.FocusOut:
                self.key = ""       # who knows when it is let go
            elif t == E.KeyRelease:
                return self._key_up(e)
            elif t == E.KeyPress and w is not self.shell.tree.rows and self._key_down(e):
                return True
            elif t == E.KeyPress:
                return self._start(e) if w is self.shell.tree.rows else self._key(e)
        except Exception:
            complain("mouse and keys")
        return False

    # ---- mouse
    def _mouse(self, t, e):
        pos, sh, b = e.position(), self.shell, e.button()
        if t != E.MouseMove and state.in_sketch():
            self.hint.again()
        if self.hold is not None:
            return self._going(t, e)
        if sh.place.active and not self.key and self._placed(t, e):
            return True
        mover = self.mover if self.mover is not None and self.mover.there and not self.mover.picking and not sh.planes.active else None
        if mover is not None:
            self._over_mover(mover, t, e)
        if t in DOWN:
            sh.ring.close()
            sh.palette.close()
            if self._begin(t, e):
                return True
            if mover is not None and b == B.LeftButton and not mover.held:
                return True     # beside the handle there is nothing to choose now
            self.pulls = mover is None and b == B.LeftButton and sh.card.dialog is not None and self.on_handle(pos)
            if self.pulls:
                handles.fine(state.view())
        elif t == E.MouseMove and not e.buttons() and (self._bare(e) or mover is not None):
            return True         # … and no face lights up
        elif t == E.MouseMove and self.pulls and e.buttons() & B.LeftButton:
            began = time.perf_counter()
            soon(lambda: self._heavy(time.perf_counter() - began))      # after FreeCAD has made the part anew
        if sh.planes.active:
            if t == E.MouseMove and not e.buttons():
                return sh.planes.move(pos)
            if b == B.LeftButton:
                if t in DOWN:
                    self.press = pos
                elif self.press is not None and (pos - self.press).manhattanLength() < 6:
                    self.press = None
                    sh.planes.click(pos)
                return True
            if t in DOWN and b == B.RightButton:
                sh.planes.stop()
                return True
        if (b == B.RightButton or self.right is not None and t == E.MouseMove) and self._right(t, e):
            return True
        if t == E.MouseButtonRelease and b == B.LeftButton and sh.value.isVisible():
            QtCore.QTimer.singleShot(0, sh.value.take_focus)
        return False

    @guard
    def _heavy(self, seconds):
        """A part that takes long to make goes on in larger steps, so that it keeps up with the hand."""
        if self.pulls and seconds > SLOW:
            self.pulls = False      # once is enough until the arrow is taken hold of again
            handles.fine(state.view(), 12)

    def _over_mover(self, m, t, e):
        """Only looks, the pulling itself is FreeCAD's."""
        pos = e.position()
        if m.held:
            if t == E.MouseButtonRelease or t == E.MouseMove and not e.buttons():
                soon(lambda: self._mover_free(m, pos))  # after FreeCAD
            elif t == E.MouseMove:
                soon(lambda: m.pulled(QtCore.QPointF(self.gl.mapTo(self.shell.stage, pos.toPoint()))))
        elif t == E.MouseMove and not e.buttons() and not e.modifiers():
            m.hover(m.under(pos))
            m.at = pos
        elif t in DOWN and e.button() == B.LeftButton and not e.modifiers():
            m.grab(m.over if m.over and m.at == pos else m.under(pos))

    @guard
    def _mover_free(self, m, pos):
        if m.there and m.held:
            m.grab(None)
            m.parent().align()
            m.hover(m.under(pos))

    def _placed(self, t, e):
        """The hole that is open follows the hand; its own arrow goes before, and so do the buttons under the model."""
        p, pos = self.shell.place, e.position()
        if t in DOWN and (self.on_handle(pos) or self.shell.nav.active and not p.over(pos)):
            return False
        return p.mouse("down" if t in DOWN else "move" if t == E.MouseMove else "up", pos, e.button(), e.buttons(), e.modifiers(), self._hit)

    # ---- turning and moving the view
    def _begin(self, t, e):
        """Does this button move the view? Then it is ours until it is let go."""
        sh, b, mods = self.shell, e.button(), e.modifiers()
        for key in (self.key, ""):      # with the key that is held at the moment, or if the table says nothing about that, without it
            what, click = layouts.action(e.buttons(), mods, key) or layouts.action(b, mods, key), layouts.action(b, mods, key, CLICK)
            if key and (what or click):
                self.used = True
                break
        if b == B.LeftButton:
            if sh.nav.active and not mods and not key and not self.on_handle(e.position()):      # the buttons under the model; an arrow under the pointer is still pulled
                what = sh.nav.active
            elif what in (None, "box") and not click or sh.flows.tool_active() and not key or not mods and not key and not sh.planes.active and self._pulled_there(e.position()):
                return False
            elif what == "orbit" and not mods and not key and state.in_sketch():
                what = "pan"        # a sketch stays flat
        elif what in (None, "ring") and not click and (b == B.RightButton or not layouts.changed()):
            return False            # once the mouse was changed by oneself, a button without a job does nothing, FreeCAD's included
        self.hold = Hold(b, "none" if what in (None, "ring", "box") else what, e.position(), mods, t == E.MouseButtonDblClick, key)
        if b == B.RightButton and not mods and not key:
            self.wait.start()
        return True

    def _means(self, buttons, mods, kind=DRAG):
        what = layouts.action(buttons, mods, self.key, kind) if self.key else None
        if what is None:
            return layouts.action(buttons, mods, "", kind)
        self.used = True
        return what

    def _going(self, t, e):
        h, pos = self.hold, e.position()
        if t == E.MouseMove:
            if not e.buttons():     # it was let go where we could not see it
                self._let_go()
                return False
            if not h.moved:
                if (pos - h.start).manhattanLength() < STILL * (2 if h.ringed else 1):
                    return True
                h.moved = True
                if h.ringed:            # the hand only thought for a moment: the button turns and moves the view after all
                    self.shell.ring.close()
                    h.last = QtCore.QPointF(pos)
                self.wait.stop()
                QtWidgets.QApplication.setOverrideCursor(Qt.CursorShape.ClosedHandCursor if h.what == "pan" else Qt.CursorShape.ArrowCursor if h.what == "none" else Qt.CursorShape.SizeAllCursor)
            d, h.last = pos - h.last, QtCore.QPointF(pos)
            self._turn(h, h.what, d, e.modifiers())
        elif t in DOWN:             # a second button: together they may mean something else
            h.what = self._means(e.buttons(), e.modifiers()) or h.what
            self.wait.stop()
        elif e.buttons():
            h.what = self._means(e.buttons(), e.modifiers()) or h.what
        else:
            self._let_go()
            if not h.moved and not h.wheeled and not h.ringed:
                self._clicked(h, e)
        return True

    def _turn(self, h, what, d, mods=M.NoModifier):
        if what == "pan":
            camera.pan(d.x(), d.y())
        elif what == "orbit":
            if h.around is None:
                h.around = self._pivot(h.start)
            if any(mods & k and not h.held & k for k in (M.ControlModifier, M.AltModifier)):      # pressed while turning: from one straight view to the next. No "~": on Windows it takes the keys away
                self._straight(h, d)
            else:
                h.free = None
                camera.orbit(d.x() * speed(), d.y() * speed(), h.around, layouts.free())
        elif what == "step":
            h.far += d
            x, y = h.far.x(), h.far.y()
            if max(abs(x), abs(y)) > h.need:
                camera.step(*((1 if x > 0 else -1, 0) if abs(x) > abs(y) else (0, 1 if y > 0 else -1)))
                h.far, h.need = QtCore.QPointF(), 120       # the next one comes later than the first
        elif what == "zoom":
            camera.zoom(math.exp(max(-1, min(1, d.y() * .008))), h.start)
        elif what == "roll":
            c = QtCore.QPointF(self.gl.width() / 2, self.gl.height() / 2)
            a, b = h.last - d - c, h.last - c
            camera.roll(math.degrees(math.remainder(math.atan2(b.y(), b.x()) - math.atan2(a.y(), a.x()), math.tau)))

    def _straight(self, h, d):
        if h.free is None:
            cam = camera.node()
            h.free, h.shown = (camera.rotation(cam), camera.target(cam)), None
        h.free = camera._orbited(*h.free, d.x() * speed(), d.y() * speed(), h.around)
        r, t = camera.snap(h.free, h.around)
        if h.shown is None or not r.isSame(h.shown, 1e-4):
            h.shown = r
            camera.fly(r, t, ms=110)

    def _let_go(self):
        self.wait.stop()
        h, self.hold = self.hold, None
        if h is not None and h.moved:
            QtWidgets.QApplication.restoreOverrideCursor()

    def _clicked(self, h, e):
        """Pressed and let go in place: a click after all."""
        sh = self.shell
        own = layouts.action(h.button, h.held, h.key, CLICK)
        if own is not None:
            self._run(own)
        elif h.button == B.MiddleButton:
            if h.twice:
                commands.trigger("Std_ViewFitAll")
        elif sh.planes.active:
            sh.planes.click(e.position()) if h.button == B.LeftButton else sh.planes.stop()
        elif h.button == B.RightButton and not sh.flows.tool_active():
            sh.ring.open(QtCore.QPointF(self.gl.mapTo(sh.stage, e.position().toPoint())))
        else:
            self._pass(h.button, e.position(), h.held, h.twice)
            if h.button == B.LeftButton and sh.value.isVisible():
                QtCore.QTimer.singleShot(0, sh.value.take_focus)

    def _held_still(self):
        """In a layout whose right button moves the view, holding it still brings the ring as a click does. Whoever then pulls wants to move the
        view, and never starts what happens to lie in that direction."""
        h = self.hold
        if h is None or h.moved or self.shell.flows.tool_active() or self.shell.planes.active:
            return
        at = QtCore.QPointF(self.gl.mapTo(self.shell.stage, h.start.toPoint()))
        if h.what != "none":
            h.ringed = True
            self.shell.ring.open(at)
            return
        self._let_go()
        self.right = at
        self.shell.ring.open(at, pulling=True)

    def _bare(self, e):
        """FreeCAD's touch pad style: keys alone move the view."""
        what = layouts.action(B.NoButton, e.modifiers()) if e.modifiers() else None
        if what is None:
            self.bare = None
            return False
        last, self.bare = self.bare, Hold(B.NoButton, what, e.position(), e.modifiers(), False)
        if last is not None:
            self.bare.around = last.around
            self._turn(self.bare, what, self.bare.start - last.start)
        return True

    def _picked(self, pos, look):
        """What lies under the pointer, handles, sketches and planes as well: look(it), or None if there is nothing."""
        v = state.view()
        w, h = v.getSize()
        a = coin.SoRayPickAction(coin.SbViewportRegion(w, h))
        a.setPoint(coin.SbVec2s(round(pos.x() * dpr(v)), round(h - 1 - pos.y() * dpr(v))))
        a.setRadius(v.getViewer().getPickRadius())       # as far as FreeCAD reaches: see reach()
        a.apply(v.getViewer().getSoRenderManager().getSceneGraph())
        p = a.getPickedPoint()
        return None if p is None else look(p)

    def _hit(self, pos):
        """The point of the model under the pointer, or None."""
        return self._picked(pos, lambda p: V(*p.getPoint().getValue()))

    def on_handle(self, pos):
        """Is one of the arrows and arcs there, with which a measure or a part is pulled?"""
        return bool(self._picked(pos, lambda p: any("Dragger" in p.getPath().getNode(i).getTypeId().getName().getString() for i in range(p.getPath().getLength()))))

    def _empty(self, pos):
        return self._hit(pos) is None

    def _pulled_there(self, pos):
        """Does the left button pull something here, where it otherwise turns the view? The points of a sketch, the parts of an assembly, an arrow."""
        return not self._empty(pos) if state.in_sketch() or state.in_assembly() else self.on_handle(pos)

    def _pivot(self, pos):
        """The point the view turns around: what the hand took hold of, else the middle of what is there, else the middle of the picture."""
        way = pref("Pivot", "pointer")
        hit = self._hit(pos) if way == "pointer" else None
        if hit is not None:
            return hit
        v, cam = state.view(), camera.node()
        box = camera.bounds(v)
        if box is None:
            return None
        t, look = camera.target(cam), camera.rotation(cam).multVec(V(0, 0, 1))
        c = box.Center
        off = (c - t) - look * (c - t).dot(look)        # how far the model is from the middle of the picture
        w, h = v.getSize()
        size = camera.height(cam)
        if way == "model" or off.Length < size * .5 * max(1, w / max(1, h)):
            return c
        return t + look * (c - t).dot(look)

    def _pass(self, button, pos, mods=M.NoModifier, twice=False):
        """Gives FreeCAD a click that we had kept."""
        self.passing = True
        try:
            for t, down in ((E.MouseButtonDblClick if twice else E.MouseButtonPress, button), (E.MouseButtonRelease, B.NoButton)):
                QtWidgets.QApplication.sendEvent(self.gl, QtGui.QMouseEvent(t, pos, QtCore.QPointF(self.gl.mapToGlobal(pos.toPoint())), button, down, mods))
        finally:
            self.passing = False

    # ---- the ring
    def _drop_ring(self):
        if self.shell.ring.pulling:
            self.right = False
        self.shell.ring.close()

    def native_menu(self, at):
        """FreeCAD's own right button menu, whole: it gets the click that we keep from it otherwise. `at` is a point of the stage."""
        view = state.view()
        view.setPopupMenuEnabled(True)
        try:
            self._pass(B.RightButton, QtCore.QPointF(self.gl.mapFrom(self.shell.stage, at.toPoint())))
        finally:
            view.setPopupMenuEnabled(False)

    def _right(self, t, e):
        """Right button: the ring, as soon as the button is down. Pulled to a command it starts there; let go at once, it stays.
        While a tool is drawing the button ends the tool, as FreeCAD does it. A key held with it that means nothing in this layout changes nothing."""
        ring, at = self.shell.ring, QtCore.QPointF(self.gl.mapTo(self.shell.stage, e.position().toPoint()))
        if t in DOWN:
            if e.buttons() != B.RightButton or self.shell.flows.tool_active():
                return False
            self.right = at
            ring.open(at, pulling=True)
        elif self.right is None:
            return False
        elif self.right is False:       # given up with a key: letting go must not open anything any more
            if t == E.MouseButtonRelease:
                self.right = None
        elif t == E.MouseMove:
            ring.track(at)
        else:
            self.right = None
            ring.release() if ring.left else ring.open(at)
        return True

    # ---- wheel and touch pad
    def _wheel(self, e):
        """Two fingers on a touch pad move the picture, with Shift they turn it; a mouse wheel zooms as always."""
        if e.phase() == Qt.ScrollPhase.NoScrollPhase and self._own_wheel(e):
            return True
        if e.phase() == Qt.ScrollPhase.NoScrollPhase and self._rolled(e):
            return True
        if e.phase() == Qt.ScrollPhase.NoScrollPhase or e.pixelDelta().isNull() or not pref("TouchPad", True):
            if e.angleDelta().y():
                camera.land()       # FreeCAD zooms from where the picture is
            return False
        d = e.pixelDelta()
        if e.modifiers() & M.ControlModifier:
            camera.zoom(1.0 - max(-.5, min(.5, d.y() * .006)), e.position())
        elif e.modifiers() & M.ShiftModifier:
            camera.orbit(d.x() * speed(), d.y() * speed(), free=layouts.free())
        else:
            camera.pan(d.x(), d.y())
        return True

    def _own_wheel(self, e):
        """The wheel while a key or a button is held, if that is to do something else."""
        if self.hold is not None:
            self.hold.wheeled = True        # letting go is no click any more
        what = self._means(e.buttons(), e.modifiers(), WHEEL)
        if what is None:
            return False
        n = (e.angleDelta().y() or e.angleDelta().x()) / 120        # with Alt, Qt makes a sideways wheel of it
        if what == "zoom":
            camera.zoom(1.2 ** (-n if params("View").GetBool("InvertZoom", True) else n), e.position())
        elif what in ("updown", "sideways"):
            camera.pan(*((0, n * 60) if what == "updown" else (n * 60, 0)))
        elif what == "spin":
            camera.turn(n * 15, 0)
        elif what == "roll":
            camera.roll(n * 5)
        return True

    def _rolled(self, e):
        """A wheel that is no wheel: the middle button that the desktop turned into scrolling, or two fingers on a touch pad under X11. A wheel only
        goes up and down in whole notches; these also go sideways. The first bit of the way decides, and until the fingers rest it stays with that:
        up and down zooms like a wheel, sideways takes hold of the picture. What had been zoomed by then, very little, is taken back."""
        d, cam, mine = e.angleDelta(), camera.node(), layouts.middle_scrolls()
        s = self.rolling
        if s is None or abs(e.timestamp() - s["last"]) > 300:
            camera.land()
            s = self.rolling = dict(hold=None, x=0, y=0, view=(camera.rotation(cam), camera.target(cam), camera.height(cam)))
        s["last"] = e.timestamp()
        if s["hold"] is None:
            if not d.x() % 120 and not (mine and d.y() % 120) or not mine and not pref("TouchPad", True):
                s["y"] += abs(d.y())
                return False
            s["x"], far, s["y"] = s["x"] + abs(d.x()), s["y"] > FAR, s["y"] + abs(d.y())
            if not mine and (far or s["x"] <= s["y"]):
                return False
            s["hold"] = Hold(B.NoButton, "pan", e.position(), e.modifiers(), False)
            camera.stop()
            camera.put(cam, *s["view"])
        d = QtCore.QPointF(d) / 12      # the desktop makes twelve of every pixel
        h, held = s["hold"], e.modifiers()
        if mine:
            self._turn(h, layouts.action(B.MiddleButton, held) or layouts.action(B.MiddleButton, M.NoModifier) or "pan", -d)
        else:
            self._turn(h, "orbit" if held & M.ShiftModifier else "zoom" if held & M.ControlModifier else "pan", d)
        return True

    def _pinch(self, e):
        if e.gestureType() == Qt.NativeGestureType.ZoomNativeGesture:
            camera.zoom(1.0 / max(.2, 1.0 + e.value()), self.gl.mapFromGlobal(e.globalPosition().toPoint()))
            return True
        return False

    # ---- keys
    def _command(self, e):
        """What a key starts here: a command, "search", "turn:…", "zoom:…", or None if it is not ours."""
        if not pref("Letters", True):
            return None
        k, drawing = layouts.pressed(e), self.shell.flows.tool_active()
        if not k or drawing and len(k) == 1 and k.isalpha() and k not in WHILE_DRAWING or layouts.gives_way(k, state.in_assembly()):
            return None
        return layouts.table(state.in_sketch()).get(k)

    def _digit(self, e):
        """Numbers go into the value box while a step is open, not to the keys for the views."""
        return self.shell.value.isVisible() and bool(e.text()) and e.text() in "0123456789.,-+"

    def _start(self, e):
        id = self._command(e)
        if id is None:
            return False
        if not e.isAutoRepeat() or id.startswith(("turn:", "zoom:")):
            self._run(id)
        return True

    def _run(self, id):
        kind, _, rest = id.partition(":")
        if kind == "turn":
            camera.turn(*map(float, rest.split(":")))
            return
        if kind == "zoom" and rest:
            camera.zoom(float(rest))
            return
        self._drop_ring()
        if id == "search":
            self.shell.search_here()
        elif id != "none":
            soon(lambda: commands.trigger(id))

    # ---- a key that is held while the mouse works
    def _key_down(self, e, field=None):
        """Such a key does nothing yet: whether it stands for itself shows when it is let go."""
        if self.key:
            return layouts.key_name(e) == self.key
        if e.isAutoRepeat() or self._digit(e) or not layouts.holds(e):
            return False
        self.key, self.used = layouts.holds(e), False
        self.late = None if field is not None else self._command(e) or next((c for c, k in layouts.NATIVE.items() if k == layouts.pressed(e)), None)
        if self.late is None:       # not ours: the number that is being typed or the tool that is drawing gets it afterwards
            self.late = field or self.viewer, e.key(), e.modifiers(), e.nativeScanCode(), e.nativeVirtualKey(), e.nativeModifiers(), e.text()
        return True

    def _number_key(self, field, e):
        """The keyboard is with the number of a step while the hand goes to the model."""
        if self.handing or e.type() == E.KeyPress and e.text() and e.text() in "0123456789.,-+*/()":
            return False
        return self._key_up(e) if e.type() == E.KeyRelease else self._key_down(e, field)

    def _key_up(self, e):
        if not self.key or layouts.key_name(e) != self.key:
            return False
        if e.isAutoRepeat():
            return True
        self.key = ""
        if self.used:
            return True
        if isinstance(self.late, str):
            self._run(self.late)
        else:
            w, *what = self.late
            self.handing = True
            try:
                for t in (E.KeyPress, E.KeyRelease):
                    if w is not None and shiboken6.isValid(w):
                        QtWidgets.QApplication.sendEvent(w, QtGui.QKeyEvent(t, *what))
            finally:
                self.handing = False
        return True

    # ---- keys that reach the view
    def _key(self, e):
        k, sh = e.key(), self.shell
        if self._digit(e):
            sh.value.field.setFocus()
            sh.value.field.selectAll()
            sh.value.field.insert(e.text())
            sh.value.field.setModified(True)
            sh.value.field.textEdited.emit(sh.value.field.text())
            return True
        if k in (K.Key_Return, K.Key_Enter) and sh.card.dialog is not None and not state.in_sketch():
            sh.card.accept()
            return True
        if k == K.Key_Escape:
            return self._escape()
        return self._start(e)

    def _escape(self):
        sh = self.shell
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
        if state.in_sketch() and sh.flows.tool_active():
            self.hint.again()
            return False
        Gui.Selection.clearSelection()      # in a sketch FreeCAD would leave it here; that surprises people
        return True
