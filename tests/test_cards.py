"""Every step command: its card opens, Cancel leaves the part as it was."""
from kit import *

CASES = (("PartDesign_Fillet", "Yuva.Edge1"), ("PartDesign_Chamfer", "Yuva.Edge1"), ("PartDesign_Thickness", "Yuva.Face1"), ("PartDesign_Draft", "Yuva.Face1"),
         ("PartDesign_Hole", "Yuva.Face1"), ("PartDesign_Mirrored", None), ("PartDesign_LinearPattern", None), ("PartDesign_PolarPattern", None),
         ("PartDesign_CompPrimitiveAdditive:0", None), ("PartDesign_CompPrimitiveAdditive:1", None), ("y.extrude", "Eskiz"), ("y.cut", "Eskiz"), ("y.revolve", "Eskiz"))


def job():
    from freecad.eksen import flows
    from freecad.eksen.shell import shell
    import sample_part
    d, b, r = sample_part.build(); yield 250
    n, vol = len(b.Group), b.Shape.Volume
    for c, sub in CASES:
        Gui.Selection.clearSelection()
        if sub == "Eskiz":
            Gui.Selection.addSelection(r["e1"])
        elif sub:
            Gui.Selection.addSelection(d.Name, b.Name, sub)
        elif not c.startswith("PartDesign_Comp"):
            Gui.Selection.addSelection(d.getObject("Taban"))
        flows.run(c); yield 450
        check(c + " opens", shell.card.dialog is not None and shell.card.isVisible())
        shell.card.reject(); yield 300
        check(c + " leaves nothing", len(b.Group) == n and shell.card.dialog is None, [o.Name for o in b.Group][n:])
        near(c + " same volume", b.Shape.Volume, vol, 1)


test(job)
