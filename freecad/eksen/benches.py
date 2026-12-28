"""FreeCAD's workbenches: Draft, BIM, FEM and whatever add-ons bring. A button beside the tabs of the ribbon lists every one. Those that we have no tab for
get one when they are opened, until it is closed; its page is made of their own tool bars, so that nothing is out of reach."""
import FreeCADGui as Gui
from PySide6 import QtCore
from PySide6.QtCore import Qt

from . import commands
from .commands import trigger
from .core import fold, guard, params, pref, set_pref, tr
from .theme import elide, text_width
from .toolbox import Group, Page, Tool, named, tool_height
from .widgets import Menu

HIDDEN = "NoneWorkbench,TestWorkbench,InspectionWorkbench,RobotWorkbench,OpenSCADWorkbench"     # FreeCAD's own choice, as long as nobody made another
EMPTY = ("NoneWorkbench", "StartWorkbench", "")
# Tool bars that every workbench has: what is in them has its place elsewhere in our window.
COMMON = {"File", "Edit", "Clipboard", "Workbench", "Macro", "View", "Individual views", "Individual Views", "Structure", "Help"}
CELL, SLIM, WIDE = 31, 106, 104      # a small tool; how narrow a group may be for its name; how wide a big tool with a long name


def _actions():
    c = Gui.Command.get("Std_Workbench")
    return {a.objectName(): a for a in c.getAction()} if c else {}


def every():
    """{workbench: FreeCAD's entry for it}, in the order and with the choice that were made in FreeCAD's settings."""
    off = set(params("Workbenches").GetString("Disabled", HIDDEN).split(","))
    return {n: a for n, a in _actions().items() if n not in off and n not in EMPTY}


def name(bench):
    a = _actions().get(bench)
    if a is not None:
        return a.text()
    try:
        return QtCore.QCoreApplication.translate("Workbench", Gui.getWorkbench(bench).MenuText)
    except Exception:
        return bench.replace("Workbench", "")


def opened():
    """Those with a tab, in the order they were opened. One whose add-on is gone is not shown."""
    there = Gui.listWorkbenches()
    return [n for n in pref("Benches", "").split(";") if n in there]


def keep(bench):
    if bench not in opened():
        set_pref("Benches", ";".join(opened() + [bench]))


def drop(bench):
    set_pref("Benches", ";".join(n for n in opened() if n != bench))


def menu(parent, tabs, pick):
    """`tabs`: {workbench: name of the tab} for those that have one of ours."""
    m, now, all_ = Menu(parent), opened(), every()
    m.head(tr("Tezgâhlar"))
    for n, a in all_.items():
        if n not in tabs:
            m.add(a.text(), a.icon(), lambda n=n: pick(n), checked=n in now).setObjectName(n)
    if any(n in tabs for n in all_):
        m.head(tr("Kendi sekmesi olanlar"))
        for n, a in all_.items():
            if n in tabs:
                m.add(f"{a.text()}\t{tabs[n]}", a.icon(), lambda n=n: pick(n)).setObjectName(n)
    m.addSeparator()
    m.add(tr("Yenilerini ekle…"), "arti", lambda: trigger("Std_AddonMgr"))
    m.add(tr("Listeyi düzenle…"), "ayar", lambda: Gui.showPreferences("Workbenches", 0))
    m.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
    return m


class Picture:
    """The icon of a workbench for the lines of the search."""

    def __init__(self, icon):
        self.icon = icon

    def pixmap(self, size, dpr=1.0):
        return self.icon.pixmap(QtCore.QSize(size, size), dpr)


def found(q, pick):
    """Workbenches for the search, by their name or by the word "workbench"."""
    out = []
    for n, a in every().items():
        words = fold(a.text() + " workbench " + tr("tezgâh")).split()
        if all(any(w.startswith(x) for w in words) for x in q.split()):
            out.append((Picture(a.icon()), a.text(), tr("tezgâh"), "", lambda n=n: pick(n)))
    return out


