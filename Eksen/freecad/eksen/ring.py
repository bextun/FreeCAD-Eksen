"""The ring under the right mouse button: eight commands around the pointer, always at the same place, so that the hand learns them.
Either click right and choose, or press right, pull in a direction and let go. A click also offers the short list of what else
can be done with the selection: it opens from the button under the ring, or stands there at once; the settings say which."""
import math

from PySide6 import QtCore, QtGui, QtWidgets
from PySide6.QtCore import QPointF, QRectF, Qt, Signal

from . import commands, objects, state
from .core import paints, pref, soon, tr
from .events import bus
from .theme import T, elide, text_width
from .widgets import Button, Card, Label, draw_icon, draw_text, rounded

R, IN, MID, SIDE = 156, 62, 111, 360
# clockwise from the top
SOLID = ("PartDesign_Fillet", "PartDesign_Chamfer", "Std_Measure", "PartDesign_Thickness", "PartDesign_Mirrored", "Std_Undo", "y.sketch", "y.extrude")
SKETCH = ("y.line", "Sketcher_CreateRectangle", "Sketcher_CreateCircle", "Sketcher_Dimension", "Sketcher_Trimming", "Std_Undo", "Sketcher_ToggleConstruction", "y.finish")
LIMITS = ("Sketcher_ConstrainCoincidentUnified", "Sketcher_ConstrainHorVer", "Sketcher_ConstrainParallel", "Sketcher_ConstrainPerpendicular", "Sketcher_ConstrainTangent",
          "Sketcher_ConstrainEqual", "Std_SelectAll")
NOTHING = ("Std_Paste", "Std_SelectAll", "y.section", "Std_ViewFitAll", "y.home", "y.settings")
COLUMNS, ROW = 2, 30


def mode():
    """How the list opens: "hover", "always" (with the ring) or "click"."""
    return pref("RingList", "hover")


class Row(Button):
    """One line of the list: icon, name, key."""

    def __init__(self, text, icon, run, key, tint, parent):
        super().__init__(text, icon, "ghost", ROW, 17, parent=parent, clicked=run)
        self.letter, self.tint = key, tint or T.mu

    @paints
    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        fill, _, ink = self.colors()
        if fill is not None:
            rounded(p, self.rect(), self.radius, fill, None)
        draw_icon(p, self.icon_name, 9, (self.height() - 17) / 2, 17, self, self.tint)
        right = text_width(self.letter, 11, 500) + 10 if self.letter else 8
        room = self.width() - 34 - right
        draw_text(p, QRectF(34, 0, room + 4, self.height()), elide(self.text(), room, 13, 500), ink, 13, 500)
        if self.letter:
            draw_text(p, QRectF(self.width() - right, 0, right, self.height()), self.letter, T.mu, 11, 500)


class Near(Card):
    """A part of the ring that stands beside it. The open list folds up again when the pointer has left these parts."""

    def enterEvent(self, e):
        self.ring.away.stop()
        super().enterEvent(e)

    def leaveEvent(self, e):
        self.ring.away.start()
        super().leaveEvent(e)


class Opener(Button):
    """The button that opens the list as soon as the pointer is on it."""
    over = Signal()

    def enterEvent(self, e):
        super().enterEvent(e)
        self.over.emit()


class Bar(Near):
    """Under the ring: the last command once more, and the way to the list."""

    def __init__(self, ring):
        super().__init__(ring.parentWidget(), 12)
        self.setObjectName("eksenRingBar")
        self.ring = ring
        self.again = Button("", "yenile", "ghost", 34, 15, parent=self, name="ringAgain", clicked=ring.repeat)
        self.all = Opener(tr("Tüm seçenekler"), "uc_nokta", "ghost", 34, 15, parent=self, name="ringAll", clicked=ring.pin)

    def lay(self, last):
        x = 4
        self.again.setVisible(last is not None)
        if last is not None:
            self.again.setText(last.name)
        for b in (self.again, self.all):
            if not b.isHidden():
                b.setGeometry(x, 4, b.sizeHint().width(), 34)
                x += b.width() + 2
        self.resize(x + 2, 42)


