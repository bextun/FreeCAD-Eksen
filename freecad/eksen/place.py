"""Where a hole sits: pull it over the face, click its new place, or type how far it is from two edges.

A hole made by a click has a small sketch of its own with one point in it. That point is what moves here; the edges are only read from the
face, so the design keeps exactly what FreeCAD would have written as well."""
import math
import time

import FreeCAD as App
import Part
import shiboken6
from pivy import coin
from PySide6 import QtCore, QtGui, QtWidgets
from PySide6.QtCore import QPointF, QRectF, Qt, Signal

from . import measures, overlay, state
from .camera import camera, dpr
from .chooser import ray
from .core import Later, guard, paints
from .events import bus
from .theme import T, text_width
from .widgets import draw_text, rounded

V = App.Vector
NAME, NEAR, STILL = "EksenPlace", 9, 4      # pixels: how far a snap reaches, how much a hand may shake
TONES = ("focus", "good")                   # the two distances, in the model and in the card


def point_of(hole):
    """(sketch, number of its point) if this hole has one place that nothing else holds; else None."""
    s = hole.Profile[0] if getattr(hole, "Profile", None) else None
    if not state.is_sketch(s) or s.Constraints or len(s.AttachmentSupport) != 1 or s.ExpressionEngine:
        return None
    o, subs = s.AttachmentSupport[0]
    own = [i for i, g in enumerate(s.Geometry) if not s.getConstruction(i)]
    if len(own) != 1 or s.Geometry[own[0]].TypeId not in ("Part::GeomPoint", "Part::GeomCircle") or not subs or not subs[0].startswith("Face"):
        return None
    return s, own[0]


class Tag(QtWidgets.QWidget):
    """The number at one of the two distances."""

    def __init__(self, stage, tone):
        super().__init__(stage)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.tone, self.text = tone, ""
        self.hide()

    def put(self, text, at):
        w = round(text_width(text, 12, 600)) + 16
        if text != self.text or w != self.width():
            self.text = text
            self.resize(w, 22)
            self.update()
        self.move(round(at.x() - w / 2), round(at.y() - 11))
        self.show()

    @paints
    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        rounded(p, self.rect(), 7, T.pan, getattr(T, self.tone), 1.4)
        draw_text(p, QRectF(self.rect()), self.text, T.tx, 12, 600, Qt.AlignmentFlag.AlignHCenter)


