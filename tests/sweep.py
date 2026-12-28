"""Presses every ribbon button with nothing selected and writes down those that do nothing at all.
The name of the run says which half of which tab:  ADDON=1 tools/hidden.sh sweep-1-solid tests/sweep.py 80 1600x900"""
from kit import *


def job():
    from freecad.eksen import commands, flows, ribbon, state
    from freecad.eksen.camera import camera
    from freecad.eksen.events import bus
    from freecad.eksen.shell import shell
    import sample_part
    mw = Gui.getMainWindow()
    tab = os.environ["OUTDIR"].rsplit("-", 1)[-1]
    timer = watch_modal()
    d, b, r = sample_part.build(); yield 300
    camera.home(0); yield 100
    if tab == "assembly":
        d.saveAs(C + "/Ayak.FCStd"); a = flows.jobs.assembly(); yield 300
        for i in (0, 1):
            l = a.newObject("App::Link", "Ayak"); l.LinkedObject = b; l.Placement.Base = App.Vector(200 * i, 0, 0)
        d.recompute(); yield 300
    if tab == "drawing":
        flows.run("TechDraw_ProjectionGroup"); yield 1500
    if tab == "make":
        flows.run("CAM_Job"); yield 1600
        if shell.card.dialog is not None:
            shell.card.accept(); yield 500
    _, _, _, groups = next(t for t in ribbon.TABS if t[0] == tab)
    ids = [i for g in groups for i in (g[1] + " " + g[2]).split() if i != "-"]
    ids = ids[int(os.environ["OUTDIR"].rsplit("-", 2)[-2]) - 1::2]
    shell.ribbon.pick(tab); yield 900
    sketch = None
    if tab == "sketch":
        sketch = next(o for o in d.Objects if state.is_sketch(o)); flows.run("y.sketch"); yield 200
        shell.planes.stop(); sketch.ViewObject.doubleClicked(); yield 700

    def now():
        hint = mw.statusBar().findChild(QtWidgets.QLabel, "hintLabel")
        return {"card": id(shell.card.dialog) if shell.card.dialog else 0, "toast": shell.toast.label.text() if shell.toast.isVisible() else "", "planes": bool(shell.planes.active) if hasattr(shell.planes, "active") else 0,
                "hint": hint.text() if hint else "", "objects": len(d.Objects), "undo": d.UndoCount, "edit": str(state.open_object() and state.open_object().Name), "docs": len(App.listDocuments()),
                "window": id(mw.findChild(QtWidgets.QMdiArea).activeSubWindow()), "tops": sum(w.isVisible() for w in QtWidgets.QApplication.topLevelWidgets()), "modal": sum(l.startswith("MODAL") for l in open(C + "/log.txt")),
                "docks": sum(w.isVisible() for w in mw.findChildren(QtWidgets.QDockWidget)), "sheet": sum(w.isVisible() for w in shell.stage.findChildren(QtWidgets.QWidget, options=Qt.FindChildOption.FindDirectChildrenOnly) if w.objectName().startswith("eksen") and w.objectName() != "eksenValue"), "faces": bool(shell.faces.active), "cursor": gl_cursor(),
                "constraints": sketch.ConstraintCount if sketch else 0}

    def gl_cursor():
        c = mw.findChild(QtWidgets.QMdiArea)
        return sum(w.cursor().shape().value for w in c.findChildren(QtWidgets.QWidget) if "GL" in w.metaObject().className() or w.metaObject().className() == "QWidget" and w.testAttribute(Qt.WidgetAttribute.WA_SetCursor))

    seen = len(errors()); quiet = []
    for i in ids:
        Gui.Selection.clearSelection(); shell.toast.hide(); yield 60
        before = now()
        flows.run(i); yield 800
        after = now()
        what = [k for k in before if before[k] != after[k]]
        c = commands.get(i)
        log(("QUIET " if not what else "      ") + f"{i:38}{c.name if c else '?':22}", ",".join(what), "| " + after["toast"] if "toast" in what else "")
        if not what:
            quiet.append(i)
        e = errors()
        if len(e) > seen:
            log("   ERRORS", "\n      ".join(e[seen:seen + 6])); seen = len(e)
        for _ in range(3):
            p = QtWidgets.QApplication.activePopupWidget()
            if p:
                p.close()
            if shell.card.dialog is not None:
                shell.card.reject(); yield 250
        shell.planes.stop()
        if sketch is not None:
            T.keyClick(mw, Qt.Key.Key_Escape) if flows.tool_active() else None; yield 60
            if state.open_object() is not sketch:
                if state.open_object() is not None:
                    Gui.ActiveDocument.resetEdit()
                sketch.ViewObject.doubleClicked(); yield 400
        n = 0
        while len(d.Objects) > before["objects"] and d.UndoCount and n < 4 and sketch is None:
            d.undo(); n += 1; yield 60
        if App.ActiveDocument is not d:
            App.setActiveDocument(d.Name)
    log("QUIET ONES:", *quiet)


steps(job, 600)
