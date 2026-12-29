"""An assembly from two saved parts, a joint, and hints instead of silence."""
from kit import *


def job():
    from freecad.eksen import flows, layouts, state
    from freecad.eksen.camera import camera, dpr
    from freecad.eksen.shell import shell
    import sample_part
    watch_modal("ok")
    d, b, r = sample_part.build(); yield 200
    d.saveAs(C + "/Ayak.FCStd"); yield 100
    flows.run("Std_New"); yield 300
    a = App.ActiveDocument
    a.saveAs(C + "/Montaj.FCStd"); yield 100
    shell.ribbon.pick("assembly"); yield 400
    flows.run("Assembly_CreateJointFixed"); yield 600
    m = [o for o in a.Objects if o.TypeId == "Assembly::AssemblyObject"]
    check("assembly is made when it is needed", len(m) == 1 and m[0].Label.startswith("Montaj"), [o.Label for o in m])
    check("and we say that parts are missing", shell.toast.isVisible() and shell.card.dialog is None)
    for n in (1, 2):
        flows.run("Assembly_Insert"); yield 700
        check(f"insert {n} opens", shell.card.dialog is not None)
        t = shell.card.dialog.root.findChild(QtWidgets.QTreeWidget, "partList")
        top = next(t.topLevelItem(i) for i in range(t.topLevelItemCount()) if t.topLevelItem(i).text(0) == "Ayak")
        page = shell.card.dialog.page.findChild(QtWidgets.QScrollArea)
        check(f"card {n} is wide enough", page.widget().width() <= page.viewport().width() + 1, page.widget().width(), page.viewport().width())
        if n == 1:
            grab("ekle")
        it = top.child(0) if top.childCount() else top
        t.itemClicked.emit(it, 0); yield 500
        shell.card.accept(); yield 800
    links = [o for o in m[0].Group if o.TypeId == "App::Link"]
    check("second one is called Ayak 2", [o.Label for o in links] == ["Ayak", "Ayak 2"], [o.Label for o in links])
    check("two parts", len(links) == 2, [(o.Label, o.TypeId) for o in m[0].Group])
    x, y = (o.Shape.BoundBox for o in links)
    check("they stand side by side", not x.intersect(y), x, y)
    w, h = (n / dpr(Gui.ActiveDocument.ActiveView) for n in Gui.ActiveDocument.ActiveView.getSize())
    spots = [pixel(c.Center) for c in (x, y)]
    check("both are in sight", all(0 < a < w and 0 < b < h for a, b in spots), spots, w, h)
    grab("iki")
    layouts.choose("easy")      # the left button turns the view: here the parts are pulled with it all the same, as FreeCAD does it
    on = [QtCore.QPointF(p, q) for p, q in ((spots[0][0] + i * 6, spots[0][1] + j * 6) for i in range(-8, 9) for j in range(-8, 9)) if not shell.hands._empty(QtCore.QPointF(p, q))]
    check("in an open assembly a part is pulled and the view stays", bool(on) and state.open_object() is m[0] and all(map(shell.hands._pulled_there, on)), len(on), state.open_object())
    check("beside the parts the view turns", not shell.hands._pulled_there(QtCore.QPointF(20, 20)))
    # with FreeCAD's keys the joints have theirs, too
    from freecad.eksen import commands
    hook, ours, keys = commands._hook, [], {}
    commands.set_hook(lambda id, value=None: ours.append(id))
    actions = {k: [x for x in shell.mw.findChildren(QtGui.QAction) if any(s.toString() == k for s in x.shortcuts()) and x.objectName().startswith("Assembly_")] for k in "FCMSEI"}
    for id in ("fusion", "freecad"):
        layouts.choose(id)
        for k in "FCMSEI":
            e = QtGui.QKeyEvent(QtCore.QEvent.Type.KeyPress, getattr(Qt.Key, "Key_" + k), NO, k.lower())
            keys[id, k] = shell.hands._command(e)
    check("with other keys the letters are ours", all(keys["fusion", k] for k in "FCMSEI"), keys)
    check("with FreeCAD's keys they make FreeCAD's joints", not any(keys["freecad", k] for k in "FCMSEI") and all(actions.values()), keys, actions)
    check("and the search says which key is left to it", layouts.search_key(layouts.gives_way("S", state.in_assembly())) == "Ctrl+K")
    commands.set_hook(hook)
    layouts.choose("fusion")
    flows.run("Assembly_CreateJointRevolute"); yield 900
    check("joint opens", shell.card.dialog is not None, shell.card.title.text())
    grab("baglanti")
    if shell.card.dialog is not None:
        shell.card.reject(); yield 400
    check("time line and tree survive", shell.tree.rows.rows and state.doc() is a)


test(job)
