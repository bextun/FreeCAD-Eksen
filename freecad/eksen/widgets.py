"""Our own widgets. Everything is painted here: one look everywhere, little cost, no style sheet lookups."""
import re

import FreeCAD as App
from PySide6 import QtCore, QtGui, QtWidgets
from PySide6.QtCore import QEvent, QPointF, QRect, QRectF, QSize, Qt, Signal

from . import icons, measures
from .core import guard, keys, Later, paints
from .theme import T, elide, font, text_width


def rounded(p, rect, r, fill=None, line=None, width=1.0):
    """A rounded rectangle; the line lies inside the rectangle and stays sharp."""
    p.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)
    rect = QRectF(rect)
    if line is not None:
        rect = rect.adjusted(width / 2, width / 2, -width / 2, -width / 2)
        p.setPen(QtGui.QPen(line, width))
    else:
        p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(fill if fill is not None else Qt.BrushStyle.NoBrush)
    p.drawRoundedRect(rect, r, r)


def draw_text(p, rect, text, color, px=13, weight=400, align=Qt.AlignmentFlag.AlignLeft):
    p.setFont(font(px, weight))
    p.setPen(color)
    p.drawText(QRectF(rect), int(align | Qt.AlignmentFlag.AlignVCenter | Qt.TextFlag.TextSingleLine), text)


def draw_icon(p, name, x, y, size, widget, color=None):
    dpr = widget.devicePixelRatioF()
    p.drawPixmap(QPointF(round(x * dpr) / dpr, round(y * dpr) / dpr), icons.pix(name, size, dpr, color))


def keycap_width(key):
    return max(18, text_width(keys(key), 11, 500) + 12)


def draw_keycap(p, right, cy, key):
    w = keycap_width(key)
    r = QRectF(right - w, cy - 9, w, 18)
    rounded(p, r, 5, T.fld, T.ln)
    draw_text(p, r, keys(key), T.mu, 11, 500, Qt.AlignmentFlag.AlignHCenter)
    return w


# ---------------------------------------------------------------- shadows and cards
_shadows = {}
SPREAD, DROP = 26, 9


def _shadow_pixmap(radius, dpr):
    key = (radius, dpr, T.dark)
    pm = _shadows.get(key)
    if pm is None:
        side = 2 * (SPREAD + radius) + 2
        pm = QtGui.QPixmap(round(side * dpr), round(side * dpr))
        pm.setDevicePixelRatio(dpr)
        pm.fill(Qt.GlobalColor.transparent)
        p = QtGui.QPainter(pm)
        p.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)
        p.setPen(Qt.PenStyle.NoPen)
        total = .62 if T.dark else .17
        for i in range(SPREAD):
            p.setBrush(T.soft("shade", total * 2 * (i + 1) / SPREAD ** 2))
            p.drawRoundedRect(QRectF(i, i, side - 2 * i, side - 2 * i), radius + SPREAD - i, radius + SPREAD - i)
        p.end()
        _shadows[key] = pm
    return pm


class Shade(QtWidgets.QWidget):
    """The shadow of a card: a widget of its own, so the mouse passes through it to the model."""

    def __init__(self, card, radius):
        super().__init__(card.parentWidget())
        self.card, self.radius = card, radius
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.hide()

    def follow(self):
        g = self.card.geometry()
        self.setGeometry(g.adjusted(-SPREAD, -SPREAD + DROP, SPREAD, SPREAD + DROP))

    @paints
    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        dpr = self.devicePixelRatioF()
        pm, c, w, h = _shadow_pixmap(self.radius, dpr), SPREAD + self.radius, self.width(), self.height()
        xs, ys, sx, sy = (0, c, w - c, w), (0, c, h - c, h), (0, c, c + 2, 2 * c + 2), (0, c, c + 2, 2 * c + 2)
        for i in range(3):
            for j in range(3):
                if i == j == 1:
                    continue
                p.drawPixmap(QRectF(xs[i], ys[j], xs[i + 1] - xs[i], ys[j + 1] - ys[j]), pm,
                             QRectF(sx[i] * dpr, sy[j] * dpr, (sx[i + 1] - sx[i]) * dpr, (sy[j + 1] - sy[j]) * dpr))


