"""Takes the pictures of the README and the web page, twice as sharp as the screen. Started by tools/pictures.sh inside FreeCAD, on a hidden screen.
With Eksen: the pictures of the program. WHAT=before: plain FreeCAD with the same part at the same step, for the comparison."""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(os.environ["EKSEN_SCRIPT"])))
sys.path.insert(0, os.path.join(ROOT, "tests"))
from kit import *

WHAT = os.environ.get("WHAT", "")
V = App.Vector


def before():
    """FreeCAD as it comes, with its own look, about to give the last sketch its height."""
    import sample_part
    with open(os.path.join(ROOT, "Eksen", "freecad", "eksen", "data", "en.json"), encoding="utf-8") as f:
        texts = json.load(f)["texts"]
    mw = Gui.getMainWindow()
    mw.showMaximized()
    d, b, r = sample_part.build("Bearing bracket", finished=False, tr=lambda t: texts.get(t, t)); yield 300
    Gui.activateWorkbench("PartDesignWorkbench"); yield 900
    v = Gui.activeDocument().activeView()
    v.viewIsometric(); v.fitAll(); yield 600
    Gui.Selection.clearSelection(); Gui.Selection.addSelection(d.Name, r["e5"].Name); Gui.runCommand("PartDesign_Pad"); yield 1200
    f = mw.findChild(QtWidgets.QWidget, "lengthEdit").findChild(QtWidgets.QLineEdit)
    f.setFocus(); f.selectAll(); T.keyClicks(f, "24"); yield 600
    v.viewIsometric(); v.fitAll(); yield 700
    grab("before")


def ours():
    from freecad.eksen import commands, core, flows, layouts, printing, sample, settings, state, welcome
    from freecad.eksen.camera import camera
    from freecad.eksen.shell import shell
    layouts.choose("fusion")
    v = lambda: shell.hands.gl        # noqa: E731

    def frame(d, room=0.0):
        camera.home(0)
        b = App.BoundBox(d.getObject("Ayak").Shape.BoundBox); b.enlarge(b.DiagonalLength * room / 2)
        camera.fit(b)

    # ---- one step of the part, with its card and the number beside the model
    d, b, r = sample.build(finished=False, tr=core.tr); yield 300
    frame(d); yield 300
    Gui.Selection.addSelection(d.Name, r["e5"].Name)
    flows.run("y.extrude"); yield 900
    f = shell.value.field; f.setFocus(); f.selectAll(); T.keyClicks(f, "24"); yield 700
    grab("extrude")
    shell.card.accept(); yield 700

    # ---- the ring on an edge
    base = b.Tip
    edge = next(f"Edge{i}" for i, e in enumerate(base.Shape.Edges, 1) if type(e.Curve).__name__ == "Circle" and abs(e.Curve.Radius - 17) < .01 and abs(e.BoundBox.ZMin - 36) < .01)
    Gui.Selection.clearSelection(); Gui.Selection.addSelection(d.Name, b.Name, f"{base.Name}.{edge}"); yield 150
    x, y = pixel(V(17, 0, 36))
    move(v(), x, y); yield 60
    T.mousePress(v(), RB, NO, pt(x, y)); yield 300
    grab("ring")
    T.mouseRelease(v(), RB, NO, pt(x, y)); yield 200
    grab("ring-list")
    shell.ring.close(); yield 150

    # ---- a fillet with its card
    flows.run("PartDesign_Fillet"); yield 900
    f = shell.value.field; f.setFocus(); f.selectAll(); T.keyClicks(f, "3"); yield 600
    grab("fillet")
    shell.card.reject(); yield 400
    Gui.Selection.clearSelection(); yield 100

    # ---- the search beside the pointer
    shell.palette.open(pt(v().width() * .5, 120)); yield 150
    f = shell.palette.line.findChild(QtWidgets.QLineEdit) or shell.palette.line
    f.setFocus(); T.keyClicks(f, "fil"); yield 400
    grab("search")
    shell.palette.close(); yield 150

    # ---- 3D printing
    printing.choose_bed("Bambu Lab A1"); yield 100
    shell.ribbon.pick("print"); yield 300
    commands.trigger("y.printcheck"); yield 100
    card = shell.sheets["printcheck"]
    for _ in range(80):
        yield 100
        if card.lines["Wall"].sign != "busy":
            break
    frame(d, .25); yield 500
    grab("print")
    click(card.lines["Support"].button); yield 900
    grab("print-below")
    commands.trigger("y.printcheck"); yield 200
    printing.show_bed(False)
    shell.ribbon.pick("solid"); yield 200

    # ---- the whole part, and cut open
    frame(d); yield 400
    grab("model")
    flows.run("y.section"); yield 900
    grab("section")
    flows.run("y.section"); yield 400
    if shell.card.dialog is not None:
        shell.card.reject(); yield 300

    # ---- settings and welcome
    settings.Settings(shell.box).open("mouse"); yield 200
    layouts.choose("solidworks"); yield 400
    grab("mouse")
    settings.close(); layouts.choose("fusion"); yield 100
    welcome.show(); yield 200
    w = welcome._open[0]; w.go(1); yield 300
    grab("welcome")
    w.go(2); yield 300
    grab("purposes")
    w.shut(); yield 200

    # ---- a sketch, then a drawing
    flows.edit(r["e2"]); yield 1500
    shell.toast.hide(); yield 50
    grab("sketch")
    shell.card.accept(); yield 500
    shell.ribbon.pick("drawing"); yield 300
    flows.run("TechDraw_ProjectionGroup"); yield 2800
    shell.toast.hide(); yield 50
    grab("drawing")


steps(before) if WHAT == "before" else test(ours)
