"""FreeCAD 26.3 crashes on Cancel in the panels for planes, axes and points after an undo. Ours must not."""
from kit import *


def job():
    from freecad.eksen import flows
    from freecad.eksen.shell import shell
    import sample_part
    d, b, r = sample_part.build(); yield 200
    n = len(b.Group)
    for c, sub in (("PartDesign_Plane", "Yuva.Face1"), ("PartDesign_Line", "Yuva.Edge1"), ("PartDesign_Point", "Yuva.Vertex1"), ("PartDesign_CoordinateSystem", "Yuva.Face1")):
        flows.edit(d.getObject("Taban")); yield 350
        shell.card.accept(); yield 350
        flows.run("Std_Undo"); yield 200
        Gui.Selection.clearSelection(); Gui.Selection.addSelection(d.Name, b.Name, sub)
        flows.run(c); yield 450
        check(c + " opens", shell.card.dialog is not None)
        shell.card.reject(); yield 350
        check(c + " leaves nothing", len(b.Group) == n and shell.card.dialog is None and not d.HasPendingTransaction, len(b.Group), n)


test(job)