class Card(QtWidgets.QWidget):
    """A floating, rounded sheet with a shadow. With `movable` it can be dragged by its empty parts."""

    def __init__(self, parent, radius=12, movable=False, ground="pan"):
        super().__init__(parent)
        self.radius, self.movable, self.moved, self._grab, self.ground = radius, movable, False, None, ground
        self.shade = Shade(self, radius)
        self.hide()

    @paints
    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        rounded(p, self.rect(), self.radius, getattr(T, self.ground), T.ln)

    def event(self, e):
        t = e.type()
        if t in (QEvent.Type.Move, QEvent.Type.Resize):
            self.shade.follow()
        elif t == QEvent.Type.Show:
            self.shade.follow()
            self.shade.show()
            self.shade.stackUnder(self)
        elif t == QEvent.Type.Hide:
            self.shade.hide()
        return super().event(e)

    def lift(self):
        self.shade.raise_()
        self.raise_()

    def mousePressEvent(self, e):
        if self.movable and e.button() == Qt.MouseButton.LeftButton:
            self._grab = e.position().toPoint()

    def mouseMoveEvent(self, e):
        if self._grab is not None:
            q = self.mapToParent(e.position().toPoint()) - self._grab
            r = self.parentWidget().rect()
            self.move(max(6, min(q.x(), r.width() - self.width() - 6)), max(6, min(q.y(), r.height() - self.height() - 6)))
            self.moved = True

    def mouseReleaseEvent(self, _):
        self._grab = None

    def wheelEvent(self, e):
        e.accept()


# ---------------------------------------------------------------- hints
class TipCard(Card):
    """The hint of a button: its name, its key and one sentence about what it does."""
    _one = None

    def __init__(self, parent):
        super().__init__(parent, 10)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.title = self.body = self.key = ""

    @classmethod
    def display(cls, widget, title, body="", key="", side="below"):
        root = widget.window()
        host = getattr(root, "centralWidget", lambda: None)() or root
        if cls._one is None or cls._one.parentWidget() is not host:
            cls.gone()
            cls._one = cls(host)
        self = cls._one
        self.title, self.body, self.key = title, body, key
        m = QtGui.QFontMetrics(font(12))
        wide = int(max(text_width(title, 13, 600) + (keycap_width(key) + 14 if key else 0), min(text_width(body, 12), 250) if body else 0)) + 28
        self.lines = m.boundingRect(QRect(0, 0, wide - 28, 400), int(Qt.TextFlag.TextWordWrap), body).height() if body else 0
        size = QSize(wide, 34 + (self.lines + 8 if body else 0))
        r = QRect(widget.mapTo(host, QtCore.QPoint(0, 0)), widget.size())
        if side == "right":
            x, y = r.right() + 10, r.center().y() - size.height() // 2
        elif side == "above":
            x, y = r.center().x() - size.width() // 2, r.top() - size.height() - 10
        else:
            x, y = r.left(), r.bottom() + 10
        if y + size.height() > host.height() - 6:
            y = r.top() - size.height() - 10
        self.setGeometry(max(6, min(x, host.width() - size.width() - 6)), max(6, y), size.width(), size.height())
        self.show()
        self.lift()
        self.update()

    @classmethod
    def gone(cls):
        if cls._one is not None:
            try:
                cls._one.hide()
            except RuntimeError:  # its window is gone
                cls._one = None

    @paints
    def paintEvent(self, e):
        super().paintEvent(e)
        p = QtGui.QPainter(self)
        draw_text(p, QRectF(14, 8, self.width() - 28, 18), self.title, T.tx, 13, 600)
        if self.key:
            draw_keycap(p, self.width() - 12, 17, self.key)
        if self.body:
            p.setFont(font(12))
            p.setPen(T.mu)
            p.drawText(QRectF(14, 30, self.width() - 28, self.lines + 4), int(Qt.TextFlag.TextWordWrap), self.body)


