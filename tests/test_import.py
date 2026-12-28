"""An imported solid can be worked on like one of our own."""
from kit import *


def job():
    from freecad.eksen import flows, sheets, state
    from freecad.eksen.shell import shell
    import Import
    import sample_part
    d, b, r = sample_part.build(); yield 200
    vol, f = b.Shape.Volume, C + "/Flans.step"
    Import.export([b], f)
    asked = []
    QtCore.QTimer.singleShot(4000, lambda: (w := QtWidgets.QApplication.activeModalWidget()) and (asked.append(w.windowTitle()), w.accept()))
    sheets.open_file(f); yield 500
    d = App.ActiveDocument
    check("no questions while importing", not asked, asked)
    check("design is named after the file", d.Label == "Flans", d.Label)
    o = next(x for x in d.Objects if flows.loose_solid(x))
    n = len(d.Objects)

    def takes_fillet(e):
        try:
            x = o.Shape.makeFillet(1, [e])
            return x.isValid() and abs(x.Volume - o.Shape.Volume) > 1
        except Exception:
            return False
    edge = next(i + 1 for i, e in enumerate(o.Shape.Edges) if e.Length > 8 and takes_fillet(e))
    vol = o.Shape.Volume
    Gui.Selection.addSelection(d.Name, o.Name, f"Edge{edge}"); flows.run("PartDesign_Fillet"); yield 700
    check("fillet opens", shell.card.dialog is not None and shell.card.title.text() == "Yuvarla", shell.card.title.text())
    old = shell.hands.viewer
    seen = []
    QtWidgets.QApplication.instance().focusChanged.connect(lambda a, b: seen.append(None if b is old else f"{type(a).__name__} -> {type(b).__name__} {b.objectName() if b else str()}"))
    shell.card.reject(); yield 400
    check("the keyboard goes straight to the model", seen and not any(seen) and QtWidgets.QApplication.focusWidget() is old, seen)
    check("the design stays in front", App.ActiveDocument is d, App.ActiveDocument.Label)
    check("Cancel takes the body away again", len(d.Objects) == n and o.Visibility and not state.bodies(), [x.Label for x in d.Objects], n, o.Visibility, state.bodies(), App.ActiveDocument.Label, f"Edge{edge}", d.UndoNames)
    Gui.Selection.clearSelection(); Gui.Selection.addSelection(d.Name, o.Name, f"Edge{edge}"); flows.run("PartDesign_Fillet"); yield 700
    base = state.open_object().Base if state.open_object() is not None else None
    seen.clear()
    shell.card.accept(); yield 400
    check("after Done as well", seen and not any(seen) and QtWidgets.QApplication.focusWidget() is old and App.ActiveDocument is d, seen, App.ActiveDocument.Label)
    b = state.bodies()[0]
    check("card is closed", shell.card.dialog is None)
    check("fillet is made", b.Tip.TypeId == "PartDesign::Fillet" and b.Tip.isValid() and b.Shape.isValid() and abs(b.Shape.Volume - vol) > 1, b.Tip.TypeId, b.Tip.State, App.ActiveDocument.Label, b.Shape.Volume, vol, base, [(round(e.Length, 3), str(e.Curve)) for e in (o.Shape.Edges[edge - 1],)])
    check("body has the name of the solid", b.Label == "Ayak", b.Label)
    check("solid is shown once in the tree", sum("Ayak" in x.text for x in shell.tree.rows.rows) == 1, [x.text for x in shell.tree.rows.rows])
    grab("yuvarla")
    top = max((i for i, x in enumerate(b.Shape.Faces) if x.Surface.TypeId == "Part::GeomPlane" and x.normalAt(0, 0).z > .9), key=lambda i: b.Shape.Faces[i].Area)
    flows.start_sketch(b.Tip, f"Face{top + 1}"); yield 800
    check("sketch on a face", state.in_sketch() and state.open_object().AttachmentSupport[0][0] is b.Tip)
    shell.card.accept(); yield 500


test(job)
