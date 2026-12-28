"""The time line: every step of the active body in the order it was made. The bar shows where the next step goes in."""
import FreeCADGui as Gui
from PySide6 import QtCore, QtGui, QtWidgets
from PySide6.QtCore import QRectF, Qt

from . import objects, state
from .core import Later, guard, paints, tr
from .events import bus
from .theme import T
from .widgets import Button, Hinted, Label, Line, Menu, TipCard, draw_icon, rounded

HEIGHT, CELL = 56, 44


def _waits(o):
    """Sketches and planes after the last solid step are there to be used; they are not undone."""
    return state.is_sketch(o) or o.TypeId.removesuffix("Python") in objects.HELPERS


def steps():
    """(steps, index after which new steps go in). Without a body: everything with a shape, in the order it was made."""
    d = state.doc()
    if d is None:
        return [], -1
    b = state.view() and state.view().getActiveObject("pdbody")
    if b is None or state.is_tool(b):
        every = state.bodies(d)
        b = every[-1] if every else None
    if b is not None:
        items = list(b.Group)
        tip = b.Tip
        at = items.index(tip) if tip in items else len(items) - 1
        while at + 1 < len(items) and _waits(items[at + 1]):
            at += 1
        return items, at
    whole = next((o for o in d.Objects if state.is_a(o, "Assembly::AssemblyObject")), None)
    if whole is not None:       # an assembly: its parts, then what connects them
        joints = [j for g in whole.Group if g.TypeId == "Assembly::JointGroup" for j in g.Group]
        items = [o for o in whole.Group if not o.TypeId.startswith(("Assembly::JointGroup", "App::Origin")) and o not in joints] + joints
        return items, len(items) - 1
    items = [o for o in d.Objects if (hasattr(o, "Shape") or state.is_sketch(o)) and not o.TypeId.startswith(("App::", "TechDraw::"))]
    return items, len(items) - 1


