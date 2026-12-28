"""The value box beside the model: the main measure of the open step, big, with OK and cancel. Typing works without clicking first."""
import math

import FreeCAD as App
from PySide6 import QtCore, QtGui, QtWidgets
from PySide6.QtCore import QPoint, QRect, Qt

from . import handles, state
from .camera import camera, dpr
from .core import Later, complain, guard, paints, pref, soon, tr
from .events import bus
from .widgets import Button, Card, Line, Menu, NumberField

V = App.Vector


class ValueBox(Card):
    def __init__(self, stage, card):
        super().__init__(stage, 14, movable=True)
        self.setObjectName("eksenValue")
        self.card, self.panel, self.field, self.paths, self.outline, self.side = card, None, None, None, None, 0
        row = self.row = QtWidgets.QHBoxLayout(self)
        row.setContentsMargins(8, 8, 8, 8)
        row.setSpacing(6)
        self.op = _Operation("", "topla", "ghost", 40, 20, radius=10, name="valueOperation", clicked=self._operations)
        self.both = Button(icon="simetrik", height=40, icon_size=19, radius=10, tip=tr("Simetrik uzat"), body=tr("Ölçüyü eskizin iki yanına eşit böler."), name="valueBoth", clicked=self._symmetric)
        self.both.setCheckable(True)
        self.dots = Button(icon="uc_nokta", height=40, icon_size=19, radius=10, tip=tr("Diğer seçenekler"), body=tr("Sağdaki kartı açar ya da kapatır."), name="valueMore", clicked=card.toggle_card)
        self.sep = Line(vertical=True)
        self.sep.setFixedHeight(24)
        self.no = Button(icon="carpi", height=40, icon_size=18, radius=10, tip=tr("Vazgeç"), key="Esc", name="valueCancel", clicked=card.reject)
        self.ok = Button(icon="tamam", kind="primary", height=40, icon_size=20, radius=10, tip=tr("Tamam"), key="Enter", name="valueOk", clicked=card.accept)
        self.ok.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        for w in (self.op, self.both, self.dots, self.sep, self.no, self.ok):
            row.addWidget(w)
        self.follow = Later(self.place, 0, self)
        bus.task.connect(guard(self._task))
        camera.moved.connect(self.follow)
        self.settle = Later(self.place, 80, self)       # the arrows keep their size on the screen, which they find out only when they are drawn
        camera.moved.connect(self.settle.again)
        bus.recomputed.connect(guard(self._computed))
        bus.theme.connect(self._theme)

    def _theme(self):
        for w in self.findChildren(QtWidgets.QWidget):
            w.update()
        self.update()

    # ---- which step
    def _task(self):
        old, self.field, self.panel, self.side = self.field, None, self.card.panel, 0
        self._forget()
        if old is not None:
            self.row.removeWidget(old)
            old.hide()
            old.deleteLater()
        link = self.panel.link() if self.panel is not None and self.panel.main else None
        if link is None or not pref("ValueBox", True):
            self.panel = None
            self.hide()
            return
        self.moved = False
        first = link.fields[0]
        f = self.field = NumberField(first.unit, big=True, minimum=first.minimum, step=first.step, digits=first.digits, name="valueField")
        f.setFixedWidth(104)
        link.add(f)
        f.accepted.connect(self.card.accept)
        f.rejected.connect(self.card.reject)
        self.row.insertWidget(0, f)
        ops = getattr(self.panel, "op", None)
        self.op.setVisible(ops is not None)
        if ops is not None:
            v = ops.value()
            self.op.setText({"add": tr("Birleştir"), "cut": tr("Kes"), "new": tr("Yeni gövde")}[v])
            self.op.set_icon({"add": "topla", "cut": "cikar", "new": "yeni_govde"}[v])
        sides = getattr(self.panel, "sides", None)
        self.both.setVisible(sides is not None)
        if sides is not None:
            self.both.setChecked(sides.value() == 2)
            sides.changed.connect(guard(lambda v: self.both.setChecked(v == 2)))
        self.layout().activate()
        self.resize(self.layout().sizeHint())
        self.place()
        soon(self.take_focus)

    def take_focus(self):
        """Digits go into the box, wherever the mouse was last."""
        if self.field is not None and self.isVisible():
            self.field.setFocus()
            self.field.selectAll()

    def _operations(self):
        m = Menu(self)
        s = self.panel.op
        for v, text, icon in (("add", tr("Birleştir"), "topla"), ("cut", tr("Kes"), "cikar"), ("new", tr("Yeni gövde"), "yeni_govde")):
            m.add(text, icon, lambda v=v: v != s.value() and (s.set_value(v), s.changed.emit(v)), checked=v == s.value())
        m.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        m.open_under(self.op)

    def _symmetric(self):
        s = self.panel.sides
        v = 2 if self.both.isChecked() else 0
        s.set_value(v)
        s.changed.emit(v)

    # ---- where
    def _handles(self, v):
        """FreeCAD's arrows and arcs of this step, each as points in the view. The first point of the first one is where the box belongs."""
        if self.paths is not None and any(not handles.alive(p, k) for k, p in self.paths):
            self._forget()
        if self.paths is None:
            self.paths = [(k, p) for k in (handles.LINEAR, handles.TURNING) for p in handles.paths(v.getSceneGraph(), k)]
        found = [handles.points(v, p, k) for k, p in self.paths]
        return [[self._on_screen(v, q) for q in points] for points in found if points]

    @staticmethod
    def _on_screen(v, p):
        k = dpr(v)
        x, y = v.getPointOnViewport(p)
        return QPoint(round(x / k), round((v.getSize()[1] - y) / k))

    def _forget(self, *_):
        for _, p in self.paths or ():
            p.unref()
        self.paths = self.outline = None

    def _computed(self):
        self._forget()      # another way of making the step may have other arrows
        self.follow()

    def _fallback(self):
        """No arrow: the middle of what the step works on."""
        o = self.panel.o
        s = getattr(o, "Shape", None)
        b = s.BoundBox if s is not None and not s.isNull() else None
        return V(b.Center.x, b.Center.y, b.ZMax) if b is not None and b.isValid() else None

    def place(self):
        v = state.view()
        if self.panel is None or v is None:
            self.hide()
            return
        if not self.moved:
            hands = []
            try:
                hands = self._handles(v)
            except ReferenceError:      # the step was just given up
                return
            except Exception:
                complain("the arrows")
            try:
                anchor = self.panel.anchor() if hasattr(self.panel, "anchor") else None
            except ReferenceError:
                return
            r = self.parentWidget().rect()
            if hands and anchor is None:
                at = hands[0][0]
            else:
                try:
                    p = anchor or self._fallback()
                except ReferenceError:
                    return
                at = self._on_screen(v, p) if p is not None else QPoint(r.width() // 2, r.height() // 3)
            spot = self._free_spot(at, r, [self._around(h) for h in hands], self._silhouette(v))
            if spot != self.geometry():
                self.setGeometry(spot)
        if not self.isVisible():
            self.show()
            self.lift()

    @staticmethod
    def _around(points):
        """The room a hand needs at an arrow."""
        x, y = [p.x() for p in points], [p.y() for p in points]
        return QRect(QPoint(min(x), min(y)), QPoint(max(x), max(y))).adjusted(-14, -14, 14, 14)

    # ---- the part itself stays in sight
    def _corners(self):
        """Points on the edges of every solid in sight; between them they tell how far the parts reach in the picture."""
        if self.outline is None:
            shapes, pts = [], []
            for o in state.doc().Objects:
                if state.is_body(o) and o.Visibility or o.TypeId.startswith("Part::") and o.Visibility and not o.InList or o is getattr(self.panel, "o", None):
                    s = getattr(o, "Shape", None)
                    if s is not None and not s.isNull() and s.Edges:
                        shapes.append(s)
            for s in shapes:
                edges = s.Edges
                if len(edges) > 400:        # large ones by their box
                    q = s.BoundBox
                    pts += [V(x, y, z) for x in (q.XMin, q.XMax) for y in (q.YMin, q.YMax) for z in (q.ZMin, q.ZMax)]
                    continue
                for e in edges:
                    a, z = e.ParameterRange
                    straight = type(e.Curve).__name__ in ("Line", "LineSegment")
                    pts += [e.valueAt(a + (z - a) * k / 4) for k in ((0, 4) if straight else range(5))] if abs(a) < 1e9 and abs(z) < 1e9 else []
            self.outline = pts
        return self.outline

    def _silhouette(self, v):
        """The outline of the parts in the picture, a little larger; None when nothing is there."""
        try:
            pts = self._corners()
        except Exception:       # a step in the middle of being made
            return None
        cam = camera.node(v)
        if len(pts) < 3 or cam is None:
            return None
        k, (w, h) = dpr(v), v.getSize()
        if state.parallel(v):
            r, t = camera.rotation(cam).inverted(), camera.target(cam)
            s = h / camera.height(cam) / k
            flat = [r.multVec(p - t) for p in pts]
            on = [(w / k / 2 + p.x * s, h / k / 2 - p.y * s) for p in flat]
        else:
            on = [(q.x(), q.y()) for q in (self._on_screen(v, p) for p in pts)]
        return Outline(hull(on))

    def _free_spot(self, at, r, taken, part=None):
        """As near to the arrow as it can be without covering the part, an arrow, the card, the cube or the bar. Where the part fills the picture
        the box goes to the bottom. It keeps to its side as long as another one is not clearly nearer."""
        from .shell import shell
        w, h, x, y = self.width(), self.height(), at.x(), at.y()
        nav = shell.nav.geometry()
        taken = taken + [q for q in (self.card.zone(), shell.cube.geometry() if shell.cube.isVisible() else QRect(), nav) if not q.isNull()]
        room = r.adjusted(10, 10, -10, -10)

        def nearest(part):
            best = None
            for n in range(16):
                a = math.tau * n / 16
                dx, dy = math.cos(a), -math.sin(a)
                for far in range(0, 421, 14):
                    # the edge of the box that looks at the arrow starts this far from it
                    q = QRect(round(x + dx * (far + 22 + w / 2) - w / 2), round(y + dy * (far + 22 + h / 2) - h / 2), w, h)
                    if not room.contains(q):
                        if far > 60:
                            break
                        continue
                    if any(q.intersects(t) for t in taken) or part is not None and part.meets(q.x() - 8, q.y() - 8, q.x() + w + 8, q.y() + h + 8):
                        continue
                    cost = far + (0 if n == self.side else 45) + (14 if n in (0, 8) else 0)
                    if best is None or cost < best[0]:
                        best = cost, n, q
                    break
            return best
        best = nearest(part)
        if best is None:
            # no free place: at the bottom, where the hand and the eye do not work, unless an arrow is just there
            left, right = 10, (self.card.zone().left() if not self.card.zone().isNull() and self.card.zone().bottom() > nav.top() - h - 12 else r.width()) - 10
            low = QRect(max(left, min(right - w, nav.center().x() - w // 2)), nav.top() - h - 10, w, h)
            if not any(low.intersects(t) for t in taken):
                return low
            best = nearest(None) or (0, self.side, low)
        self.side = best[1]
        return best[2]


def hull(points):
    """The corners of the smallest outline without dents around the points."""
    pts, out = sorted({(round(x), round(y)) for x, y in points}), []
    for run in (pts, pts[::-1]):
        part = []
        for p in run:
            while len(part) > 1 and (part[-1][0] - part[-2][0]) * (p[1] - part[-2][1]) - (part[-1][1] - part[-2][1]) * (p[0] - part[-2][0]) <= 0:
                part.pop()
            part.append(p)
        out += part[:-1]
    return out


class Outline:
    """An outline without dents, ready to be asked often whether an upright box meets it."""

    def __init__(self, points):
        x, y = [p[0] for p in points], [p[1] for p in points]
        self.left, self.right, self.top, self.bottom = min(x), max(x), min(y), max(y)
        self.edges = []     # (nx, ny, c): outside is where nx x + ny y > c
        for (ax, ay), (bx, by) in zip(points, points[1:] + points[:1]):
            nx, ny = by - ay, ax - bx
            self.edges.append((nx, ny, nx * ax + ny * ay))

    def meets(self, x0, y0, x1, y1):
        if x0 > self.right or x1 < self.left or y0 > self.bottom or y1 < self.top:
            return False
        return not any(nx * (x0 if nx > 0 else x1) + ny * (y0 if ny > 0 else y1) > c for nx, ny, c in self.edges)


class _Operation(Button):
    """"Birleştir ▾" """

    def sizeHint(self):
        s = super().sizeHint()
        return QtCore.QSize(s.width() + 18, s.height())

    @paints
    def paintEvent(self, e):
        from .theme import T
        from .widgets import draw_icon, draw_text, rounded
        p = QtGui.QPainter(self)
        if self.underMouse():
            rounded(p, self.rect(), self.radius, T.hov)
        draw_icon(p, self.icon_name, 11, 10, 20, self)
        draw_text(p, self.rect().adjusted(37, 0, -18, 0), self.text(), T.tx, 13, 500)
        draw_icon(p, "asagi", self.width() - 23, 13.5, 13, self, T.mu)
