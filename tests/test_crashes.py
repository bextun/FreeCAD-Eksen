"""Short ways that once made FreeCAD fall over, found by tests/monkey.py. Getting to the end is the test."""
from kit import *


def job():
    from freecad.eksen import flows, sample, state
    from freecad.eksen.core import tr
    from freecad.eksen.shell import shell
    d, b, r = sample.build(tr=tr); yield 300
    pad = [o for o in d.Objects if o.TypeId == "PartDesign::Pad"][-1]

    # an assembly that is undone while it is open; then another step is opened and closed
    n = len(d.Objects)
    flows.run("Assembly_CreateAssembly"); yield 700
    check("the assembly is open", state.is_a(state.open_object(), "Assembly::AssemblyObject"))
    while len(d.Objects) > n and d.UndoCount:
        flows.run("Std_Undo"); yield 150
    flows.edit(pad); yield 350
    shell.card.reject(); yield 250
    check("undone assembly, then another step", state.open_object() is None)

    # an assembly that FreeCAD itself closed (Esc in the view), then undone, then another step
    flows.run("Assembly_CreateAssembly"); yield 700
    tab = shell.ribbon.row.current
    Gui.ActiveDocument.resetEdit(); yield 250
    check("closed by FreeCAD: stays closed, same tab", state.open_object() is None and shell.ribbon.row.current == tab, state.open_object(), shell.ribbon.row.current, tab)
    while len(d.Objects) > n and d.UndoCount:
        flows.run("Std_Undo"); yield 150
    flows.edit(pad); yield 350
    shell.card.reject(); yield 250
    check("Esc, undo, then another step", state.open_object() is None)

    # an assembly that was left for a step of a part does not come back after it
    flows.run("Assembly_CreateAssembly"); yield 700
    flows.edit(pad); yield 350
    check("the step is open", state.open_object() is pad)
    shell.card.reject(); yield 250
    check("the assembly stays closed", state.open_object() is None and shell.card.dialog is None, state.open_object())
    flows.run("TechDraw_ProjectionGroup"); yield 700
    check("drawings find their settings", "debug" in App.ParamGet("User parameter:BaseApp/Preferences/Mod/TechDraw").GetGroups())
    check("three views of a part beside an assembly", any(o.TypeId == "TechDraw::DrawProjGroup" for o in d.Objects))

    # an assembly that is open behind a drawing, undone, then a step
    n, a = len(d.Objects), next(o for o in d.Objects if state.is_a(o, "Assembly::AssemblyObject"))
    a.ViewObject.doubleClicked(); yield 400
    flows.run("TechDraw_PageDefault"); yield 600
    flows.edit(pad); yield 350
    check("a step opens from behind a drawing", state.open_object() is pad, state.open_object())
    shell.card.reject(); yield 250
    check("and nothing comes back", state.open_object() is None, state.open_object())

    # an undo while a step is open gives that step up, and nothing else
    count = len(d.Objects)
    for c in ("Part_Thickness", "Part_Loft", "PartDesign_Fillet", "PartDesign_LinearPattern"):
        flows.run(c); yield 450
        here = shell.card.dialog is not None
        flows.run("Std_Undo"); yield 250
        check(f"undo while {c} is open", here and shell.card.dialog is None and not Gui.Control.activeDialog() and len(d.Objects) == count, here, shell.card.dialog, [o.Name for o in d.Objects[count:]])

    # what an undo brought back, given up for good, then a redo
    d.openTransaction("make"); x = d.addObject("PartDesign::Body", "Body"); y = x.newObject("PartDesign::AdditiveBox", "Box"); d.commitTransaction(); d.recompute(); yield 50
    names = x.Name, y.Name
    d.openTransaction("delete"); d.removeObject(names[1]); d.removeObject(names[0]); d.commitTransaction(); yield 50
    flows.run("Std_Undo"); yield 100
    check("an undo brings a deleted body back, in sight", d.getObject(names[0]) is not None and len(d.getObject(names[0]).Shape.Faces) == 6)
    flows.run("Std_Undo"); yield 50
    d.openTransaction("other"); d.addObject("App::FeaturePython", "Other"); d.commitTransaction(); yield 50
    waste = [QtWidgets.QLabel("x" * 300) for _ in range(800)]; yield 50
    flows.run("Std_Undo"); yield 50
    flows.run("Std_Redo"); yield 150
    check("delete, undo twice, something else, undo, redo", d.getObject("Other") is not None and len(waste) == 800)
    T.keyClick(shell.hands.gl, Qt.Key.Key_Z, Qt.KeyboardModifier.ControlModifier); yield 200
    check("Ctrl+Z", d.getObject("Other") is None)

    # the right button with a key held, in a sketch: our ring, not FreeCAD's long menu (which waits for an answer for ever)
    sketch = next(o for o in d.Objects if state.is_sketch(o))
    flows.edit(sketch); yield 500
    gl = shell.hands.gl
    T.mouseClick(gl, Qt.MouseButton.RightButton, Qt.KeyboardModifier.ControlModifier, QtCore.QPoint(300, 200)); yield 200
    check("Ctrl and the right button: the ring", shell.ring.isVisible() and popup() is None)
    shell.ring.close(); flows.finish(); yield 300

    # copies on rings start with few, so that the first picture is there at once
    flows.run("PartDesign_CircularPattern"); yield 300
    o = state.open_object()
    check("copies on rings begin with seven", o is not None and (o.NumberCircles, o.TangentialDistance.Value) == (2, 50), o)
    shell.card.reject(); yield 250

    # a design with an assembly that was open more than once is closed; then another tab
    a = next(o for o in d.Objects if state.is_a(o, "Assembly::AssemblyObject"))
    for _ in range(2):
        a.ViewObject.doubleClicked(); yield 300
        flows.edit(pad); yield 300
        shell.card.reject(); yield 150
    a.ViewObject.doubleClicked(); yield 300
    App.closeDocument(d.Name); yield 300
    waste = [QtWidgets.QLabel("x" * 500) for _ in range(500)]
    for t in ("solid", "assembly", "sketch", "assembly", "solid"):
        shell.ribbon.pick(t); yield 150
    check("closed design, then the tab for assemblies", len(waste) == 500 and Gui.activeWorkbench().name() == "PartDesignWorkbench", Gui.activeWorkbench().name())


test(job)