class Hinted:
    """Mixin: a widget with a hint card in place of Qt's yellow box."""
    tip = ("", "", "")
    tip_side = "below"

    def set_tip(self, title, body="", key="", side="below"):
        self.tip, self.tip_side = (title, body, key), side
        self.setAccessibleName(title)
        self.setAccessibleDescription(body)

    def event(self, e):
        t = e.type()
        if t == QEvent.Type.ToolTip:
            if self.tip[0]:
                TipCard.display(self, *self.tip, side=self.tip_side)
            return True
        if t in (QEvent.Type.Leave, QEvent.Type.MouseButtonPress, QEvent.Type.Hide, QEvent.Type.Wheel):
            TipCard.gone()
        return super().event(e)


# ---------------------------------------------------------------- buttons
class Button(Hinted, QtWidgets.QAbstractButton):
    """kind: ghost (background only under the mouse), plain, primary, segment (part of a Segment)."""

    def __init__(self, text="", icon=None, kind="ghost", height=32, icon_size=18, tip="", key="", body="", parent=None, name=None,
                 clicked=None, radius=8, px=13, weight=500):
        super().__init__(parent)
        self.icon_name, self.kind, self.icon_size, self.radius, self.px, self.weight = icon, kind, icon_size, radius, px, weight
        self.tint = None  # colour of a line icon, if not that of the text
        self.bare = False       # no room for the picture beside the word
        self._h = height
        self.setText(text)
        self.setAttribute(Qt.WidgetAttribute.WA_Hover)
        self.setFocusPolicy(Qt.FocusPolicy.TabFocus if kind in ("plain", "primary") else Qt.FocusPolicy.NoFocus)
        self.setSizePolicy(QtWidgets.QSizePolicy.Policy.Fixed if not text else QtWidgets.QSizePolicy.Policy.Preferred, QtWidgets.QSizePolicy.Policy.Fixed)
        if tip or text:
            self.set_tip(tip or text, body, key)
            if not tip:
                self.tip = ("", "", "")
        if name:
            self.setObjectName(name)
        if clicked:
            self.clicked.connect(guard(lambda *_: clicked()))

    def set_icon(self, name):
        if name != self.icon_name:
            self.icon_name = name
            self.update()

    def sizeHint(self):
        w = 0
        if self.icon_name:
            w += self.icon_size
        if self.text():
            w += text_width(self.text(), self.px, self.weight) + (7 if self.icon_name else 0)
            return QSize(round(w + 26), self._h)
        return QSize(self._h, self._h)

    minimumSizeHint = sizeHint

    def colors(self):
        hover, down = self.underMouse() and self.isEnabled(), self.isDown()
        if self.kind == "primary":
            c = QtGui.QColor(T.acc)
            if down or hover:
                c.setAlphaF(.82 if down else .91)
            return c, None, T.acct
        if self.kind == "plain":
            return (T.press if down else T.hov if hover else T.fld), T.ln, T.tx
        if self.kind == "segment":
            return (T.sel if self.isChecked() else T.hov if hover else None), None, (T.tx if self.isChecked() or hover else T.mu)
        return (T.press if down else T.sel if self.isChecked() else T.hov if hover else None), None, T.tx

    @paints
    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        fill, line, ink = self.colors()
        if not self.isEnabled():
            p.setOpacity(.4)
        if fill is not None or line is not None:
            rounded(p, self.rect(), self.radius, fill, line)
        if self.hasFocus():
            rounded(p, self.rect(), self.radius, None, T.focus, 2)
        text, iw = self.text(), self.icon_size if self.icon_name and not self.bare else 0
        gap = 7 if text and iw else 0
        room = self.width() - iw - gap - 12
        text = elide(text, room, self.px, self.weight) if text else ""
        tw = text_width(text, self.px, self.weight) if text else 0
        x = (self.width() - iw - gap - tw) / 2
        if iw:
            draw_icon(p, self.icon_name, x, (self.height() - iw) / 2, iw, self, self.tint or ink)
        if text:
            draw_text(p, QRectF(x + iw + gap, 0, tw + 4, self.height()), text, ink, self.px, self.weight)


