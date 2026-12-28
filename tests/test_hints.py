"""No button is silent, and nothing that was deleted is ever painted."""
from kit import *


def job():
    from freecad.eksen import flows, state
    from freecad.eksen.camera import camera
    from freecad.eksen.shell import shell
    import sample_part
    watch_modal()
    d, b, r = sample_part.build(); yield 250
    camera.home(0); yield 100

    def said(id, part):
        shell.toast.hide(); flows.run(id)
        return shell.toast.isVisible() and part in shell.toast.label.text()

    shell.ribbon.pick("surface"); yield 700
    for id, part in (("Part_Cut", "iki gövde"), ("Part_SliceApart", "iki gövde"), ("Surface_ExtendFace", "yüze"), ("Part_RuledSurface", "iki kenar"), ("Part_MakeFace", "eskize")):
        check(f"{id} says what to click", said(id, part), shell.toast.label.text()); yield 60
    check("no window asked anything", "MODAL" not in open(C + "/log.txt").read())
    shell.ribbon.pick("solid"); yield 500
    Gui.Selection.clearSelection(); flows.run("PartDesign_Clone"); yield 700
    check("the only body is taken by itself", any(o.TypeId == "PartDesign::FeatureBase" for o in d.Objects), [o.TypeId for o in d.Objects][-3:])
    while d.UndoCount and any(o.TypeId == "PartDesign::FeatureBase" for o in d.Objects):
        d.undo(); yield 60

    # a face picked through the body, not through its last step
    top = max((i for i, f in enumerate(b.Shape.Faces) if f.Surface.TypeId == "Part::GeomPlane"), key=lambda i: b.Shape.Faces[i].Area)
    Gui.Selection.clearSelection(); Gui.Selection.addSelection(d.Name, b.Name, f"Face{top + 1}")
    check("face belongs to the last step", state.Picked().faces[0][0] is b.Tip)
    n = len(d.Objects); flows.run("PartDesign_Hole"); yield 900
    check("hole opens", shell.card.dialog is not None and shell.card.title.text() == "Delik")
    shell.card.reject(); yield 300
    check("and leaves nothing behind", len(d.Objects) == n and b.isValid(), len(d.Objects), n)

    # deleting and painting in the same moment
    d.openTransaction("x"); x = d.addObject("Part::Box", "Kutu"); d.recompute(); yield 200
    check("box is in the tree", any(n.obj is x for n in shell.tree.rows.rows))
    d.abortTransaction()        # what Cancel does; only this really destroys the object, undo would keep it
    shell.tree.rows.viewport().repaint(); shell.timeline.strip.repaint()
    check("painted without the deleted one", not errors(), errors()[:3]); yield 200
    check("painting still works", "QPainter" not in report(), report()[-400:])

    s = next(o for o in d.Objects if state.is_sketch(o)); s.ViewObject.doubleClicked(); yield 700
    flows.run("Sketcher_ToggleConstruction"); yield 300
    mark = lambda id: next(t.on for t in shell.ribbon.page.tools() if t.cmd.id == id)
    check("construction mode is shown", mark("Sketcher_ToggleConstruction") and shell.toast.isVisible() and "yardımcı" in shell.toast.label.text(), shell.toast.label.text())
    grab("mod")
    flows.run("Sketcher_ToggleConstruction"); yield 300
    check("and goes off again", not mark("Sketcher_ToggleConstruction") and "normal" in shell.toast.label.text(), shell.toast.label.text())


test(job)