class Options(Near):
    """The list that belongs to the ring. It is filled like a menu, so the entries come from the same place as in the tree."""

    def __init__(self, ring):
        super().__init__(ring.parentWidget(), 14)
        self.setObjectName("eksenOptions")
        self.ring, self.rows, self.last, self.title, self.line = ring, [], [], Label("", "mu", 11, 600, parent=self), 0

    def clear(self):
        for w in self.rows + self.last:
            w.hide()
            w.deleteLater()
        self.rows, self.last = [], []
        self.title.setText("")

    def head(self, text):
        self.title.setText(text)

    def addSeparator(self):
        pass        # the columns are order enough

    def _row(self, text, icon, run, key="", tint=None):
        def go():
            self.ring.close()
            soon(run)
        w = Row(text, icon, go, key, tint, self)
        w.show()
        return w

    def add(self, *args, **more):
        self.rows.append(self._row(*args, **more))

    def end(self, *args):
        """An entry under the line."""
        self.last.append(self._row(*args))

    def lay(self):
        """Down the left column first, then the right one."""
        w, y = (SIDE - 12) // 2 if COLUMNS == 2 else 236, 6
        full = w * COLUMNS + 12
        self.title.setVisible(bool(self.title.text()))
        if self.title.text():
            self.title.setGeometry(15, y + 3, full - 30, 18)
            y += 24
        for rows in (self.rows, self.last):
            n = -(-len(rows) // COLUMNS)
            for i, r in enumerate(rows):
                r.setGeometry(6 + i // n * w, y + i % n * ROW, w, ROW)
            y += n * ROW
            if rows is self.rows:
                self.line = y + 4
                y += 9
        self.resize(full, y + 6)

    def place_by(self, bar, up):
        """Next to the button, away from the ring. Where there is no room it opens to the other side, over the ring, like any menu."""
        r, w, h = self.parentWidget().rect(), self.width(), self.height()
        above, below = bar.y() - 6 - h, bar.geometry().bottom() + 7
        top = (above if above >= 8 else below) if up else (below if below + h <= r.height() - 8 else above)
        self.move(max(8, min(bar.x() + (bar.width() - w) // 2, r.width() - w - 8)), max(8, top))
        self.show()
        self.lift()

    def place_at(self, x, y):
        """Under the ring whose corner is x, y; above it when there is no room, else beside it."""
        r, w, h, edge, gap = self.parentWidget().rect(), self.width(), self.height(), SIDE // 2 - R, 10
        left, top = x + (SIDE - w) // 2, y + SIDE - edge + gap
        if top + h > r.height() - 8:
            top = y + edge - gap - h
        if top < 8:
            top = max(8, min(y + (SIDE - h) // 2, r.height() - h - 8))
            left = x + SIDE - edge + gap
            if left + w > r.width() - 8:
                left = x + edge - gap - w
        self.move(max(8, min(left, r.width() - w - 8)), top)
        self.show()
        self.lift()

    @paints
    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        solid = QtGui.QColor(T.pan)
        solid.setAlpha(255)         # it may lie over the ring
        rounded(p, self.rect(), self.radius, solid, T.ln)
        p.setPen(QtGui.QPen(T.ln, 1))
        p.drawLine(QPointF(14, self.line + .5), QPointF(self.width() - 14, self.line + .5))


class Ring(QtWidgets.QWidget):
    def __init__(self, stage):
        super().__init__(stage)
        self.setObjectName("eksenRing")
        self.setMouseTracking(True)
        self.setAttribute(Qt.WidgetAttribute.WA_NoSystemBackground)
        self.items, self.hot, self.best, self.pulling, self.left, self.at = [], None, None, False, False, QPointF()
        self.resize(SIDE, SIDE)
        self.last, self.pinned, self.up = None, False, False
        self.away = QtCore.QTimer(self)
        self.away.setSingleShot(True)
        self.away.setInterval(350)
        self.away.timeout.connect(self._fold)
        self.options, self.bar = Options(self), Bar(self)
        self.bar.all.over.connect(lambda: mode() == "hover" and self.unfold())
        self.hide()
        bus.theme.connect(self.update)

    # ---- what is offered
    def _fill(self):
        self.items = [commands.get(i) for i in (SKETCH if state.in_sketch() else SOLID)]
        p = state.Picked()
        self.best = None
        if not state.in_sketch() and p:
            self.best = (7 if p.regions or p.sketches else 6 if len(p.flat_faces) == 1 and not p.edges else 0 if p.edges or p.faces else None)

    def open(self, at, pulling=False):
        """`at` is the pointer in the stage; the ring lies around it. The list is left out while the ring is pulled."""
        if not self.isVisible():
            self._fill()
        self.hot, self.pulling, self.left, self.at = None, pulling, False, QPointF(at)
        r = self.parentWidget().rect()
        x, y = round(at.x()) - SIDE // 2, round(at.y()) - SIDE // 2
        if not pulling:     # a ring that is pulled stays under the hand even at the edge
            x, y = max(-20, min(x, r.width() - SIDE + 20)), max(-20, min(y, r.height() - SIDE + 20))
        self.move(x, y)
        self.show()
        self.raise_()
        self.update()
        if not pulling:
            self._beside(x, y)

    def close(self):
        self.hide()
        self.options.hide()
        self.bar.hide()
        self.away.stop()
        self.pulling = self.pinned = False

    # ---- the list
    def _beside(self, x, y):
        """What stands beside the ring: the list itself, or the button that opens it."""
        from .shell import shell
        self.last, self.pinned = shell.last_command, False
        self.options.hide()
        if mode() == "always":
            self.bar.hide()
            self._list()
            return self.options.place_at(x, y)
        b, r, edge = self.bar, self.parentWidget().rect(), SIDE // 2 - R
        b.lay(self.last)
        top = y + SIDE - edge + 10
        self.up = top + b.height() > r.height() - 8
        if self.up:
            top = y + edge - 10 - b.height()
        b.move(max(8, min(x + (SIDE - b.width()) // 2, r.width() - b.width() - 8)), top)
        b.show()
        b.lift()

    def unfold(self):
        if self.options.isHidden() and self.bar.isVisible():
            self._list()
            self.options.place_by(self.bar, self.up)

    def _fold(self):
        if mode() == "hover" and not self.pinned:
            self.options.hide()

    def pin(self):
        """A click on the button: the list stays, or goes when a click had opened it."""
        if self.pinned:
            self.options.hide()
        else:
            self.unfold()
        self.pinned = not self.pinned

    def repeat(self):
        self.close()
        soon(lambda: commands.trigger(self.last.id))

    # ---- choosing
    def _at(self, pos):
        d = QPointF(pos) - QPointF(SIDE / 2, SIDE / 2)
        far = math.hypot(d.x(), d.y())
        if far < (28 if self.pulling else IN) or not self.pulling and far > R:
            return None
        return round(math.degrees(math.atan2(d.x(), -d.y())) / 45) % 8

    def track(self, stage_pos):
        self._hover(self._at(self.mapFrom(self.parentWidget(), stage_pos.toPoint())))
        self.left = self.left or self.hot is not None       # back in the middle after that means: nothing

    def _hover(self, i):
        if i != self.hot:
            self.hot = i
            self.update()

    def release(self):
        """End of a pull."""
        i = self.hot
        self.close()
        if i is not None:
            self._run(i)

    def _run(self, i):
        c = self.items[i]
        soon(lambda: commands.trigger(c.id))

    def mouseMoveEvent(self, e):
        self._hover(self._at(e.position()))

    def leaveEvent(self, _):
        self._hover(None)

    def mousePressEvent(self, e):
        i = self._at(e.position())
        self.close()
        if i is not None and e.button() != Qt.MouseButton.MiddleButton:
            self._run(i)

    def _list(self):
        """What else can be done: with the selection, in a sketch, or with nothing chosen. FreeCAD's own menu stands at the end, so that nothing is missing."""
        from . import tree
        from .shell import shell
        m, p, trigger = self.options, state.Picked(), commands.trigger
        m.clear()
        o = next(iter(p.objects + [x for x, _ in p.faces + p.edges + p.points + p.regions]), None)
        if state.in_sketch() or o is None:
            for c in filter(None, map(commands.get, LIMITS if state.in_sketch() else NOTHING)):
                m.add(c.name, c.icon, lambda i=c.id: trigger(i), c.key)
            if state.in_sketch():
                m.add(tr("Sil"), "cop", lambda: trigger("Std_Delete"), "Del", tint=T.bad)
        else:
            body = state.body_of(o)
            step = body.Tip if body is not None and o is body else o
            m.head(objects.label(step or o))
            tree.object_menu(m, step or o, view=True)
        c = self.last
        if c is not None and mode() == "always":        # otherwise the bar has it
            m.end(c.name, "yenile", lambda: trigger(c.id))
        m.end(tr("FreeCAD menüsü"), "uc_nokta", lambda: shell.hands.native_menu(self.at))
        m.lay()

    # ---- painting
    @staticmethod
    def _wedge(i, inner, outer):
        a = 90 - i * 45 + 22.5
        c = QPointF(SIDE / 2, SIDE / 2)
        big, small = QRectF(c.x() - outer, c.y() - outer, 2 * outer, 2 * outer), QRectF(c.x() - inner, c.y() - inner, 2 * inner, 2 * inner)
        q = QtGui.QPainterPath()
        q.arcMoveTo(big, a)
        q.arcTo(big, a, -45)
        q.arcTo(small, a - 45, 45)
        q.closeSubpath()
        return q

    @paints
    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        p.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)
        for k in range(8):      # a soft shadow
            p.setPen(QtGui.QPen(T.soft("shade", (.05 if T.dark else .014)), 2 * (k + 1)))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawEllipse(QPointF(SIDE / 2, SIDE / 2 + 4), R, R)
        for i, c in enumerate(self.items):
            on = i == self.hot or self.hot is None and i == self.best
            p.setPen(QtGui.QPen(T.acc if on else T.ln, 1))
            p.setBrush(T.acc if on else T.pan)
            p.drawPath(self._wedge(i, IN, R))
        for i, c in enumerate(self.items):
            on = i == self.hot or self.hot is None and i == self.best
            a = math.radians(i * 45 - 90)
            x, y = SIDE / 2 + MID * math.cos(a), SIDE / 2 + MID * math.sin(a)
            ink = T.acct if on else T.tx
            draw_icon(p, c.icon, x - 14, y - 23, 28, self, ink)
            name = tr(NAMES[c.id]) if c.id in NAMES else c.name
            draw_text(p, QRectF(x - 44, y + 7, 88, 18), name, ink, 12, 600, Qt.AlignmentFlag.AlignHCenter)


NAMES = {"Sketcher_ToggleConstruction": "Yardımcı", "y.finish": "Bitir"}
