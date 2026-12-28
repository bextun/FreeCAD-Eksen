"""Inches: what is shown, what is typed, and that the model inside stays exact."""
from kit import *


def job():
    from freecad.eksen import measures, state
    from freecad.eksen.camera import camera
    from freecad.eksen.shell import shell
    from freecad.eksen.widgets import read_number
    import sample_part
    d, b, r = sample_part.build(); yield 300
    camera.home(0)
    measures.choose(3); yield 100
    near("a plain number is one in inches", read_number("1"), 25.4)
    near("maths as well", read_number("1/2 + 1/4"), 19.05)
    near("other units keep their meaning", read_number("10 mm"), 10)
    near("angles have no inches", read_number("30", "°"), 30)
    check("lengths", measures.length(25.4) == "1 in" and measures.length(3.175) == "0,125 in" or measures.length(3.175) == "0.125 in", measures.length(3.175))
    check("areas", measures.area(645.16) == "1 in²", measures.area(645.16))
    f = b.Shape.Faces[0]
    Gui.Selection.clearSelection(); Gui.Selection.addSelection(d.Name, b.Name, "Edge1"); yield 60
    check("the selection is told in inches", " in" in state.describe() and "mm" not in state.describe(), state.describe())
    Gui.Selection.clearSelection()
    before = b.Shape.Volume
    shell.flows.edit(r["kulak"]); yield 700
    v = shell.value.field
    near("the box holds the same measure", v.value(), r["kulak"].Length.Value)
    check("and shows it in inches", v.sign == "in" and abs(float(v.text().replace(",", ".")) - r["kulak"].Length.Value / 25.4) < 1e-3, v.text())
    grab("inc")
    v.setFocus(); v.selectAll(); T.keyClicks(v, "1"); yield 400
    near("1 is one inch", r["kulak"].Length.Value, 25.4)
    T.keyClick(v, Qt.Key.Key_Up); yield 300
    near("an arrow key adds a round step", r["kulak"].Length.Value, 25.4 * 1.05)
    shell.card.reject(); yield 400
    near("cancel brings the part back", b.Shape.Volume, before, 1)
    # a new step begins with a round number
    Gui.Selection.clearSelection(); Gui.Selection.addSelection(d.Name, b.Name, "Edge3"); yield 60
    from freecad.eksen import commands
    commands.trigger("PartDesign_Fillet"); yield 700
    v = shell.value.field or shell.card.panel.link().fields[0]
    n = v.value() / 25.4
    check("a new step begins with a round number", abs(n * 1000 - round(n * 1000)) < 1e-6 and n > 0, v.text())
    shell.card.reject(); yield 300
    measures.choose(0); yield 60
    check("back to millimetres", measures.length(25.4) in ("25,4 mm", "25.4 mm"))


test(job)
