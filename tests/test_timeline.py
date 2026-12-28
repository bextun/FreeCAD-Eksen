"""The steps at the bottom: choose, open, go back, go forward, insert."""
from kit import *


def job():
    from freecad.eksen import flows, state
    from freecad.eksen.camera import camera
    from freecad.eksen.shell import shell
    import sample_part
    d, b, r = sample_part.build(); yield 300
    camera.home(0); yield 200
    s = shell.timeline.strip
    full = b.Shape.Volume

    def x(i):
        return s._x(i) + 20
    names = [o.Name for o in s.items]
    i = names.index("Taban")
    click(s, x(i), 27); yield 100
    check("click chooses", [o.Name for o in Gui.Selection.getSelection()] == ["Taban"])
    double(s, x(i), 27); yield 600
    check("double click opens", shell.card.isVisible() and shell.card.sub.text() == "Taban", shell.card.sub.text())
    shell.card.reject(); yield 400
    near("nothing changed", b.Shape.Volume, full, 1)
    bar = s._x(s.at) + 45
    drag(s, bar, 27, s._x(i) + 45, 27); yield 400
    check("bar goes back", b.Tip.Name == "Taban", b.Tip.Name)
    check("model of that moment", b.Shape.Volume != full and b.Shape.isValid())
    check("later steps are shown as waiting", s.at == i, s.at, i)
    grab("geri")
    bar = s._x(s.at) + 45
    drag(s, bar, 27, s._x(len(s.items) - 1) + 60, 27); yield 400
    near("bar goes forward again", b.Shape.Volume, full, 1)
    flows.run("Std_Undo"); yield 300
    check("undo steps over it", b.Tip.Name == "Taban", b.Tip.Name)
    flows.run("Std_Redo"); yield 300
    near("redo", b.Shape.Volume, full, 1)
    click(s, x(i), 27, RB); yield 250
    m = popup()
    check("menu of a step", m is not None and any("dön" in a.text() for a in m.actions()))
    if m:
        m.grab().save(C + "/menu.png"); m.close()
    yield 100


test(job)