class Segment(QtWidgets.QWidget):
    """A few choices side by side, one of them on. options = [(value, text, icon or None), …]"""
    changed = Signal(object)

    def __init__(self, options, value=None, parent=None, height=34, name=None):
        super().__init__(parent)
        self.setFixedHeight(height)
        box = QtWidgets.QHBoxLayout(self)
        box.setContentsMargins(3, 3, 3, 3)
        box.setSpacing(2)
        self.group, self.values = QtWidgets.QButtonGroup(self), []
        for i, (v, text, icon) in enumerate(options):
            b = Button(text, icon, "segment", height - 6, 15, px=12, radius=6)
            b.setCheckable(True)
            b.setSizePolicy(QtWidgets.QSizePolicy.Policy.Expanding, QtWidgets.QSizePolicy.Policy.Fixed)
            b.setMinimumWidth(10)
            self.group.addButton(b, i)
            self.values.append(v)
            box.addWidget(b)
        if name:
            self.setObjectName(name)
        self.set_value(value if value is not None else options[0][0])
        self.group.idClicked.connect(guard(lambda i: self.changed.emit(self.values[i])))

    def resizeEvent(self, _):
        """Long words in a narrow row: first every choice gets the room its word needs, then the pictures go, then the letters shrink."""
        all_, room = self.group.buttons(), self.width() - 6 - 2 * (len(self.values) - 1)
        for icons_, px in ((True, 12), (False, 12), (False, 11), (False, 10)):
            need = [text_width(b.text(), px, b.weight) + 14 + (b.icon_size + 7 if icons_ and b.icon_name else 0) for b in all_]
            if sum(need) <= room or not all(b.text() for b in all_):
                break
        equal = max(need) <= room / len(all_)
        for i, (b, n) in enumerate(zip(all_, need)):
            b.bare, b.px = not icons_, px
            self.layout().setStretch(i, 1 if equal else round(n))
            b.update()

    def value(self):
        return self.values[self.group.checkedId()]

    def set_value(self, v):
        """None: no choice is on."""
        if v in self.values:
            self.group.button(self.values.index(v)).setChecked(True)
        elif v is None and self.group.checkedButton() is not None:
            self.group.setExclusive(False)
            self.group.checkedButton().setChecked(False)
            self.group.setExclusive(True)

    def button(self, v):
        return self.group.button(self.values.index(v))

    @paints
    def paintEvent(self, _):
        rounded(QtGui.QPainter(self), self.rect(), 9, T.fld, T.ln)


class Switch(Hinted, QtWidgets.QAbstractButton):
    """An on/off line: text on the left, the switch on the right."""

    def __init__(self, text, on=False, parent=None, name=None, body=""):
        super().__init__(parent)
        self.setText(text)
        self.setCheckable(True)
        self.setChecked(on)
        self.setAttribute(Qt.WidgetAttribute.WA_Hover)
        self.setFocusPolicy(Qt.FocusPolicy.TabFocus)
        self.setSizePolicy(QtWidgets.QSizePolicy.Policy.Expanding, QtWidgets.QSizePolicy.Policy.Fixed)
        if body:
            self.set_tip(text, body)
        if name:
            self.setObjectName(name)

    def sizeHint(self):
        return QSize(round(text_width(self.text(), 12.5) + 56), 28)

    @paints
    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        if not self.isEnabled():
            p.setOpacity(.4)
        on, h = self.isChecked(), self.height()
        draw_text(p, QRectF(0, 0, self.width() - 44, h), elide(self.text(), self.width() - 44, 13), T.tx if self.underMouse() else T.mu, 13)
        r = QRectF(self.width() - 34, h / 2 - 9, 34, 18)
        rounded(p, r, 9, T.acc if on else T.fld, None if on else T.ln)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(T.acct if on else T.mu)
        p.drawEllipse(QPointF(r.right() - 9 if on else r.left() + 9, h / 2), 6, 6)
        if self.hasFocus():
            rounded(p, r.adjusted(-2, -2, 2, 2), 11, None, T.focus, 1.5)


