"""Settings, variables, section, keys, main menu, theme."""
from kit import *


def job():
    from freecad.eksen import flows, sheets, state, variables
    from freecad.eksen.camera import camera
    from freecad.eksen.shell import shell
    from freecad.eksen.theme import T as Theme
    import sample_part
    d, b, r = sample_part.build(); yield 250
    camera.home(0); yield 200
    for n in ("settings", "keys", "section", "params"):
        flows.run("y." + n); yield 200
        w = shell.sheets[n]
        check(n + " opens", w.isVisible() and w.height() > 80 and shell.stage.rect().contains(w.geometry()), w.geometry())
        grab(n)
        flows.run("y." + n); yield 80
        check(n + " closes", not w.isVisible())
    check("section is gone", not state.view().hasClippingPlane())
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
