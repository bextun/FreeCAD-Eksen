"""Areas of a sketch whose lines cross: one clicks on what is meant."""
from kit import *


def job():
    from freecad.eksen import flows, state
    from freecad.eksen.camera import camera
    from freecad.eksen.shell import shell
    import Part
    flows.new_design(); yield 300
    d = App.ActiveDocument
    b = state.body(create=True); yield 100
    s = b.newObject("Sketcher::SketchObject", "Eskiz")
    s.AttachmentSupport = ([f for f in b.Origin.OriginFeatures if f.Role == "XY_Plane"][0], ""); s.MapMode = "FlatFace"
    for x in (-10, 10):
        s.addGeometry(Part.Circle(App.Vector(x, 0, 0), App.Vector(0, 0, 1), 18))
    d.recompute(); yield 200
    camera.face(App.Vector(0, 0, 1), ms=0); yield 200
    Gui.Selection.addSelection(s); flows.run("y.extrude"); yield 400
    check("asks for the area", shell.prompt.isVisible(), shell.prompt.text)
    gl = shell.hands.gl
    x, y = pixel(App.Vector(0, 0, 0))
    move(gl, x, y); yield 100
    click(gl, x, y); yield 900
    o = shell.card.panel.o if shell.card.panel else None
    check("card is open", o is not None)
    if o:
        check("one area was taken", len(o.Profile[1]) == 1, o.Profile)
        lens = o.Shape.Volume
        shell.card.accept(); yield 400
        a = 2 * 18 ** 2 * __import__("math").acos(10 / 18) - 2 * 10 * (18 ** 2 - 100) ** .5
        near("volume of the lens", lens, a * 10, 1)
    grab("bolge")


test(job)