class Label(QtWidgets.QWidget):
    """One line of text in the colours of the theme."""

    def __init__(self, text="", color="mu", px=13, weight=400, parent=None, align=Qt.AlignmentFlag.AlignLeft):
        super().__init__(parent)
        self._text, self.color, self.px, self.weight, self.align = text, color, px, weight, align
        self.setSizePolicy(QtWidgets.QSizePolicy.Policy.Preferred, QtWidgets.QSizePolicy.Policy.Fixed)

    def text(self):
        return self._text

    def setText(self, text):
        if text != self._text:
            self._text = text
            self.updateGeometry()
            self.update()

    def sizeHint(self):
        return QSize(round(text_width(self._text, self.px, self.weight)) + 2, round(self.px * 1.55))

    def minimumSizeHint(self):
        return QSize(20, round(self.px * 1.55))

    @paints
    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        draw_text(p, self.rect(), elide(self._text, self.width(), self.px, self.weight), getattr(T, self.color), self.px, self.weight, self.align)


class Paragraph(QtWidgets.QLabel):
    """Wrapped text."""

    def __init__(self, text="", px=12, color="mu", parent=None):
        super().__init__(text, parent)
        self.px, self.color = px, color
        self.setWordWrap(True)
        self.setFont(font(px))
        self.tone()

    def tone(self):
        p = self.palette()
        p.setColor(QtGui.QPalette.ColorRole.WindowText, getattr(T, self.color))
        self.setPalette(p)
        self.setStyleSheet(f"color:{getattr(T, self.color).name()}; background:transparent; font-size:{self.px}px;")


class Line(QtWidgets.QWidget):
    def __init__(self, parent=None, vertical=False):
        super().__init__(parent)
        self.vertical = vertical
        if vertical:
            self.setFixedWidth(1)
        else:
            self.setFixedHeight(1)

    @paints
    def paintEvent(self, _):
        QtGui.QPainter(self).fillRect(self.rect(), T.ln)


# ---------------------------------------------------------------- numbers
_plain = re.compile(r"^\s*([-+]?\d*[.,]?\d+)\s*$")


shown = measures.number


def read_number(text, unit="mm"):
    """The number in `text` in the base unit, or None. Understands 24, 24,5, 2*12+3, 1 in, 30°. "mm" stands for any length:
    a number without a unit is one in the unit that is shown."""
    each = measures.now().mm if unit == "mm" else 1.0
    m = _plain.match(text)
    if m:
        return float(m[1].replace(",", ".")) * each
    t = re.sub(r"(?<=\d),(?=\d)", ".", text).strip()
    t = re.sub(r"(?<![\d./*])(\d+)\s+(\d+)\s*/\s*(\d+)", r"(\1+\2/\3)", t)       # 1 1/2 is one and a half
    if not t:
        return None
    try:
        q = App.Units.parseQuantity(t)
    except Exception:
        return None
    if q.Unit == App.Units.Unit() and unit:
        return float(q.Value) * each
    want = App.Units.Quantity(1, App.Units.Unit("mm" if unit == "mm" else "deg")) if unit else None
    if want is not None and q.Unit != want.Unit:
        return None
    return float(q.Value)


