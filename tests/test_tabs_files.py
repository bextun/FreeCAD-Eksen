"""All tabs, saving and opening, the start page, a narrow window."""
import os

import shiboken6
from kit import *


def job():
    from freecad.eksen import purpose, settings, sheets, state, theme
    from freecad.eksen.camera import camera
    from freecad.eksen.shell import shell
    import sample_part
    mw = Gui.getMainWindow()
    d, b, r = sample_part.build(); yield 250
    camera.home(0); yield 150
    for id, wb in (("surface", "Surface"), ("assembly", "Assembly"), ("drawing", "TechDraw"), ("solid", "PartDesign")):
        shell.ribbon.pick(id); yield 350
        check("tab " + id, wb in Gui.activeWorkbench().name(), Gui.activeWorkbench().name())
        check("tab " + id + " shows no bars of FreeCAD", not [t.objectName() for t in mw.findChildren(QtWidgets.QToolBar) if t.isVisible()])
    vol = b.Shape.Volume
    f = C + "/Deneme.FCStd"
    same = lambda x: os.path.normpath(x) == os.path.normpath(f)      # noqa: E731
    d.saveAs(f); yield 150
    App.closeDocument(d.Name); yield 400
    check("start page comes back", shell.start.isVisible())
    w = shell.start.work
    click(w); yield 200
    m = popup()
    check("what one makes can be chosen here", m is not None and len(m.actions()) == 5 and [a.isChecked() for a in m.actions()] == [True] + [False] * 4)
    grab("ne_icin")
    if m:
        m.actions()[1].trigger(); m.close(); yield 200
    check("it is the same choice as in the settings", purpose.current().id == "print" and [i for i, _ in shell.ribbon.row.items][2] == "print" and w.text() == "3B baskı", w.text())
    grab("ne_icin_baski")
    check("no ring around it", not w.ring)
    for who in (w, shell.start):
        w.setFocus(); key(who, Qt.Key.Key_S); yield 250
        check("S opens the search on the start page, as it says there", shell.palette.isVisible())
        key(shell.palette.field if hasattr(shell.palette, "field") else QtWidgets.QApplication.focusWidget(), Qt.Key.Key_Escape); yield 150
        check("Esc closes it", not shell.palette.isVisible())
    size = mw.size()
    for wide in (1600, 1000):
        mw.resize(wide, 800); yield 250
        for id in purpose.PURPOSES:
            purpose.choose(id); yield 20
            r = QtCore.QRectF(w.geometry())
            check(f"{wide}: {id} fits beside the heading", r.right() <= shell.start.left + shell.start.wide + 1 and r.left() >= shell.start.left + theme.text_width("Ne tasarlıyoruz?", 28, 700) + 20 and r.width() >= w.wish() - 1, r, w.wish())
        grab(f"ne_icin_{wide}")
    mw.resize(size); purpose.choose("all"); yield 200
    sheets.open_file(f); yield 800
    check("file opens", App.ActiveDocument is not None and not shell.start.isVisible())
    near("same part", state.bodies()[0].Shape.Volume, vol, 1)
    check("steps are there", len(shell.timeline.strip.items) == 13, len(shell.timeline.strip.items))
    App.closeDocument(App.ActiveDocument.Name); yield 400
    check("the last file is on the start page", any(map(same, shell.start.files)) and any(k == "file" for _, k, _ in shell.start.spots), shell.start.files)
    yield from until(lambda: shell.start.pictures, 3000)
    check("with its picture", any(shell.start.pictures.values()))
    grab("start")
    r = next(r for r, k, _ in shell.start.spots if k == "file")
    click(shell.start, r.center().x(), r.center().y()); yield 800
    check("a click there opens it", App.ActiveDocument is not None and same(App.ActiveDocument.FileName))
    deaf = 0        # a new window often lies where an old one lay in memory; mouse and keys have to find it each time
    for _ in range(16):
        n = App.newDocument(); yield 130
        h, gl = shell.hands, state.page(state.view()).viewport()
        move(gl, gl.width() / 2, gl.height() / 2)
        deaf += h.viewer is None or not shiboken6.isValid(h.viewer) or h.gl is None or not shiboken6.isValid(h.gl)
        App.closeDocument(n.Name); yield 30
    check("mouse and keys find every new design", deaf == 0, deaf)
    s = settings.Settings(shell.box); s.open("look"); yield 200
    check("the cross of the settings can be seen", s.sheet.rect().contains(s.cross.geometry()) and s.cross.width() == s.cross.height(), s.cross.geometry())
    grab("settings")
    click(s.cross); yield 200
    check("and closes them", not settings._open)
    box = QtWidgets.QMessageBox(QtWidgets.QMessageBox.Icon.Question, "?", "?", QtWidgets.QMessageBox.StandardButton.Save | QtWidgets.QMessageBox.StandardButton.Cancel, mw)
    box.show(); yield 150
    check("no black signs on the buttons of a question", all(b.icon().isNull() for b in box.buttons()))
    im = box.iconPixmap().toImage()
    check("the question has our sign", any(im.pixelColor(x, y).blue() > 180 and im.pixelColor(x, y).alpha() > 200 for x in range(im.width()) for y in range(im.height())))
    box.close(); box.deleteLater()
    mw.resize(1000, 680); yield 350
    g = shell.ribbon.stack.currentWidget().groups if hasattr(shell.ribbon, "stack") else []
    check("narrow window folds groups", not g or any(x.folded for x in g))
    check("nothing sticks out", all(shell.box.rect().contains(QtCore.QRect(w.mapTo(shell.box, QtCore.QPoint(0, 0)), w.size())) for w in (shell.header, shell.ribbon, shell.stage)))
    grab("dar")


test(job)
