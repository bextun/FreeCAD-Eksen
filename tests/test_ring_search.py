"""Right button ring with its list, S search, letters, value box."""
import math

from kit import *


def job():
    from freecad.eksen import flows
    from freecad.eksen.camera import camera
    from freecad.eksen.shell import shell
    import sample_part
    d, b, r = sample_part.build(); yield 250
    camera.home(0); yield 200
    gl, v = shell.hands.gl, shell.hands.viewer
    click(gl, 600, 380, RB); yield 150
    check("right click opens the ring", shell.ring.isVisible())
    key(v, Qt.Key.Key_Escape); yield 80
    check("Esc closes it", not shell.ring.isVisible())
    # another program is in front: then Qt may count none of the 3D views as active
    main = Gui.getMainWindow()
    QtWidgets.QApplication.sendEvent(main, QtCore.QEvent(QtCore.QEvent.Type.WindowDeactivate))
    shell.mdi.setActiveSubWindow(None); yield 100
    gone = shell.mdi.activeSubWindow() is None
    click(gl, 600, 380, RB); yield 150
    check("a right click from another program opens it too", gone and shell.hands.gl is gl and shell.ring.isVisible(), gone, shell.hands.gl)
    key(v, Qt.Key.Key_Escape); yield 80
    QtWidgets.QApplication.sendEvent(main, QtCore.QEvent(QtCore.QEvent.Type.WindowActivate)); yield 100
    click(gl, 600, 380, RB); yield 150
    key(v, Qt.Key.Key_S); yield 200
    check("S puts the search in its place", shell.palette.isVisible() and not shell.ring.isVisible())
    T.keyClick(shell.palette.line, Qt.Key.Key_Escape); yield 150
    T.mousePress(gl, RB, NO, pt(600, 380)); yield 60
    check("the ring is there as soon as the button is down", shell.ring.isVisible() and not shell.ring.bar.isVisible())
    move(gl, 640, 380, RB); yield 60
    move(gl, 602, 380, RB); yield 60
    T.mouseRelease(gl, RB, NO, pt(602, 380)); yield 120
    check("back in the middle it goes without doing anything", not shell.ring.isVisible() and shell.card.panel is None)
    T.mousePress(gl, RB, NO, pt(600, 380)); yield 400
    T.mouseRelease(gl, RB, NO, pt(600, 380)); yield 120
    check("held and let go in place it stays, with its list", shell.ring.isVisible() and shell.ring.bar.isVisible())
    key(v, Qt.Key.Key_Escape); yield 80
    T.mousePress(gl, RB, NO, pt(600, 380))
    move(gl, 600, 340, RB); yield 60
    move(gl, 600, 310, RB); yield 60
    check("pulling shows the ring", shell.ring.isVisible() and shell.ring.pulling)
    key(v, Qt.Key.Key_Escape); yield 60
    move(gl, 600, 290, RB); yield 60
    T.mouseRelease(gl, RB, NO, pt(600, 290)); yield 200
    check("Esc gives up the pull, also when the button is let go", not shell.ring.isVisible() and shell.card.panel is None and popup() is None)
    Gui.Selection.addSelection(d.Name, b.Name, "Yuva.Edge1")
    from freecad.eksen import commands
    h0 = camera.node().height.getValue()
    commands.trigger("Std_ViewFitSelection"); yield 600
    check("zoom to selection goes close", camera.node().height.getValue() < h0 * .8, h0, camera.node().height.getValue())
    grab("yakin")
    camera.home(0); yield 200
    names = lambda m: [a.text().split("\t")[0].replace("&", "") for a in m.actions() if not a.isSeparator()]
    ring, box, R = shell.ring, shell.ring.options, 156
    row = lambda text: next((x for x in box.rows + box.last if x.text() == text), None)
    apart = lambda: all(math.hypot(max(box.x() - c.x(), 0, c.x() - box.geometry().right()), max(box.y() - c.y(), 0, c.y() - box.geometry().bottom())) > R for c in [ring.geometry().center()])
    # the list opens from the button under the ring, without a click
    bar, inside = ring.bar, lambda w: shell.stage.rect().contains(w.geometry())
    def on(w): QtWidgets.QApplication.sendEvent(w, QtGui.QEnterEvent(QtCore.QPointF(5, 5), QtCore.QPointF(5, 5), QtCore.QPointF(5, 5)))
    def off(w): QtWidgets.QApplication.sendEvent(w, QtCore.QEvent(QtCore.QEvent.Type.Leave))
    where = []
    for x, y in ((600, 200), (600, 330), (600, 560), (1240, 330), (30, 330)):
        click(gl, x, y, RB); yield 120
        calm = bar.isVisible() and not box.isVisible() and inside(bar)
        on(bar.all); yield 60
        where.append((x, y, calm, box.isVisible() and inside(box) and not box.geometry().intersects(bar.geometry())))
        if y in (200, 330) and x == 600: grab(f"ustune{y}")
        key(v, Qt.Key.Key_Escape); yield 60
    check("only the button at first; pointing at it opens the list, wherever one clicks", all(w[2] and w[3] for w in where), where)
    check("both go with the ring", not box.isVisible() and not bar.isVisible())
    click(gl, 600, 200, RB); yield 120
    on(bar); on(bar.all); yield 60
    off(bar); yield 100
    on(box); yield 500
    check("the way from the button to the list is no hurry", box.isVisible())
    off(box); yield 500
    check("leaving the list folds it, the ring stays", not box.isVisible() and bar.isVisible() and ring.isVisible())
    click(bar.all); off(bar); yield 500
    check("a click holds it open", box.isVisible())
    click(bar.all); yield 100
    check("and another one closes it", not box.isVisible())
    key(v, Qt.Key.Key_Escape); yield 60
    # the settings
    from freecad.eksen import commands as cs, settings
    def choose(i):
        cs.trigger("y.settings")
        page = settings._open[0]
        page.show_part("mouse")
        pick = page.findChild(QtWidgets.QComboBox, "setRing")
        pick.setCurrentIndex(i); pick.activated.emit(i)
        page.shut()
    choose(2); click(gl, 600, 200, RB); yield 120
    on(bar.all); yield 60
    still = box.isVisible()
    click(bar.all); yield 60
    check("set to a click, pointing does nothing", not still and box.isVisible())
    key(v, Qt.Key.Key_Escape); yield 60
    choose(1); shell.stage.setFocus(); yield 60
    where = []
    for x, y in ((600, 200), (600, 330), (600, 560), (1240, 330), (30, 330)):
        click(gl, x, y, RB); yield 120
        where.append((x, y, box.isVisible() and inside(box) and apart() and not bar.isVisible()))
        key(v, Qt.Key.Key_Escape); yield 60
    check("set to always, the list stands beside the ring at once", all(w[2] for w in where), where)
    check("and goes with it", not box.isVisible())
    click(gl, 600, 200, RB); yield 150
    grab("liste")
    check("what can be done with the edge", all(map(row, ("Düzenle", "Gizle", "Renk", "Seçime yaklaş", "Seçime dik bak", "Saydam yap", "Sil", "FreeCAD menüsü"))), [x.text() for x in box.rows + box.last])
    was = r["yuva"].ViewObject.Transparency
    click(row("Saydam yap")); yield 400
    check("a click does it and closes both", r["yuva"].ViewObject.Transparency > was and not ring.isVisible() and not box.isVisible(), r["yuva"].ViewObject.Transparency)
    click(gl, 600, 200, RB); yield 150
    check("the name follows the state", row("Saydamlığı kapat") is not None)
    click(row("Saydamlığı kapat")); yield 400
    click(gl, 600, 200, RB); yield 150
    click(row("FreeCAD menüsü")); yield 500
    m = popup()
    check("and FreeCAD's own menu, whole", m is not None and len(names(m)) >= 18, m and names(m))
    check("in Turkish", m is not None and "Standard Views" not in names(m), m and names(m))
    if m is not None:
        grab("freecad-menu", m); m.close(); yield 200
    check("the selection stays", len(Gui.Selection.getSelectionEx()) == 1 and Gui.Selection.getSelectionEx()[0].SubElementNames != ())
    click(gl, 600, 380, RB); yield 200
    check("after that the right button is the ring again", shell.ring.isVisible() and popup() is None)
    key(v, Qt.Key.Key_Escape); yield 100
    drag(gl, 600, 380, 600, 290, RB); yield 600
    check("pulling up starts the fillet", shell.card.isVisible() and shell.card.title.text() == "Yuvarla", shell.card.title.text())
    key(v, Qt.Key.Key_2); yield 300
    near("a digit goes into the value box", shell.card.panel.o.Radius.Value, 2)
    key(v, Qt.Key.Key_Escape); yield 300
    check("Esc gives up", shell.card.dialog is None)
    choose(0); click(gl, 600, 380, RB); yield 150
    check("the last command is offered once more", bar.again.isVisible() and bar.again.text() == "Yuvarla", bar.again.text())
    click(bar.again); yield 600
    check("and starts again", shell.card.isVisible() and shell.card.title.text() == "Yuvarla")
    key(v, Qt.Key.Key_Escape); yield 300
    key(v, Qt.Key.Key_S); yield 200
    p = shell.palette
    check("S opens the search", p.isVisible())
    for q, want in (("yuvarla", "Yuvarla"), ("extrude", "Uzat"), ("kesit", "Kesit"), ("dlk", None)):
        p.line.setText(q); p.fill(); yield 20
        got = [i[1] for i in p.rows.items]
        check("search " + q, want is None or got[:1] == [want], got[:3])
    p.line.setText("yuvarla 3"); p.fill(); yield 20
    T.keyClick(p.line, Qt.Key.Key_Return); yield 600
    check("search with a number", shell.card.panel is not None and abs(shell.card.panel.o.Radius.Value - 3) < 1e-6, shell.card.panel and shell.card.panel.o.Radius)
    shell.card.reject(); yield 300
    c0 = camera.rotation(camera.node())
    drag(gl, 600, 380, 700, 400, MB, SHIFT); yield 200
    check("Shift + middle turns", c0.inverted().multiply(camera.rotation(camera.node())).Angle > .01)


test(job)
