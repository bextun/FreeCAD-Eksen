"""A plane to draw on: from a face, halfway between two, through three corners; and a sketch on it."""
from kit import *


def job():
    from freecad.eksen import flows, objects
    from freecad.eksen.camera import camera
    from freecad.eksen.shell import shell
    import sample_part
    d, b, r = sample_part.build(); yield 300
    camera.home(0); yield 200
    F = b.Shape.Faces
    level = lambda z: max((i for i, f in enumerate(F) if f.Surface.TypeId == "Part::GeomPlane" and abs(f.normalAt(0, 0).z - z) < .01), key=lambda i: F[i].Area) + 1
    top, bottom, round_ = level(1), level(-1), next(i for i, f in enumerate(F) if f.Surface.TypeId == "Part::GeomCylinder") + 1
    face = lambda n: Gui.Selection.addSelection(d.Name, b.Name, f"{b.Tip.Name}.{n}")
    n = {o.Name for o in d.Objects}
    made = lambda: next(o for o in d.Objects if o.Name not in n)

    # a face is selected already
    face(f"Face{top}"); flows.run("PartDesign_Plane"); yield 700
    p, card, box = shell.card.panel, shell.card, shell.stage.findChild(QtWidgets.QWidget, "valueField")
    check("our own short card", type(p).__name__ == "Plane" and card.title.text() == "Düzlem", card.title.text())
    check("it says what it lies on", p.chip.text() == "Yuva · yüz", p.chip.text())
    check("it does not wait for clicks", not p.waiting and not any(x.isChecked() for x, _ in p.lines))
    check("the value box stands by the model", box is not None and box.isVisible())
    grab("yuzden")
    T.keyClicks(box, "40"); yield 300
    near("a number moves it", p.o.Placement.Base.z, F[top - 1].BoundBox.ZMax + 40)
    p.links["attachmentOffsetRoll"].put(15); yield 300
    near("and an angle tilts it", p.o.AttachmentOffset.Rotation.toEuler()[2], 15)
    p.links["attachmentOffsetRoll"].formula("10 + 20"); yield 200
    near("sums work for angles", p.o.AttachmentOffset.Rotation.toEuler()[2], 30)
    p.links["attachmentOffsetRoll"].put(0); yield 200
    face(f"Face{round_}"); yield 300
    check("a click in the model changes nothing by accident", p.o.MapMode == "FlatFace" and len(p.refs()) == 1, p.o.MapMode, p.refs())
    grab("uzakta")
    card.accept(); yield 500
    o = made()
    check("OK closes the card", card.dialog is None and shell.toast.isVisible())
    check("it has a Turkish name", objects.label(o) == "Düzlem", objects.label(o))
    from freecad.eksen import timeline
    items, at = timeline.steps()
    check("the time line shows it as done", items[at] is o, [x.Name for x in items], at)
    grab("sonra")
    from freecad.eksen import state
    check("no endless number in the status line", len(state.describe()) < 40, state.describe())
    shell.toast.action.click(); yield 900
    s = [x for x in d.Objects if x.TypeId == "Sketcher::SketchObject"][-1]
    grab("eskiz"); check("the sketch lies on it", state_of(s) == (o.Name, 40 + F[top - 1].BoundBox.ZMax), state_of(s))
    card.accept(); yield 500

    # nothing is selected
    n |= {o.Name for o in d.Objects}
    Gui.Selection.clearSelection(); flows.run("PartDesign_Plane"); yield 700
    p = card.panel
    check("it asks for a face", p.waiting and shell.prompt.isVisible() and p.chip.text() == "Yüz seç", p.chip.text())
    grab("bos")
    card.accept(); yield 300
    check("OK without a choice says what is missing", card.dialog is not None and shell.toast.isVisible() and QtWidgets.QApplication.activeModalWidget() is None)
    face(f"Face{round_}"); yield 500
    check("a round face is refused, it goes on asking", p.waiting and not p.refs() and shell.toast.isVisible(), p.refs(), p.o.MapMode)
    face(f"Face{top}"); yield 400
    check("a flat one is taken", p.o.MapMode == "FlatFace" and not p.waiting and not shell.prompt.isVisible(), p.o.MapMode)
    click(p.chip); yield 200
    check("a click on the chip asks again", p.waiting and not p.refs())
    p.way.set_value(2); p.way.changed.emit(2); yield 200
    face(f"Face{top}"); yield 300
    check("one of two", p.chip.text() == "1 / 2" and p.waiting, p.chip.text())
    face(f"Face{bottom}"); yield 400
    lo, hi = F[bottom - 1].BoundBox.ZMax, F[top - 1].BoundBox.ZMax
    check("halfway between two faces", p.o.MapMode == "MidPlane" and not p.waiting and abs(p.o.Placement.Base.z - (lo + hi) / 2) < .01, p.o.MapMode, p.o.Placement.Base, lo, hi)
    grab("ortadan")
    p.way.set_value(3); p.way.changed.emit(3); yield 200
    V = b.Shape.Vertexes
    a = 0
    c = max(range(len(V)), key=lambda i: V[i].Point.distanceToPoint(V[a].Point))
    e = max(range(len(V)), key=lambda i: V[i].Point.distanceToLine(V[a].Point, V[c].Point - V[a].Point))
    for i in (a, c, e):
        face(f"Vertex{i + 1}"); yield 250
    check("through three corners", p.o.MapMode == "ThreePointsPlane" and p.chip.text() == "3 köşe" and not p.waiting, p.o.MapMode, p.chip.text())
    grab("koseden")
    card.reject(); yield 500
    check("Cancel leaves nothing", not [o.Name for o in d.Objects if o.Name not in n] and card.dialog is None)

    # once more
    flows.edit(o); yield 700
    p = card.panel
    near("opened again it knows its distance", p.link().get(), 40)
    card.reject(); yield 400
    check("and stays as it was", abs(o.AttachmentOffset.Base.z - 40) < 1e-6)


def state_of(s):
    return s.AttachmentSupport[0][0].Name if s.AttachmentSupport else None, round(s.Placement.Base.z, 6)


test(job)