class NumberField(QtWidgets.QLineEdit):
    """A measure. Typing applies after a short pause, arrows and the wheel step it, Enter accepts, Esc gives up."""
    edited = Signal(float)      # a new number in the base unit
    formula = Signal(str)       # something that is not a number: perhaps an expression
    accepted = Signal()
    rejected = Signal()
    keeper = None       # asked first about every key: one's own mouse may use it while it is held (hands.py)

    def __init__(self, unit="mm", value=0.0, parent=None, big=False, minimum=None, step=1.0, digits=2, name=None):
        super().__init__(parent)
        u = measures.now() if unit == "mm" else None        # inside, a length stays in millimetres; the field reads and writes the unit of the design
        self.unit, self.sign, self.each = unit, u.name if u else unit, u.mm if u else 1.0
        self.big, self.minimum, self.step, self.digits, self.bad, self.bound = big, minimum, step, digits, False, ""
        self.hop, self.places = step * (u.step if u else 1), digits + (u.more if u else 0)
        self._value, self.fresh = value, False      # fresh: something was typed that is not applied yet
        h = 40 if big else 32
        self.setFixedHeight(h)
        self.setFont(font(20 if big else 13, 700 if big else 500))
        self.setFrame(False)
        self.setStyleSheet(f"QLineEdit{{background:transparent;border:0;padding:0;margin:0;min-height:{h}px;max-height:{h}px}}")
        self.setTextMargins(11, 0, round(text_width(self.sign, 13)) + 16 if unit else 8, 0)
        self.setText(self.text_of(value))
        self._apply = Later(self._read, 140, self)
        self.textEdited.connect(self._typed)
        self.setAccessibleName(name or "")
        if name:
            self.setObjectName(name)

    def _typed(self, *_):
        self.fresh = True
        self._apply.again()

    def value(self):
        return self._value

    def text_of(self, v):
        return shown(v / self.each, self.places)

    def set_value(self, v, force=False):
        """From outside (gizmo, FreeCAD). While the user is typing, their text stays."""
        same = abs(v - self._value) < self.each * 10 ** -self.places / 2
        self._value = v
        if self.bound:
            self.bound = ""
        if (force or not self.hasFocus() or not self.isModified()) and not (same and read_number(self.text(), self.unit) is not None and not force):
            self.fresh = False
            self.setText(self.text_of(v))
            if self.hasFocus():
                self.selectAll()

    def show_formula(self, text):
        self.bound = text
        if not self.hasFocus():
            self.setText(text)

    def _read(self):
        """Once for everything typed: said again when the field is left, it would bring back what a button or an arrow has changed since."""
        self._apply.stop()
        if not self.fresh:
            return
        self.fresh = False
        n = read_number(self.text(), self.unit)
        self.bad = n is None or (self.minimum is not None and n < self.minimum)
        if n is None and self.text().strip():
            self.bad = False
            self.formula.emit(self.text().strip())
        elif not self.bad:
            self._value = n
            self.edited.emit(n)
        self.update()

    def flush(self):
        """Applies what was typed without waiting."""
        self._read()

    def nudge(self, n):
        fine = QtWidgets.QApplication.keyboardModifiers() & Qt.KeyboardModifier.ShiftModifier
        v = self._value + n * self.hop * self.each * (.1 if fine else 1)
        if self.minimum is not None:
            v = max(self.minimum, v)
        v = round(v / self.each, 6) * self.each
        self._value, self.fresh = v, False
        self.setText(self.text_of(v))
        self.selectAll()
        self.edited.emit(v)

    def event(self, e):
        if e.type() in (QEvent.Type.KeyPress, QEvent.Type.KeyRelease) and NumberField.keeper is not None and NumberField.keeper(self, e):
            return True
        # Letters typed here are text, never one-key commands.
        if e.type() == QEvent.Type.ShortcutOverride and not e.modifiers() & (Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.AltModifier):
            e.accept()
            return True
        return super().event(e)

    def keyPressEvent(self, e):
        k = e.key()
        if k in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            self.flush()
            self.accepted.emit()
        elif k == Qt.Key.Key_Escape:
            self.rejected.emit()
        elif k in (Qt.Key.Key_Up, Qt.Key.Key_Down):
            self.nudge(1 if k == Qt.Key.Key_Up else -1)
        else:
            super().keyPressEvent(e)

    def wheelEvent(self, e):
        if self.hasFocus():
            self.nudge(1 if e.angleDelta().y() > 0 else -1)
        e.accept()

    def focusInEvent(self, e):
        super().focusInEvent(e)
        QtCore.QTimer.singleShot(0, self.selectAll)
        self.update()

    def focusOutEvent(self, e):
        self.flush()
        super().focusOutEvent(e)
        if not self.bad:
            self.setText(self.bound or self.text_of(self._value))
        self.update()

    @paints
    def paintEvent(self, e):
        p = QtGui.QPainter(self)
        focus = self.hasFocus()
        rounded(p, self.rect(), 9, T.fld, T.bad if self.bad else T.focus if focus else T.ln, 2 if focus or self.bad else 1)
        if self.unit:
            draw_text(p, QRectF(0, 0, self.width() - 11, self.height()), self.sign, T.mu, 13, 400, Qt.AlignmentFlag.AlignRight)
        p.end()
        super().paintEvent(e)


