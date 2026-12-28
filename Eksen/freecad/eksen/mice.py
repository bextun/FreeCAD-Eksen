"""Shows what the mouse does in a layout: a list with small pictures of the mouse, and a cube to try it with one's own hand."""
import math

from PySide6 import QtCore, QtGui, QtWidgets
from PySide6.QtCore import QPointF, QRectF, Qt, Signal

from . import commands, gestures, layouts
from .core import Later, guard, keys, paints, params, tr, turkish
from .events import bus
from .gestures import CLICK, DRAG, WHEEL
from .theme import T, elide, text_width
from .widgets import Menu, draw_icon, draw_text, rounded

B, M = Qt.MouseButton, Qt.KeyboardModifier
BUTTONS = {"M": "orta tuş", "L": "sol tuş", "R": "sağ tuş", "X1": "arka yan tuş", "X2": "ön yan tuş"}
WHAT = {"select": ("Seç", "imlec"), "orbit": ("Döndür|bakış", "orbit"), "pan": ("Kaydır", "pan"), "zoom": ("Yakınlaş", "ara"), "roll": ("Yana yatır", "yenile"),
        "step": ("Düz bakışa geç", "kup"),
        "ring": ("Halka menü", "cember"), "box": ("Kutuyla seç", "cerceve"), "none": ("Hiçbir şey", "carpi"),
        "updown": ("Yukarı aşağı kaydır", "pan"), "sideways": ("Sağa sola kaydır", "pan"), "spin": ("Sağa sola döndür", "orbit")}
# What one may choose for the two that are always there; for all others see gestures.WAYS
CHOICES = {"L": ("box", "orbit", "pan"), "R": ("ring", "orbit", "pan", "zoom")}
ORDER = {DRAG: 0, gestures.MOVE: 1, CLICK: 2, WHEEL: 3}


def button(b):
    return tr(BUTTONS[b]) if b in BUTTONS else tr("ek tuş {}").format(b[1:])


def label(what):
    """(name, picture) of what a gesture does: something with the view, or a command."""
    if what in WHAT:
        return tr(WHAT[what][0]), WHAT[what][1]
    c = commands.get(what)
    return (c.name, c.icon) if c is not None else (what, "")


def spoken(way):
    """ "Shift+M" → "Shift ile orta tuş" """
    mods, key, buttons, kind = gestures.split(way)
    held = " + ".join(map(keys, (*mods, *([key] if key else []))))
    names = [button(b) for b in buttons] + ([tr("tekerlek")] if kind == WHEEL else [])
    if not names:
        return held
    text = tr("{} ve {}").format(*names[-2:]) if len(names) > 1 else names[0]
    return tr("{} ile {}").format(held, text) if held else text


def how(way):
    return {DRAG: tr("Sürükle"), CLICK: tr("Tıkla"), WHEEL: tr("Çevir"), gestures.MOVE: tr("Fareyi oynat")}[gestures.split(way)[3]]


def sentence(way):
    """ "X1!" → "Arka yan tuş: Tıkla" """
    text = spoken(way)
    first = text[:1].replace("i", chr(0x130)) if turkish() else text[:1]
    return f"{first.upper()}{text[1:]}: {how(way)}"


def lines(layout=None, freecad=None, ways=None):
    """[(buttons, held keys, how, what), …] in the order of the hand; without a layout: what is chosen now, own changes included.
    `ways` gets the name of each as in layouts.py, None where there is nothing to choose."""
    table = layouts.mouse(layout, freecad)
    ways = [] if ways is None else ways
    out = [("L", [], tr("Tıkla"), "select"), ("L", [], tr("Boşlukta sürükle"), table["L"])]
    ways += [None, "L"]
    more = [w for w, what in table.items() if w not in ("L", "R") and what != "none"]
    for way in sorted(more, key=lambda w: ORDER[gestures.split(w)[3]]) if layout is None and layouts.current().id == layouts.OWN else more:
        mods, key, buttons, kind = gestures.split(way)
        ways.append(way)
        side = {"X1": tr("arka"), "X2": tr("ön")}.get(buttons[0] if buttons else "")       # the picture is small
        out.append(("".join(buttons) + ("W" if kind == WHEEL else ""), [*mods, *([key] if key else [])], f"{how(way)} · {side}" if side else how(way), table[way]))
    if table["R"] != "ring" or layout is None and layouts.current().id == layouts.OWN:
        out.append(("R", [], tr("Sürükle"), table["R"]))
        ways.append("R")
    ways += [None, None]
    out.append(("R", [], tr("Basılı tut") if table["R"] == "ring" else tr("Tıkla ya da basılı tut"), "ring"))
    out.append(("W", [], tr("Çevir"), "zoom"))
    return out


