"""The search under the S key: commands, parts and variables from one line. "yuvarla 3" starts the command with its number."""
import re

import FreeCADGui as Gui
from PySide6 import QtCore, QtGui, QtWidgets
from PySide6.QtCore import QEvent, QRectF, Qt, Signal

from . import benches, commands, objects, state, variables
from .core import fold, guard, paints, pref, set_pref, soon, tr
from .events import bus
from .theme import T, elide, text_width
from .widgets import Card, TextField, draw_icon, draw_keycap, draw_text, keycap_width, rounded, shown

WIDTH, ROW, SEEN = 460, 40, 8
START = ("y.sketch", "y.extrude", "PartDesign_Fillet", "PartDesign_Hole", "Std_Measure", "y.section", "y.params")
IN_SKETCH = ("y.line", "Sketcher_CreateRectangle", "Sketcher_CreateCircle", "Sketcher_Dimension", "Sketcher_Trimming", "Sketcher_Offset", "y.finish")
_number = re.compile(r"^(.*\S)\s+(-?\d+(?:[.,]\d+)?)\s*(?:mm|°)?$")


# commands whose card has one main measure
NUMBERS = {"y.extrude", "y.cut", "y.revolve", "y.groove", "y.helix", "y.helixcut", "PartDesign_Fillet", "PartDesign_Chamfer", "PartDesign_Thickness", "PartDesign_Draft", "PartDesign_Hole",
           "PartDesign_LinearPattern", "PartDesign_PolarPattern"}
def _where(native):
    """The place of a command of FreeCAD: the name of its tab, ours or that of a workbench."""
    from .ribbon import SAME
    bench = commands.HOME.get(native.split("_")[0])
    return tr("Genel") if bench is None else tr(SAME[bench][1]) if bench in SAME else benches.name(bench)


def _takes_number(c):
    return c.id in NUMBERS