class TextField(QtWidgets.QLineEdit):
    """A line of text in our look."""

    def __init__(self, text="", hint="", parent=None, icon=None, height=32, name=None):
        super().__init__(text, parent)
        self.icon = icon
        self.setPlaceholderText(hint)
        self.setFixedHeight(height)
        self.setFrame(False)
        self.setFont(font(13))
        self.setStyleSheet(f"QLineEdit{{background:transparent;border:0;padding:0;margin:0;min-height:{height}px;max-height:{height}px}}")
        self.setTextMargins(34 if icon else 11, 0, 10, 0)
        if name:
            self.setObjectName(name)

    @paints
    def paintEvent(self, e):
        p = QtGui.QPainter(self)
        rounded(p, self.rect(), 9, T.fld, T.focus if self.hasFocus() else T.ln, 2 if self.hasFocus() else 1)
        if self.icon:
            draw_icon(p, self.icon, 11, (self.height() - 15) / 2, 15, self, T.mu)
        p.end()
        super().paintEvent(e)


class Combo(QtWidgets.QComboBox):
    """A choice from a list, painted like our other fields."""

    def __init__(self, parent=None, name=None):
        super().__init__(parent)
        self.setFixedHeight(32)
        self.setStyleSheet("QComboBox{min-height:32px;max-height:32px;padding:0;border:0}")
        self.setFocusPolicy(Qt.FocusPolicy.TabFocus)
        self.setAttribute(Qt.WidgetAttribute.WA_Hover)
        if name:
            self.setObjectName(name)

    @paints
    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        if not self.isEnabled():
            p.setOpacity(.4)
        rounded(p, self.rect(), 9, T.hov if self.underMouse() else T.fld, T.focus if self.hasFocus() else T.ln, 2 if self.hasFocus() else 1)
        draw_text(p, QRectF(11, 0, self.width() - 36, self.height()), elide(self.currentText(), self.width() - 38), T.tx)
        draw_icon(p, "asagi", self.width() - 24, (self.height() - 14) / 2, 14, self, T.mu)

    def wheelEvent(self, e):
        e.ignore()


class Chip(Hinted, QtWidgets.QAbstractButton):
    """What is selected for a step, for example "2 kenar". Clicking asks for a new pick; the cross empties it."""
    cleared = Signal()

    def __init__(self, text="", parent=None, name=None):
        super().__init__(parent)
        self.setFixedHeight(32)
        self.setCheckable(True)
        self.empty, self.can_clear = False, True
        self.setText(text)
        self.setAttribute(Qt.WidgetAttribute.WA_Hover)
        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.setSizePolicy(QtWidgets.QSizePolicy.Policy.Expanding, QtWidgets.QSizePolicy.Policy.Fixed)
        if name:
            self.setObjectName(name)

    def set_state(self, text, empty=False):
        self.empty = empty
        self.setText(text)
        self.update()

    def sizeHint(self):
        return QSize(140, 32)

    def _cross(self):
        return QRect(self.width() - 30, 0, 30, self.height())

    def mouseReleaseEvent(self, e):
        if self.can_clear and not self.empty and self._cross().contains(e.position().toPoint()):
            self.setDown(False)
            self.cleared.emit()
            return
        super().mouseReleaseEvent(e)

    @paints
    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        picking = self.isChecked()
        rounded(p, self.rect(), 9, T.fld if self.empty else T.sel, T.focus if picking else T.ln if self.empty else None, 2 if picking else 1)
        room = self.width() - (38 if self.can_clear and not self.empty else 20)
        draw_text(p, QRectF(11, 0, room, self.height()), elide(self.text(), room, 13, 500), T.mu if self.empty else T.tx, 13, 500)
        if self.can_clear and not self.empty:
            draw_icon(p, "carpi", self.width() - 23, (self.height() - 12) / 2, 12, self, T.tx if self.underMouse() else T.mu)