def draw_mouse(p, x, y, h, active, line=None, fill=None, sides=False):
    """A small mouse; the buttons in `active` ("M", "ML", "R", "X1", "W" for the wheel) are filled. The two at the side are only seen
    where they are meant, or with `sides`."""
    w = h * .66
    body = QtGui.QPainterPath()
    body.addRoundedRect(QRectF(x, y, w, h), w / 2, w / 2)
    p.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)
    p.setPen(Qt.PenStyle.NoPen)
    p.fillPath(body, T.fld)
    cut, fill = y + h * .44, fill or T.focus
    small = h < 40
    for b, at in (("X2", .24 if small else .47), ("X1", .58 if small else .65)):
        if sides or "X1" in active or "X2" in active:
            side = QRectF(x - 3.4, y + h * at, 6, h * .27) if small else QRectF(x - h * .035, y + h * at, h * .09, h * .15)
            p.setBrush(fill if b in active else T.fld)
            p.setPen(QtGui.QPen(fill if b in active else line or T.mu, 1 if small else 1.2))
            p.drawRoundedRect(side, side.width() / 2, side.width() / 2)
            p.setPen(Qt.PenStyle.NoPen)
            p.fillPath(body, T.fld)
    for b, rect in (("L", QRectF(x, y, w / 2, cut - y)), ("R", QRectF(x + w / 2, y, w / 2, cut - y))):
        if b in active:
            q = QtGui.QPainterPath()
            q.addRect(rect)
            p.fillPath(q.intersected(body), fill)
    p.setPen(QtGui.QPen(line or T.mu, 1.2))
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.drawPath(body)
    p.drawLine(QPointF(x, cut), QPointF(x + w, cut))
    p.drawLine(QPointF(x + w / 2, y), QPointF(x + w / 2, cut))
    wheel = QRectF(x + w * .36, y + h * .12, w * .28, h * .25)
    on = "M" in active or "W" in active
    p.setPen(QtGui.QPen(line or T.mu, 1.2))
    p.setBrush(fill if on else T.pan)
    p.drawRoundedRect(wheel, w * .14, w * .14)


