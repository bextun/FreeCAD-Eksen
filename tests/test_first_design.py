"""From nothing to a solid, only with mouse and keys."""
from kit import *


def job():
    from freecad.eksen import flows, state
    from freecad.eksen.shell import shell
    check("start page is there", shell.start.isVisible())
    r = shell.start.spots[0][0].center()
    click(shell.start, r.x(), r.y()); yield 800
    check("planes to choose from", shell.planes.active)
    gl, v = shell.hands.gl, shell.hands.viewer
    top = next((pt(x + 20, y + 20) for y in range(80, 640, 14) for x in range(200, 1100, 14)
                if (s := shell.planes._sheet_at(QtCore.QPointF(x, y))) and s[1]["role"] == "XY_Plane"), None)
    check("top plane can be hit", top is not None)
    move(gl, top.x(), top.y()); yield 60
    click(gl, top.x(), top.y()); yield 900
    check("sketch is open", state.in_sketch())
    s = state.open_object()
    key(v, Qt.Key.Key_R); yield 250
    check("R starts the rectangle", flows.tool_active())
    for x, y in ((480, 250), (760, 430)):
        move(gl, x, y); yield 60
        click(gl, x, y); yield 120
    check("rectangle has four lines", s.GeometryCount == 4, s.GeometryCount)
    click(gl, 300, 200, RB); yield 150
    check("right button ends the tool", not flows.tool_active() and not shell.ring.isVisible())
    key(v, Qt.Key.Key_C); yield 150
    for x, y in ((620, 340), (660, 340)):
        move(gl, x, y); yield 60
        click(gl, x, y); yield 120
    check("circle", s.GeometryCount == 5, s.GeometryCount)
    key(v, Qt.Key.Key_Escape); yield 200
    check("Esc keeps the sketch open", state.in_sketch())
    shell.card.accept(); yield 600
    check("sketch left", not state.in_sketch())
    key(v, Qt.Key.Key_E); yield 700
    check("E opens the card", shell.card.isVisible() and shell.card.title.text() == "Uzat", shell.card.title.text())
    check("value box at the model", shell.value.isVisible())
    f = shell.value.field
    f.setFocus(); T.keyClicks(f, "25"); yield 300
    near("typed value arrives", shell.card.panel.o.Length.Value, 25)
    T.keyClick(f, Qt.Key.Key_Return); yield 500
    b = state.body()
    check("solid is valid", b.Shape.isValid() and b.Shape.Volume > 100 and len(b.Shape.Faces) == 7, len(b.Shape.Faces))
    near("height", b.Shape.BoundBox.ZLength, 25)
    grab("bitti")
    # the sketch once more: from our tree, and the way FreeCAD opens it by itself
    for way in (lambda: flows.edit(s), lambda: Gui.ActiveDocument.setEdit(b, 0, s.Name + ".")):
        way(); yield 700
        check("opened again it has our card", state.in_sketch() and type(shell.card.panel).__name__ == "Sketch" and shell.card.title.text() == "Eskiz", shell.card.title.text(), type(shell.card.panel).__name__)
        shell.card.accept(); yield 500
        check("and it can be left", not state.in_sketch() and not shell.card.isVisible())


test(job)
