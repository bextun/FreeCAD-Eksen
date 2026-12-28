"""The value box beside the model: the main measure of the open step, big, with OK and cancel. Typing works without clicking first."""
import FreeCAD as App
from pivy import coin
from PySide6 import QtCore, QtGui, QtWidgets
from PySide6.QtCore import QPoint, QRect, Qt

from . import state
from .camera import camera, dpr
from .core import Later, guard, paints, pref, soon, tr
from .events import bus
from .widgets import Button, Card, Line, Menu, NumberField

V = App.Vector


class ValueBox(Card):
    def __init__(self, stage, card):
        super().__init__(stage, 14, movable=True)
        self.setObjectName("eksenValue")
        self.card, self.panel, self.field, self.path = card, None, None, None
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
        bus.recomputed.connect(self.follow)
        bus.theme.connect(self._theme)

    def _theme(self):
        for w in self.findChildren(QtWidgets.QWidget):
            w.update()
        self.update()

    # ---- which step
    def _task(self):
        old, self.field, self.panel, self.path = self.field, None, self.card.panel, None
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
    def _arrow(self, v):
        """End of FreeCAD's arrow for this measure, in the model."""
        if self.path is None:
            root = v.getSceneGraph()
            coin.SoBaseKit.setSearchingChildren(True)
            a = coin.SoSearchAction()
            for name in ("SoLinearDraggerContainer", "SoRotationDraggerContainer"):
                a.reset()
                a.setType(coin.SoType.fromName(name))
                a.setInterest(coin.SoSearchAction.FIRST)
                a.setSearchingAll(False)
                a.apply(root)
                if a.getPath() is not None:
                    self.path = a.getPath().copy()
                    self.path.ref()
                    self.linear = name.startswith("SoLinear")
                    break
            coin.SoBaseKit.setSearchingChildren(False)
        if self.path is None:
            return None
        node = self.path.getTail()
        w, h = v.getSize()
        m = coin.SoGetMatrixAction(coin.SbViewportRegion(w, h))
        head = self.path.copy(0, self.path.getLength() - 1)
        m.apply(head)
        base = coin.SbVec3f(node.getField("translation").getValue())
        if self.linear:
            d = node.getPart("dragger", False).getField("translation").getValue().getValue()[1]
            s = node.getPart("dragger", False).getField("geometryScale").getValue().getValue()[1]
            up = node.getField("rotation").getValue().multVec(coin.SbVec3f(0, 1, 0))
            k = d + (5.4 * s if d >= 0 else -5.4 * s)
            base = coin.SbVec3f(*[a + b * k for a, b in zip(base.getValue(), up.getValue())])
        return V(*m.getMatrix().multVecMatrix(base).getValue())

    def _fallback(self):
        """No arrow: the middle of what the step works on."""
        o = self.panel.o
        if hasattr(self.panel, "anchor"):
            return self.panel.anchor()
        s = getattr(o, "Shape", None)
        b = s.BoundBox if s is not None and not s.isNull() else None
        return V(b.Center.x, b.Center.y, b.ZMax) if b is not None and b.isValid() else None

    def place(self):
        v = state.view()
        if self.panel is None or v is None:
            self.hide()
            return
        r = self.parentWidget().rect()
        if not self.moved:
            try:
                p = not hasattr(self.panel, "anchor") and self._arrow(v) or self._fallback()
            except ReferenceError:      # the step was just given up
                return
            except Exception:
                p = self._fallback()
            if p is None:
                at = QPoint(r.width() // 2, r.height() // 3)
            else:
                k = dpr(v)
                x, y = v.getPointOnViewport(p)
                at = QPoint(round(x / k), round((v.getSize()[1] - y) / k))
            spot = QRect(at.x() + 18 - self.width(), at.y() - 16 - self.height(), self.width(), self.height())
            spot = self._clear_of(spot, r, at)
            if spot != self.geometry():
                self.setGeometry(spot)
        if not self.isVisible():
            self.show()
            self.lift()

    def _clear_of(self, spot, r, at):
        """Inside the view and not over the card, the cube or the bar."""
        card = self.card.zone()
        right = (card.left() - 10) if not card.isNull() and spot.bottom() > card.top() - 6 else r.width() - 10
        if spot.top() < 60:     # no room above the arrow: beside it
            spot.moveTop(max(60, at.y() - self.height() // 2))
            spot.moveRight(at.x() - 26)
        spot.moveLeft(max(10, min(spot.left(), right - spot.width())))
        spot.moveTop(max(10, min(spot.top(), r.height() - spot.height() - 62)))
        return spot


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