# ---------------------------------------------------------------- the page of a workbench
class BenchTool(Tool):
    """A tool that we know only from FreeCAD: grey while it cannot be used, marked while it is a switch that is on, with an arrow when it holds several."""

    def __init__(self, cmd, parent=None):
        super().__init__(cmd, parent)
        self.acts, self.lit = cmd.actions(), False
        self.more = len(self.acts) > 1
        self.big = min(self.width(), WIDE)
        self.label = elide(cmd.name, self.big - 6, 11.5, 500)
        if len(self.acts) == 1:
            self.acts[0].changed.connect(self.follow)
            self.follow()

    def shape(self, small):
        self.small = small
        self.setFixedSize(CELL - 1 if small else self.big, tool_height() // rows() if small else tool_height())

    @guard
    def follow(self):
        a = self.acts[0]
        on, dim = a.isCheckable() and a.isChecked(), not a.isEnabled() and commands.App.ActiveDocument is not None
        if (on, dim) != (self.lit, self.dim):
            self.lit, self.dim = on, dim
            self.set_on(False)
            self.update()

    def set_on(self, on):
        super().set_on(on or self.lit)

    def start(self):
        if self.more:
            m = Menu(self)
            several(m, self.cmd)
            m.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
            m.open_under(self)
        elif self.acts and self.acts[0].isCheckable() and self.acts[0].isEnabled():
            self.acts[0].trigger()
        else:
            trigger(self.cmd.id)


def several(m, cmd):
    """The entries of a tool that holds more than one."""
    for i, a in enumerate(cmd.actions()):
        if a.isSeparator() or not a.text():
            m.addSeparator()
        else:
            m.add(a.text().replace("&", ""), a.icon(), lambda i=i: trigger(f"{cmd.native}:{i}"))


def rows():
    return 2 if named() else 1


class BenchGroup(Group):
    """One tool bar. With room for it the tools are big and have their names, otherwise they are small, in two rows. What finds no place is in the list
    that opens under the name."""
    Kind = BenchTool

    def __init__(self, title, cmds, parent=None):
        self.columns = -(-len(cmds) // rows())
        self.full = round(text_width(title, 11.5)) + 34
        self.least = min(self.full, SLIM)
        super().__init__(title, cmds, [], parent)
        self.fold.setText(elide(title, 70))

    def need(self, columns):
        """How wide it is. None: with names; 0: folded to one button."""
        if columns == 0:
            return SLIM + 13
        return max(self.least, 11 + (sum(t.big + 2 for t in self.tools) if columns is None else columns * CELL))

    def set_folded(self, folded):
        self.shape(0 if folded else self.columns)

    def shape(self, columns):
        self.folded, h, per = columns == 0, tool_height(), rows()
        w = self.need(columns)
        self.setFixedSize(w, h + 24)
        self.fold.setVisible(self.folded)
        self.fold.setGeometry(6, 0, SLIM, h)
        x = 6 + (w - self.need_inner(columns)) // 2
        for i, t in enumerate(self.tools):
            t.setVisible(columns is None or i < columns * per)
            t.shape(columns is not None)
            if columns is None:
                t.move(x, 0)
                x += t.big + 2
            else:
                t.move(x + i // per * CELL, i % per * (h // per))
        n = min(round(text_width(self.title, 11.5)) + 28, w - 3)
        self.name.setGeometry((w - n) // 2, h + 1, n, 20)

    def need_inner(self, columns):
        return 11 + (sum(t.big + 2 for t in self.tools) if columns is None else (columns or 0) * CELL)

    def open(self):
        m = Menu(self)
        m.head(self.title)
        for c in self.seen:
            if len(c.actions()) > 1:
                sub = Menu(m, c.name)
                sub.setIcon(c.qicon())
                several(sub, c)
                m.addMenu(sub)
            else:
                m.add(c.name, c.qicon(), lambda c=c: trigger(c.id), c.key).setObjectName(c.id)
        m.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        m.open_under(self.fold if self.folded else self.name)


class BenchPage(Page):
    def __init__(self, bench, parent=None):
        super().__init__([], parent)
        try:
            bars = Gui.getWorkbench(bench).getToolbarItems()
        except Exception:
            bars = {}
        for title, ids in bars.items():
            cmds = [c for c in (commands.get(i) for i in ids if i != "Separator") if c] if title not in COMMON else []
            if cmds:
                self.groups.append(BenchGroup(QtCore.QCoreApplication.translate("Workbench", title), cmds, self))
        commands.learn([c for g in self.groups for c in g.seen])

    def lay(self):
        """First every tool in sight, small. Names for as many groups as there is room for, from the left. In a narrow window the longest bars get shorter."""
        room, gs = self.width() - 6 - self.reserve, self.groups
        plan = [g.columns for g in gs]
        for g in gs:
            g.least = min(g.full, SLIM)

        def need():
            return sum(g.need(n) for g, n in zip(gs, plan))
        if need() <= room:
            for i in range(len(gs)):
                was, plan[i] = plan[i], None
                if need() > room:
                    plan[i] = was
        while need() > room and max((n or 0 for n in plan), default=0) > 2:
            plan[plan.index(max(plan))] -= 1
        for i in reversed(range(len(gs))):
            if need() <= room:
                break
            plan[i] = 0
        for g, n in zip(gs, plan):      # what is left goes to names that were cut short
            g.least = min(g.full, max(g.least, g.need(n) + room - need()))
        x = 6
        for g, n in zip(gs, plan):
            g.shape(n)
            g.move(x, 2)
            x += g.width()
