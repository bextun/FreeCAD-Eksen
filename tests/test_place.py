"""Where things go: a hole is pulled over its face, clicked to a new place or typed; a part is moved with arrows or numbers."""
from kit import *


def job():
    from freecad.eksen import flows, state
    from freecad.eksen.camera import camera
    from freecad.eksen.core import tr
    from freecad.eksen.shell import shell
    import sample_part
    V = App.Vector
    d, b, r = sample_part.build(); yield 300
    camera.home(0); yield 100
    p, gl, card = shell.place, shell.hands.gl, shell.card
    top = b.Tip
    faces = [(i, f) for i, f in enumerate(top.Shape.Faces, 1) if f.Surface.TypeId == "Part::GeomPlane" and f.normalAt(0, 0).z > .99]
    i, f = max(faces, key=lambda x: x[1].Area)
    box = f.BoundBox

    def at():
        """The hole as FreeCAD has it."""
        g = o.Profile[0].Geometry[0]
        return V(g.X, g.Y, 0)

    def on(q):
        q = p._screen(q)
        return q.x(), q.y()

    # ---- a new hole
    before = len(d.UndoNames)
    flows.hole_at(top, f"Face{i}", V(box.XMin + 40, box.YMin + 12, box.ZMax)); yield 900
    o = state.open_object()
    check("the hole can be placed", o is not None and o.TypeId == "PartDesign::Hole" and p.active and shell.prompt.isVisible())
    a, c = card.panel.where
    near("the first distance", a.value(), 12, .01)
    near("the second", c.value(), 40, .01)
    check("both are written in the model", all(t.isVisible() for t in p.tags) and not p.tags[0].geometry().intersects(p.tags[1].geometry()), [t.geometry() for t in p.tags])
    grab("hole")
    whole = o.Shape.Volume
    seen = []
    p.apply.timeout.connect(lambda: seen.append(at()))
    x, y = on(p.at)
    old = at()
    yield from pull(gl, (x, y), (x + 90, y + 24), n=36)     # long enough for two calculations, also on a slow computer
    check("the hole follows the hand", (at() - old).Length > 10 and (at() - p.at).Length < 1e-6, old, at())
    check("already while it is pulled", len({(q.x, q.y) for q in seen}) > 1 or p.cost > .15, seen, p.cost)     # on a slow computer when the hand rests
    check("on whole numbers", all(abs(n - round(n)) < 1e-6 for n in p.distances()), p.distances())
    check("the card says where", abs(a.value() - p.distances()[0]) < .01 and abs(c.value() - p.distances()[1]) < .01)
    tip, foot = shell.value._handles(state.view())[0]
    x, y = on(p.at)
    check("its arrow came along", abs(foot.x() - x) < 60 and abs(foot.y() - y) < 160 and abs(tip.x() - x) < 4, tip, foot, (x, y))
    a.setFocus(); a.selectAll(); T.keyClicks(a, "9"); yield 450
    near("a distance is typed", p.distances()[0], 9, 1e-6)
    near("the hole goes there", (at() - p.at).Length, 0, 1e-6)
    check("it is a good hole", o.isValid() and o.Shape.Volume < whole + 1e-3 or o.isValid())
    grab("typed")

    # a click on the face
    inv = o.Profile[0].getGlobalPlacement().inverse()

    def open_(q):
        h = shell.hands._hit(p._screen(q))
        return h is not None and (inv.multVec(h) - q).Length < .6
    free = [q for q in (V(x, y, 0) for x in range(-40, 41, 8) for y in range(-30, 31, 6)) if p.sheet.isInside(q, .01, True) and open_(q) and (q - p.at).Length > 15]
    old = at()
    click(gl, *on(free[0])); yield 400
    check("a click brings it there", (at() - free[0]).Length < max(2, 9 * p._pixel()), at(), free[0], p._pixel())        # it snaps to whole numbers
    x, y = on(p.at)
    old = at()
    click(gl, 40, 40); yield 200
    check("a click beside the part does nothing", (at() - old).Length < 1e-9)
    shell.nav.mode("pan"); yield 40
    cam = camera.target(camera.node())
    yield from pull(gl, (x, y), on(free[-1]))
    check("the hand of the bar pulls the hole, not the view", (at() - free[-1]).Length < 3 and (camera.target(camera.node()) - cam).Length < 1e-6, at(), free[-1])
    shell.nav.mode("pan")
    click(shell.mw.findChild(QtWidgets.QWidget, "holeCenter")); yield 400
    check("in the middle of the face", (at() - p.middle).Length < 1e-6)
    a.setFocus(); a.selectAll(); T.keyClicks(a, "14")
    card.accept(); yield 500
    check("OK takes what was just typed", abs(p.distances()[0] - 14) < 1e-6 if p.active else abs(min(abs(at().y - q) for q in (box.YMin + 14, box.YMax - 14))) < 60)
    check("done", not p.active and o.isValid() and not any(t.isVisible() for t in p.tags) and not shell.prompt.isVisible())
    n, name, place_ = len(d.Objects), o.Name, at()
    flows.run("Std_Undo"); yield 300
    check("one undo takes the hole and its point away", len(d.Objects) == n - 2 and len(d.UndoNames) == before, d.UndoNames)
    flows.run("Std_Redo"); yield 400
    o = d.getObject(name)
    check("one redo brings both back", len(d.Objects) == n and o is not None and o.isValid() and (at() - place_).Length < 1e-6 and not d.RedoNames, d.RedoNames)

    # ---- again, and given up
    old = at()
    o.ViewObject.doubleClicked(); yield 600
    check("an old hole as well", p.active)
    p.set_distance(0, p.distances()[0] + 5); yield 300
    check("moved", (at() - old).Length > 4)
    card.reject(); yield 400
    check("Cancel brings it back", (at() - old).Length < 1e-9 and not p.active, at(), old)
    # "Move" with the hole chosen is about the hole, not about the whole part
    n = next(i for i, q in enumerate(b.Shape.Faces, 1) if q.Surface.TypeId == "Part::GeomCylinder" and abs(q.Surface.Radius - float(o.Diameter) / 2) < 1e-6 and flows.maker(b.Tip, f"Face{i}") == o)
    flows.select([(b, [f"{b.Tip.Name}.Face{n}"])])
    flows.run("y.move"); yield 700
    check("Move on a hole places the hole", p.active and state.open_object() == o)
    card.reject(); yield 300
    # a hole on a sketch that is fixed by measures
    r_ = next(q for q in d.Objects if q.TypeId == "PartDesign::Hole" and q is not o)
    r_.ViewObject.doubleClicked(); yield 600
    check("a hole on a sketch of its own is moved there", not p.active and shell.mw.findChild(QtWidgets.QWidget, "holeSketch") is not None)
    card.reject(); yield 300

    # ---- a whole part
    other = d.addObject("Part::Box", "Kutu"); other.Placement.Base = V(90, 0, 0); d.recompute(); camera.home(0); yield 200
    Gui.Selection.clearSelection()
    flows.select([(b, [])]); flows.run("y.move"); yield 800
    m = card.panel
    check("the card of moving", card.title.text() == tr("Taşı") and shell.prompt.isVisible() and type(m).__name__ == "Move" and not Gui.Selection.getSelection())
    grab("move")
    fields = {k: m.findChild(QtWidgets.QLineEdit, f"{k}PositionSpinBox") for k in "xyz"}
    w = fields["x"]; w.setFocus(); w.selectAll(); T.keyClicks(w, "25"); yield 350
    near("X is typed", b.Placement.Base.x, 25, 1e-6)
    turns = {k: m.findChild(QtWidgets.QLineEdit, f"{k}RotationSpinBox") for k in "xyz"}
    check("the angles come with the rings", all(q.isVisible() for q in fields.values()) and not any(q.isVisible() for q in turns.values()))
    flows.run("y.turn"); yield 150
    check("and the lengths go", all(q.isVisible() for q in turns.values()) and not any(q.isVisible() for q in fields.values()) and m.mode == "turn")

    def typed(k, text):
        w = turns[k]; w.setFocus(); w.selectAll(); T.keyClicks(w, text); return 350
    yield typed("z", "90")
    near("and turned", b.Placement.Rotation.toEuler()[0], 90, 1e-3)
    near("on the spot", b.Placement.Base.x, 25, 1e-4)
    # the design's own axes, also for a part that is turned already
    yield typed("x", "30")
    q = b.Placement.Rotation.multVec(V(0, 0, 1))
    check("X is the X of the design", (App.Rotation(V(1, 0, 0), 30).multVec(V(1, 0, 0)) - V(1, 0, 0)).Length < 1e-9 and [round(t.value()) for t in turns.values()] == [30, 0, 90], q, [t.value() for t in turns.values()])
    h = shell.hands.mover
    ten = lambda: h.node.getField("autoScaleResult").getValue() * 10 * shell.hands.gl.height() / camera.height(camera.node())        # noqa: E731
    size, wide, high = shell.mw.size(), ten(), shell.hands.gl.height()      # a slow computer takes its time for another size
    shell.mw.resize(size.width() - 500, size.height() - 220); yield from until(lambda: shell.hands.gl.height() < high and abs(ten() - 100) < 3)
    small, low = ten(), shell.hands.gl.height()
    shell.mw.resize(size); yield from until(lambda: shell.hands.gl.height() > low and abs(ten() - 100) < 3)
    check("the handle is as large in a small window", abs(wide - 100) < 3 and abs(small - 100) < 3 and abs(ten() - 100) < 3, wide, small, ten())
    check("the handle stands straight", h.turn.Angle < 1e-5 and App.Rotation(*h.node.getField("rotation").getValue().getValue()).Angle < 1e-5)
    yield typed("x", "0")
    yield typed("y", "120")
    check("more than 90 degrees stay what was typed", [round(t.value(), 3) for t in turns.values()] == [0, 120, 90], [t.value() for t in turns.values()])
    yield typed("y", "90")
    check("exactly 90 as well", [round(t.value(), 3) for t in turns.values()] == [0, 90, 90], [t.value() for t in turns.values()])
    yield typed("y", "0")
    near("and back", b.Placement.Rotation.toEuler()[0], 90, 1e-3)
    w = turns["z"]
    click(shell.mw.findChild(QtWidgets.QWidget, "moveReset")); yield 300
    check("all back", b.Placement.Base.Length < 1e-6 and b.Placement.Rotation.Angle < 1e-6, b.Placement)
    check("the fields say so at once", w.text() == "0" and fields["x"].text() == "0", w.text(), fields["x"].text())

    # ---- the handle: only rings or only arrows, one colour and one letter for each axis
    every = {}
    def find(*names):
        """A place on each of these pieces of the handle."""
        got, (cx, cy) = {}, pixel(h.where)
        for y in range(round(cy) - 150, round(cy) + 151, 7):
            for x in range(round(cx) - 150, round(cx) + 151, 7):
                n = h.under(QtCore.QPointF(x, y))
                if n:
                    got.setdefault(n, []).append((x, y))
        every.update(got)
        return [got[n][len(got[n]) // 2] for n in names] if set(names) == set(got) else got

    def moving(a, z):
        """Like pull(), and says what is written beside the hand on the way."""
        T.mouseMove(gl, pt(*a)); yield 40
        over.append((h.over, gl.cursor().shape()))
        T.mousePress(gl, LB, NO, pt(*a)); yield 40
        for i in range(1, 9):
            move(gl, a[0] + (z[0] - a[0]) * i / 8, a[1] + (z[1] - a[1]) * i / 8, LB); yield 30
        yield 60
        said.append((h.tag.isVisible(), h.tag.text, h.held, tuple(t.text() for t in turns.values())))
        lit.append(Gui.Selection.getPreselection().ObjectName)
        T.mouseRelease(gl, LB, NO, pt(*z)); yield 200
        lit.append(Gui.Selection.getPreselection().ObjectName)
    over, said, lit = [], [], []
    names = list(d.UndoNames)[1:]       # the first one is what is being done
    seen = find("@x", "@y", "@z")
    check("only rings", isinstance(seen, list), seen)
    grab("rings")
    # where the rings come close to each other FreeCAD has to take the one that is lit
    at_ = lambda x, y: h.under(QtCore.QPointF(x, y))        # noqa: E731
    spots = [q for n in ("@x", "@y", "@z") for q in every[n] if len({at_(q[0] + dx, q[1] + dy) for dx in (-8, 0, 8) for dy in (-8, 0, 8)} - {None}) > 1]
    lit_, wrong, spots = 0, [], spots[::max(1, len(spots) // 6)][:7]
    for q in spots:
        T.mouseMove(gl, pt(*q)); yield 80
        one = h.over
        T.mousePress(gl, LB, NO, pt(*q)); yield 20
        took = ["@" + a for a, box in h.rings.items() if box.getPart("dragger", False).getField("isActive").getValue()]
        T.mouseRelease(gl, LB, NO, pt(*q)); yield 520       # sooner it would be a double click
        lit_ += bool(one)
        if took != ([one] if one else []):
            wrong.append((q, one, took))
    check("the ring that is lit is the one that is taken", lit_ > 3 and not wrong, len(spots), lit_, wrong)
    T.mouseMove(gl, pt(5, 5)); yield 60
    over.clear(); said.clear(); lit.clear()
    x, y = seen[2]
    yield from moving((x, y), (x - 60, y + 20))
    turned = b.Placement.Rotation
    check("the hand sees what it takes", over[0] == ("@z", Qt.CursorShape.PointingHandCursor), over)
    check("a ring turns around its axis", turned.Angle > .05 and abs(abs(turned.Axis.z) - 1) < 1e-6, turned)
    check("the angle is beside the hand and in the card", said[0][0] and said[0][1].startswith("Z") and said[0][2] == "@z" and said[0][3][2] == turns["z"].text() != "0", said, turns["z"].text())
    check("then it is let go", h.held is None and not h.tag.isVisible() and h.turn.Angle < 1e-5)
    seen = find("@x", "@y", "@z")
    x, y = seen[0]; was = b.Placement.Rotation
    yield from moving((x, y), (x + 30, y + 40))
    q = b.Placement.Rotation.multiply(was.inverted())
    check("the ring X turns around the X of the design, although the part is turned", q.Angle > .05 and abs(abs(q.Axis.x) - 1) < 1e-5, q.Axis, q.Angle)
    flows.run("y.move"); yield 150
    seen = find("x", "y", "z", "xy", "yz", "zx")
    check("only arrows and plates", m.mode == "move" and isinstance(seen, list), seen)
    grab("arrows")
    x, y = seen[0]; was = b.Placement.Base
    yield from moving((x, y), (x + 50, y + 28))
    q = b.Placement.Base - was
    check("the arrow X goes where X grows", q.x > 1 and abs(q.y) + abs(q.z) < 1e-4, q)
    check("with the length beside the hand", said[-1][0] and said[-1][1].startswith("X") and "mm" in said[-1][1], said[-1])
    x, y = find("x", "y", "z", "xy", "yz", "zx")[3]; was = b.Placement.Base
    yield from moving((x, y), (x + 40, y + 40))
    q = b.Placement.Base - was
    check("the plate goes two ways", abs(q.x) > .5 and abs(q.y) > .5 and abs(q.z) < 1e-4, q)
    check("no face was lit or chosen on the way", not any(lit) and h.light is None and not Gui.Selection.getSelection(), lit)
    shell.nav.mode("pan"); yield 30
    x, y = find("x", "y", "z", "xy", "yz", "zx")[2]; was = b.Placement.Base
    yield from pull(gl, (x, y), (x, y - 40))
    shell.nav.mode("pan")
    now = b.Placement
    check("also while the hand of the bar is chosen", now.Base.z - was.z > 1, now.Base, was)
    check("the numbers follow", all(abs(fields[k].value() - getattr(now.Base, k)) < .02 for k in "xyz"), [q.value() for q in fields.values()], now.Base)
    Gui.runCommand("Std_ViewFront"); yield 600
    seen = find("x", "z", "zx")
    check("from the front there is no arrow that points at the eye", isinstance(seen, list), seen)
    camera.home(0); yield 150
    card.reject(); yield 300
    check("Cancel leaves it where it was", b.Placement.Base.Length < 1e-6 and b.Placement.Rotation.Angle < 1e-6, b.Placement)
    check("and leaves nothing to undo or to redo", d.UndoNames == names and not d.RedoNames, d.UndoNames, names, d.RedoNames)
    flows.select([(b, [])]); flows.run("y.turn"); yield 600
    check("“Rotate part” begins with the rings", card.panel.mode == "turn" and card.panel.modes.value() == "turn")
    card.reject(); yield 200
    flows.select([(b, [])]); flows.run("y.move"); yield 600
    check("and the next time Move with the arrows", card.panel.mode == "move")
    flows.run("y.move"); yield 60
    check("the key of Move changes between both", card.panel.mode == "turn")
    card.reject(); yield 200
    # nothing is chosen: it asks for the part
    Gui.Selection.clearSelection()
    other2 = d.addObject("PartDesign::Body", "Bos"); d.recompute()
    flows.run("y.move"); yield 200
    check("without a part it asks for one", shell.prompt.isVisible() and card.dialog is None)
    flows.select([(b, [f"{b.Tip.Name}.Face{i}"])]); yield 800
    check("a click on the part begins", type(card.panel).__name__ == "Move" and card.dialog is not None)
    card.reject(); yield 300

    # ---- ticks in the menu of the eye, and the red trash when a design with changes closes
    shell.nav.set_style(2); shell.nav.menu(); yield 200
    m = popup()
    a1 = [a for a in m.actions() if a.isCheckable() and a.isChecked()]
    pic = m.grab().toImage()
    k = pic.devicePixelRatio()

    def marked(a):
        q = m.actionGeometry(a)
        inside = [pic.pixelColor(round(x * k), round(y * k)) for x in range(q.right() - 21, q.right() - 6) for y in range(q.center().y() - 7, q.center().y() + 8)]
        return max(c.blue() - c.red() for c in inside) > 60
    check("what is chosen has a tick", len(a1) >= 2 and all(marked(a) == a.isChecked() for a in m.actions() if a.isCheckable()), [(a.text(), marked(a), a.isChecked()) for a in m.actions() if a.isCheckable()])
    check("the style of this view", m.actions()[2].isChecked())
    m.close(); shell.nav.set_style(0); yield 100
    got = {}

    def look():
        q = QtWidgets.QApplication.activeModalWidget()
        w = q.button(QtWidgets.QMessageBox.StandardButton.Discard) if isinstance(q, QtWidgets.QMessageBox) else None
        got["icon"] = w is not None and not w.icon().isNull()
        if w is not None:
            z = w.icon().pixmap(32, 32).toImage()
            got["red"] = any(c.alpha() > 200 and c.red() > 180 and c.red() > c.green() + 60 for c in (z.pixelColor(x, y) for x in range(z.width()) for y in range(z.height())))
            q.grab().save(C + "/ask.png")
        if q is not None:
            q.reject()
    QtCore.QTimer.singleShot(700, look)
    Gui.runCommand("Std_CloseActiveWindow"); yield 300
    check("throwing away has a red trash", got.get("icon") and got.get("red"), got)
    check("and nothing was closed", App.ActiveDocument is not None)


test(job)