class Place(QtCore.QObject):
    """At most one hole is being placed: the one whose card is open."""
    changed = Signal()      # it sits somewhere else now, or other edges count

    def __init__(self, stage):
        super().__init__(stage)
        self.tags = [Tag(stage, t) for t in TONES]
        self.hole = self.sketch = self.face = self.view = None
        self.press, self.pulled, self.hot, self.cost, self.field = None, False, False, 0.0, None
        self.apply = Later(self._compute, 30, self)     # while the hand moves, the part follows
        self.rest = Later(self._compute, 260, self)     # a large part only when the hand is still
        self.follow = Later(self._tags, 0, self)
        camera.moved.connect(self.follow)
        bus.theme.connect(lambda: self.active and self.draw())

    @property
    def active(self):
        return self.hole is not None

    # ---- beginning and end
    def begin(self, hole, field=None):
        """Can this hole be placed by hand? `field` is FreeCAD's list "DepthType" in the open panel."""
        self.stop()
        self.field, self.cost = field, 0.0
        found = point_of(hole)
        v = state.view()
        if found is None or v is None:
            return False
        s, n = found
        o, subs = s.AttachmentSupport[0]
        try:
            f = o.Shape.getElement(subs[0]).copy()
        except Exception:       # the face is gone
            return False
        f.Placement = s.Placement.inverse().multiply(f.Placement)       # flat on the sheet of the sketch
        self.hole, self.sketch, self.number, self.face, self.view = hole, s, n, f, v
        g = s.Geometry[n]
        p = g.Center if hasattr(g, "Center") else V(g.X, g.Y, 0)
        self.at = V(p.x, p.y, 0)
        self.lines = [(a, (b - a).normalize(), a, b) for e in f.OuterWire.Edges if e.Curve.TypeId == "Part::GeomLine" and e.Length > 1e-3
                      for a, b in ((flat(e.Vertexes[0].Point), flat(e.Vertexes[-1].Point)),)]
        box = f.OuterWire.BoundBox
        self.lines = [x for x in self.lines if (x[3] - x[2]).Length > box.DiagonalLength * .12] or self.lines       # nobody measures from a stub
        self.middle = flat(box.Center) if len(self.lines) > 1 or len(f.OuterWire.Edges) == 1 else flat(f.CenterOfMass)
        self.rounds = [flat(e.Curve.Center) for e in f.Edges if e.Curve.TypeId == "Part::GeomCircle"]
        self.sheet = Part.Face(f.OuterWire)     # a boss that stands on the face is no obstacle for the hand
        self.refer()
        self.draw()
        return True

    def stop(self):
        self.apply.stop()
        self.rest.stop()
        if self.view is not None:
            try:
                overlay.drop(self.view, NAME)
            except (ReferenceError, RuntimeError):      # the design was closed
                pass
        if self.hot or self.press is not None:
            self._cursor(False)
        self.hole = self.sketch = self.face = self.view = self.press = self.field = None
        self.pulled = False
        for t in self.tags:
            t.hide()

    def alive(self):
        """FreeCAD may have taken the step or the whole design away meanwhile."""
        try:
            return self.hole is not None and self.sketch.Document is not None and self.hole.Document is not None
        except ReferenceError:
            return False

    # ---- the two distances
    def refer(self):
        """The nearest edge and the nearest one that runs another way. Without two such edges the distances count from the middle."""
        def far(x):
            _, d, a, b = x
            t = max(0.0, min((b - a).Length, (self.at - a).dot(d)))
            return (a + d * t - self.at).Length
        near = sorted(self.lines, key=far)
        other = next((x for x in near[1:] if abs(x[1].cross(near[0][1]).z) > .2), None) if near else None
        if other is None:
            self.edges, self.sides = None, None
            return
        self.edges, self.sides = (near[0], other), []
        for p, d, _, _ in self.edges:
            n = V(-d.y, d.x, 0)
            inside = (self.at - p).dot(n)
            self.sides.append(n if (inside if abs(inside) > 1e-6 else (self.middle - p).dot(n)) >= 0 else -n)

    def distances(self, at=None):
        q = at or self.at
        if self.edges is None:
            return [q.x - self.middle.x, q.y - self.middle.y]
        return [(q - e[0]).dot(n) for e, n in zip(self.edges, self.sides)]

    def _where(self, a, b):
        """The point that lies so far from both."""
        if self.edges is None:
            return V(self.middle.x + a, self.middle.y + b, 0)
        (p, *_), (q, *_) = self.edges
        n, m = self.sides
        c, d, k = p.dot(n) + a, q.dot(m) + b, n.x * m.y - n.y * m.x
        return V((c * m.y - d * n.y) / k, (n.x * d - m.x * c) / k, 0)

    def set_distance(self, i, value):
        now = self.distances()
        now[i] = value
        self.put(self._where(*now))

    def center(self):
        self.put(self.middle)
        self.refer()
        self.changed.emit()

    def put(self, at, now=False):
        if not self.alive():
            return
        self.at = V(at.x, at.y, 0)
        self.draw()
        self.changed.emit()
        if now:
            self._compute()
        elif self.cost < .15:
            self.apply()
        else:
            self.rest.again()

    @guard
    def _compute(self):
        self.apply.stop()
        self.rest.stop()
        if not self.alive():
            return
        t = time.perf_counter()
        s = self.sketch
        g = s.Geometry[self.number]
        new = Part.Point(self.at)
        if hasattr(g, "Center"):
            new = Part.Circle(self.at, V(0, 0, 1), g.Radius)
        every = list(s.Geometry)
        if (V(g.X, g.Y, 0) if not hasattr(g, "Center") else flat(g.Center)).isEqual(self.at, 1e-7):
            return
        every[self.number] = new
        s.Geometry = every
        if self.field is not None and shiboken6.isValid(self.field):
            s.recompute()
            self.field.currentIndexChanged.emit(self.field.currentIndex())      # FreeCAD computes the hole and brings its arrow along
        else:
            s.Document.recompute([s, self.hole])
        self.cost = time.perf_counter() - t
        self.apply.setInterval(max(30, min(200, round(self.cost * 800))))

    # ---- on the screen
    def _global(self, p):
        return self.sketch.getGlobalPlacement().multVec(p)

    def _screen(self, p):
        v, k = self.view, dpr(self.view)
        x, y = v.getPointOnViewport(self._global(p))
        return QPointF(x / k, (v.getSize()[1] - y) / k)

    def _pixel(self):
        """How many millimetres a pixel is there."""
        v = self.view
        return camera.height(v.getCameraNode()) / max(1, v.getSize()[1]) * dpr(v)

    def _under(self, pos):
        """The point of the sheet under the pointer."""
        o, d = ray(self.view, pos)
        inv = self.sketch.getGlobalPlacement().inverse()
        o, d = inv.multVec(o), inv.Rotation.multVec(d)
        return None if abs(d.z) < 1e-4 else flat(o - d * (o.z / d.z))

    def radius(self):
        h = self.hole
        cut = float(h.HoleCutDiameter) if str(h.HoleCutType) != "None" else 0
        return max(float(h.Diameter), cut) / 2

    def draw(self):
        if not self.alive():
            return
        overlay.drop(self.view, NAME)
        g = self._global
        r, c = self.radius(), self.at
        ink = overlay.rgba(T.focus)
        ring = [V(c.x + r * math.cos(a), c.y + r * math.sin(a), 0) for a in (i * math.tau / 48 for i in range(49))]
        nodes = []
        depth = coin.SoDepthBuffer()
        depth.test = False
        nodes.append(depth)
        tri = [q for i in range(48) for q in (c, ring[i], ring[i + 1])]
        both = coin.SoShapeHints()
        both.vertexOrdering = coin.SoShapeHints.UNKNOWN_ORDERING
        nodes.append(both)
        nodes += overlay.faces([tuple(g(q)) for q in tri], overlay.rgba(T.focus, 150 if self.hot or self.press is not None else 80))
        nodes += overlay.lines([tuple(g(q)) for i in range(48) for q in (ring[i], ring[i + 1])], ink, 2.4 * dpr(self.view))
        for tone, (a, b, edge) in zip(TONES, self._legs()):
            color = overlay.rgba(getattr(T, tone))
            nodes += overlay.lines([tuple(g(a)), tuple(g(b))], color, 1.6 * dpr(self.view))
            if edge:
                nodes += overlay.lines([tuple(g(q)) for q in edge], color, 3.2 * dpr(self.view))
        self.view.getSceneGraph().addChild(overlay.group(NAME, *nodes))
        self._tags()

    def _legs(self):
        """The two distances as lines: (from the hole, to there, the edge)."""
        a = self.at
        if self.edges is None:
            k = V(self.middle.x, a.y, 0)
            return [(a, k, None), (k, self.middle, None)]
        return [(a, a - n * (a - e[0]).dot(n), e[2:]) for e, n in zip(self.edges, self.sides)]

    @guard
    def _tags(self):
        if not self.alive() or state.view() is None or state.doc() is None or state.doc().Name != self.sketch.Document.Name:
            for t in self.tags:
                t.hide()
            return
        before = None
        for t, d, (a, b, _) in zip(self.tags, self.distances(), self._legs()):
            p, q = self._screen(a), self._screen(b)
            if (p - q).manhattanLength() < 30:
                t.hide()
            else:
                t.put(measures.length(abs(d), 2), (p + q) / 2)
                if before is not None and t.geometry().adjusted(-3, -3, 3, 3).intersects(before):       # the two never cover each other
                    t.move(t.x(), before.y() + (26 if t.y() >= before.y() else -26))
                before = t.geometry()

    # ---- the hand; called by hands.py with positions in the pixels of the view
    def over(self, pos):
        d = pos - self._screen(self.at)
        return math.hypot(d.x(), d.y()) < max(12, self.radius() / self._pixel())

    def _snapped(self, q, free):
        """Middle, centres of round edges, whole numbers; `free` = exactly where the hand is."""
        if free:
            return q
        reach = NEAR * self._pixel()
        best = min([self.middle, *self.rounds], key=lambda c: (c - q).Length)
        if (best - q).Length < reach:
            return best
        step = next(s for s in (.1, .5, 1, 5, 10, 50, 100, 1000) if s >= self._pixel() * 4) * measures.now().step * measures.now().mm
        now, mid = self.distances(q), self.distances(self.middle)
        return self._where(*(m if abs(n - m) < reach else round(n / step) * step for n, m in zip(now, mid)))

    def _to(self, pos, mods):
        q = self._under(pos)
        if q is None:
            return
        q = self._snapped(q, bool(mods & Qt.KeyboardModifier.AltModifier))
        if self.sheet.isInside(q, 1e-3, True):      # not beside the part
            self.put(q)

    def mouse(self, kind, pos, button, buttons, mods, hit):
        """kind = "down", "move", "up". Answers whether the hand is ours. `hit` finds the point of the model under the pointer."""
        if not self.alive():
            self.stop()
            return False
        if kind == "down":
            if button != Qt.MouseButton.LeftButton or mods & (Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.ShiftModifier):
                return False
            grip = self.over(pos)
            if not grip:
                p = hit(pos)
                if p is None:
                    return False
                q = self.sketch.getGlobalPlacement().inverse().multVec(p)
                if abs(q.z) > .02 or not self.face.isInside(flat(q), 1e-3, True):
                    return False
            self.press, self.pulled, self.grip = QPointF(pos), False, grip
            self._cursor(grip)
            self.draw()
            return True
        if self.press is None:
            if kind == "move" and not buttons:
                hot = self.over(pos)
                if hot != self.hot:
                    self.hot = hot
                    self._cursor(hot)
                    self.draw()
            return False
        if kind == "move":
            if not buttons:     # let go where we could not see it
                self.press = None
                self._cursor(False)
                return False
            if self.pulled or (pos - self.press).manhattanLength() >= STILL:
                self.pulled = True
                if self.grip:
                    self._to(pos, mods)
            return True
        self.press = None
        if not self.grip and not self.pulled:
            self._to(pos, mods)     # a click on the face: there
        self.hot = self.over(pos)
        self._cursor(self.hot)
        self.refer()
        self.put(self.at, now=True)
        return True

    def _cursor(self, on):
        from .shell import shell
        gl = shell.hands.gl
        if gl is not None:
            gl.setCursor(Qt.CursorShape.SizeAllCursor) if on else gl.unsetCursor()


def flat(p):
    return V(p.x, p.y, 0)
