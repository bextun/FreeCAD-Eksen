"""Variables, section, main menu, theme."""
from kit import *


def job():
    import Part
    from freecad.eksen import flows, overlay, sheets, state, variables
    V = App.Vector
    from freecad.eksen.camera import camera
    from freecad.eksen.shell import shell
    from freecad.eksen.theme import T as Theme
    import sample_part
    d, b, r = sample_part.build(); yield 250
    camera.home(0); yield 200
    for n in ("section", "params"):
        flows.run("y." + n); yield 200
        w = shell.sheets[n]
        check(n + " opens", w.isVisible() and w.height() > 80 and shell.stage.rect().contains(w.geometry()), w.geometry())
        if n == "section":
            v = state.view()
            for axis, x in ((1, 0), (2, 6), (0, 45)):
                w.axis.set_value("xyz"[axis]); w.axis.changed.emit("xyz"[axis]); yield 60
                w._move(x); yield 120
                tris, edges = w.cut._faces(axis, x)
                area = sum((V(*tris[i + 1]) - V(*tris[i])).cross(V(*tris[i + 2]) - V(*tris[i])).Length / 2 for i in range(0, len(tris), 3))
                normal = V(*(int(i == axis) for i in range(3)))
                near(f"what is cut has its area {axis}", area, Part.makeFace(b.Shape.slice(normal, x), "Part::FaceMakerBullseye").Area, area * .004)
                hatch = w.cut._hatch(axis, x, edges)
                inside = [b.Shape.isInside((V(*hatch[i]) + V(*hatch[i + 1])) / 2, .01, True) for i in range(0, len(hatch), 2)]
                check(f"hatching only in the material {axis}", len(inside) > 20 and all(inside), len(inside), inside.count(False))
                seen = lambda: [v.getSceneGraph().getChild(i).getName().getString() for i in range(v.getSceneGraph().getNumChildren())].count("EksenCut")      # noqa: E731
                yield from until(lambda: seen() == 1)       # a slow one is only drawn when the slider rests
                check("it is in the picture, once", seen() == 1, seen())
                grab(f"kesit{axis}")
            log("      a cut takes", round(w.cut.cost * 1000, 1), "ms")
        grab(n)
        flows.run("y." + n); yield 80
        check(n + " closes", not w.isVisible())
    check("section is gone", not state.view().hasClippingPlane() and not overlay.has(state.view(), "EksenCut"))
    flows.run("y.params"); yield 150
    s = shell.sheets["params"]
    for a, x in (("duvar", "3"), ("genislik", "duvar*4")):
        s.name.setText(a); s.value.setText(x); s.add(); yield 120
    names = variables.names()
    check("variables", set(names) == {"duvar", "genislik"} and getattr(names["genislik"][0], "genislik").Value == 12, list(names))
    grab("degiskenler")
    v = names["duvar"][0]
    d.getObject("Taban").setExpression("Length", f"{v.Name}.genislik"); d.recompute()
    v.duvar = 5; d.recompute(); yield 100
    near("part follows", d.getObject("Taban").Length.Value, 20)
    flows.run("y.params"); yield 80
    dark = Theme.dark
    flows.run("y.theme"); yield 250
    check("theme changes", Theme.dark != dark)
    grab("tema")
    flows.run("y.theme"); yield 250
    check("and back", Theme.dark == dark)
    sheets.main_menu(shell.header.menu); yield 200
    m = popup()
    check("main menu", m is not None and len(m.actions()) > 10)
    if m:
        m.grab().save(C + "/menu.png"); m.close()
    yield 80


test(job)