class Strip(Hinted, QtWidgets.QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("eksenTimeline")
        self.setFixedHeight(HEIGHT - 1)
        self.setSizePolicy(QtWidgets.QSizePolicy.Policy.Expanding, QtWidgets.QSizePolicy.Policy.Fixed)
        self.setMouseTracking(True)
        self.items, self.at, self.over, self.scroll, self.selected, self.drag, self.press = [], -1, -1, 0, set(), None, None
        self.reload = Later(self._reload, 0, self)
        bus.gone.connect(guard(self._gone))
        for s in (bus.structure, bus.document, bus.recomputed, bus.view, bus.editing, bus.faces):
            s.connect(self.reload)
        bus.selection.connect(self._selection)
        bus.theme.connect(self.update)

    def _reload(self):
        old = len(self.items)
        self.items, self.at = steps()
        if len(self.items) != old:
            self.scroll = max(0, len(self.items) * CELL + 20 - self.width())
        self._selection()
        self.update()

    def _selection(self):
        d = state.doc()
        new = {o.Name for o in Gui.Selection.getSelection(d.Name)} if d else set()
        if new != self.selected:
            self.selected = new
            self.update()

    def resizeEvent(self, _):
        self.scroll = max(0, min(self.scroll, len(self.items) * CELL + 20 - self.width()))

    def _x(self, i):
        return 6 + i * CELL + (12 if i > self.at else 0) - self.scroll

    def _at(self, x):
        for i in range(len(self.items)):
            if self._x(i) <= x < self._x(i) + 40:
                return i
        return -1

    def _gone(self, o):
        self.items = [x for x in self.items if x is not o] if o is not None else []
        self.at, self.over = min(self.at, len(self.items) - 1), -1

    @paints
    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        open_ = state.open_object()
        for i, o in enumerate(self.items):
            x = self._x(i)
            if x < -44 or x > self.width():
                continue
            r = QRectF(x, 7, 40, 40)
            on, hot = o.Name in self.selected or o is open_, i == self.over
            if on or hot:
                rounded(p, r, 9, T.sel if on else T.hov, T.acc if on else None, 2 if on else 1)
            p.setOpacity(.32 if i > self.at or objects.off(o) else 1)
            draw_icon(p, objects.icon(o), x + 8, 15, 24, self)
            p.setOpacity(1)
            if objects.broken(o):
                p.setPen(QtGui.QPen(T.bar, 2))
                p.setBrush(T.bad)
                p.drawEllipse(QRectF(x + 27, 10, 10, 10))
        if self.items:
            x = self.drag if self.drag is not None else self._x(self.at) + 44 if self.at >= 0 else 2 - self.scroll
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(T.focus if self.drag is not None or self.over == -2 else T.acc)
            p.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)
            p.drawRoundedRect(QRectF(x, 8, 3, 38), 1.5, 1.5)
        for edge, there in ((0, self.scroll > 0), (self.width() - 24, len(self.items) * CELL + 20 - self.scroll > self.width())):
            if there:
                g = QtGui.QLinearGradient(edge, 0, edge + 24, 0)
                clear = T.soft("bar", 0)
                g.setColorAt(0, T.bar if edge == 0 else clear)
                g.setColorAt(1, clear if edge == 0 else T.bar)
                p.fillRect(QRectF(edge, 0, 24, self.height()), g)

    def _bar_at(self, x):
        return bool(self.items) and self.at >= 0 and abs(self._x(self.at) + 45 - x) < 6

    @guard
    def mouseMoveEvent(self, e):
        x = e.position().x()
        if self.drag is not None:
            self.drag = max(0, min(x, self.width() - 4))
            self.update()
            return
        over = -2 if self._bar_at(x) else self._at(x)
        if over != self.over:
            self.over = over
            self.setCursor(Qt.CursorShape.SplitHCursor if over == -2 else Qt.CursorShape.ArrowCursor)
            TipCard.gone()
            if over >= 0:
                name, text = objects.summary(self.items[over])
                o = self.items[over]
                self.tip = (name, tr("Bu adım hesaplanamadı. Çift tıkla, düzelt.") if objects.broken(o) else text, "")
            else:
                self.tip = (tr("Buradan sonrası beklemede"), tr("Çubuğu sürükle: yeni adım, çubuğun olduğu yere girer."), "") if over == -2 else ("", "", "")
            self.update()

    def event(self, e):
        if e.type() == QtCore.QEvent.Type.ToolTip and self.tip[0]:
            i = max(self.over, 0) if self.over != -2 else self.at
            spot = QtWidgets.QWidget(self)  # the hint points at the step, not at the whole strip
            spot.setGeometry(round(self._x(i)), 6, 40, 42)
            TipCard.display(spot, *self.tip, side="above")
            spot.deleteLater()
            return True
        return super().event(e)

    def leaveEvent(self, _):
        self.over = -1
        self.update()

    @guard
    def mousePressEvent(self, e):
        x = e.position().x()
        i = self._at(x)
        if e.button() == Qt.MouseButton.LeftButton:
            if self._bar_at(x):
                self.drag = x
            elif i >= 0:
                if not e.modifiers() & Qt.KeyboardModifier.ControlModifier:
                    Gui.Selection.clearSelection()
                Gui.Selection.addSelection(self.items[i])
            else:
                Gui.Selection.clearSelection()
        elif e.button() == Qt.MouseButton.RightButton and i >= 0:
            if self.items[i].Name not in self.selected:
                Gui.Selection.clearSelection()
                Gui.Selection.addSelection(self.items[i])
            self.menu(i, e.globalPosition().toPoint())

    @guard
    def mouseReleaseEvent(self, e):
        if self.drag is not None:
            x, self.drag = self.drag, None
            n = max(-1, min(len(self.items) - 1, round((x + self.scroll - 6) / CELL) - 1))
            self.roll(n)
            self.update()

    @guard
    def mouseDoubleClickEvent(self, e):
        i = self._at(e.position().x())
        if i >= 0 and e.button() == Qt.MouseButton.LeftButton:
            from .tree import open_object
            open_object(self.items[i])

    def wheelEvent(self, e):
        d = e.angleDelta().y() or e.angleDelta().x()
        self.scroll = max(0, min(self.scroll - d / 2, max(0, len(self.items) * CELL + 20 - self.width())))
        self.update()
        e.accept()

    def menu(self, i, at):
        from .tree import object_menu
        o, m = self.items[i], Menu(self)
        object_menu(m, o)
        first = m.actions()[1] if len(m.actions()) > 1 else None
        if state.body_of(o) is not None and i != self.at:
            a = m.add(tr("Bu adıma dön"), "saat", lambda: self.roll(i))
            if first is not None:
                m.removeAction(a)
                m.insertAction(first, a)
        m.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        m.popup(at)

    def roll(self, n):
        """Moves the bar behind step n: the model goes back to that moment."""
        if not self.items:
            return
        b = state.body_of(self.items[0])
        if b is None:
            return
        while n >= 0 and _waits(self.items[n]):
            n -= 1
        target = self.items[n] if n >= 0 else None
        if target is b.Tip or target is None:
            self.reload()
            return
        d = b.Document
        d.openTransaction(tr("Yapım sırasında gez"))
        for f in self.items:
            if not state.is_sketch(f) and hasattr(f, "Shape") and f.Visibility and f is not target:
                f.Visibility = False
        b.Tip = target
        target.Visibility = True
        d.recompute()
        d.commitTransaction()
        self.reload()


