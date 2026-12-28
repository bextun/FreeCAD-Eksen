"""A mouse of one's own: side buttons, keys that are held, clicks that start commands, the wheel; and the page where one shows them."""
from kit import *

ALT = Qt.KeyboardModifier.AltModifier
X1, X2 = Qt.MouseButton.BackButton, Qt.MouseButton.ForwardButton
KEY = Qt.Key


def job():
    from freecad.eksen import commands, core, gestures, layouts, mice, settings, state
    from freecad.eksen.camera import camera
    from freecad.eksen.shell import shell
    import sample_part
    d, b, r = sample_part.build(); yield 300
    v, gl = shell.hands.viewer, shell.hands.gl
    done, hook = [], commands._hook
    commands.set_hook(lambda id, value=None: done.append(id))

    def look():
        cam = camera.node()
        return camera.rotation(cam), camera.target(cam), camera.height(cam)

    def change(was):
        """What happened with the view since then."""
        (r0, t0, h0), (r1, t1, h1) = was, look()
        if abs(h1 / h0 - 1) > 1e-3:
            return "zoom"
        if r0.inverted().multiply(r1).Angle > 1e-3:
            return "roll" if r0.multVec(App.Vector(0, 0, 1)).getAngle(r1.multVec(App.Vector(0, 0, 1))) < 1e-4 else "orbit"
        return "pan" if (t1 - t0).Length > 1e-3 else ""

    def moved(button, mods=NO, a=(60, 60), z=(140, 110)):
        was = look()
        drag(gl, *a, *z, button=button, mods=mods)
        return change(was)

    def wheel(n=1, mods=NO, buttons=Qt.MouseButton.NoButton):
        was = look()
        d_ = QtCore.QPoint(n * 120, 0) if mods & ALT else QtCore.QPoint(0, n * 120)      # as Qt does it
        p = QtCore.QPointF(300, 300)
        QtWidgets.QApplication.sendEvent(gl, QtGui.QWheelEvent(p, QtCore.QPointF(gl.mapToGlobal(p.toPoint())), QtCore.QPoint(), d_, buttons, mods, Qt.ScrollPhase.NoScrollPhase, False))
        return was

    # ---- the words
    for way in ("M", "Shift+M", "Ctrl+Alt+Shift+[X]+M+L", "X1!", "Shift+[Space]+X2!", "Shift+W", "X1+W", "X24!", "Ctrl+M+X7", "[+]+M", "[]]+L", "Ctrl+Shift"):
        check(f"{way} is a word", gestures.well_written(way), gestures.split(way))
    for way in ("", "Q", "M+Shift", "L+M", "Shift", "[X]", "+", "M+M", "[]+M", "X1!+W", "X25"):
        check(f"“{way}” is none" if way != "Shift" else "a key alone is one, FreeCAD has such a style", gestures.well_written(way) == (way in ("Shift", "[X]")), gestures.split(way))
    fits = lambda way, what: gestures.fits(way, what, commands.BY_ID)      # noqa: E731
    check("what nobody can take away", not any(fits(w, "Std_Undo") for w in ("L!", "Ctrl+L!", "Shift+L!", "R!")) and not fits("W", "roll"))
    check("a key alone is a shortcut and no gesture", gestures.alone("Ctrl+[F13]") == "Ctrl+F13" and not gestures.alone("[X]+M") and not gestures.alone("Shift") and not fits("[F13]", "Std_Undo") and not fits("[F13]", "orbit"))
    check("only what we know", fits("X1!", "Std_Undo") and not fits("X1!", "rm -rf") and not fits("X1", "Std_Undo") and not fits("X1!", "orbit") and not fits("Shift+W", "orbit") and not fits("M", 3))

    # ---- in the view
    layouts.choose("fusion"); camera.home(0); yield 60
    n = len(layouts.mouse())
    for way, what in (("X1", "orbit"), ("Shift+X1", "pan"), ("X1!", "Std_Undo"), ("X2!", "PartDesign_Hole"), ("X2+W", "spin"), ("Shift+W", "updown"), ("Alt+W", "roll"), ("[V]+M", "roll"), ("[X]+L", "pan"),
                      ("[V]+X2!", "y.home"), ("Shift+R!", "Std_Redo"), ("Alt+L!", "Std_ViewFitAll")):
        layouts.change(way, what)
    yield 60
    check("all of it is kept", len(layouts.mouse()) == n + 12 and layouts.current().id == "own" and layouts.current().base == "fusion", layouts.mouse())
    check("a side button turns the view", moved(X1) == "orbit" and not done, done)
    check("with Shift it moves it", moved(X1, SHIFT) == "pan")
    check("the rest is as before", moved(MB) == "pan" and moved(MB, SHIFT) == "orbit" and moved(LB) == "")
    check("a button without a job does nothing", moved(X2) == "" and moved(MB, CTRL) == "" and moved(MB, ALT) == "" and not done, done)
    was = look()
    T.mouseClick(gl, X1, NO, pt(200, 200)); yield 60
    check("a click with it starts its command", done == ["Std_Undo"] and change(was) == "", done)
    done.clear(); T.mouseClick(gl, X2, NO, pt(200, 200)); yield 60
    check("with the other one another", done == ["PartDesign_Hole"], done)
    done.clear(); T.mouseClick(gl, X1, CTRL, pt(200, 200)); yield 60
    check("with Ctrl nothing", not done, done)
    T.mousePress(gl, X2, NO, pt(300, 300)); was = wheel(1, buttons=X2); yield 260
    got = change(was)
    T.mouseRelease(gl, X2, NO, pt(300, 300)); yield 60
    check("the wheel with a button held", got == "orbit" and not done, got, done)
    check("the wheel with Shift", change(wheel(1, SHIFT)) == "pan")
    check("the wheel with Alt", change(wheel(1, ALT)) == "roll")
    p = QtCore.QPointF(300, 300)
    e = QtGui.QWheelEvent(p, p, QtCore.QPoint(), QtCore.QPoint(0, 120), Qt.MouseButton.NoButton, NO, Qt.ScrollPhase.NoScrollPhase, False)
    check("the wheel alone stays with FreeCAD, which zooms", shell.hands.eventFilter(gl, e) is False)
    camera.home(0); yield 60

    # keys that are held
    v.setFocus()
    T.keyPress(v, KEY.Key_V); yield 20
    check("such a key waits", not done, done)
    check("held, it changes the button", moved(MB) == "roll")
    T.keyRelease(v, KEY.Key_V); yield 40
    check("and does nothing of its own then", not done, done)
    check("afterwards the button is as before", moved(MB) == "pan")
    T.keyClick(v, KEY.Key_V); yield 40
    check("pressed alone it does what it always did", done == ["y.visible"], done)
    done.clear(); T.keyPress(v, KEY.Key_V); T.mouseClick(gl, X2, NO, pt(200, 200)); yield 40; T.keyRelease(v, KEY.Key_V); yield 40
    check("a click with a key held", done == ["y.home"], done)
    done.clear(); T.keyClick(v, KEY.Key_V, CTRL); yield 40
    check("with Ctrl it is another key", "y.visible" not in done and shell.hands.key == "", done)
    camera.home(0); yield 60
    x, y = pixel(App.Vector(0, 0, 58))
    Gui.Selection.clearSelection()
    T.keyPress(v, KEY.Key_X); got = moved(LB, a=(x, y), z=(x + 60, y + 40)); T.keyRelease(v, KEY.Key_X); yield 40
    check("with a key the left button moves the view from the part, too", got == "pan" and not Gui.Selection.getSelection(), got)
    T.keyPress(v, KEY.Key_X); QtWidgets.QApplication.sendEvent(v, QtGui.QFocusEvent(QtCore.QEvent.Type.FocusOut)); yield 20
    check("a key that is let go elsewhere is not held for ever", shell.hands.key == "" and moved(LB) == "")
    done.clear(); T.keyClick(v, KEY.Key_E); yield 40
    check("other keys work at once", done == ["y.extrude"], done)

    # what always stays
    camera.home(0); yield 60
    done.clear(); T.mouseClick(gl, LB, ALT, pt(50, 50)); yield 60
    check("Alt and a click", done == ["Std_ViewFitAll"], done)
    x, y = pixel(App.Vector(0, 0, 58))
    click(gl, x, y); yield 60
    first = len(Gui.Selection.getSelectionEx())
    x2, y2 = pixel(App.Vector(-40, -20, 12))
    click(gl, x2, y2, mods=CTRL); yield 60
    check("a click chooses, with Ctrl one more", first == 1 and len(Gui.Selection.getSelectionEx()[0].SubElementNames) == 2, [s.SubElementNames for s in Gui.Selection.getSelectionEx()])
    Gui.Selection.clearSelection()
    done.clear(); T.mouseClick(gl, RB, SHIFT, pt(600, 300)); yield 60
    check("Shift and the right button start a command", done == ["Std_Redo"] and not shell.ring.isVisible(), done)
    T.mouseClick(gl, RB, NO, pt(600, 300)); yield 60
    check("the right button alone opens the ring", shell.ring.isVisible())
    shell.ring.close()
    check("the hint of the bar knows the way", "Fare 4" in shell.nav.orbit.tip[1] or "orta tuş" in shell.nav.orbit.tip[1], shell.nav.orbit.tip)
    layouts.change("M!", "y.look"); done.clear()
    T.mouseClick(gl, MB, NO, pt(300, 300)); T.mouseDClick(gl, MB, NO, pt(300, 300)); T.mouseRelease(gl, MB, NO, pt(300, 300)); yield 60
    check("a middle click of one's own takes the place of the double click", done and set(done) == {"y.look"}, done)

    # a step is open, and the keyboard is with its number
    commands.set_hook(hook)
    from freecad.eksen import flows
    flows.select([(b, [f"{b.Tip.Name}.Edge1"])]); flows.run("PartDesign_Fillet"); yield 700
    field = shell.value.field
    field.setFocus(); field.selectAll(); yield 30
    camera.home(0); yield 30
    before = field.text()
    T.keyPress(field, KEY.Key_X); got = moved(LB, a=(60, 60)); T.keyRelease(field, KEY.Key_X); yield 40
    check("a key held while the number has the keyboard", field.isVisible() and got == "pan" and field.text() == before, got, field.text(), before)
    field.setFocus(); field.selectAll(); T.keyClicks(field, "2+1"); T.keyClick(field, KEY.Key_X); yield 40
    check("typed alone it is a letter as always", field.text() == "2+1x", field.text())
    field.selectAll(); T.keyClicks(field, "2"); yield 200
    shell.card.reject(); yield 300

    # while something is drawn
    flows.run("y.sketch"); yield 300
    if shell.planes.active:
        shell.planes.stop()
    s_ = next(o for o in d.Objects if o.TypeId == "Sketcher::SketchObject")
    Gui.ActiveDocument.setEdit(s_); yield 500
    done.clear(); commands.set_hook(lambda id, value=None: done.append(id))
    Gui.runCommand("Sketcher_CreatePolyline"); yield 200
    check("a tool is drawing", shell.flows.tool_active())
    check("a side button moves the view meanwhile", moved(X1, SHIFT) == "pan" and shell.flows.tool_active())
    T.keyPress(v, KEY.Key_X); got = moved(LB); T.keyRelease(v, KEY.Key_X); yield 40
    check("a key with the left button as well, and nothing is drawn", got == "pan" and shell.flows.tool_active() and not done, got, done)
    commands.set_hook(hook)
    T.keyClick(v, KEY.Key_Escape); yield 60
    Gui.ActiveDocument.resetEdit(); d.recompute(); yield 300

    # ---- the page
    layouts.choose("fusion")
    s = settings.Settings(shell.box); s.open("mouse"); yield 200
    find = lambda n: s.findChild(QtWidgets.QWidget, n)      # noqa: E731
    ways, pad, cube = s.findChild(mice.Ways), find("gesturePad"), s.findChild(mice.TryIt)
    rows = lambda: {w: (how, what) for w, (_, _, how, what) in zip(ways.ways, ways.lines) if w}       # noqa: E731
    check("one can add a gesture, whatever is chosen", find("gestureAdd").isVisible() and not find("gestureReset").isVisible() and not pad.isVisible())
    click(find("gestureAdd")); yield 60
    grab("empty")
    check("the pad comes in the place of the list", pad.isVisible() and pad.hasFocus() and not ways.isVisible() and not cube.isVisible())
    rec = pad.parentWidget()
    T.keyPress(pad, KEY.Key_Shift, SHIFT)
    drag(pad, 40, 60, 110, 80, button=X1, mods=SHIFT)
    check("what was shown stays to be read while Shift is still held", pad._parts() == ([("Shift", False), ("Fare 4", True)], "drag"), pad._parts())
    T.keyRelease(pad, KEY.Key_Shift); yield 40
    check("it writes down what the hand did", rec.way == "Shift+X1" and rec.head.text() == "Shift ile Fare 4: Sürükle", rec.way, rec.head.text())
    check("and asks what it shall do", [x[1] for x in rec.rows.items] == ["Döndür", "Kaydır", "Yakınlaş", "Yana yatır", "Düz bakışa geç"] and not rec.find.isVisible(), [x[1] for x in rec.rows.items])
    grab("drag")
    T.keyPress(pad, KEY.Key_Space); T.mouseClick(pad, MB, NO, pt(60, 60)); T.keyRelease(pad, KEY.Key_Space); yield 40
    check("another one counts instead", rec.way == "[Space]+M!" and rec.find.isVisible(), rec.way)
    drag(pad, 40, 60, 110, 80, button=MB); yield 40
    check("one that has a job already says so", rec.way == "M" and "Kaydır" in rec.text.text(), rec.text.text())
    for what, act, words in (("a left click", lambda: T.mouseClick(pad, LB, NO, pt(60, 60)), "Sol tık"), ("a right click", lambda: T.mouseClick(pad, RB, NO, pt(60, 60)), "Sağ tık"),
                             ("a key that numbers need", lambda: T.keyClick(pad, KEY.Key_5), "F13"), ("a key that ends them", lambda: T.keyClick(pad, KEY.Key_Return), "ölçü")):
        act(); yield 40
        check(f"{what} is refused with a reason", words in rec.note.text() and rec.note.isVisible(), rec.note.text())
    grab("refused")
    # every button of every mouse, each with a number and none with a place
    for n in (3, 9, 24):
        T.mouseClick(pad, getattr(Qt.MouseButton, f"ExtraButton{n}"), NO, pt(60, 60)); yield 20
        check(f"button {n + 3}", rec.way == f"X{n}!" and rec.head.text() == f"Fare {n + 3}: Tıkla" and pad._parts() == ([(f"Fare {n + 3}", True)], "click"), rec.way, rec.head.text(), pad._parts())
    T.mousePress(pad, X1, CTRL, pt(60, 60)); yield 30
    check("what is held is read at once", pad._parts() == ([("Ctrl", False), ("Fare 4", True)], ""), pad._parts())
    grab("held")
    T.mouseRelease(pad, X1, CTRL, pt(60, 60)); yield 30
    # mice whose other buttons send a key
    T.keyClick(pad, KEY.Key_F13); yield 40
    check("a key alone is taken as well", rec.way == "[F13]" and rec.head.text() == "F13" and rec.find.isVisible() and not rec.note.isVisible(), rec.way, rec.head.text())
    rec.find.setFocus(); T.keyClicks(rec.find, "delik"); yield 60
    T.keyClick(rec.find, KEY.Key_Return); yield 150
    check("and becomes a shortcut", layouts.table(False).get("F13") == "PartDesign_Hole" and "F13" not in str(layouts.mouse()) and pad.isVisible() and "F13" in rec.note.text() and "Delik" in rec.note.text(), rec.note.text())
    grab("shortcut")
    T.keyClick(pad, KEY.Key_F13); yield 40
    check("next time it says so", "Delik" in rec.text.text(), rec.text.text())
    layouts.set_key("PartDesign_Hole", None); yield 40
    T.keyPress(pad, KEY.Key_Q); drag(pad, 40, 60, 110, 80, button=MB); T.keyRelease(pad, KEY.Key_Q); yield 40
    check("held with a button it belongs to that", rec.way == "[Q]+M", rec.way)
    p = QtCore.QPointF(60, 60)
    QtWidgets.QApplication.sendEvent(pad, QtGui.QWheelEvent(p, QtCore.QPointF(pad.mapToGlobal(p.toPoint())), QtCore.QPoint(), QtCore.QPoint(120, 0), Qt.MouseButton.NoButton, ALT, Qt.ScrollPhase.NoScrollPhase, False)); yield 40
    check("the wheel with a key", rec.way == "Alt+W" and [x[4] for x in rec.rows.items] == ["updown", "sideways", "spin", "roll"], rec.way, [x[4] for x in rec.rows.items])
    T.mouseClick(pad, X2, NO, pt(60, 60)); yield 40
    check("a click may start any command", rec.way == "X2!" and rec.rows.items[0][4] == "Std_ViewFitAll")
    rec.find.setFocus(); T.keyClicks(rec.find, "delik"); yield 60
    check("which is found by its name", rec.rows.items[0][4] == "PartDesign_Hole", [x[1] for x in rec.rows.items])
    grab("click")
    T.keyClick(rec.find, KEY.Key_Return); yield 150
    check("and there it is", layouts.current().id == "own" and layouts.mouse().get("X2!") == "PartDesign_Hole" and rows().get("X2!", ("",))[1] == "PartDesign_Hole" and ways.isVisible() and not pad.isVisible(), layouts.mouse())
    click(find("gestureAdd")); yield 40
    drag(pad, 40, 60, 110, 80, button=X1); yield 40
    click(rec.rows, 60, 20); yield 150
    check("a job is chosen with a click", layouts.mouse().get("X1") == "orbit", layouts.mouse())
    layouts.change("[X]+M", "roll"); layouts.change("X1!", "Std_Undo"); layouts.change("Shift+W", "sideways"); yield 100
    names = {w: line[:2] for w, line in zip(ways.ways, ways.lines) if w}
    check("in the list a numbered button is a name, not a picture", names["X1"] == ("", ["Fare 4"]) and names["[X]+M"] == ("M", ["X"]) and names["Shift+W"] == ("W", ["Shift"]), names)
    grab("list")

    # the cube does it, too
    yaw = cube.yaw
    drag(cube, 40, 40, 90, 60, button=X1); yield 30
    check("the cube turns with the side button", cube.yaw != yaw and ways.ways[ways.on] == "X1", ways.on)
    T.mouseClick(cube, X2, NO, pt(60, 60)); yield 30
    check("and says what a click would do", cube.word == "Delik" and ways.ways[ways.on] == "X2!", cube.word)
    grab("cube")
    cube.setFocus(); T.keyPress(cube, KEY.Key_X); drag(cube, 40, 40, 90, 60, button=MB); T.keyRelease(cube, KEY.Key_X); yield 30
    check("a key held over the cube", abs(cube.roll) > 1 and ways.ways[ways.on] == "[X]+M", cube.roll)

    # changing and taking away
    def menu(way):
        click(ways, 60, ways.ROW * ways.ways.index(way) + 12); yield 150
    yield from menu("X2!")
    m = popup()
    check("the menu of a click", m is not None and [a.text() for a in m.actions() if a.isChecked()] == ["Delik"] and "Kaldır" in [a.text() for a in m.actions()], m and [a.text() for a in m.actions()])
    grab("menu")
    next(a for a in m.actions() if a.text().startswith("Başka")).trigger(); m.close(); yield 100
    check("another command: the pad knows the gesture already", pad.isVisible() and rec.way == "X2!" and rec.find.isVisible())
    T.keyClick(rec.find, KEY.Key_Escape); yield 60
    check("Esc gives up", not pad.isVisible() and s.isVisible() and layouts.mouse()["X2!"] == "PartDesign_Hole")
    yield from menu("X2!")
    m = popup()
    next(a for a in m.actions() if a.text() == "Kaldır").trigger(); m.close(); yield 100
    check("taken away", "X2!" not in layouts.mouse() and "X2!" not in rows() and layouts.mouse()["X1"] == "orbit")
    yield from menu("L")
    m = popup()
    check("the left button on empty space cannot be taken away", "Kaldır" not in [a.text() for a in m.actions()])
    m.close()
    for way in [w for w, x in layouts.mouse().items() if x == "orbit"]:
        layouts.remove(way)
    yield 100
    how = next(q for q in s.findChildren(QtWidgets.QLabel) if q.isVisible() and "hiçbir tuş görünümü döndürmüyor" in q.text())
    check("without any way to turn the view it says how it can be done", how is not None)
    click(find("gestureReset")); yield 100
    check("back to the program one began with", layouts.current().id == "own" and layouts.mouse() == {"R": "ring", "M": "pan", "Shift+M": "orbit", "L": "box"}, layouts.mouse())

    # a long list, and a file of somebody else
    for i, k in enumerate("ABCDEFGHJK"):
        layouts.change(f"[{k}]+M", "orbit")
    yield 100
    check("a long list has room", ways.height() == len(ways.lines) * ways.ROW and len(ways.lines) > 14)
    ways.setFixedWidth(150); yield 60
    n = ways.ways.index("[A]+M"); move(ways, 60, ways.ROW * n + 12)
    check("a shortened line says all of it under the pointer", ways.toolTip() == f"{ways.lines[n][2]}: {mice.label('orbit')[0]}", ways.toolTip())
    ways.setFixedWidth(420); yield 60
    move(ways, 60, ways.ROW * n + 14)
    check("a whole one says nothing", ways.toolTip() == "", ways.toolTip())
    s.shut(); yield 60
    core.set_pref("OwnMouse", '{"M": "orbit", "X1!": "Std_Undo", "Q!": "Std_Undo", "R!": "Std_Quit", "X2!": "__import__", "Shift+M": 7, "L": "pan", "W": "roll"}')
    check("from a file only what we know counts", layouts.mouse() == {"R": "ring", "M": "orbit", "X1!": "Std_Undo", "L": "pan"}, layouts.mouse())
    for text in ("[1, 2]", "{", "7", '{"M": '):
        core.set_pref("OwnMouse", text)
        check(f"{text} does no harm", layouts.mouse() == {"R": "ring", "M": "pan", "Shift+M": "orbit", "L": "box"}, layouts.mouse())

    # what KDE keeps for itself
    was = dict(os.environ)
    folder = os.path.join(os.environ["OUTDIR"] if "OUTDIR" in os.environ else App.getUserAppDataDir(), "kde"); os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, "kcminputrc"), "w", encoding="utf-8") as f:
        f.write("[ButtonRebinds][Mouse]\nExtraButton2=Key,Alt+F2\nExtraButton1=\n\n[Mouse]\nExtraButton1=x\n")
    os.environ["XDG_CONFIG_HOME"] = folder
    check("a button that KDE has given away", layouts.taken() == (["X2"] if sys.platform.startswith("linux") else []), layouts.taken())
    os.environ.clear(); os.environ.update(was)


test(job)
