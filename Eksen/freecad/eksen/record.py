"""What a button of the mouse shall do, for a new one and for one that is in the list already. One presses the button, the program writes down which
one it was; whether it is a click or a drag, and what is held with it, is shown with the hand or chosen below; then one says what it shall do."""
from PySide6 import QtCore, QtGui, QtWidgets
from PySide6.QtCore import QRectF, Qt, Signal

from . import commands, gestures, layouts, mice
from .core import guard, keys, paints, tr
from .events import bus
from .gestures import CLICK, DRAG, MOVE, WHEEL
from .palette import Rows
from .theme import T, elide, font, text_width
from .widgets import Button, Label, Paragraph, Segment, TextField, draw_text, rounded

B, M, K = Qt.MouseButton, Qt.KeyboardModifier, Qt.Key
OFTEN = ("Std_ViewFitAll", "y.home", "Std_Undo", "Std_Redo", "y.visible")       # what a click is often wanted for
NEEDED = {K.Key_Return, K.Key_Enter, K.Key_Tab, K.Key_Backtab}                  # numbers and what ends them belong to the value box
SEEN, FAR = 5, 8
SIDES = {"L": ("box", "orbit", "pan"), "R": ("ring", "orbit", "pan", "zoom")}    # what the two that are always there may do


class Pad(QtWidgets.QWidget):
    """Here the hand shows what it wants, and reads what arrived. There is no picture of a mouse: everybody's has other buttons."""
    shown, refused, left = Signal(str), Signal(str), Signal()

    def __init__(self):
        super().__init__()
        self.setObjectName("gesturePad")
        self.setMinimumSize(200, 130)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setAccessibleName(tr("Tuşa bas"))
        bus.theme.connect(self.update)
        self.clear()

    def clear(self):
        self.parts, self.key, self.mods, self.buttons, self.all = None, "", M.NoModifier, B.NoButton, B.NoButton
        self.start, self.done, self.worked, self.settled = None, False, False, False
        self.update()

    def show_parts(self, parts):
        """(held keys, key of the keyboard, buttons, kind), as gestures.split() gives them; None: nothing yet."""
        self.parts = parts
        self.update()

    def _say(self, buttons, mods, kind):
        way = gestures.name(buttons, mods, self.key, kind)
        self.done = self.worked = True
        self.show_parts(gestures.split(way))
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
        if self._live() or self.parts is None:
            held, key, buttons, kind = [n for m, n in gestures.HELD if self.mods & m], self.key, [n for b, n in gestures.BUTTONS if self.buttons & b], ""
        else:
            held, key, buttons, kind = self.parts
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
            text = tr("Şimdi sürükle ya da bırak") if self.buttons else {MOVE: tr("Klavye tuşu") if self.parts and self.parts[1] else tr("Fareyi oynat")}.get(kind, "")
            draw_text(p, QRectF(14, y, room, 23), elide(text, room, 12.5, 600), T.mu, 12.5, 600, center)
        text = tr("Hangi tuş olursa olsun") if self.parts is None else tr("Başka bir tuşa basarsan o sayılır")
        p.setFont(font(12, 500))
        p.setPen(T.mu)
        p.drawText(QRectF(14, self.height() - 60, self.width() - 28, 46), center | Qt.AlignmentFlag.AlignBottom | Qt.TextFlag.TextWordWrap, text)


class Cap(Button):
    """A key that is held with the button: on or off."""

    def __init__(self, text, name, clicked):
        super().__init__(text, None, "plain", 28, radius=7, px=12, name=name, clicked=clicked)
        self.setCheckable(True)
        self.setMinimumWidth(20)
        self.setSizePolicy(QtWidgets.QSizePolicy.Policy.Expanding, QtWidgets.QSizePolicy.Policy.Fixed)

    def colors(self):
        if self.isChecked():
            return T.soft("focus", .16), T.focus, T.tx
        return (T.hov if self.underMouse() and self.isEnabled() else T.fld), T.ln, T.mu


