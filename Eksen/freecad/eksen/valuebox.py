"""The value box beside the model: the main measure of the open step, big, with OK and cancel. Typing works without clicking first."""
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
        self.card, self.panel, self.field, self.paths, self.side = card, None, None, None, 0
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
        self.paths = None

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
            spot = self._free_spot(at, r, [self._around(h) for h in hands])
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

    def _free_spot(self, at, r, taken):
        """Beside the arrow, where the box covers neither an arrow nor the card, the cube or the bar. It keeps to the side it is on as long as that is free."""
        from .shell import shell
        w, h, x, y = self.width(), self.height(), at.x(), at.y()
        sides = [(x + 18 - w, y - 16 - h), (x - 18, y - 16 - h), (x - w - 26, y - h // 2), (x + 26, y - h // 2), (x + 18 - w, y + 18), (x - 18, y + 18)]
        for far in (70, 120, 180):
            sides += [(x - w // 2, y - far - h), (x - w - far, y - h // 2), (x + far, y - h // 2), (x - w // 2, y + far), (x - w - far, y - far - h), (x + far, y - far - h)]
        taken = taken + [q for q in (self.card.zone(), shell.cube.geometry() if shell.cube.isVisible() else QRect(), shell.nav.geometry()) if not q.isNull()]
        best = None
        for n in [self.side] + [i for i in range(len(sides)) if i != self.side]:
            q = QRect(max(10, min(sides[n][0], r.width() - w - 10)), max(10, min(sides[n][1], r.height() - h - 10)), w, h)
            over = sum(c.width() * c.height() for c in (q.intersected(t) for t in taken) if not c.isEmpty())
            if best is None or over < best[0]:
                best = over, n, q
            if not over:
                break
        self.side = best[1]
        return best[2]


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
