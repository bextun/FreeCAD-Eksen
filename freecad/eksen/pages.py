"""What our large pages are made of: a sheet over the darkened window, groups of rows, and the choice of a program one comes from."""
from PySide6 import QtCore, QtGui, QtWidgets
from PySide6.QtCore import QEvent, QPoint, QRectF, QSize, Qt, Signal

from . import commands, layouts, mice
from .core import Later, fold, guard, keys, paints, pref, set_pref, tr
from .events import bus
from .record import Recorder
from .theme import T, elide, text_width
from .widgets import Button, Card, Combo, Hinted, Label, Paragraph, Switch, draw_icon, draw_keycap, draw_text, keycap_width, rounded


class Page(QtWidgets.QWidget):
    """A large sheet in the middle of the window. What lies behind is darker and waits; a click there or Esc closes the page."""
    SIZE = QSize(1010, 690)
    front = []      # the pages that are open, the topmost last

    def __init__(self, host, name):
        super().__init__(host)
        self.setObjectName(name)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.sheet = Card(self, 16, ground="bar")
        self.sheet.setObjectName(name + "Sheet")
        host.installEventFilter(self)
        bus.theme.connect(self._theme)
        self.hide()

    def open(self):
        if self not in Page.front:
            Page.front.append(self)
        self.place()
        self.show()
        self.raise_()
        self.sheet.show()
        self.sheet.lift()
        self.setFocus()

    def shut(self):
        from .shell import shell
        if self in Page.front:
            Page.front.remove(self)
        if shell.toast.parentWidget() is self:      # what it says still holds, and it must not go down with the page
            shell.toast.over(shell.stage)
        shell.hands.keyboard(self)      # or another open design would get it, and on macOS come to the front with it
        self.hide()
        self.gone()
        self.deleteLater()

    def gone(self):
        """After closing."""

    def toggle(self):
        self.shut() if self.isVisible() else self.open()

    def place(self):
        self.setGeometry(self.parentWidget().rect())
        w, h = min(self.SIZE.width(), self.width() - 32), min(self.SIZE.height(), self.height() - 32)
        self.sheet.setGeometry((self.width() - w) // 2, (self.height() - h) // 2, w, h)

    def eventFilter(self, w, e):
        if e.type() == QEvent.Type.Resize and w is self.parentWidget() and self.isVisible():
            self.place()
        return False

    def event(self, e):
        # While the page is open, letters and Esc are for it, not for commands of FreeCAD.
        if e.type() == QEvent.Type.ShortcutOverride and (e.key() == Qt.Key.Key_Escape or not e.modifiers() & (Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.AltModifier)):
            e.accept()
            return True
        return super().event(e)

    def _theme(self):
        for w in self.findChildren(QtWidgets.QWidget):
            if hasattr(w, "tone"):
                w.tone()
            w.update()
        self.update()

    def mousePressEvent(self, e):
        if not self.sheet.geometry().contains(e.position().toPoint()):
            self.shut()

    def keyPressEvent(self, e):
        if e.key() == Qt.Key.Key_Escape:
            self.shut()

    def wheelEvent(self, e):
        e.accept()

    @paints
    def paintEvent(self, _):
        QtGui.QPainter(self).fillRect(self.rect(), T.soft("shade", .55 if T.dark else .30))


class Scroll(QtWidgets.QScrollArea):
    """A part that scrolls when it is higher than its room."""

    def __init__(self, inside, name=None):
        super().__init__()
        self.setFrameShape(QtWidgets.QFrame.Shape.NoFrame)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setWidgetResizable(True)
        self.setStyleSheet("QScrollArea{background:transparent;border:0}")
        self.viewport().setAutoFillBackground(False)
        self.setWidget(inside)
        inside.setAutoFillBackground(False)
        if name:
            self.setObjectName(name)


# ---------------------------------------------------------------- groups and rows
class Row(QtWidgets.QWidget):
    """One setting: its name, a sentence about it, and the control on the right. `words` are other names the search should know."""

    def __init__(self, title, control=None, help="", words="", wide=None):
        super().__init__()
        self.title, self.control, self.words = title, control, fold(f"{title} {help} {words}")
        box = QtWidgets.QHBoxLayout(self)
        box.setContentsMargins(16, 10, 14, 10)
        box.setSpacing(18)
        text = QtWidgets.QVBoxLayout()
        text.setSpacing(1)
        text.addWidget(Label(title, "tx", 13, 500))
        self.help = Paragraph(help, 12) if help else None
        if self.help is not None:
            text.addWidget(self.help)
        box.addLayout(text, 1)
        if control is not None:
            if wide:
                control.setFixedWidth(wide)
            if not control.accessibleName():
                control.setAccessibleName(title)
            box.addWidget(control, 0, Qt.AlignmentFlag.AlignVCenter)

    def fits(self, words):
        return all(w in self.words for w in words)

    def mouseReleaseEvent(self, e):
        if isinstance(self.control, Switch) and self.control.isEnabled() and self.rect().contains(e.position().toPoint()):
            self.control.click()        # the whole line is the switch


class Frame(QtWidgets.QWidget):
    """The rounded field around rows that belong together, with thin lines between them."""

    def __init__(self, rows=()):
        super().__init__()
        self.box = QtWidgets.QVBoxLayout(self)
        self.box.setContentsMargins(0, 0, 0, 0)
        self.box.setSpacing(0)
        self.rows = []
        for r in rows:
            self.add(r)

    def add(self, row):
        self.rows.append(row)
        self.box.addWidget(row)
        return row

    @paints
    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        rounded(p, self.rect(), 12, T.soft("fld", .55), T.ln)
        first = True
        for r in self.rows:
            if not r.isHidden():
                if not first:
                    p.fillRect(QRectF(16, r.y(), self.width() - 32, 1), T.ln)
                first = False


class Group(QtWidgets.QWidget):
    """A small heading and a field of rows."""

    def __init__(self, title, rows):
        super().__init__()
        self.off = False
        box = QtWidgets.QVBoxLayout(self)
        box.setContentsMargins(0, 0, 0, 0)
        box.setSpacing(8)
        self.name = Label(title, "mu", 12, 600) if title else None
        if title:
            box.addWidget(self.name)
        self.frame = Frame([r for r in rows if r is not None])
        box.addWidget(self.frame)

    def look(self, words):
        """Shows only the rows that fit; tells whether there are any. A group that is `off` can still be searched for."""
        if self.off and not words:
            self.hide()
            return False
        any_ = False
        for r in self.frame.rows:
            on = (not words or r.fits(words)) and not getattr(r, "off", False)
            r.setVisible(on)
            any_ = any_ or on
        self.setVisible(any_)
        self.frame.update()
        return any_


class Bare(Switch):
    """Only the switch; its name stands at the left of the row."""

    def __init__(self, on, run, name=None):
        super().__init__("", on, name=name)
        self.setFixedSize(34, 24)
        self.toggled.connect(guard(run))


# ---------------------------------------------------------------- the list of pages at the left
class Nav(QtWidgets.QWidget):
    picked = Signal(str)
    ROW = 38

    def __init__(self, items):
        """items = [(id, text, icon), …]"""
        super().__init__()
        self.items, self.now, self.over = items, items[0][0], None
        self.setFixedHeight(len(items) * self.ROW)
        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.FocusPolicy.TabFocus)
        self.setAccessibleName(tr("Bölümler"))

    def select(self, id):
        if id != self.now:
            self.now = id
            self.update()

    def _at(self, y):
        i = int(y // self.ROW)
        return self.items[i][0] if 0 <= i < len(self.items) else None

    def mouseMoveEvent(self, e):
        o = self._at(e.position().y())
        if o != self.over:
            self.over = o
            self.update()

    def leaveEvent(self, _):
        self.over = None
        self.update()

    def mousePressEvent(self, e):
        if (id := self._at(e.position().y())) is not None:
            self.picked.emit(id)

    def keyPressEvent(self, e):
        step = {Qt.Key.Key_Up: -1, Qt.Key.Key_Down: 1}.get(e.key())
        if step is None:
            return super().keyPressEvent(e)
        ids = [i[0] for i in self.items]
        self.picked.emit(ids[max(0, min(len(ids) - 1, (ids.index(self.now) if self.now in ids else 0) + step))])

    @paints
    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        for i, (id, text, icon) in enumerate(self.items):
            r = QRectF(0, i * self.ROW + 1, self.width(), self.ROW - 3)
            on = id == self.now
            if on or id == self.over:
                rounded(p, r, 9, T.sel if on else T.hov)
            draw_icon(p, icon, 12, r.y() + 9, 17, self, T.tx if on else T.mu)
            draw_text(p, QRectF(39, r.y(), self.width() - 46, r.height()), elide(text, self.width() - 48, 13, 500), T.tx if on else T.mu, 13, 500)
        if self.hasFocus():
            rounded(p, self.rect(), 9, None, T.focus, 1.5)


# ---------------------------------------------------------------- which program one comes from
class Names(QtWidgets.QWidget):
    """The programs, one line each."""
    picked = Signal(str)
    ROW = 33

    def __init__(self):
        super().__init__()
        self.ids, self.over = [*layouts.LAYOUTS, layouts.OWN], None
        self.setFixedHeight(len(self.ids) * self.ROW)
        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.FocusPolicy.TabFocus)
        self.setAccessibleName(tr("Alışık olduğun program"))
        self.setObjectName("programNames")

    @staticmethod
    def mine(id):
        """A program whose mouse was changed by oneself has a small pencil."""
        return id != layouts.OWN and layouts.changed(id)

    def spot(self, id):
        return QPoint(40, self.ids.index(id) * self.ROW + self.ROW // 2)

    def _at(self, y):
        i = int(y // self.ROW)
        return self.ids[i] if 0 <= i < len(self.ids) else None

    def mouseMoveEvent(self, e):
        o = self._at(e.position().y())
        if o != self.over:
            self.over = o
            self.setToolTip(tr("Bu programın fare ayarını değiştirdin.") if o and self.mine(o) else "")
            self.update()

    def leaveEvent(self, _):
        self.over = None
        self.update()

    def mousePressEvent(self, e):
        if (id := self._at(e.position().y())) is not None:
            self.picked.emit(id)

    def keyPressEvent(self, e):
        step = {Qt.Key.Key_Up: -1, Qt.Key.Key_Down: 1}.get(e.key())
        if step is None:
            return super().keyPressEvent(e)
        self.picked.emit(self.ids[max(0, min(len(self.ids) - 1, self.ids.index(layouts.current().id) + step))])

    @paints
    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        now = layouts.current().id
        for i, id in enumerate(self.ids):
            r = QRectF(0, i * self.ROW + 1, self.width(), self.ROW - 2)
            on = id == now
            if on or id == self.over:
                rounded(p, r, 9, T.sel if on else T.hov)
            p.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)
            c = QtCore.QPointF(17, r.center().y())
            p.setPen(QtGui.QPen(T.tx if on else T.mu, 1.4))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawEllipse(c, 7, 7)
            if on:
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(T.tx)
                p.drawEllipse(c, 3.6, 3.6)
            name, room = tr(layouts.LAYOUTS[id].name) if id != layouts.OWN else tr("Kendi ayarım"), self.width() - 42
            if self.mine(id):
                draw_icon(p, "kalem", self.width() - 24, r.y() + 9, 13, self, T.focus)
                room -= 20
            draw_text(p, QRectF(34, r.y(), room + 2, r.height()), elide(name, room, 13, 600 if on else 500), T.tx if on else T.mu, 13, 600 if on else 500)
        if self.hasFocus():
            rounded(p, self.rect(), 9, None, T.focus, 1.5)


SHOWN = ("search", "y.sketch", "y.extrude", "PartDesign_Fillet", "PartDesign_Hole", "y.move", "Std_Measure", "y.line", "Sketcher_CreateRectangle", "Sketcher_CreateCircle",
         "Sketcher_Dimension", "Sketcher_Trimming", "Std_ViewFitAll", "y.home", "y.orbit", "y.visible")


class KeyStrip(QtWidgets.QWidget):
    """The most used keys of what is chosen, in a few lines."""

    def __init__(self, rows=2):
        super().__init__()
        self.rows = rows
        self.setFixedHeight(rows * 28)
        bus.keys.connect(self.update)

    @paints
    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        x, y = 0.0, 0.0
        for id in SHOWN:
            c = commands.get(id) if id != "search" else None
            key = layouts.search_key() if id == "search" else c.key if c is not None else ""
            if not key:
                continue
            name = tr("Ara") if id == "search" else c.name
            kw = keycap_width(key)
            w = kw + 7 + text_width(name, 12.5) + 20
            if x + w > self.width() and x > 0:
                x, y = 0.0, y + 28
                if y >= self.rows * 28:
                    return
            draw_keycap(p, x + kw, y + 14, key)
            draw_text(p, QRectF(x + kw + 7, y, w, 28), name, T.mu, 12.5)
            x += w


class Programs(QtWidgets.QWidget):
    """Choose the program one comes from; beside it stands what the hand does then, and a cube to try it."""

    def __init__(self, room=0):
        """`room`: how many lines there is room for, where the page around it cannot grow."""
        super().__init__()
        self.names, self.ways, self.cube, self.strip, self.recorder, self.room = Names(), mice.Ways(), mice.TryIt(), KeyStrip(), Recorder(), room
        self.names.setFixedWidth(196)
        self.cube.setFixedWidth(216)
        top = QtWidgets.QHBoxLayout()
        top.setSpacing(16)
        top.addWidget(self.names, 0, Qt.AlignmentFlag.AlignTop)
        self.list = QtWidgets.QWidget()
        middle = QtWidgets.QVBoxLayout(self.list)
        middle.setContentsMargins(0, 0, 0, 0)
        middle.setSpacing(0)
        if room:
            self.scroll = Scroll(self.ways)
            middle.addWidget(self.scroll)
        else:
            middle.addWidget(self.ways)
        middle.addSpacing(8)
        self.how = Paragraph("", 12)
        self.add = Button(tr("Tuş ekle"), "arti", "plain", 32, 14, radius=9, name="gestureAdd", clicked=lambda: self.record())
        self.reset = Button(tr("Sıfırla"), "geriyukle", "ghost", 32, 14, radius=9, name="gestureReset", clicked=lambda: self._undoable(layouts.begin_again, tr("Fare ayarı sıfırlandı.")))
        if self.add.sizeHint().width() + self.reset.sizeHint().width() > 262:      # long words: the picture alone, its name comes with the pointer
            self.reset.setText("")
        row = QtWidgets.QHBoxLayout()
        row.setSpacing(6)
        row.addWidget(self.add)
        row.addWidget(self.reset)
        row.addStretch(1)
        middle.addWidget(self.how)
        middle.addSpacing(8)
        middle.addLayout(row)
        middle.addStretch(1)
        top.addWidget(self.list, 1)
        top.addWidget(self.cube)
        top.addWidget(self.recorder, 1)
        self.recorder.hide()
        self.recorder.finished.connect(guard(self._finished))
        self.recorder.dropped.connect(guard(self._drop))
        self.ways.wanted.connect(guard(self.record))
        self.ways.dropped.connect(guard(self._drop))
        box = QtWidgets.QVBoxLayout(self)
        box.setContentsMargins(0, 0, 0, 0)
        box.setSpacing(12)
        box.addLayout(top)
        box.addWidget(self.strip)
        self.names.picked.connect(guard(self._pick))
        self.cube.used.connect(self.ways.light)
        self.again = Later(self._show, 0, self)
        bus.keys.connect(self.again)
        self._show()

    def _pick(self, id):
        self.record(None)
        if id != layouts.current().id:
            layouts.choose(id)
            self._show()

    def _reach(self, i):
        w = self.ways.parentWidget()
        while w is not None and i is not None:
            if isinstance(w, QtWidgets.QScrollArea) and w.widget() is not None:
                p = self.ways.mapTo(w.widget(), QPoint(0, i * self.ways.ROW + self.ways.ROW // 2))
                w.ensureVisible(0, p.y(), 0, self.ways.ROW)
            w = w.parentWidget()

    def _finished(self, way):
        self.ways.news = way        # lights up in the list
        self.record(None)

    def _drop(self, way):
        self.record(None)
        self._undoable(lambda: layouts.remove(way), tr("{} kaldırıldı.").format(mice.sentence(way)))

    @staticmethod
    def _undoable(do, text):
        from .shell import shell
        was = layouts.kept()
        do()
        shell.say(text, "tamam", action=tr("Geri al"), run=lambda: layouts.bring_back(was), ms=8000)

    def record(self, way=""):
        """Instead of the list and the cube: the page for a button, a new one or one of the list. None: back to them."""
        on = way is not None
        for w in (self.list, self.cube):
            w.setVisible(not on)
        self.recorder.setVisible(on)
        if on:
            self.recorder.start(way)

    def _show(self):
        self.ways.show_layout()
        if self.room:
            self.scroll.setFixedHeight(min(len(self.ways.lines), self.room) * self.ways.ROW)
        if self.ways.on is not None:        # a new line may lie further down
            QtCore.QTimer.singleShot(0, self, guard(lambda: self._reach(self.ways.on)))
        turns = any(w == "orbit" for w in layouts.mouse().values())
        self.how.setText(tr("Bir satıra tıkla: tuşunu ya da işini değiştir. Çöp kutusu kaldırır.") if turns else tr("Şimdi hiçbir tuş görünümü döndürmüyor. Modelin altındaki çubuktan yine döndürebilirsin."))
        self.reset.setVisible(layouts.changed() and layouts.mouse() != layouts.plain(layouts.current()))
        self.reset.set_tip(tr("Sıfırla"), tr("Farenin ayarı yine {} gibi olur.").format(tr(layouts.LAYOUTS[layouts.current().base].name)))
        self.cube.show_layout()
        self.names.update()


# ---------------------------------------------------------------- cards to choose from
class Choice(Hinted, QtWidgets.QAbstractButton):
    """A large card: a picture, a name and a sentence. One of several is chosen."""

    def __init__(self, name, text, icon=None, draw=None, height=104, objectname=None):
        super().__init__()
        self.name, self.text_, self.icon, self.draw = name, text, icon, draw
        self.setCheckable(True)
        self.setAutoExclusive(True)
        self.setFixedHeight(height)
        self.setAttribute(Qt.WidgetAttribute.WA_Hover)
        self.setFocusPolicy(Qt.FocusPolicy.TabFocus)
        self.setSizePolicy(QtWidgets.QSizePolicy.Policy.Expanding, QtWidgets.QSizePolicy.Policy.Fixed)
        self.setAccessibleName(name)
        self.setAccessibleDescription(text)
        if objectname:
            self.setObjectName(objectname)

    def sizeHint(self):
        return QSize(180, self.height())

    @paints
    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        on = self.isChecked()
        rounded(p, self.rect(), 12, T.sel if on else T.hov if self.underMouse() else T.soft("fld", .55), T.focus if on or self.hasFocus() else T.ln, 2 if on else 1)
        w, h = self.width(), self.height()
        text_h = 20 + (34 if self.text_ else 0)
        if self.draw is not None:
            self.draw(p, QRectF(12, 12, w - 24, h - text_h - 28))
        elif self.icon:
            size = 30 if h < 130 else 64
            draw_icon(p, self.icon, 16, 14 if size == 30 else 18, size, self, T.tx)
        draw_text(p, QRectF(16, h - text_h - 10, w - 32, 20), elide(self.name, w - 32, 13.5, 600), T.tx, 13.5, 600)
        if self.text_:
            from .theme import font
            p.setFont(font(12))
            p.setPen(T.mu)
            p.drawText(QRectF(16, h - 42, w - 30, 36), int(Qt.TextFlag.TextWordWrap | Qt.AlignmentFlag.AlignTop), self.text_)


class Purposes(QtWidgets.QWidget):
    """What one makes, as cards. The choice works at once: tabs and tools of the ribbon change places behind the page."""

    def __init__(self, columns=3, height=104):
        super().__init__()
        from . import purpose
        grid = QtWidgets.QGridLayout(self)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setSpacing(10)
        self.cards = {}
        for i, p in enumerate(purpose.PURPOSES.values()):
            c = self.cards[p.id] = Choice(tr(p.name), tr(p.text), p.icon, height=height, objectname="purpose_" + p.id)
            c.setChecked(p is purpose.current())
            c.clicked.connect(guard(lambda *_, id=p.id: purpose.choose(id)))
            grid.addWidget(c, i // columns, i % columns)
        for i in range(columns):
            grid.setColumnStretch(i, 1)


def printer_combo():
    """All printers by name, one's own size, or none."""
    from . import printing
    c = Combo(name="setPrinter")
    ids = ["", *printing.BEDS, printing.OWN]
    c.addItems([tr("Seçilmedi"), *printing.BEDS, tr("Kendi ölçüm")])
    c.setMaxVisibleItems(16)
    now = pref("Bed", "")
    c.setCurrentIndex(ids.index(now) if now in ids else 0)
    c.activated.connect(guard(lambda i: printing.choose_bed(ids[i])))
    return c


def stuff_combo():
    from . import purpose
    c = Combo(name="setStuff")
    ids = ["", *(n for n, _ in purpose.STUFF)]
    c.addItems([tr("Gösterme"), *(tr(n) for n, _ in purpose.STUFF)])
    c.setMaxVisibleItems(16)

    def show():
        now = pref("Stuff", "")
        c.setCurrentIndex(ids.index(now) if now in ids else 0)
    c.activated.connect(guard(lambda i: (set_pref("Stuff", ids[i]), bus.selection.emit())))
    bus.purpose.connect(Later(show, 0, c))
    show()
    return c


def link_button(text, run, icon=None, name=None):
    return Button(text, icon, "plain", 32, 15, radius=9, clicked=run, name=name)


__all__ = ["Bare", "Choice", "Frame", "Group", "KeyStrip", "Label", "Names", "Nav", "Page", "Programs", "Purposes", "Row", "Scroll", "keys", "link_button", "printer_combo", "stuff_combo"]