# ---------------------------------------------------------------- menus
def dress_menu(menu):
    """Round corners for a menu; also for FreeCAD's own ones when they open under ours."""
    if not menu.property("eksen"):
        menu.setProperty("eksen", True)
        menu.setWindowFlags(menu.windowFlags() | Qt.WindowType.FramelessWindowHint | Qt.WindowType.NoDropShadowWindowHint)
        menu.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)


class Menu(QtWidgets.QMenu):
    def __init__(self, parent=None, title=""):
        super().__init__(title, parent)
        dress_menu(self)
        self.setToolTipsVisible(False)

    def add(self, text, icon=None, run=None, key="", enabled=True, checked=None, tint=None):
        a = QtGui.QAction(text, self)
        if icon:
            a.setIcon(icon if isinstance(icon, QtGui.QIcon) else icons.icon(icon, tint or T.mu, (18,)))
        if key:
            a.setText(f"{text}\t{keys(key)}")
        a.setEnabled(enabled)
        if checked is not None:
            a.setCheckable(True)
            a.setChecked(checked)
        if run:
            a.triggered.connect(guard(lambda *_: run()))
        self.addAction(a)
        return a

    def head(self, text):
        a = QtWidgets.QWidgetAction(self)
        w = Label(text, "mu", 11, 600)
        w.setContentsMargins(0, 0, 0, 0)
        w.setFixedHeight(24)
        host = QtWidgets.QWidget()
        box = QtWidgets.QHBoxLayout(host)
        box.setContentsMargins(14, 4, 14, 0)
        box.addWidget(w)
        a.setDefaultWidget(host)
        self.addAction(a)

    @paints
    def paintEvent(self, e):
        """Beside an icon Qt shows no tick: the chosen lines get one at the right."""
        super().paintEvent(e)
        p = None
        for a in self.actions():
            if a.isCheckable() and a.isChecked():
                p, r = p or QtGui.QPainter(self), self.actionGeometry(a)
                draw_icon(p, "tamam", r.right() - 21, r.y() + (r.height() - 15) / 2, 15, self, T.focus)
        if p is not None:
            p.end()

    def open_under(self, widget, right=False):
        self.ensurePolished()
        x = widget.width() - self.sizeHint().width() if right else 0
        self.popup(widget.mapToGlobal(QtCore.QPoint(x, widget.height() + 4)))


# ---------------------------------------------------------------- messages
class Toast(Card):
    """A short message over the model that goes away by itself. It may carry one button."""

    def __init__(self, parent):
        super().__init__(parent, 18)
        box = QtWidgets.QHBoxLayout(self)
        box.setContentsMargins(14, 4, 8, 4)
        box.setSpacing(9)
        self.icon = Button(icon="bilgi", height=22, icon_size=17)
        self.icon.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.label = Label("", "tx", 13, 500)
        self.action = Button("", kind="plain", height=26, px=12, radius=7)
        self.action.clicked.connect(self._run)
        self._do = None
        for w in (self.icon, self.label, self.action):
            box.addWidget(w)
        self.timer = Later(self.hide, 4200, self)

    def say(self, text, icon="bilgi", action=None, run=None, ms=4200):
        self.label.setText(text)
        self.icon.set_icon(icon)
        self._do = run
        self.action.setVisible(bool(action))
        if action:
            self.action.setText(action)
            self.action.updateGeometry()
        self.layout().activate()
        w = min(self.layout().sizeHint().width() + (8 if not action else 0), self.parentWidget().width() - 40)
        self.resize(w, 38)
        self.place()
        self.show()
        self.lift()
        self.timer.setInterval(ms)
        self.timer.again()

    def place(self):
        r, sheet = self.parentWidget().rect(), getattr(self.parentWidget(), "sheet", None)
        self.move((r.width() - self.width()) // 2, r.height() - 38 - 76 if sheet is None else sheet.geometry().bottom() - 38 - 16)

    def over(self, host):
        """Lies on this from now on: the model, or a page in front of it."""
        if self.parentWidget() is host:
            return
        on = self.isVisible()
        self.hide()
        self.shade.setParent(host)
        self.setParent(host)
        if on:
            self.place()
            self.show()
            self.lift()

    @guard
    def _run(self, *_):
        self.hide()
        if self._do:
            self._do()
