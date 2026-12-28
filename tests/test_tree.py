"""The part tree: choose, hide, fold, rename, open."""
from kit import *


def job():
    from freecad.eksen import state
    from freecad.eksen.camera import camera
    from freecad.eksen.shell import shell
    from freecad.eksen.tree import ROW
    import sample_part
    d, b, r = sample_part.build(); yield 300
    camera.home(0); yield 200
    t = shell.tree.rows
    w = t.viewport()

    def row(name):
        return next(i for i, n in enumerate(t.rows) if n.text == name)

    def y(i):
        return i * ROW + ROW / 2 - t.verticalScrollBar().value()
    i = row("Taban eskizi")
    click(w, 120, y(i)); yield 100
    check("click chooses", [o.Label for o in Gui.Selection.getSelection()] == ["Taban eskizi"])
    click(w, 120, y(row("Kulak eskizi")), mods=CTRL); yield 100
    check("Ctrl adds", len(Gui.Selection.getSelection()) == 2)
    i = row("Ayak")
    click(w, w.width() - 20, y(i)); yield 150
    check("eye hides", not b.Visibility)
    click(w, w.width() - 20, y(row("Ayak"))); yield 150
    check("eye shows", b.Visibility)
    n = len(t.rows)
    i = row("Eskizler")
    click(w, 14 + 16 * t.rows[i].depth, y(i)); yield 100
    check("arrow folds", len(t.rows) < n, len(t.rows), n)
    click(w, 14 + 16 * t.rows[row("Eskizler")].depth, y(row("Eskizler"))); yield 100
    check("arrow opens", len(t.rows) == n)
    t.rename(t.rows[row("Ayak")]); yield 100
    check("name can be edited", t.edit is not None)
    t.edit.selectAll(); t.edit.insert("Gövdem"); T.keyClick(t.edit, Qt.Key.Key_Return); yield 200
    check("new name", b.Label == "Gövdem", b.Label)
    double(w, 120, y(row("Taban eskizi"))); yield 700
    check("double click opens the sketch", state.in_sketch() and state.open_object().Label == "Taban eskizi")
    shell.card.accept(); yield 500
    check("and closes", not state.in_sketch() and b.Shape.isValid())
    click(w, 120, y(row("Gövdem")), RB); yield 250
    m = popup()
    check("right button opens the menu", m is not None and len(m.actions()) > 3)
    if m:
        m.grab().save(C + "/menu.png"); m.close()
    yield 100
    shell.tree._filter("kulak"); yield 100
    check("search filters", all("ulak" in n.text or n.kids for n in t.rows) and len(t.rows) >= 2, [n.text for n in t.rows])
    shell.tree._filter(""); yield 50


test(job)
