"""Adding a gesture to one's own mouse: one shows it, the program writes down what it was, and then one says what it shall do."""
from PySide6 import QtCore, QtGui, QtWidgets
from PySide6.QtCore import QPointF, QRectF, Qt, Signal

from . import commands, gestures, layouts, mice
from .core import guard, keys, paints, tr
from .events import bus
from .gestures import CLICK, DRAG, WHEEL
from .palette import Rows
from .theme import T, elide, font, text_width
from .widgets import Button, Paragraph, TextField, draw_text, rounded

B, M, K = Qt.MouseButton, Qt.KeyboardModifier, Qt.Key
OFTEN = ("Std_ViewFitAll", "y.home", "Std_Undo", "Std_Redo", "y.visible")       # what a click is often wanted for
NEEDED = {K.Key_Return, K.Key_Enter, K.Key_Tab, K.Key_Backtab}                  # numbers and what ends them belong to the value box
SEEN, FAR = 5, 8


class Pad(QtWidgets.QWidget):
    """Here the hand shows what it wants. A large mouse shows what arrives."""
    shown, refused, left = Signal(str), Signal(str), Signal()

    def __init__(self):
        super().__init__()
        self.setObjectName("gesturePad")
        self.setMinimumSize(200, 240)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setAccessibleName(tr("İstediğin hareketi burada yap"))
        bus.theme.connect(self.update)
        self.clear()

    def clear(self, way=""):
        self.way, self.key, self.mods, self.buttons, self.all = way, "", M.NoModifier, B.NoButton, B.NoButton
        self.start, self.done, self.worked = None, False, False
        self.update()

    def _say(self, buttons, mods, kind):
        way = gestures.name(buttons, mods, self.key, kind)
        self.done = self.worked = True
        self.way = way
        self.update()
        self.shown.emit(way)

    # ---- the mouse
    def mousePressEvent(self, e):
        self.setFocus()
        if self.start is None:
            self.start, self.done, self.all = e.position(), False, B.NoButton
        self.buttons, self.mods = e.buttons(), e.modifiers()
        self.all |= e.button()
        self.update()

    mouseDoubleClickEvent = mousePressEvent

    def mouseMoveEvent(self, e):
        if self.start is not None and e.buttons() and not self.done and (e.position() - self.start).manhattanLength() >= FAR:
            self._say(e.buttons(), e.modifiers(), DRAG)

    def mouseReleaseEvent(self, e):
        self.buttons = e.buttons()
        if not e.buttons():
            if self.start is not None and not self.done and self.all == e.button():     # two buttons at once are no click
                self._say(e.button(), e.modifiers(), CLICK)
            self.start = None
        self.update()

    def wheelEvent(self, e):
        self.setFocus()
        if not e.buttons() & (B.LeftButton | B.RightButton):
            self.mods = e.modifiers()
            self._say(e.buttons(), e.modifiers(), WHEEL)
        e.accept()

    def contextMenuEvent(self, e):
        e.accept()

    # ---- the keys
    def event(self, e):
        if e.type() == QtCore.QEvent.Type.ShortcutOverride:
            e.accept()
            return True
        if e.type() == QtCore.QEvent.Type.KeyPress and e.key() in (K.Key_Tab, K.Key_Backtab):
            return True
        return super().event(e)

    HELD = {K.Key_Shift: M.ShiftModifier, K.Key_Control: M.ControlModifier, K.Key_Alt: M.AltModifier}

    def keyPressEvent(self, e):
        if e.isAutoRepeat():
            return
        name = layouts.key_name(e)
        if e.key() == K.Key_Escape:
            self.left.emit()
        elif e.key() in self.HELD:
            self.mods |= self.HELD[e.key()]
        elif name in ("Del", "Backspace") or e.key() in NEEDED or name[-1:].isdigit() and not name.startswith("F"):
            self.refused.emit(tr("Bu tuş ölçü yazmak için gerekli. Başka bir tuş dene."))
        elif name:
            self.key, self.worked = name, False
        self.update()

    def keyReleaseEvent(self, e):
        if e.isAutoRepeat():
            return
        if e.key() in self.HELD:
            self.mods &= M(~self.HELD[e.key()].value & 0xFE000000)
        elif layouts.key_name(e) == self.key and self.key:
            self.key = ""
            if not self.worked:
                self.refused.emit(tr("Tuşu basılı tut ve o sırada fareyi kullan. Yalnızca tuşla başlayan komutlar Kısayollar sayfasında."))
        self.update()

    def focusOutEvent(self, e):
        self.key, self.mods = "", M.NoModifier
        self.update()
        super().focusOutEvent(e)

    # ---- the picture
    @paints
    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        p.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)
        r = QRectF(self.rect()).adjusted(1, 1, -1, -1)
        live = bool(self.buttons or self.key or self.mods)
        p.setBrush(T.fld)
        p.setPen(QtGui.QPen(T.focus if live or self.hasFocus() else T.ln, 1.6, Qt.PenStyle.SolidLine if live else Qt.PenStyle.DashLine))
        p.drawRoundedRect(r, 12, 12)
        if live or not self.way:
            held, key, buttons, kind = tuple(n for m, n in gestures.HELD if self.mods & m), self.key, tuple(n for b, n in gestures.BUTTONS if self.buttons & b), ""
        else:
            held, key, buttons, kind = gestures.split(self.way)
        h, mid = 104.0, self.height() * .46
        w = h * .66
        x = self.width() / 2 - w / 2
        mice.draw_mouse(p, x, mid - h / 2, h, (*buttons, *(("W",) if kind == WHEEL else ())), T.mu, T.focus, sides=True)
        caps = [*held, *([key] if key else [])]
        if caps:        # above the mouse
            wide = [max(34, text_width(keys(k), 13, 600) + 20) for k in caps]
            cx = self.width() / 2 - (sum(wide) + 6 * (len(caps) - 1)) / 2
            for k, cw in zip(caps, wide):
                rounded(p, QRectF(cx, mid - h / 2 - 44, cw, 28), 7, T.pan, T.focus, 1.4)
                draw_text(p, QRectF(cx, mid - h / 2 - 44, cw, 28), keys(k), T.tx, 13, 600, Qt.AlignmentFlag.AlignHCenter)
                cx += cw + 6
        if kind == DRAG or kind == WHEEL:
            p.setPen(QtGui.QPen(T.focus, 2.2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
            for s in (-1, 1):       # two small arrows: it moves, or the wheel turns
                if kind == DRAG:
                    a = QPointF(self.width() / 2 + s * (w / 2 + 34), mid)
                    p.drawLine(QPointF(self.width() / 2 + s * (w / 2 + 14), mid), a)
                    ends = [a + QPointF(-s * 7, -7), a + QPointF(-s * 7, 7)]
                else:
                    a = QPointF(x + w + 20, mid - h * .25 + s * 17)
                    p.drawLine(QPointF(x + w + 20, mid - h * .25 + s * 3), a)
                    ends = [a + QPointF(-6, -s * 6), a + QPointF(6, -s * 6)]
                for q in ends:
                    p.drawLine(a, q)
        text = tr("İstediğin hareketi burada yap") if not self.way else tr("Başka bir hareket yaparsan o sayılır")
        draw_text(p, QRectF(10, self.height() - 34, self.width() - 20, 20), elide(text, self.width() - 20, 12, 500), T.mu, 12, 500, Qt.AlignmentFlag.AlignHCenter)


class Recorder(QtWidgets.QWidget):
    """Left the pad, right what it shall do."""
    finished = Signal()

    def __init__(self):
        super().__init__()
        self.pad, self.rows = Pad(), Rows(self)
        self.head, self.text, self.note = Paragraph("", 14, "tx"), Paragraph("", 12.5), Paragraph("", 12.5, "tx")
        self.head.setFont(font(14, 600))
        self.find = TextField(hint=tr("Komut ara"), icon="ara", name="gestureFind")
        self.no = Button(tr("Vazgeç"), None, "plain", 32, radius=9, clicked=self.finished.emit, name="gestureCancel")
        self.way = ""
        side = QtWidgets.QVBoxLayout()
        side.setSpacing(8)
        for w in (self.head, self.text, self.note, self.find, self.rows):
            side.addWidget(w)
        side.addStretch(1)
        side.addWidget(self.no, 0, Qt.AlignmentFlag.AlignRight)
        box = QtWidgets.QHBoxLayout(self)
        box.setContentsMargins(0, 0, 0, 0)
        box.setSpacing(16)
        box.addWidget(self.pad, 1)
        box.addLayout(side, 1)
        self.pad.shown.connect(guard(self.take))
        self.pad.refused.connect(guard(self._refuse))
        self.pad.left.connect(self.finished)
        self.rows.chosen.connect(guard(self._chosen))
        self.find.textChanged.connect(guard(lambda *_: self._fill()))
        self.find.installEventFilter(self)

    def start(self, way=""):
        """`way`: one that is known already and shall only do something else."""
        self.pad.clear(way)
        self.way = ""
        self.head.setText(tr("Hareketi göster"))
        self.text.setText(tr("Bir fare tuşuyla sürükle ya da tıkla. Yan tuşlar da olur. Ctrl, Shift, Alt ya da bir klavye tuşunu basılı tutarsan o da sayılır; tekerleği de öyle çevirebilirsin."))
        self.text.show()
        self._refuse(self._taken())
        for w in (self.find, self.rows):
            w.hide()
        self.show()
        if way:
            self.take(way)
        else:
            self.pad.setFocus()

    @staticmethod
    def _taken():
        """A button that never arrives here needs a word, or one would press it again and again."""
        lost = [mice.button(b) for b in layouts.taken()]
        return tr("KDE şu tuşu başka bir işe ayırmış, program onu göremez: {}. Geri almak için KDE'nin Sistem Ayarları, Fare sayfasına bak.").format(", ".join(lost)) if lost else ""

    def _refuse(self, text):
        self.note.setText(text)
        self.note.setVisible(bool(text))

    def take(self, way):
        if gestures.always(way):
            kind, buttons = gestures.split(way)[3], gestures.split(way)[2]
            self.start_over(tr("Tekerlek tek başına hep yakınlaştırır. Yanında bir tuş basılı tut.") if kind == WHEEL else
                            tr("Sol tık hep seçer. Yanında Alt ya da bir klavye tuşu basılı tut, ya da başka bir fare tuşu dene.") if buttons == ("L",) else
                            tr("Sağ tık hep halka menüyü açar. Yanında bir tuş basılı tut, ya da başka bir fare tuşu dene."))
            return
        self.way = way
        now = layouts.mouse().get(way)
        self.head.setText(mice.sentence(way))
        self.text.setText(tr("Şimdi: {}. Ne yapsın?").format(mice.label(now)[0]) if now and now != "none" else tr("Ne yapsın?"))
        self._refuse("")
        self.find.blockSignals(True)
        self.find.clear()
        self.find.blockSignals(False)
        self.find.setVisible(gestures.split(way)[3] == CLICK)
        self._fill()
        self.rows.show()

    def start_over(self, why):
        self.pad.clear()
        self.start()
        self._refuse(why)

    def _fill(self):
        kind, now = gestures.split(self.way)[3], layouts.mouse().get(self.way)
        if kind == CLICK:
            text = self.find.text().strip()
            found = commands.search(text, SEEN) if text else [commands.get(i) for i in OFTEN]
            items = [(c if c.icon and not commands.icons.has(c.icon) else c.icon or c, c.name, "", c.key, c.id) for c in found if c.id in commands.BY_ID]
        else:
            what = ("box", "orbit", "pan") if self.way == "L" else ("ring", "orbit", "pan", "zoom") if self.way == "R" else gestures.WAYS[kind]
            items = [(mice.WHAT[w][1], mice.label(w)[0], "", "", w) for w in what if kind != WHEEL or w != "zoom"]
        self.rows.show_items(items)
        self.rows.at = next((i for i, x in enumerate(items) if x[4] == now), 0 if kind == CLICK else -1)
        self.rows.setVisible(bool(items))

    def _chosen(self, i):
        what = self.rows.items[i][4]
        self.finished.emit()
        layouts.change(self.way, what)

    def eventFilter(self, w, e):
        t = e.type()
        if t == QtCore.QEvent.Type.ShortcutOverride:
            e.accept()
            return True
        if t == QtCore.QEvent.Type.KeyPress:
            if e.key() in (K.Key_Down, K.Key_Up):
                self.rows.step(1 if e.key() == K.Key_Down else -1)
                return True
            if e.key() in (K.Key_Return, K.Key_Enter) and self.rows.items:
                self._chosen(max(0, self.rows.at))
                return True
            if e.key() == K.Key_Escape:
                self.finished.emit()
                return True
        return False