class Ways(QtWidgets.QWidget):
    """What every button does, one line each. A line lights up while the hand does it in the picture beside. A click on it chooses something else."""
    ROW = 30
    wanted = Signal(str)        # this gesture shall start a command that is not in the short menu

    def __init__(self, parent=None):
        super().__init__(parent)
        self.lines, self.ways, self.on, self.over = [], [], None, None
        self.short = set()          # the lines whose words had to be shortened
        self.setMouseTracking(True)
        self.setObjectName("mouseWays")
        self.fade = Later(lambda: self.light(None), 900, self)
        bus.theme.connect(self.update)

    def show_layout(self, layout=None, freecad=None):
        self.ways, self.on, self.over = [], None, None
        self.lines = lines(layout, freecad, self.ways)
        self.setMinimumHeight(len(self.lines) * self.ROW)
        self.setMaximumHeight(len(self.lines) * self.ROW)
        self.setAccessibleName("; ".join(f"{' + '.join(h + [button(b) if b in BUTTONS else b])} {way}: {label(w)[0]}" for b, h, way, w in self.lines))
        self.updateGeometry()
        self.update()

    # ---- choosing
    def _at(self, pos):
        i = int(pos.y() // self.ROW)
        return i if 0 <= i < len(self.ways) and self.ways[i] is not None else None

    def mouseMoveEvent(self, e):
        i = self._at(e.position())
        n = int(e.position().y() // self.ROW)
        self.setToolTip(f"{self.lines[n][2]}: {label(self.lines[n][3])[0]}" if n in self.short and n < len(self.lines) else "")
        if i != self.over:
            self.over = i
            self.setCursor(Qt.CursorShape.ArrowCursor if i is None else Qt.CursorShape.PointingHandCursor)
            self.update()

    def leaveEvent(self, _):
        self.over = None
        self.update()

    @guard
    def mousePressEvent(self, e):
        i = self._at(e.position())
        if i is not None and e.button() == Qt.MouseButton.LeftButton:
            self.choose(i)

    def choose(self, i):
        way, now = self.ways[i], self.lines[i][3]
        m = Menu(self)
        m.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        kind = gestures.split(way)[3]
        if kind == CLICK:
            from .record import OFTEN
            for what in OFTEN if now in OFTEN else (now, *OFTEN):
                m.add(*label(what), lambda w=what: w != now and layouts.change(way, w), checked=what == now)
            m.add(tr("Başka bir komut …"), "ara", lambda: self.wanted.emit(way))
        else:
            for what in CHOICES.get(way) or [w for w in gestures.WAYS[kind] if kind != WHEEL or w != "zoom" or now == w]:
                m.add(*label(what), lambda w=what: w != now and layouts.change(way, w), checked=what == now)
        if way not in CHOICES:
            m.addSeparator()
            m.add(tr("Kaldır"), "cop", lambda: layouts.remove(way), tint=T.bad)
        m.ensurePolished()
        m.popup(self.mapToGlobal(QtCore.QPoint(self.width() - m.sizeHint().width(), (i + 1) * self.ROW)))

    def light(self, way):
        """way = (buttons, held, what)"""
        i = None
        if way is not None:
            b, held, what = way
            i = next((n for n, (x, h, _, w) in enumerate(self.lines) if x == b and h == held and w == what), None)
            self.fade.again()
        if i != self.on:
            self.on = i
            self.update()

    @paints
    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        self.short.clear()
        for i, (b, held, how, what) in enumerate(self.lines):
            y = i * self.ROW
            if i == self.on or i == self.over:
                rounded(p, QRectF(0, y + 1, self.width(), self.ROW - 2), 8, T.sel if i == self.on else T.hov)
            draw_mouse(p, 9, y + 5, 20, b)
            x = 33.0
            for k in held:
                w = max(20, text_width(keys(k), 11, 500) + 12)
                rounded(p, QRectF(x, y + 6, w, 18), 5, T.fld, T.ln)
                draw_text(p, QRectF(x, y + 6, w, 18), keys(k), T.mu, 11, 500, Qt.AlignmentFlag.AlignHCenter)
                x += w + 5
            name, icon = label(what)
            right = self.width() - 18
            name = elide(name, max(60, right - x - min(text_width(how, 13), 56) - 24), 13, 600)
            w = text_width(name, 13, 600)
            how = elide(how, max(24, right - w - 18 - x), 13)       # some languages need more words than there is room
            if (how, name) != (self.lines[i][2], label(what)[0]):
                self.short.add(i)
            draw_text(p, QRectF(x + 3, y, self.width() - x, self.ROW), how, T.mu, 13)
            draw_text(p, QRectF(right - w - 10, y, w + 6, self.ROW), name, T.mu if what == "none" else T.tx, 13, 600)
            if self.ways[i] is not None:
                draw_icon(p, "asagi", right, y + 9, 12, self, T.tx if i == self.over else T.mu)
            if icon and x + 3 + text_width(how, 13) + 8 < right - w - 34:
                draw_icon(p, icon, right - w - 34, y + 7, 16, self, T.mu)


FACES = (((0, 0, 1), 0), ((0, 0, -1), 3), ((1, 0, 0), 2), ((-1, 0, 0), 1), ((0, 1, 0), 2), ((0, -1, 0), 1))
SHADES = ("#6AA3FF", "#2F6FE4", "#1C4FB3", "#163F90")


class TryIt(QtWidgets.QWidget):
    """The cube of our logo on a small floor. The mouse does with it what the shown layout says."""
    used = Signal(object)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(220, 200)
        self.setCursor(Qt.CursorShape.OpenHandCursor)
        self.setFocusPolicy(Qt.FocusPolicy.ClickFocus)
        self.setAccessibleName(tr("Denemek için bir küp"))
        self.key, self.word, self.wheeled = "", "", False
        self.hush = Later(self._hush, 1400, self)
        self.layout_, self.freecad = None, None
        self.home()
        self.ring = self.box = None
        self.picked, self.held, self.what = False, "", None
        self.start = self.last = QPointF()
        self.wait = Later(self._still, 220, self)
        self.spin = QtCore.QVariantAnimation(self)
        self.spin.setDuration(620)
        self.spin.setEasingCurve(QtCore.QEasingCurve.Type.OutCubic)
        self.spin.setStartValue(0.0)
        self.spin.setEndValue(1.0)
        self.spin.valueChanged.connect(self._spin)
        bus.theme.connect(self.update)

    def home(self):
        self.yaw, self.pitch, self.roll, self.scale, self.off = 45.0, 32.0, 0.0, 1.0, QPointF()

    def show_layout(self, layout=None, freecad=None):
        self.layout_, self.freecad = layout, freecad
        self.ring = self.box = None
        self.home()
        self.spin.stop()
        if self.isVisible():
            self.spin.start()
        self.update()

    def _spin(self, k):
        self.yaw = 45 + 90 * (k - 1)
        self.update()

    # ---- the mouse
    def _action(self, e, buttons=None, kind=DRAG):
        table = layouts.mouse(self.layout_, self.freecad)
        for key in (self.key, ""):
            way = gestures.name(e.buttons() if buttons is None else buttons, e.modifiers(), key, kind)
            if way in table:
                break
        return way, table.get(way)

    def _hush(self):
        self.word = ""
        self.update()

    # ---- a key that is held with it
    def enterEvent(self, e):
        if any(gestures.split(w)[1] for w in layouts.mouse()):
            self.setFocus()
        super().enterEvent(e)

    def event(self, e):
        if e.type() == QtCore.QEvent.Type.ShortcutOverride and layouts.holds(e):
            e.accept()
            return True
        return super().event(e)

    def keyPressEvent(self, e):
        name = layouts.holds(e)
        if name:
            self.key = name
        else:
            super().keyPressEvent(e)

    def keyReleaseEvent(self, e):
        if self.key and layouts.key_name(e) == self.key and not e.isAutoRepeat():
            self.key = ""
        else:
            super().keyReleaseEvent(e)

    def focusOutEvent(self, e):
        self.key = ""
        super().focusOutEvent(e)

    def mousePressEvent(self, e):
        self.spin.stop()
        self.ring = self.box = None
        self.start = self.last = e.position()
        self.wheeled = False
        self.held, self.what = self._action(e)
        if self.held == "L" and self._on_cube(self.start):
            self.what = "select"
        if self.what == "ring":
            self.ring = self.start
            self._tell()
        elif self.held == "R":
            self.wait.again()
        elif self.what == "select":
            self.picked = True
            self._tell()
        self.update()

    mouseDoubleClickEvent = mousePressEvent

    def _still(self):
        if self.held == "R" and self.last == self.start:
            self.what, self.ring = "ring", self.start
            self._tell()
            self.update()

    def _tell(self):
        mods, key, buttons, kind = gestures.split(self.held)
        self.used.emit(("".join(buttons) + ("W" if kind == WHEEL else ""), [*mods, *([key] if key else [])], self.what))

    def mouseMoveEvent(self, e):
        d, self.last = e.position() - self.last, e.position()
        if not e.buttons() or self.what is None or (self.last - self.start).manhattanLength() < 3:
            return
        w = self.what
        if w == "orbit":
            self.yaw += d.x() * .6
            self.pitch = max(-88, min(88, self.pitch + d.y() * .6))
        elif w == "step":
            far = self.last - self.start
            if max(abs(far.x()), abs(far.y())) > 30:
                self.start = self.last
                if abs(far.x()) > abs(far.y()):
                    self.yaw, self.pitch = round((self.yaw + math.copysign(60, far.x())) / 90) * 90, 0
                else:
                    self.pitch = max(-88, min(88, round((self.pitch + math.copysign(60, far.y())) / 90) * 90))
        elif w == "pan":
            self.off += d
        elif w == "zoom":
            self._zoom(math.exp(-d.y() * .01))
        elif w == "roll":
            self.roll += d.x() * .6
        elif w == "box":
            self.box = QRectF(self.start, self.last).normalized()
        self._tell()
        self.update()

    def mouseReleaseEvent(self, e):
        self.wait.stop()
        way, does = self._action(e, e.button(), CLICK)
        if does is not None and not e.buttons() and not self.wheeled and (e.position() - self.start).manhattanLength() < 4:
            self.held, self.what, self.word = way, does, label(does)[0]
            self.hush.again()
            self._tell()
        elif self.what == "box":
            self.picked = self.box is not None and self.box.contains(self._middle())
        elif self.held == "L" and self.what != "select" and (e.position() - self.start).manhattanLength() < 4:
            self.picked = False
        elif self.held == "R" and self.what != "ring" and (e.position() - self.start).manhattanLength() < 4:
            self.what, self.ring = "ring", self.start
            self._tell()
        elif self.what == "ring":
            self.ring = None
        self.box, self.what = None, None
        self.update()

    def wheelEvent(self, e):
        up = e.angleDelta().y() > 0
        near = params("View").GetBool("InvertZoom", True) if self.layout_ is None else self.layout_.forward == "in"
        self.wheeled = True
        n = (e.angleDelta().y() or e.angleDelta().x()) / 120
        self.held, self.what = self._action(e, kind=WHEEL)
        if self.what in (None, "zoom"):
            self._zoom(1.12 if up == near else 1 / 1.12)
        elif self.what in ("updown", "sideways"):
            self.off += QPointF(0, n * 14) if self.what == "updown" else QPointF(n * 14, 0)
        elif self.what == "spin":
            self.yaw += n * 15
        elif self.what == "roll":
            self.roll += n * 5
        if self.what is None:
            self.held, self.what = "W", "zoom"
        self._tell()
        self.update()
        e.accept()

    def _zoom(self, k):
        self.scale = max(.45, min(2.4, self.scale * k))

    # ---- the picture
    def _middle(self):
        return QPointF(self.width() / 2, self.height() * .47) + self.off

    def _flat(self, v):
        """Where a point of the small world lies in the picture, and how near it is."""
        a, b, c = math.radians(self.yaw), math.radians(self.pitch), math.radians(self.roll)
        x, y, z = v
        x, y = x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)
        up, near = z * math.cos(b) - y * math.sin(b), z * math.sin(b) + y * math.cos(b)
        x, up = x * math.cos(c) - up * math.sin(c), x * math.sin(c) + up * math.cos(c)
        s = min(self.width(), self.height()) * .2 * self.scale
        m = self._middle()
        return QPointF(m.x() + x * s, m.y() - up * s), near

    def _faces(self):
        """[(outline, coloured part, shade)] of the sides one can see."""
        out = []
        for n, shade in FACES:
            if self._flat(n)[1] - self._flat((0, 0, 0))[1] <= 1e-6:
                continue
            u = (n[1], n[2], n[0])
            v = (n[1] * u[2] - n[2] * u[1], n[2] * u[0] - n[0] * u[2], n[0] * u[1] - n[1] * u[0])
            polys = []
            for k in (1.0, .84):
                polys.append(QtGui.QPolygonF([self._flat(tuple(n[i] + k * (a * u[i] + b * v[i]) for i in range(3)))[0] for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]))
            out.append((*polys, shade))
        return out

    def _on_cube(self, pos):
        return any(f[0].containsPoint(pos, Qt.FillRule.OddEvenFill) for f in self._faces())

    @paints
    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        p.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)
        frame = QtGui.QPainterPath()
        frame.addRoundedRect(QRectF(self.rect()).adjusted(.5, .5, -.5, -.5), 12, 12)
        g = QtGui.QRadialGradient(self.width() / 2, self.height() * .4, max(self.width(), self.height()) * .8)
        g.setColorAt(0, T.vp0)
        g.setColorAt(1, T.vp1)
        p.fillPath(frame, g)
        p.save()
        p.setClipPath(frame)
        ink = T.soft("tx", .13)
        for i in range(-5, 6):
            for a, b in (((i, -5, -1), (i, 5, -1)), ((-5, i, -1), (5, i, -1))):
                p.setPen(QtGui.QPen(ink, 1))
                p.drawLine(self._flat(a)[0], self._flat(b)[0])
        faces = self._faces()
        for outline, _, _ in faces:
            p.setPen(QtGui.QPen(T.focus, 5) if self.picked else Qt.PenStyle.NoPen)
            p.setBrush(QtGui.QColor("#FFFFFF" if T.dark else "#F3F6FB"))
            p.drawPolygon(outline)
        p.setPen(Qt.PenStyle.NoPen)
        for outline, inner, shade in faces:
            p.setBrush(QtGui.QColor("#FFFFFF" if T.dark else "#F3F6FB"))
            p.drawPolygon(outline)
            p.setBrush(QtGui.QColor(SHADES[shade]))
            p.drawPolygon(inner)
        if self.box is not None:
            p.setPen(QtGui.QPen(T.focus, 1.4))
            p.setBrush(T.soft("focus", .16))
            p.drawRect(self.box)
        if self.ring is not None:
            for i in range(8):
                a = math.radians(i * 45 - 90)
                q = self.ring + QPointF(34 * math.cos(a), 34 * math.sin(a))
                p.setPen(QtGui.QPen(T.ln, 1))
                p.setBrush(T.pan)
                p.drawEllipse(q, 11, 11)
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(T.mu)
                p.drawEllipse(q, 2.6, 2.6)
        p.restore()
        p.setPen(QtGui.QPen(T.ln, 1))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawPath(frame)
        draw_text(p, QRectF(0, self.height() - 28, self.width(), 20), elide(self.word, self.width() - 16, 13, 600) if self.word else tr("Burada farenle dene"), T.tx if self.word else T.mu, 13 if self.word else 12, 600 if self.word else 500, Qt.AlignmentFlag.AlignHCenter)
