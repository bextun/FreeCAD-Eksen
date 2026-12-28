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
    check("all of it is kept", len(layouts.mouse()) == n + 12 and layouts.current().id == "fusion" and layouts.changed(), layouts.mouse())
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
    layouts.choose("fusion"); layouts.begin_again()
    check("the program is as it was", not layouts.changed() and layouts.mouse() == layouts.plain(layouts.current()) and not core.params("Mod/Eksen/Mice").GetStrings(), layouts.mouse())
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
    check("and there it is", layouts.current().id == "fusion" and layouts.changed() and ways.on == ways.ways.index("X2!") and layouts.mouse().get("X2!") == "PartDesign_Hole" and rows().get("X2!", ("",))[1] == "PartDesign_Hole" and ways.isVisible() and not pad.isVisible(), layouts.mouse())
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

    # ---- a line of the list is opened and any part of it changed
    def line(way, x=60):
        click(ways, x, ways.ROW * ways.ways.index(way) + 12); yield 60
    kind, ok, bin_, no = find("gestureKind"), find("gestureOk"), find("gestureRemove"), find("gestureCancel")
    ticked = lambda: rec.rows.items[rec.rows.tick][1] if rec.rows.tick >= 0 else ""       # noqa: E731
    caps = lambda: [n for n in ("Ctrl", "Shift", "Alt") if find("gesture" + n).isChecked()]      # noqa: E731
    yield from line("X2!")
    check("a line opens with all that it is", pad.isVisible() and pad._parts() == ([("Fare 5", True)], "click") and kind.value() == "click" and ticked() == "Delik" and not caps()
          and all(b.isVisible() for b in (ok, bin_, no)) and ok.isEnabled(), pad._parts(), kind.value(), ticked())
    grab("edit")
    T.keyClick(pad, KEY.Key_Escape); yield 60
    check("Esc gives up", not pad.isVisible() and s.isVisible() and layouts.mouse()["X2!"] == "PartDesign_Hole")
    yield from line("X2!")
    T.mouseClick(pad, Qt.MouseButton.ExtraButton3, NO, pt(60, 60)); yield 40
    check("another button, the same job", rec.way == "X3!" and ticked() == "Delik" and ok.isEnabled(), rec.way, ticked())
    before = list(layouts.mouse())
    click(ok); yield 150
    check("it has taken the place of the old one", [{"X2!": "X3!"}.get(w, w) for w in before] == list(layouts.mouse()) and layouts.mouse()["X3!"] == "PartDesign_Hole" and ways.ways[ways.on] == "X3!", layouts.mouse())
    yield from line("X1")
    T.mouseClick(pad, X2, NO, pt(60, 60)); yield 40
    check("a drag stays one when only the button is pressed", rec.way == "X2" and kind.value() == "drag" and ticked() == "Döndür", rec.way)
    click(kind.button("click")); yield 40
    check("a click cannot do the job of a drag", rec.way == "X2!" and not rec.rows.tick >= 0 and not ok.isEnabled() and rec.find.isVisible(), rec.way, ticked())
    click(kind.button("drag")); click(find("gestureShift")); yield 40
    check("Shift is held with it, and the box shows all of it", rec.way == "Shift+X2" and pad._parts() == ([("Shift", False), ("Fare 5", True)], "drag") and caps() == ["Shift"] and pad.hasFocus(), rec.way)
    click(find("gestureShift")); click(find("gestureAlt")); click(kind.button("wheel")); yield 40
    check("or the wheel is turned", rec.way == "Alt+X2+W" and ("Tekerlek", True) in pad._parts()[0] and not rec.find.isVisible(), rec.way, pad._parts())
    click(kind.button("drag")); yield 40
    click(rec.rows, 60, next(i for i, x in enumerate(rec.rows.items) if x[4] == "pan") * 40 + 20); yield 150
    check("the line is another one now", layouts.mouse().get("Alt+X2") == "pan" and "X1" not in layouts.mouse(), layouts.mouse())
    yield from line("[X]+M")
    check("the key of the keyboard can be left away", find("gestureKey").isVisible() and find("gestureKey").text() == "X")
    click(find("gestureKey")); yield 40
    check("without it the button has a job already, and says so", rec.way == "M" and not find("gestureKey").isVisible() and "Kaydır" in rec.text.text() and ticked() == "Yana yatır", rec.way, rec.text.text())
    click(no); yield 60
    # chosen without a movement of the hand
    click(find("gestureAdd")); yield 40
    check("a new one: first the button", not kind.isEnabled() and not find("gestureCtrl").isEnabled() and not ok.isVisible() and not bin_.isVisible() and not rec.rows.isVisible() and no.text() == "Kapat")
    T.mouseClick(pad, LB, NO, pt(60, 60)); yield 40
    check("the left click cannot be changed", kind.value() == "click" and not rec.way and not rec.rows.isVisible() and "Sol tık" in rec.note.text(), rec.way, rec.note.text())
    grab("left")
    click(find("gestureAlt")); yield 40
    check("with Alt it can", rec.way == "Alt+L!" and rec.rows.isVisible() and not rec.note.isVisible(), rec.way, rec.note.text())
    click(find("gestureAlt")); click(kind.button("drag")); yield 40
    check("and as a drag", rec.way == "L" and ticked() == "Kutuyla seç" and [x[4] for x in rec.rows.items] == ["box", "orbit", "pan"], rec.way)
    click(kind.button("wheel")); yield 40
    check("the wheel alone stays what it is", not rec.way and "Tekerlek" in rec.note.text(), rec.way, rec.note.text())
    click(find("gestureCtrl")); yield 40
    check("with Ctrl it can be chosen", rec.way == "Ctrl+W" and [x[4] for x in rec.rows.items] == ["updown", "sideways", "spin", "roll"], rec.way)
    click(kind.button("drag")); click(kind.button("wheel")); click(find("gestureCtrl")); yield 40
    check("the button comes back with the drag", rec.state[2] == ("L",), rec.state)
    click(no); yield 60
    # what nobody can change says why
    for way, words in (("L!", "Sol tık"), ("R!", "Sağ tık"), ("W", "Tekerlek")):
        yield from line(way)
        check(f"{way} says why it stays", words in rec.note.text() and rec.note.isVisible() and not bin_.isVisible() and not ok.isEnabled(), rec.note.text())
        click(no); yield 40
    yield from line("L")
    check("the left button on empty space cannot be taken away", not bin_.isVisible() and ticked() == "Kutuyla seç")
    click(no); yield 40

    # taken away: with the bin of the line, and on its page
    now = layouts.mouse()
    yield from line("X3!", ways.width() - 12)
    check("the bin takes a line away at once", "X3!" not in layouts.mouse() and "X3!" not in ways.ways and not pad.isVisible() and shell.toast.isVisible() and "Fare 6" in shell.toast.label.text(), shell.toast.label.text())
    grab("removed")
    click(shell.toast.action); yield 150
    check("and one click brings it back", layouts.mouse() == now and "X3!" in ways.ways, layouts.mouse())
    yield from line("X1!"); click(bin_); yield 150
    check("the page has a bin as well", "X1!" not in layouts.mouse() and not pad.isVisible())
    yield from line("R", ways.width() - 12)
    check("the right button has none, a click there opens it", pad.isVisible() and rec.origin == "R" and layouts.mouse()["R"] == "ring")
    click(no); yield 40

    # every program keeps its own
    names, fusion = s.findChild(QtWidgets.QWidget, "programNames"), layouts.mouse()
    layouts.choose("blender"); layouts.change("X1", "zoom"); yield 60
    layouts.choose("own"); mine = layouts.mouse(); layouts.change("X2", "roll"); yield 60
    check("one's own begins with what one has", mine["X1"] == "zoom" and layouts.current().base == "blender" and layouts.current().id == "own", mine)
    layouts.choose("fusion"); layouts.change("X4!", "Std_Redo"); yield 60
    check("a change here leaves the others alone", layouts.mouse() == {**fusion, "X4!": "Std_Redo"} and names.mine("fusion") and names.mine("blender") and not names.mine("solidworks") and not names.mine("own"), layouts.mouse())
    layouts.choose("own"); check("one's own is untouched", layouts.mouse() == {**mine, "X2": "roll"}, layouts.mouse())
    layouts.choose("blender"); check("Blender as well", layouts.mouse().get("X1") == "zoom" and "X2" not in layouts.mouse(), layouts.mouse())
    layouts.begin_again(); check("and it goes back alone", not layouts.changed() and layouts.changed("fusion"))
    layouts.choose("fusion"); yield 100

    for way in [w for w, x in layouts.mouse().items() if x == "orbit"]:
        layouts.remove(way)
    yield 100
    how = next(q for q in s.findChildren(QtWidgets.QLabel) if q.isVisible() and "hiçbir tuş görünümü döndürmüyor" in q.text())
    check("without any way to turn the view it says how it can be done", how is not None)
    was = layouts.mouse()
    click(find("gestureReset")); yield 100
    check("back to the program", layouts.current().id == "fusion" and layouts.mouse() == {"R": "ring", "M": "pan", "Shift+M": "orbit", "L": "box"} and not find("gestureReset").isVisible(), layouts.mouse())
    click(shell.toast.action); yield 100
    check("that can be taken back, too", layouts.mouse() == was and find("gestureReset").isVisible(), layouts.mouse())
    click(find("gestureReset")); yield 100

    # a long list, and a file of somebody else
    for i, k in enumerate("ABCDEFGHJK"):
        layouts.change(f"[{k}]+M", "orbit")
    yield 100
    check("a long list has room", ways.height() == len(ways.lines) * ways.ROW and len(ways.lines) > 14)
    seen = lambda way: s.rect().contains(ways.mapTo(s, pt(20, ways.ROW * ways.ways.index(way) + 15))) and not ways.visibleRegion().intersected(QtCore.QRect(0, ways.ROW * ways.ways.index(way), 50, ways.ROW)).isEmpty()      # noqa: E731
    click(find("gestureAdd")); yield 40
    T.mouseClick(pad, Qt.MouseButton.ExtraButton9, NO, pt(60, 60)); yield 40
    click(rec.rows, 60, 20); yield 200
    check("the new line comes into sight", seen("X9!") and ways.ways[ways.on] == "X9!", ways.ways)
    ways.setFixedWidth(150); yield 60
    n = ways.ways.index("[A]+M"); move(ways, 60, ways.ROW * n + 12)
    check("a shortened line says all of it under the pointer", ways.toolTip() == f"{ways.lines[n][2]}: {mice.label('orbit')[0]}", ways.toolTip())
    ways.setFixedWidth(420); yield 60
    move(ways, 60, ways.ROW * n + 14)
    check("a whole one says nothing", ways.toolTip() == "", ways.toolTip())
    s.shut(); yield 60
    core.set_pref("OwnBase", "fusion"); layouts.choose("own")
    core.set_pref("OwnMouse", '{"M": "orbit", "X1!": "Std_Undo", "Q!": "Std_Undo", "R!": "Std_Quit", "X2!": "__import__", "Shift+M": 7, "L": "pan", "W": "roll"}')
    check("from a file only what we know counts", layouts.mouse() == {"R": "ring", "M": "orbit", "X1!": "Std_Undo", "L": "pan"}, layouts.mouse())
    for text in ("[1, 2]", "{", "7", '{"M": '):
        core.set_pref("OwnMouse", text)
        check(f"{text} does no harm", layouts.mouse() == {"R": "ring", "M": "pan", "Shift+M": "orbit", "L": "box"}, layouts.mouse())
    layouts.choose("fusion"); core.params("Mod/Eksen/Mice").SetString("fusion", '{"X1": "sudo", "[F13]": "orbit"}')
    check("nor does it in a program", layouts.mouse() == layouts.plain(layouts.current()) and not layouts.changed(), layouts.mouse())
    layouts.forget()
    # what was set before each program had its own
    core.set_pref("LeftDrag", "pan"); layouts.start(); yield 60
    check("an older setting of the left button still counts", layouts.mouse()["L"] == "pan" and not core.pref("LeftDrag", "") and layouts.changed(), layouts.mouse())
    layouts.forget()

    # what KDE keeps for itself
    was = dict(os.environ)
    folder = os.path.join(os.environ["OUTDIR"] if "OUTDIR" in os.environ else App.getUserAppDataDir(), "kde"); os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, "kcminputrc"), "w", encoding="utf-8") as f:
        f.write("[ButtonRebinds][Mouse]\nExtraButton2=Key,Alt+F2\nExtraButton1=\n\n[Mouse]\nExtraButton1=x\n")
    os.environ["XDG_CONFIG_HOME"] = folder
    check("a button that KDE has given away", layouts.taken() == (["X2"] if sys.platform.startswith("linux") else []), layouts.taken())
    os.environ.clear(); os.environ.update(was)


test(job)
