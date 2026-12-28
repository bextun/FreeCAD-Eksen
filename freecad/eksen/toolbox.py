"""What a page of the ribbon is made of: tools with their names, in groups that open to more."""
from PySide6 import QtCore, QtGui, QtWidgets
from PySide6.QtCore import QRectF, Qt

from . import commands
from .commands import trigger
from .core import guard, paints, pref
from .theme import T, elide, text_width
from .widgets import Button, Hinted, Menu, draw_icon, draw_text, rounded

TABS_H = 34


def named():
    """Whether the names stand below the icons. Without them the ribbon is lower, and the name comes with the pointer."""
    return pref("ToolNames", True)


def tool_height():
    return 54 if named() else 36


def height():
    return TABS_H + tool_height() + 28


class Tool(Hinted, QtWidgets.QAbstractButton):
    """A tool of the ribbon: icon above, name below."""

    def __init__(self, cmd, parent=None):
        super().__init__(parent)
        self.cmd, self.on, self.small, self.dim, self.more, self.label = cmd, False, False, False, False, cmd.name
        self.setObjectName(cmd.id)
        self.setAttribute(Qt.WidgetAttribute.WA_Hover)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.key()
        self.named = named()
        self.setFixedSize(max(58, round(text_width(cmd.name, 11.5, 500)) + 12) if self.named else 42, tool_height())
        self.clicked.connect(guard(lambda *_: self.start()))

    def start(self):
        trigger(self.cmd.id)

    def key(self):
        self.set_tip(self.cmd.name, self.cmd.help, self.cmd.key)

    def set_on(self, on):
        if on != self.on:
            self.on = on
            self.update()

    @paints
    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        if self.on or self.isDown() or self.underMouse():
            rounded(p, self.rect(), 6 if self.small else 8, T.sel if self.on else T.press if self.isDown() else T.hov)
        if self.dim:
            p.setOpacity(.38)
        ours = commands.icons.has(self.cmd.icon)
        size = 20 if self.small else 28 if ours else 24
        x, y = (self.width() - size) / 2, (self.height() - size) / 2 if self.small else 4 if ours else 6
        if ours:
            draw_icon(p, self.cmd.icon, x, y, size, self)
        else:
            p.drawPixmap(QtCore.QPointF(x, y), self.cmd.pixmap(size, self.devicePixelRatioF()))
        if self.more:       # it opens a list
            draw_icon(p, "asagi", x + size - 4, y + size - 7, 9, self, T.mu)
        if self.named and not self.small:
            draw_text(p, QRectF(0, 34, self.width(), 16), self.label, T.tx, 11.5, 500, Qt.AlignmentFlag.AlignHCenter)


class GroupName(Button):
    """The name under a group, with a small arrow."""

    @paints
    def paintEvent(self, _):
        p, hot = QtGui.QPainter(self), self.underMouse()
        if hot:
            rounded(p, self.rect(), 6, T.hov)
        ink = T.tx if hot else T.mu
        draw_text(p, QRectF(5, 0, self.width() - 22, self.height()), elide(self.text(), self.width() - 21, self.px, self.weight), ink, self.px, self.weight)
        draw_icon(p, "asagi", self.width() - 18, (self.height() - 11) / 2, 11, self, ink)


class Group(QtWidgets.QWidget):
    """Tools with a name below. The name opens the whole list; in a narrow window the group folds to one button."""
    Kind = Tool

    def __init__(self, title, seen, more, parent=None):
        super().__init__(parent)
        self.title, self.seen, self.more, self.folded = title, seen, more, False
        self.tools = [self.Kind(c, self) for c in seen]
        self.name = GroupName(title, None, "ghost", 20, px=11.5, weight=400, radius=6, parent=self, name=f"group-{title}", clicked=self.open)
        self.fold = Button(title, seen[0].icon if seen and commands.icons.has(seen[0].icon) else "izgara", "ghost", tool_height(), 26, radius=8, parent=self, clicked=self.open)
        self.fold.hide()
        self.set_folded(False)

    def set_folded(self, folded):
        self.folded, h = folded, tool_height()
        for t in self.tools:
            t.setVisible(not folded)
        self.fold.setVisible(folded)
        if folded:
            w = max(80, self.fold.sizeHint().width())
            self.fold.setGeometry(6, 0, w, h)
            self.setFixedSize(w + 13, h + 24)
        else:
            wide = 11 + sum(t.width() + 2 for t in self.tools)
            self.setFixedSize(max(wide, round(text_width(self.title, 11.5)) + 40), h + 24)
            x = 6 + (self.width() - wide) // 2
            for t in self.tools:
                t.move(x, 0)
                x += t.width() + 2
        w = round(text_width(self.title, 11.5)) + 28
        self.name.setGeometry((self.width() - w) // 2, h + 1, w, 20)

    @paints
    def paintEvent(self, _):
        QtGui.QPainter(self).fillRect(self.width() - 1, 2, 1, self.height() - 5, T.ln)

    def open(self):
        m = Menu(self)
        m.head(self.title)
        for i, c in enumerate(self.seen + ["-"] + self.more if self.more else self.seen):
            if c == "-":
                m.addSeparator()
            else:
                a = m.add(c.name, c.qicon(), lambda c=c: trigger(c.id), c.key)
                a.setObjectName(c.id)
        m.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        m.open_under(self.fold if self.folded else self.name)


class Page(QtWidgets.QWidget):
    def __init__(self, groups, parent=None):
        super().__init__(parent)
        self.groups = [Group(t, a, b, self) for t, a, b in groups]
        self.reserve = 0

    def tools(self):
        return [t for g in self.groups for t in g.tools]

    def lay(self):
        """Folds groups from the right until everything fits."""
        room = self.width() - 6 - self.reserve
        for g in self.groups:
            if g.folded:
                g.set_folded(False)
        for g in reversed(self.groups):
            if sum(x.width() for x in self.groups) <= room:
                break
            if len(g.tools) > 1:
                g.set_folded(True)
        x = 6
        for g in self.groups:
            g.move(x, 2)
            x += g.width()

    def resizeEvent(self, _):
        self.lay()
