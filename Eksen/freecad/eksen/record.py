"""Adding a gesture to one's own mouse: one presses the button, the program writes down which one it was, and then one says what it shall do."""
from PySide6 import QtCore, QtGui, QtWidgets
from PySide6.QtCore import QRectF, Qt, Signal

from . import commands, gestures, layouts, mice
from .core import guard, keys, paints, tr
from .events import bus
from .gestures import CLICK, DRAG, MOVE, WHEEL
from .palette import Rows
from .theme import T, elide, font, text_width
from .widgets import Button, Paragraph, TextField, draw_icon, draw_text, rounded

B, M, K = Qt.MouseButton, Qt.KeyboardModifier, Qt.Key
OFTEN = ("Std_ViewFitAll", "y.home", "Std_Undo", "Std_Redo", "y.visible")       # what a click is often wanted for
NEEDED = {K.Key_Return, K.Key_Enter, K.Key_Tab, K.Key_Backtab}                  # numbers and what ends them belong to the value box
SEEN, FAR = 5, 8


class Pad(QtWidgets.QWidget):
    """Here the hand shows what it wants, and reads what arrived. There is no picture of a mouse: everybody's has other buttons."""
    shown, refused, left = Signal(str), Signal(str), Signal()

    def __init__(self):
        super().__init__()
        self.setObjectName("gesturePad")
        self.setMinimumSize(200, 240)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setAccessibleName(tr("Tuşa bas"))
        bus.theme.connect(self.update)
        self.clear()

    def clear(self, way=""):
        self.way, self.key, self.mods, self.buttons, self.all = way, "", M.NoModifier, B.NoButton, B.NoButton
        self.start, self.done, self.worked, self.settled = None, False, False, False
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
        self.buttons, self.mods, self.settled = e.buttons(), e.modifiers(), False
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
            self.start, self.settled = None, self.done
        self.update()

    def wheelEvent(self, e):
        self.setFocus()
        if not e.buttons() & (B.LeftButton | B.RightButton):
            self.mods = e.modifiers()
            self._say(e.buttons(), e.modifiers(), WHEEL)
            self.settled = not e.buttons()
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
            self.settled = False
        elif name in ("Del", "Backspace") or e.key() in NEEDED:
            self.refused.emit(tr("Bu tuş ölçü yazmak için gerekli. Başka bir tuş dene."))
        elif name[-1:].isdigit() and not name.startswith("F"):      # what many mice for games send from their side
            self.refused.emit(tr("Rakamlar ölçü yazmak için gerekli. Bunu farenin bir tuşu gönderiyorsa, farenin kendi programında o tuşa F13 gibi bir tuş ver."))
        elif name:
            self.key, self.mods, self.worked, self.settled = name, e.modifiers(), False, False
        self.update()

    def keyReleaseEvent(self, e):
        if e.isAutoRepeat():
            return
        if e.key() in self.HELD:
            self.mods &= M(~self.HELD[e.key()].value & 0xFE000000)
        elif layouts.key_name(e) == self.key and self.key:
            alone, mods = not self.worked, e.modifiers()
            if alone:           # some mice send a key from their other buttons
                self._say(B.NoButton, mods, MOVE)
                self.settled = True
            self.key = ""
        self.update()

    def focusOutEvent(self, e):
        self.key, self.mods = "", M.NoModifier
        self.update()
        super().focusOutEvent(e)

    # ---- what one sees
    def _live(self):
        """Something is held down now. What was shown stays to be read, also while a key of it is still down."""
        return bool(self.buttons or self.key or self.mods) and not self.settled

    def _parts(self):
        """([(name, is it of the mouse), …], what the hand does with them)"""
        if self._live() or not self.way:
            held, key, buttons, kind = [n for m, n in gestures.HELD if self.mods & m], self.key, [n for b, n in gestures.BUTTONS if self.buttons & b], ""
        else:
            held, key, buttons, kind = gestures.split(self.way)
        parts = [(keys(k), False) for k in (*held, *([key] if key else []))] + [(mice.large(mice.button(b)), True) for b in buttons]
        return parts + ([(mice.large(tr("tekerlek")), True)] if kind == WHEEL else []), kind

    @paints
    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        p.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)
        r = QRectF(self.rect()).adjusted(1, 1, -1, -1)
        live = self._live()
        p.setBrush(T.fld)
        p.setPen(QtGui.QPen(T.focus if live or self.hasFocus() else T.ln, 1.6, Qt.PenStyle.SolidLine if live else Qt.PenStyle.DashLine))
        p.drawRoundedRect(r, 12, 12)
        parts, kind = self._parts()
        mid, room, center = self.height() * .46, self.width() - 28, Qt.AlignmentFlag.AlignHCenter
        if not parts:
            draw_text(p, QRectF(14, mid - 14, room, 28), elide(tr("Tuşa bas"), room, 20, 600), T.tx, 20, 600, center)
        else:
            rows, wide = [[]], 0
            for name, mouse in parts:       # as many beside each other as there is room for
                w = min(room, max(44, text_width(name, 16, 600) + 28))
                if rows[-1] and wide + w > room:
                    rows.append([])
                    wide = 0
                rows[-1].append((name, mouse, w))
                wide += w + 8
            y = mid - len(rows) * 25 - 10
            for row in rows:
                x = self.width() / 2 - (sum(w for _, _, w in row) + 8 * (len(row) - 1)) / 2
                for name, mouse, w in row:
                    rounded(p, QRectF(x, y, w, 42), 10, T.focus if mouse else T.pan, None if mouse else T.focus, 1.5)
                    draw_text(p, QRectF(x, y, w, 42), elide(name, w - 16, 16, 600), QtGui.QColor("#FFFFFF") if mouse else T.tx, 16, 600, center)
                    x += w + 8
                y += 50
            text, icon = {DRAG: (tr("Sürükle"), "tasi"), CLICK: (tr("Tıkla"), "imlec"), WHEEL: (tr("Çevir"), "cevir"), MOVE: (tr("Klavye tuşu"), "")}.get(kind, (tr("Şimdi sürükle ya da bırak") if self.buttons else "", ""))
            size = 14 if icon else 12.5
            text = elide(text, room - 26, size, 600)
            w = text_width(text, size, 600) + (24 if icon else 0)
            x = self.width() / 2 - w / 2
            if icon:
                draw_icon(p, icon, x, y + 3, 17, self, T.tx)
                x += 24
            draw_text(p, QRectF(x, y, w + 4, 23), text, T.tx if icon else T.mu, size, 600)
        text = tr("Hangi tuş olursa olsun") if not self.way else tr("Başka bir tuşa basarsan o sayılır")
        p.setFont(font(12, 500))
        p.setPen(T.mu)
        p.drawText(QRectF(14, self.height() - 60, self.width() - 28, 46), center | Qt.AlignmentFlag.AlignBottom | Qt.TextFlag.TextWordWrap, text)