class Rows(QtWidgets.QWidget):
    """The hits, painted. Each is (icon or command, title, detail, key, run)."""
    chosen = Signal(int)

    def __init__(self, parent):
        super().__init__(parent)
        self.items, self.at, self.tick = [], 0, -1
        self.setMouseTracking(True)

    def show_items(self, items, tick=-1):
        """`tick`: the one that is chosen already."""
        self.items, self.at, self.tick = items, 0, tick
        self.setFixedHeight(len(items) * ROW)
        self.update()

    def step(self, n):
        if self.items:
            self.at = (self.at + n) % len(self.items)
            self.update()

    def mouseMoveEvent(self, e):
        i = int(e.position().y() // ROW)
        if 0 <= i < len(self.items) and i != self.at:
            self.at = i
            self.update()

    def mouseReleaseEvent(self, e):
        i = int(e.position().y() // ROW)
        if 0 <= i < len(self.items):
            self.chosen.emit(i)

    @paints
    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        for i, (icon, title, detail, key, _) in enumerate(self.items):
            y = i * ROW
            if i == self.at:
                rounded(p, QRectF(6, y + 1, self.width() - 12, ROW - 2), 8, T.sel)
            if isinstance(icon, str):
                draw_icon(p, icon, 16, y + 8, 24, self, T.tx)
            else:
                p.drawPixmap(16, y + 8, icon.pixmap(24, self.devicePixelRatioF()))
            right = self.width() - 18
            if i == self.tick:
                draw_icon(p, "tamam", right - 15, y + (ROW - 15) / 2, 15, self, T.focus)
                right -= 23
            if key:
                draw_keycap(p, right, y + ROW / 2, key)
                right -= keycap_width(key) + 8
            tw = min(text_width(title, 13, 600), right - 52)
            draw_text(p, QRectF(52, y, tw + 4, ROW), elide(title, tw + 2, 13, 600), T.tx, 13, 600)
            room = right - 52 - tw - 12
            if detail and room > 40:
                draw_text(p, QRectF(52 + tw + 10, y, room, ROW), elide(detail, room, 12), T.mu, 12)


class Palette(Card):
    def __init__(self, stage):
        super().__init__(stage, 14)
        self.setObjectName("eksenPalette")
        box = QtWidgets.QVBoxLayout(self)
        box.setContentsMargins(0, 8, 0, 8)
        box.setSpacing(6)
        self.line = TextField(hint=tr("Komut, parça ya da değişken yaz"), icon="ara", height=38, name="paletteLine")
        row = QtWidgets.QHBoxLayout()
        row.setContentsMargins(8, 0, 8, 0)
        row.addWidget(self.line)
        box.addLayout(row)
        self.rows = Rows(self)
        box.addWidget(self.rows)
        self.line.textEdited.connect(guard(lambda *_: self.fill()))
        self.line.installEventFilter(self)
        self.rows.chosen.connect(guard(self.run))
        self.recent = [i for i in pref("Recent", "").split(";") if i]
        bus.theme.connect(self.update)

    def used(self, id):
        """Newest first; what is used often comes up first in the search, too."""
        if id in self.recent[:1]:
            return
        self.recent = ([id] + [i for i in self.recent if i != id])[:12]
        set_pref("Recent", ";".join(self.recent))

    def open(self, at=None):
        """`at` is a point of the stage; without it the search opens at the top."""
        r = self.parentWidget().rect()
        self.resize(min(WIDTH, r.width() - 20), 10)
        self.line.clear()
        self.fill()
        x = at.x() - 40 if at is not None else (r.width() - self.width()) // 2
        y = at.y() - 26 if at is not None else 60
        full = 60 + SEEN * ROW
        self.move(int(max(10, min(x, r.width() - self.width() - 10))), int(max(10, min(y, r.height() - full - 10))))
        self.show()
        self.lift()
        self.line.setFocus()

    def place(self):
        self.hide()

    def close(self):
        if self.isVisible():
            self.hide()
            from .shell import shell
            if shell.hands.viewer is not None:
                shell.hands.viewer.setFocus()

    # ---- hits
    def fill(self):
        text = self.line.text().strip()
        self.rows.show_items(self._hits(text) if text else self._start())
        self.layout().activate()
        self.resize(self.width(), self.layout().sizeHint().height())

    def _command(self, c, value=None):
        title = c.name if value is None else f"{c.name}  {shown(value)}"
        detail = c.help if c.icon else f"{_where(c.native)} · {c.help}" if c.help else _where(c.native)
        return c, title, detail, c.key, lambda: commands.trigger(c.id, value)

    def _start(self):
        inside = state.in_sketch()
        ids = [i for i in self.recent if i.startswith(("Sketcher_", "y.line")) == inside][:3]
        ids += [i for i in (IN_SKETCH if inside else START) if i not in ids]
        return [self._command(c) for c in map(commands.get, ids[:SEEN]) if c is not None]

    def _hits(self, text):
        m, value, usable = _number.match(text), None, None
        if m and commands.search(m[1], 1, usable=_takes_number):
            text, value, usable = m[1], float(m[2].replace(",", ".")), _takes_number
        from .shell import shell
        inside, tools = state.in_sketch(), shell.ribbon.tools()

        def boost(id):
            return (12 if inside == id.startswith(("Sketcher_", "y.line")) else 0) + (6 if id in self.recent else 0) + (10 if id in tools else 0)
        out = [self._command(c, value) for c in commands.search(text, SEEN, boost, usable)]
        q = fold(text)
        things = [] if value is not None or len(q) < 2 else benches.found(q, shell.ribbon.row.bench)
        d = state.doc()
        if d is not None and len(q) > 1 and value is None:
            for name, (s, prop) in variables.names(d).items():
                if q in fold(name):
                    things.append(("degisken", name, tr("değişken") + f" · {variables.text(s, prop)}", "", lambda: commands.trigger("y.params")))
            for o in d.Objects:
                if q in fold(objects.label(o)) and o.ViewObject is not None and o.TypeId != "App::Origin":
                    things.append((objects.icon(o), objects.label(o), objects.summary(o)[1], "", lambda o=o: self._select(o)))
                    if len(things) > 5:
                        break
        keep = min(len(things), 3 if out else SEEN)
        exact = [t for t in things if fold(t[1]).startswith(q)]
        return (exact[:keep] + out[:SEEN - keep] + [t for t in things if t not in exact][:max(0, keep - len(exact))]) if keep else out

    @staticmethod
    def _select(o):
        Gui.Selection.clearSelection()
        Gui.Selection.addSelection(o)

    def run(self, i=None):
        i = self.rows.at if i is None else i
        if 0 <= i < len(self.rows.items):
            go = self.rows.items[i][4]
            self.close()
            soon(go)

    def eventFilter(self, w, e):
        t = e.type()
        if t == QEvent.Type.ShortcutOverride:
            e.accept()
            return True
        if t == QEvent.Type.KeyPress:
            k = e.key()
            if k in (Qt.Key.Key_Down, Qt.Key.Key_Up):
                self.rows.step(1 if k == Qt.Key.Key_Down else -1)
                return True
            if k in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
                self.run()
                return True
            if k == Qt.Key.Key_Escape:
                self.close()
                return True
        elif t == QEvent.Type.FocusOut and e.reason() != Qt.FocusReason.PopupFocusReason:
            QtCore.QTimer.singleShot(0, self.hide)
        return False