class Recorder(QtWidgets.QWidget):
    """Left the button and how it is used, right what it shall do."""
    finished = Signal(str)          # the one that has a job now, "" if it was given up
    dropped = Signal(str)

    def __init__(self):
        super().__init__()
        self.pad, self.rows = Pad(), Rows(self)
        self.kind = Segment([(DRAG, tr("Sürükle"), None), (CLICK, tr("Tıkla"), None), (WHEEL, mice.large(tr("tekerlek")), None)], height=34, name="gestureKind")
        self.kind.changed.connect(self._kind)
        self.held = {n: Cap(keys(n), f"gesture{n}", lambda n=n: self._hold(n)) for n in ("Ctrl", "Shift", "Alt")}
        self.other = Cap("", "gestureKey", lambda: self._hold(""))
        self.with_ = Label(tr("Yanında basılı tut (istersen)"), "mu", 11.5, 500)
        self.head, self.text, self.note = Paragraph("", 14, "tx"), Paragraph("", 12.5), Paragraph("", 12.5, "tx")
        self.head.setFont(font(14, 600))
        self.find = TextField(hint=tr("Komut ara"), icon="ara", name="gestureFind")
        self.bin = Button("", "cop", "plain", 32, 15, tip=tr("Kaldır"), radius=9, clicked=lambda: self.dropped.emit(self.origin), name="gestureRemove")
        self.no = Button(tr("Kapat"), None, "plain", 32, radius=9, clicked=lambda: self.finished.emit(""), name="gestureCancel")
        self.yes = Button(tr("Tamam"), None, "primary", 32, radius=9, clicked=lambda: self._done(self._job()), name="gestureOk")
        self.origin, self.way, self.told, self.state = "", "", None, None
        left = QtWidgets.QVBoxLayout()
        left.setSpacing(8)
        left.addWidget(self.pad, 1)
        left.addWidget(self.kind)
        left.addWidget(self.with_)
        row = QtWidgets.QHBoxLayout()
        row.setSpacing(6)
        for w in (*self.held.values(), self.other):
            row.addWidget(w)
        left.addLayout(row)
        side = QtWidgets.QVBoxLayout()
        side.setSpacing(8)
        for w in (self.head, self.text, self.note, self.find, self.rows):
            side.addWidget(w)
        side.addStretch(1)
        row = QtWidgets.QHBoxLayout()
        row.setSpacing(8)
        row.addWidget(self.bin)
        row.addStretch(1)
        row.addWidget(self.no)
        row.addWidget(self.yes)
        side.addLayout(row)
        box = QtWidgets.QHBoxLayout(self)
        box.setContentsMargins(0, 0, 0, 0)
        box.setSpacing(16)
        box.addLayout(left, 1)
        box.addLayout(side, 1)
        self.pad.shown.connect(guard(self.take))
        self.pad.refused.connect(guard(self._refuse))
        self.pad.left.connect(guard(lambda: self.finished.emit("")))
        self.rows.chosen.connect(guard(lambda i: self._done(self.rows.items[i][4])))
        self.find.textChanged.connect(guard(lambda *_: self._fill()))
        self.find.installEventFilter(self)

    def start(self, way=""):
        """`way`: one that is in the list and shall be changed. Then everything stands as it is, and any part of it can be another one."""
        self.pad.clear()
        self.origin, self.state = way, gestures.split(way) if way else None
        self.told = self.state[3] if way else None
        self.bin.tint = T.bad
        self.show()
        self.pad.setFocus()
        self._show()
        if not way:
            self._refuse(self._taken())

    @staticmethod
    def _taken():
        """A button that never arrives here needs a word, or one would press it again and again."""
        lost = [mice.button(b) for b in layouts.taken()]
        return tr("KDE şu tuşu başka bir işe ayırmış, program onu göremez: {}. Geri almak için KDE'nin Sistem Ayarları, Fare sayfasına bak.").format(", ".join(lost)) if lost else ""

    def _refuse(self, text):
        self.note.setText(text)
        self.note.setVisible(bool(text))

    # ---- which button, and how
    def take(self, way):
        """The hand has shown something. Whoever has said below that it is a drag only needs to press the button."""
        mods, key, buttons, kind = gestures.split(way)
        if kind == CLICK and self.told in (DRAG, WHEEL):
            kind = self.told
        elif self.told and kind in (DRAG, WHEEL):
            self.told = kind
        self.state = mods, key, buttons, kind
        self._show()

    def _kind(self, kind):
        self.told = kind
        self.state = (*self.state[:3], kind)
        self.pad.setFocus()         # a key is still read there
        self._show()

    def _hold(self, name):
        mods, key, buttons, kind = self.state
        self.state = (tuple(n for n in gestures.MODS if (n in mods) != (n == name)), key, buttons, kind) if name else (mods, "", buttons, kind)
        self.pad.setFocus()
        self._show()

    def _parts(self):
        """What counts of it: a click has one button, and the wheel is never turned with the left or the right one."""
        mods, key, buttons, kind = self.state
        return mods, key, buttons[:1] if kind == CLICK else tuple(b for b in buttons if b not in ("L", "R")) if kind == WHEEL else buttons, kind

    @staticmethod
    def _why(parts):
        """Why this cannot be, or ""."""
        _, _, buttons, kind = parts
        if kind in (DRAG, CLICK) and not buttons:
            return tr("Önce soldaki kutuda bir fare tuşuna bas.")
        if not gestures.always(gestures.word(*parts)):
            return ""
        return (tr("Tekerlek tek başına hep yakınlaştırır. Yanında bir tuş basılı tut.") if kind == WHEEL else
                tr("Sol tık hep seçer. Sürükle'yi seç, yanında Alt ya da bir klavye tuşu basılı tut, ya da başka bir fare tuşu dene.") if buttons == ("L",) else
                tr("Sağ tık hep halka menüyü açar. Sürükle'yi seç, yanında bir tuş basılı tut, ya da başka bir fare tuşu dene."))

    def _show(self):
        """Everything on this page says the same: the pad, the choices below it, and the jobs beside it."""
        if self.state is not None and not any(self.state[:3]) and self.state[3] == MOVE:
            self.state = None       # the last key was taken away
        parts = self._parts() if self.state else None
        why = self._why(parts) if parts else ""
        word = gestures.word(*parts) if parts else ""
        kind = parts[3] if parts else None
        self.way = "" if why else word
        self.pad.show_parts(parts)
        self.kind.setEnabled(kind in (DRAG, CLICK, WHEEL))
        self.kind.set_value(kind if self.kind.isEnabled() else None)
        for n, b in self.held.items():
            b.setEnabled(parts is not None)
            b.setChecked(parts is not None and n in parts[0])
        self.other.setText(keys(parts[1]) if parts else "")
        self.other.setVisible(bool(parts and parts[1] and kind != MOVE))
        self.other.setChecked(True)
        key = gestures.alone(self.way)
        self.head.setText(keys(key) or (mice.sentence(word) if word and (parts[2] or kind in (WHEEL, MOVE)) else tr("Hangi tuş olsun?")))
        now = self._now(self.way)
        self.text.setText(tr("Soldaki kutuda farenin istediğin tuşuna bas. Sonra altından tıklama mı, sürükleme mi olacağını seç. Kutuda doğrudan sürükleyebilir, tekerleği çevirebilir, "
                             "yanında Ctrl, Shift, Alt ya da bir klavye tuşu da basılı tutabilirsin.") if parts is None else
                          tr("Şimdi: {}. Ne yapsın?").format(mice.label(now)[0]) if now and now != "none" else tr("Ne yapsın?"))
        self.text.setVisible(not why)
        self._refuse(why)
        self.find.blockSignals(True)
        self.find.clear()
        self.find.blockSignals(False)
        self.find.setVisible(bool(self.way) and kind in (CLICK, MOVE) and (kind == CLICK or bool(key)))
        self._fill()
        self.bin.setVisible(bool(self.origin) and not gestures.always(self.origin) and self.origin not in SIDES)
        self.no.setText(tr("Vazgeç") if self.origin or parts else tr("Kapat"))
        self.no.updateGeometry()

    # ---- what it shall do
    def _now(self, way):
        """What it does at the moment, or None."""
        key = gestures.alone(way)
        return (layouts.table(False).get(key) or layouts.table(True).get(key)) if key else layouts.mouse().get(way)

    def _job(self):
        """What is ticked: the one that is being changed keeps its job as long as the new button can do it."""
        what = layouts.mouse().get(self.origin)
        return what if what and self.way and gestures.fits(self.way, what, commands.BY_ID) else self._now(self.way)

    def _fill(self):
        kind, now = gestures.split(self.way)[3], self._job()
        if not self.way:
            items = []
        elif kind == CLICK or gestures.alone(self.way):
            text = self.find.text().strip()
            found = commands.search(text, SEEN) if text else [commands.get(i) for i in ([now] if now in commands.BY_ID and now not in OFTEN else []) + list(OFTEN)][:SEEN]
            items = [(c if c.icon and not commands.icons.has(c.icon) else c.icon or c, c.name, "", c.key, c.id) for c in found if c.id in commands.BY_ID]
        else:
            items = [(mice.WHAT[w][1], mice.label(w)[0], "", "", w) for w in SIDES.get(self.way) or gestures.WAYS[kind] if kind != WHEEL or w != "zoom" or now == w]
        at = next((i for i, x in enumerate(items) if x[4] == now), -1)
        self.rows.show_items(items, at)
        self.rows.at = at if at >= 0 else 0 if self.find.isVisible() else -1
        self.rows.setVisible(bool(items))
        self.yes.setVisible(bool(self.origin))
        self.yes.setEnabled(bool(self.way and now and not gestures.alone(self.way)))

    def _done(self, what):
        key, way = gestures.alone(self.way), self.way
        if key:         # a shortcut is not in the list of the mouse: it is said here, and the next one can be shown
            layouts.set_key(what, key)
            self.start()
            self._refuse(tr("Oldu. {} artık şunu yapar: {}. Kısayollar sayfasında da görürsün.").format(keys(key), mice.label(what)[0]))
            return
        self.finished.emit(way)
        layouts.change(way, what, self.origin)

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
                self._done(self.rows.items[max(0, self.rows.at)][4])
                return True
            if e.key() == K.Key_Escape:
                self.finished.emit("")
                return True
        return False