class Timeline(QtWidgets.QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(HEIGHT)
        self.strip = Strip()
        self.first = Button(icon="basa", tip=tr("Başa dön"), body=tr("İlk adımdan sonraki hâli gösterir."), icon_size=16, clicked=lambda: self._go(0))
        self.play = Button(icon="oynat", tip=tr("Yapılışını izle"), body=tr("Parçanın adım adım oluşmasını oynatır."), icon_size=16, clicked=self._play, name="eksenPlay")
        self.last = Button(icon="sona", tip=tr("Sona git"), body=tr("Bütün adımları gösterir."), icon_size=16, clicked=lambda: self._go(-1))
        self.info = Label("", "mu", 12, 400, align=Qt.AlignmentFlag.AlignRight)
        self.info.setMinimumWidth(40)
        self.body = Button("", "govde", "ghost", 32, 18, px=12, clicked=self._bodies)
        self.body.hide()
        row = QtWidgets.QHBoxLayout(self)
        row.setContentsMargins(10, 1, 12, 0)
        row.setSpacing(0)
        for w in (self.first, self.play, self.last):
            row.addWidget(w)
        row.addSpacing(8)
        line = Line(vertical=True)
        line.setFixedHeight(28)
        row.addWidget(line)
        row.addSpacing(6)
        row.addWidget(self.body)
        row.addWidget(self.strip, 1)
        row.addSpacing(10)
        row.addWidget(self.info)
        self._info = Later(self._describe, 20, self)
        self._who = Later(self._which, 20, self)
        bus.selection.connect(self._info)
        for s in (bus.structure, bus.document, bus.view):
            s.connect(self._who)
        bus.theme.connect(self.update)
        self.timer = QtCore.QTimer(self)
        self.timer.setInterval(420)
        self.timer.timeout.connect(guard(self._frame))
        self.film = None

    @paints
    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        p.fillRect(self.rect(), T.bar)
        p.fillRect(0, 0, self.width(), 1, T.ln)

    def _describe(self):
        self.info.setText(state.describe())

    def _which(self):
        every = state.bodies()
        self.body.setVisible(len(every) > 1)
        v = state.view()
        b = v.getActiveObject("pdbody") if v is not None else None
        if b is not None:
            self.body.setText(objects.label(b))
            self.body.updateGeometry()

    def _bodies(self):
        m = Menu(self)
        now = state.view().getActiveObject("pdbody") if state.view() else None
        for b in state.bodies():
            m.add(objects.label(b), None, lambda b=b: (state.activate(b), bus.structure.emit()), checked=b is now)
        m.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        m.popup(self.body.mapToGlobal(QtCore.QPoint(0, -m.sizeHint().height() - 4)))

    def _solid(self):
        return [i for i, o in enumerate(self.strip.items) if not state.is_sketch(o) and o.TypeId.removesuffix("Python") not in objects.HELPERS]

    def _go(self, where):
        s = self._solid()
        if s:
            self.strip.roll(s[where])

    # ---- the film: shows the steps one after the other without changing the design
    def _play(self):
        if self.film is not None:
            self._stop()
            return
        s = [self.strip.items[i] for i in self._solid() if i <= self.strip.at]
        if len(s) < 2:
            return
        g = Gui.ActiveDocument
        self.film = dict(steps=s, n=0, was={o.Name: o.Visibility for o in self.strip.items}, dirty=g.Modified, doc=g.Document.Name)
        self.play.set_icon("dur")
        self._frame()
        self.timer.start()

    def _frame(self):
        f = self.film
        d = state.doc()
        if f is None or d is None or d.Name != f["doc"] or f["n"] >= len(f["steps"]):
            self._stop()
            return
        for i, o in enumerate(f["steps"]):
            if o.Visibility != (i == f["n"]):
                o.Visibility = i == f["n"]
        self.strip.selected = {f["steps"][f["n"]].Name}
        self.strip.update()
        f["n"] += 1

    def _stop(self):
        self.timer.stop()
        f, self.film = self.film, None
        self.play.set_icon("oynat")
        d = state.doc()
        if f and d is not None and d.Name == f["doc"]:
            for name, on in f["was"].items():
                o = d.getObject(name)
                if o is not None and o.Visibility != on:
                    o.Visibility = on
            if not f["dirty"]:
                Gui.ActiveDocument.Modified = False
        self.strip.selected = set()
        self.strip._selection()
        self.strip.update()
