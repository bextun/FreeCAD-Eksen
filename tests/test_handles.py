"""The arrows on the model: easy to see, never under the value box, and a pull changes the measure."""
from kit import *


def job():
    from freecad.eksen import handles, sample, state
    from freecad.eksen.camera import camera
    from freecad.eksen.core import tr
    from freecad.eksen.presets import HANDLE
    from freecad.eksen.shell import shell
    from freecad.eksen.theme import T as theme
    d, b, r = sample.build(tr=tr); yield 200
    camera.home(0); yield 100
    box, gl = shell.value, shell.hands.gl

    def steps_with(kind):
        return [o for o in d.Objects if o.TypeId == f"PartDesign::{kind}"]
    for o in (steps_with("Pad")[-1], steps_with("Pad")[1], *steps_with("Fillet")):
        o.ViewObject.doubleClicked(); yield 450
        v = state.view()
        hands = box._handles(v)
        check(f"{o.Label}: arrows are there", bool(hands))
        for turn in ((0, 0), (70, 0), (0, 40), (110, -30)):
            camera.turn(*turn); yield 180
            find = lambda: [h for h in box._handles(v) if box.geometry().intersects(box._around(h))]      # noqa: E731
            yield from until(lambda: not find(), 1500)
            covered = find()
            check(f"{o.Label}: the box covers none, view {turn}", not covered, covered, box.geometry())
            check(f"{o.Label}: the box is in the view, {turn}", shell.stage.rect().contains(box.geometry()), box.geometry())
        path = handles.paths(v.getSceneGraph(), handles.LINEAR, first=True)[0]
        color = path.getTail().getPart("dragger", False).getField("color").getValue().getValue()
        want = handles.rgb(HANDLE[theme.dark][0]).getValue()
        check(f"{o.Label}: our colour", all(abs(a - b) < .01 for a, b in zip(color, want)), color, want)
        shell.card.reject(); yield 150
        camera.home(0); yield 60

    pad = steps_with("Pad")[-1]
    pad.ViewObject.doubleClicked(); yield 450
    before = float(pad.Length)
    tip, foot = box._handles(state.view())[0]
    x, y = tip.x(), tip.y() + 10
    grab("arrow")
    T.mouseMove(gl, pt(x, y)); yield 60
    T.mousePress(gl, LB, NO, pt(x, y)); yield 40
    for i in range(1, 13):
        move(gl, x, y - 5 * i, LB); yield 15
    T.mouseRelease(gl, LB, NO, pt(x, y - 60)); yield 300
    check("pulling the arrow makes it longer", float(pad.Length) > before + 5, before, pad.Length)
    near("the box shows the new measure", box.field.value(), float(pad.Length), .01)
    covered = [h for h in box._handles(state.view()) if box.geometry().intersects(box._around(h))]
    check("the box has moved out of the way", not covered)
    grab("pulled")
    # the button under the model that moves the view is on: beside the arrow it moves the view, on the arrow the arrow is pulled
    long = float(pad.Length)
    shell.nav.mode("pan"); yield 60
    tip, foot = box._handles(state.view())[0]
    x, y = tip.x(), tip.y() + 10
    at = camera.target(camera.node())
    T.mouseMove(gl, pt(x, y)); yield 60
    T.mousePress(gl, LB, NO, pt(x, y)); yield 40
    for i in range(1, 9):
        move(gl, x, y + 5 * i, LB); yield 15
    T.mouseRelease(gl, LB, NO, pt(x, y + 40)); yield 300
    check("with the hand of the bar the arrow is pulled as well", float(pad.Length) < long - 3 and (camera.target(camera.node()) - at).Length < 1e-6, long, pad.Length)
    drag(gl, 60, 60, 120, 90); yield 60
    check("and beside it the view moves", (camera.target(camera.node()) - at).Length > 1)
    shell.nav.mode("pan")
    shell.card.reject(); yield 150
    near("Cancel brings the old measure back", pad.Length, before)


test(job)
