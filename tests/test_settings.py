"""The settings page: every subject opens, choices arrive in FreeCAD, the search finds, keys can be changed; and FreeCAD's own window keeps our look."""
from kit import *


def job():
    from freecad.eksen import commands, core, layouts, preferences, settings, theme, widgets
    from freecad.eksen.camera import camera
    from freecad.eksen.shell import shell
    from freecad.eksen.theme import T as colors
    import sample_part
    sample_part.build(); yield 300
    camera.home(0); yield 200
    find = lambda n: page().findChild(QtWidgets.QWidget, n)     # noqa: E731
    page = lambda: settings._open[0]        # noqa: E731
    P = lambda g: App.ParamGet("User parameter:BaseApp/Preferences/" + g)       # noqa: E731

    def pick(name, i):
        c = find(name)
        c.setCurrentIndex(i)
        c.activated.emit(i)

    click(shell.header.settings); yield 200
    check("the button opens the page", bool(settings._open) and page().isVisible() and page().sheet.isVisible())
    for id, *_ in settings.PAGES:
        page().nav.picked.emit(id); yield 60
        part = page().parts[id]
        check(f"{id} is there", part.isVisible() and part.blocks and not [w for i, w in page().parts.items() if i != id and w.isVisible()])
        inside = page().scroll.widget()
        wide = [w.objectName() or type(w).__name__ for w in part.findChildren(QtWidgets.QWidget) if w.isVisible() and w.mapTo(inside, pt(0, 0)).x() + w.width() > inside.width() + 1]
        check(f"{id} fits in its width", not wide, wide)
        grab(id)

    # ---- look
    page().show_part("look")
    dark = colors.dark
    s = find("setTheme")
    click(s.button("light" if dark else "dark")); yield 200
    check("the theme changes", colors.dark != dark and theme.choice() == ("light" if dark else "dark"))
    grab("other")
    click(s.button("system")); yield 200
    check("it follows the system", core.pref("FollowSystem", False) and colors.dark == theme.system_dark() and s.value() == "system")
    click(s.button("dark" if dark else "light")); yield 200
    check("and back", colors.dark == dark and not core.pref("FollowSystem", True))
    v = Gui.ActiveDocument.ActiveView
    click(find("setProjection").button(True)); yield 60
    check("perspective", v.getCameraType() == "Perspective" and P("View").GetBool("Perspective"))
    click(find("setProjection").button(False)); yield 60
    check("parallel", v.getCameraType() == "Orthographic" and P("View").GetBool("Orthographic"))
    click(find("setGrid")); yield 60
    check("the grid goes", not core.pref("Grid", True) and not shell.nav.grid.isChecked())
    click(find("setGrid")); yield 60
    click(find("setCube")); yield 60
    check("the cube goes", not shell.cube.isVisible())
    click(find("setCube")); yield 60
    check("the cube comes back", shell.cube.isVisible())

    # ---- the names below the icons
    mw, r = Gui.getMainWindow(), shell.ribbon
    room = lambda: sum(x.width() for x in r.page.tools()[:4])       # noqa: E731
    tall, wide = r.height(), room()
    click(find("setToolNames")); yield 200
    t = r.page.tools()[0]
    check("without the names the ribbon is lower and narrower", r.height() <= tall - 16 and room() < wide and not core.pref("ToolNames", True), r.height(), tall)
    check("nothing sticks out", all(g.geometry().bottom() < r.page.height() and x.geometry().bottom() <= g.name.y() and x.geometry().right() < g.width() for g in r.page.groups for x in [*g.tools, g.fold] if x.isVisible()))
    QtWidgets.QApplication.sendEvent(t, QtGui.QHelpEvent(QtCore.QEvent.Type.ToolTip, t.rect().center(), t.mapToGlobal(t.rect().center()))); yield 200
    tips = [w for w in QtWidgets.QApplication.topLevelWidgets() + mw.findChildren(QtWidgets.QWidget) if type(w).__name__ == "TipCard" and w.isVisible()]
    check("the name comes with the pointer", tips and t.tip[0] == t.cmd.name, t.tip)
    widgets.TipCard.gone()
    grab("no_names")
    for id in ("sketch", "surface", "assembly", "drawing", "make", "print", "solid"):
        r.show_page(id); yield 60
        grab(f"no_names_{id}")
    size = mw.size()
    mw.resize(1000, 800); yield 250
    grab("no_names_narrow"); mw.resize(size); yield 200
    click(find("setToolNames")); yield 200
    check("and back", r.height() == tall and room() == wide)

    # ---- mouse: a program is chosen with a click, the list beside it and the cube follow
    page().show_part("mouse"); yield 60
    names = find("programNames")
    from freecad.eksen import mice, pages
    ways = lambda: page().findChild(mice.Ways)      # noqa: E731
    way = lambda: {("+".join(h + [b]), w) for b, h, _, w in ways().lines}      # noqa: E731
    for id in layouts.LAYOUTS:
        p = names.spot(id)
        click(names, p.x(), p.y()); yield 30
        table = layouts.mouse()
        check(f"{id} is chosen", layouts.current().id == id and find("setLeft").value() == table["L"])
        check(f"{id} is explained", ("L", "select") in way() and all((k.replace("+", "+"), w) in way() or "+" in k and w in {x for _, x in way()} for k, w in table.items()), way(), table)
        check(f"{id}: FreeCAD's styles", (not find("setFreecadMouse").isHidden() and find("setFreecadMouse").isVisible()) == (id == "freecad"))
    grab("freecad")
    p = names.spot("blender")
    click(names, p.x(), p.y()); yield 60
    cube = page().findChild(mice.TryIt)
    yaw = cube.yaw
    cube.spin.stop()
    drag(cube, 40, 40, 90, 60, button=MB); yield 30
    check("the cube turns as in Blender", cube.yaw != yaw and ways().on is not None and ways().lines[ways().on][3] == "orbit")
    off = QtCore.QPointF(cube.off)
    drag(cube, 40, 40, 90, 60, button=MB, mods=SHIFT); yield 30
    check("and moves", cube.off != off)
    grab("blender")
    p = names.spot("fusion")
    click(names, p.x(), p.y()); yield 30
    click(find("setLeft").button("orbit")); yield 30
    check("the left button turns the view", layouts.mouse()["L"] == "orbit" and ("L", "orbit") in way())
    click(find("setLeft").button("box")); yield 30
    grab("speed", find("setTurnSpeed").parentWidget().parentWidget())
    from freecad.eksen import hands
    was = hands.speed()
    click(find("setTurnSpeed").button("slow")); yield 30
    check("the view turns more slowly when one says so", hands.speed() < was * .7 and core.pref("TurnSpeed", "even") == "slow", was, hands.speed())
    click(find("setTurnSpeed").button("even")); yield 30
    check("and as before", hands.speed() == was)
    click(find("setOrbit").button("free")); yield 30
    check("the model turns freely when one says so", layouts.free() and core.pref("Orbit", "") == "free")
    layouts.choose("freecad"); yield 30
    check("FreeCAD's way is free", find("setOrbit").value() == "free")
    layouts.choose("fusion"); yield 30
    check("Fusion's is not", find("setOrbit").value() == "level" and not layouts.free())
    # every line can be changed; then it is one's own, and the list has a line more: the right button may move the view as well
    n = len(ways().lines)
    i = ways().ways.index("M")
    click(ways(), 60, ways().ROW * i + 12); yield 150
    from freecad.eksen import record
    rows = page().findChild(record.Recorder).rows
    check("a click on a line shows what the button may do", rows.isVisible() and rows.items[rows.tick][1] == "Kaydır", rows.items)
    grab("choice")
    click(rows, 60, next(i for i, x in enumerate(rows.items) if x[1] == "Yakınlaş") * 40 + 20); yield 150
    check("the program has a change of one's own now", layouts.current().id == "fusion" and layouts.changed() and layouts.mouse()["M"] == "zoom" and ("M", "zoom") in way() and len(ways().lines) > n)
    p = names.spot("own")
    check("the names say so, and shows only what has a job", names.rect().contains(p) and "none" not in {w for _, w in way()} and find("gestureAdd").isVisible(), way())
    grab("own")
    p = names.spot("fusion")
    click(names, p.x(), p.y()); yield 30
    check("a change stays with its program", layouts.current().id == "fusion" and layouts.mouse()["M"] == "zoom" and names.mine("fusion"))
    click(find("gestureReset")); yield 60
    check("and goes with one click", layouts.mouse()["M"] == "pan" and not names.mine("fusion"))
    near_ = P("View").GetBool("InvertZoom")
    click(find("setWheel").button(not near_)); yield 30
    check("the wheel turns round", P("View").GetBool("InvertZoom") != near_)
    click(find("setWheel").button(near_)); yield 30

    # ---- keys
    page().show_part("keys"); yield 60
    rows = find("keyRows")
    q = rows.where("y.extrude")
    click(rows, q.x(), q.y()); yield 30
    T.keyClick(rows, Qt.Key.Key_J); yield 30
    check("a new key", commands.get("y.extrude").key == "J" and layouts.own_keys().get("y.extrude") == "J")
    q = rows.where("PartDesign_Hole")
    click(rows, q.x(), q.y()); T.keyClick(rows, Qt.Key.Key_J); yield 30
    check("the key moves on", commands.get("PartDesign_Hole").key == "J" and commands.get("y.extrude").key == "")
    grab("keys2")
    click(rows, q.x(), q.y()); T.keyClick(rows, Qt.Key.Key_5); yield 30
    check("digits stay for measures", commands.get("PartDesign_Hole").key == "J")
    T.keyClick(rows, Qt.Key.Key_Escape); yield 30
    check("Esc only ends the waiting", bool(settings._open) and rows.wait is None)
    click(find("keyReset")); yield 30
    check("all keys back", commands.get("y.extrude").key == "E" and commands.get("PartDesign_Hole").key == "H")
    find("keyFind").setText(commands.get("PartDesign_Fillet").name); yield 30
    check("the search in the keys", 0 < sum(not isinstance(c, str) for _, _, c in rows.lines) < 12)

    # ---- units
    page().show_part("units"); yield 60
    pick("setUnit", 3); yield 60
    d = App.ActiveDocument
    check("inches", App.Units.getSchema() == 3 and P("Units").GetInt("UserSchema") == 3 and "in" in App.Units.Quantity(25.4, App.Units.Length).UserString)
    pick("setUnit", 0); yield 60
    check("millimetres", App.Units.getSchema() == 0 and d.getEnumerationsOfProperty("UnitSystem").index(d.UnitSystem) == 0)

    # ---- files, modelling
    page().show_part("files"); yield 30
    pick("setAutosave", 0)
    check("no recovery copies", not P("Document").GetBool("AutoSaveEnabled"))
    pick("setAutosave", 3)
    check("every five minutes", P("Document").GetBool("AutoSaveEnabled") and P("Document").GetInt("AutoSaveTimeout") == 5)
    page().show_part("model"); yield 30
    click(find("setFine").button("fine")); yield 30
    check("rounder", abs(P("Mod/Part").GetFloat("MeshDeviation") - .05) < 1e-6 and abs(d.Objects[0].ViewObject.Deviation - .05) < 1e-6 if hasattr(d.Objects[0].ViewObject, "Deviation") else True)
    click(find("setFine").button("even")); yield 30

    # ---- the search over everything
    page().find.setText("wheel"); yield 60
    seen = [r.title for r in page().findChildren(pages.Row) if r.isVisible()]
    check("the search finds a row", core.tr("Tekerleği ileri çevirince") in seen and len(seen) < 5, seen)
    grab("find")
    page().find.setText("touchpad"); yield 60
    check("it knows other words", any(r.title == core.tr("Dokunmatik yüzeyde iki parmakla kaydır") for r in page().findChildren(pages.Row) if r.isVisible()))
    page().find.setText("bu yok ki"); yield 60
    check("then FreeCAD's settings", find("settingsElsewhere").isVisible() and not [r for r in page().findChildren(pages.Row) if r.isVisible()])
    page().find.clear(); yield 30
    page().setFocus()
    T.keyClick(page(), Qt.Key.Key_D); yield 30
    check("typing starts the search", page().find.text() == "d")
    T.keyClick(page(), Qt.Key.Key_Escape); T.keyClick(page(), Qt.Key.Key_Escape); yield 100
    check("Esc closes", not settings._open)

    # ---- a small window
    mw = Gui.getMainWindow()
    mw.resize(1000, 640); yield 250
    commands.trigger("y.keys"); yield 250
    check("the key of the list opens its page", page().parts["keys"].isVisible())
    check("the page stays inside", page().rect().contains(page().sheet.geometry()))
    page().show_part("mouse"); yield 60
    grab("small")
    click(page(), 4, 4); yield 60
    check("a click beside closes", not settings._open)
    mw.resize(1592, 871); yield 200

    # ---- FreeCAD's own window
    M = P("MainWindow")
    before = {n: M.GetString(n) for n in preferences.OURS["MainWindow"]}
    layouts.choose("solidworks")
    got = {}

    def look():
        w = QtWidgets.QApplication.activeModalWidget()
        if w is None or w.objectName() != preferences.NAME:
            return QtCore.QTimer.singleShot(100, look)
        s = w.findChild(preferences.Subjects)
        got["ours"] = s is not None and s.isVisible() and len(s.lines) > 10
        got["tree"] = w.findChild(QtWidgets.QTreeView, "groupsTreeView").isVisible()
        got["theme"] = w.findChild(QtWidgets.QComboBox, "themesCombobox").isVisible()
        w.grab().save(os.path.join(C, "native.png"))
        x = next(x for x in s.lines if x[3] and x[2].data() == "Ekran" or x[3] and x[2].data() == "Display")
        click(s, 60, x[0] + 10)
        t = w.findChild(QtWidgets.QTreeView, "groupsTreeView").currentIndex()
        got["picked"] = t.parent().data()
        QtCore.QTimer.singleShot(150, lambda: (w.grab().save(os.path.join(C, "native2.png")), w.findChild(QtWidgets.QDialogButtonBox).button(QtWidgets.QDialogButtonBox.StandardButton.Ok).click()))
    def enough():       # whatever goes wrong in there, the test must not wait for ever
        w = QtWidgets.QApplication.activeModalWidget()
        if w is not None:
            got["stuck"] = True
            w.reject()
    QtCore.QTimer.singleShot(300, look)
    QtCore.QTimer.singleShot(6000, enough)
    commands.trigger("Std_DlgPreferences"); yield 500
    check("our list stands in FreeCAD's window", got.get("ours") and not got["tree"] and not got["theme"], got)
    check("a click there opens the subject", got.get("picked") in ("Ekran", "Display"), got)
    check("its OK leaves our look alone", before == {n: M.GetString(n) for n in before}, {n: (before[n], M.GetString(n)) for n in before if before[n] != M.GetString(n)})
    check("and the mouse", layouts.current().id == "solidworks", layouts.current().id)


test(job)