class Recorder(QtWidgets.QWidget):
    """Left the pad, right what it shall do."""
    finished = Signal()

    def __init__(self):
        super().__init__()
        self.pad, self.rows = Pad(), Rows(self)
        self.head, self.text, self.note = Paragraph("", 14, "tx"), Paragraph("", 12.5), Paragraph("", 12.5, "tx")
        self.head.setFont(font(14, 600))
        self.find = TextField(hint=tr("Komut ara"), icon="ara", name="gestureFind")
        self.no = Button(tr("Kapat"), None, "plain", 32, radius=9, clicked=self.finished.emit, name="gestureCancel")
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
        self.head.setText(tr("Hangi tuş olsun?"))
        self.text.setText(tr("Soldaki alanda farenin istediğin tuşuna bas. Bırakırsan tıklama olur, basılı tutup çekersen sürükleme. Yanında Ctrl, Shift, Alt ya da bir klavye tuşu basılı olabilir; tekerleği de öyle çevirebilirsin."))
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

    def _now(self, way):
        """What it does at the moment, or None."""
        key = gestures.alone(way)
        return (layouts.table(False).get(key) or layouts.table(True).get(key)) if key else layouts.mouse().get(way)

    def take(self, way):
        if gestures.always(way):
            kind, buttons = gestures.split(way)[3], gestures.split(way)[2]
            self.start_over(tr("Tekerlek tek başına hep yakınlaştırır. Yanında bir tuş basılı tut.") if kind == WHEEL else
                            tr("Sol tık hep seçer. Yanında Alt ya da bir klavye tuşu basılı tut, ya da başka bir fare tuşu dene.") if buttons == ("L",) else
                            tr("Sağ tık hep halka menüyü açar. Yanında bir tuş basılı tut, ya da başka bir fare tuşu dene."))
            return
        self.way = way
        now = self._now(way)
        self.head.setText(keys(gestures.alone(way)) or mice.sentence(way))
        self.text.setText(tr("Şimdi: {}. Ne yapsın?").format(mice.label(now)[0]) if now and now != "none" else tr("Ne yapsın?"))
        self._refuse("")
        self.find.blockSignals(True)
        self.find.clear()
        self.find.blockSignals(False)
        self.find.setVisible(gestures.split(way)[3] in (CLICK, MOVE))
        self._fill()
        self.rows.show()

    def start_over(self, why):
        self.pad.clear()
        self.start()
        self._refuse(why)

    def _fill(self):
        kind, now = gestures.split(self.way)[3], self._now(self.way)
        if kind in (CLICK, MOVE):
            text = self.find.text().strip()
            found = commands.search(text, SEEN) if text else [commands.get(i) for i in OFTEN]
            items = [(c if c.icon and not commands.icons.has(c.icon) else c.icon or c, c.name, "", c.key, c.id) for c in found if c.id in commands.BY_ID]
        else:
            what = ("box", "orbit", "pan") if self.way == "L" else ("ring", "orbit", "pan", "zoom") if self.way == "R" else gestures.WAYS[kind]
            items = [(mice.WHAT[w][1], mice.label(w)[0], "", "", w) for w in what if kind != WHEEL or w != "zoom"]
        self.rows.show_items(items)
        self.rows.at = next((i for i, x in enumerate(items) if x[4] == now), 0 if kind in (CLICK, MOVE) else -1)
        self.rows.setVisible(bool(items))

    def _chosen(self, i):
        what, key = self.rows.items[i][4], gestures.alone(self.way)
        if key:         # a shortcut is not in the list of the mouse: it is said here, and the next one can be shown
            layouts.set_key(what, key)
            self.start_over(tr("Oldu. {} artık şunu yapar: {}. Kısayollar sayfasında da görürsün.").format(keys(key), mice.label(what)[0]))
            return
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
