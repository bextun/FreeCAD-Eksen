"""The button "Tezgâhlar": every workbench of FreeCAD, those of add-ons too, opens as a tab with all of its tools, stays there and can be closed."""
from kit import *

TWICE = True


class Own(Gui.Workbench):
    MenuText, ToolTip = "Kendi tezgâhım", ""

    def Initialize(self):
        self.appendToolbar("Kendi araçlarım", ["Part_Box", "Separator", "Std_Measure"])

    def GetClassName(self):
        return "Gui::PythonWorkbench"


def job():
    from freecad.eksen import benches, commands
    from freecad.eksen.shell import shell
    r, row, mw = shell.ribbon, shell.ribbon.row, Gui.getMainWindow()

    def tabs():
        return [n for n, _ in row.more]

    def tool(id):
        return next((t for t in r.page.tools() if t.cmd.id == id), None)

    def choose(id):
        row.every.click()
        a = next((a for a in popup().actions() if a.objectName() == id), None)
        a.trigger()
        popup().close()
    if os.environ.get("EKSEN_START") == "2":
        check("the tabs are there again", tabs() == ["BIMWorkbench", "PartWorkbench"], tabs())
        check("nothing was loaded for that", "BIMWorkbench" not in r.pages and Gui.Command.get("Arch_Wall") is None)
        click(row, *row.rects["BIMWorkbench"].center().toTuple())
        yield from until(lambda: r.current == "BIMWorkbench", 9000)
        check("a click opens it", len(r.page.tools()) > 80 if r.current == "BIMWorkbench" else False, r.current)
        return
    Gui.addWorkbench(Own()); yield 100
    row.every.click(); yield 200
    m = popup()
    grab("menu", m)
    names = [a.objectName() for a in m.actions() if a.objectName()]
    off = set(benches.HIDDEN.split(","))
    want = {a.objectName() for a in Gui.Command.get("Std_Workbench").getAction()} - off
    check("every workbench is in the list", set(names) == want and "Own" in names and "BIMWorkbench" in names, want ^ set(names))
    m.close()

    # BIM: many tools, some of them hold several
    choose("BIMWorkbench")
    yield from until(lambda: r.current == "BIMWorkbench", 9000)
    yield from until(lambda: QtWidgets.QApplication.activeModalWidget(), 4000)
    hello = QtWidgets.QApplication.activeModalWidget()
    check("the first time BIM says hello", hello is not None)       # and Draft waits for the answer with everything it does
    if hello is not None:
        hello.reject()
    yield 300
    grab("bim")
    bars = {k: [i for i in v if i != "Separator"] for k, v in Gui.getWorkbench("BIMWorkbench").getToolbarItems().items() if k not in benches.COMMON}
    count, seen = sum(map(len, bars.values())), [t for t in r.page.tools() if t.isVisible()]
    check("all its tools are in the page", len(r.page.tools()) == count, len(r.page.tools()), count)
    if r.width() > 1500:
        check("nearly all are in sight", len(seen) > count - 12 and not any(g.folded for g in r.page.groups), len(seen), count)
    else:       # a small screen: every group keeps some of its tools in sight, the others are in its list
        check("every group is in sight", all(g.isVisible() and any(t.isVisible() for t in g.tools) for g in r.page.groups), len(seen), count)
    check("nothing lies over the edge", all(t.geometry().right() <= g.width() and g.geometry().right() <= r.width() for g in r.page.groups for t in g.tools if t.isVisible()))
    more = next(t for t in r.page.tools() if t.more)
    more.click(); yield 150
    check("a tool that holds several opens them", popup() is not None and sum(bool(a.text()) for a in popup().actions()) == sum(bool(a.text()) for a in more.acts), more.cmd.id)
    popup().close()
    g = next(g for g in r.page.groups if len(g.tools) == max(len(x.tools) for x in r.page.groups))
    g.name.click(); yield 150
    check("the list under the name has all of them", sum(bool(a.text()) for a in popup().actions()) == len(g.tools), len(g.tools))
    popup().close()
    lock = tool("Draft_Snap_Lock")
    was = lock.lit
    lock.click(); yield 200
    check("a switch shows that it is on", lock.lit != was and lock.on == lock.lit, was, lock.lit)
    lock.click(); yield 200
    tool("Arch_Wall").click()
    yield from until(lambda: shell.card.isVisible(), 4000)
    check("a wall: its options are in our card", shell.card.isVisible() and Gui.Control.activeDialog(), shell.card.title.text())
    gl = shell.hands.gl
    move(gl, 500, 500); yield 150
    click(gl, 500, 500); yield 500
    move(gl, 900, 400); yield 150
    click(gl, 900, 400)
    yield from until(lambda: App.ActiveDocument.getObject("Wall") is not None, 4000)
    check("two clicks make it", App.ActiveDocument.getObject("Wall") is not None, [o.Name for o in App.ActiveDocument.Objects])
    yield from until(lambda: not Gui.Control.activeDialog(), 3000)
    grab("wall")

    # Part: FreeCAD tells of it before its tools can be asked for
    choose("PartWorkbench")
    yield from until(lambda: r.current == "PartWorkbench", 5000)
    yield 200
    check("Part has its own tab and its tools", tool("Part_Box") is not None and len(r.page.tools()) > 25, len(r.page.tools()))
    check("with names where there is room", not tool("Part_Box").small)
    n = len(App.ActiveDocument.Objects) if App.ActiveDocument else 0
    tool("Part_Box").click(); yield 500
    check("a box", App.ActiveDocument is not None and len(App.ActiveDocument.Objects) == n + 1)
    Gui.Selection.clearSelection(); yield 700
    check("what cannot be used now is grey", tool("Part_Fuse") is not None and tool("Part_Fuse").dim and not tool("Part_Box").dim)
    tool("Part_Fuse").click(); yield 200
    check("and says what it needs", shell.toast.isVisible(), shell.toast.label.text())

    # tabs
    choose("Own")
    yield from until(lambda: r.current == "Own", 3000)
    yield 100
    check("a workbench of an add-on", tabs() == ["BIMWorkbench", "PartWorkbench", "Own"] and [t.cmd.id for t in r.page.tools()] == ["Part_Box", "Std_Measure"], tabs())
    grab("own")
    click(row, *row.shuts["Own"].center().toTuple()); yield 300
    check("its cross closes it", tabs() == ["BIMWorkbench", "PartWorkbench"] and r.current == "solid" and Gui.activeWorkbench().name() == "PartDesignWorkbench", tabs(), r.current)
    choose("SurfaceWorkbench"); yield 400
    check("some are behind one of our tabs", r.current == "surface" and len(tabs()) == 2, r.current)
    commands.waking = True
    r._workbench("PartWorkbench")
    commands.waking = False
    check("a tool of ours that needs Part does not leave its tab", r.current == "surface", r.current)
    size = mw.size()
    mw.resize(1024, 700); yield 300
    choose("BIMWorkbench"); yield 400
    check("in a narrow window the button and the open tab are still there", row.every.geometry().right() < row.width() and "BIMWorkbench" in row.rects and row.rects["BIMWorkbench"].right() <= row.every.x() + 1,
          row.width(), row.every.geometry())
    grab("narrow")
    mw.resize(size); yield 200

    # the search
    from freecad.eksen.palette import Palette
    p = shell.palette
    p.open(); T.keyClicks(p.line, "bim"); yield 100
    items = [(i[1], i[2]) for i in p.rows.items]
    check("the search finds the workbench first", items and items[0] == ("BIM", "tezgâh"), items[:3])
    p.close()
    p.open(); T.keyClicks(p.line, "duvar"); yield 100
    items = [(i[1], i[2]) for i in p.rows.items]
    check("and its tools, with the place where they are", any(a == "Duvar" and b.startswith("BIM") for a, b in items), items)
    p.close()
    check("no errors until here", not errors(), report()[-1500:])
    for n in list(App.listDocuments()):
        App.closeDocument(n)
    yield 200
    mw.close(); yield 5000      # like a person: only so FreeCAD writes its settings
    check("FreeCAD ended", False)


test(job)
