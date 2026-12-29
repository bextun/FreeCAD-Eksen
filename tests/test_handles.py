"""The arrows on the model: easy to see, never under the value box, and a pull changes the measure."""
from kit import *


def job():
    from freecad.eksen import handles, layouts, measures, sample, state
    from freecad.eksen.camera import camera, dpr as camera_dpr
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
    # slim to look at, wide to take hold of
    hand, foot = box._handles(state.view())[0][:2]
    dx, dy = hand.x() - foot.x(), hand.y() - foot.y()
    long = (dx * dx + dy * dy) ** .5
    dx, dy = dx / long, dy / long
    wide = lambda back: [k for k in range(-30, 31) if shell.hands.on_handle(QtCore.QPointF(hand.x() - dx * back - dy * k, hand.y() - dy * back + dx * k))]        # noqa: E731
    room = [(min(w), max(w)) if w else (0, 0) for w in map(wide, (3, 10, 17))]
    check("around its head the hand has room", all(10 <= -a <= 18 and 10 <= b <= 18 for a, b in room), room)
    check("along its shaft a little", 2 <= len(wide(long - 6)) <= 16, wide(long - 6))
    check("beside it there is nothing", not shell.hands.on_handle(QtCore.QPointF(hand.x() + 26, hand.y())))

    # in a small window and on a large screen an arrow is as large
    def thick():
        node = state.view().getCameraNode()
        s = handles.paths(state.view().getSceneGraph(), handles.LINEAR, first=True)[0].getTail().getPart("dragger", False)
        return 2 * s.getPart("arrow", False).getField("coneBottomRadius").getValue() * s.getField("geometryScale").getValue().getValue()[1] * gl.height() / camera.height(node)
    size, high, wide_ = shell.mw.size(), gl.height(), thick()
    shell.mw.resize(size.width() - 500, size.height() - 220); yield 400
    small = gl.height(), thick()
    shell.mw.resize(size); yield 400
    check("the arrow is as thick in a small window", small[0] < high - 100 and abs(small[1] - wide_) < .3 and 11 <= wide_ <= 14 and abs(thick() - wide_) < .1, high, wide_, small, thick())
    hand, foot = box._handles(state.view())[0][:2]
    # the measure follows the hand: small round steps, by how near one is
    def pulled(o, name, far=30):
        """All values on the way, pulled along the arrow."""
        hand, foot = box._handles(state.view())[0][:2]
        dx, dy = hand.x() - foot.x(), hand.y() - foot.y()
        long = max(1, (dx * dx + dy * dy) ** .5)
        dx, dy, back = dx / long, dy / long, min(10, long / 4)
        x, y, out = hand.x() - dx * back, hand.y() - dy * back, []
        T.mouseMove(gl, pt(x, y)); yield 60
        check("the hand is on the arrow", shell.hands.on_handle(QtCore.QPointF(round(x), round(y))), x, y)
        T.mousePress(gl, LB, NO, pt(x, y)); yield 40
        for i in range(1, far + 1):
            move(gl, x + dx * i, y + dy * i, LB); yield 5
            out.append(round(float(getattr(o, name)), 4))
        T.mouseRelease(gl, LB, NO, pt(x + dx * far, y + dy * far)); yield 120
        values[:] = out
    values = []
    steps_ = lambda: sorted({round(b - a, 4) for a, b in zip(values, values[1:]) if b != a})        # noqa: E731
    whole = lambda each: all(abs(v / each - round(v / each)) < 1e-3 for v in values[2:])        # noqa: E731
    camera.home(0); camera.zoom(min(1, gl.height() / 655)); yield 200       # as near as on a large screen
    yield from pulled(pad, "Length")
    check("pulled over 30 pixels the length goes on by one millimetre", steps_() == [1] and whole(1) and len(set(values)) >= 6, values)
    camera.zoom(.25); yield 300
    yield from pulled(pad, "Length")
    check("from near in finer steps", max(steps_()) <= .5 and whole(.1) and len(set(values)) >= 4, values)
    camera.home(0); camera.zoom(4); yield 300
    yield from pulled(pad, "Length")
    check("from far away in larger ones", min(steps_()) >= 2 and whole(1), values)
    # a part that takes its time
    camera.home(0); yield 200
    from freecad.eksen import hands
    quick, hands.SLOW = hands.SLOW, 0
    yield from pulled(pad, "Length")
    check("a part that is slow to make goes on in larger steps", max(steps_()) >= 5, values)
    hands.SLOW = quick
    measures.choose(3); yield 100
    yield from pulled(pad, "Length")
    check("in inches the steps are round there", whole(25.4 * .05), values)
    measures.choose(0); yield 100
    shell.card.reject(); yield 300
    camera.home(0); pad.ViewObject.doubleClicked(); yield 450
    # a left button that turns the view: on the arrow it pulls the arrow, on the part beside it it turns
    layouts.choose("easy"); camera.home(0); yield 200
    tip, foot = box._handles(state.view())[0]
    x, y, long, was = tip.x(), tip.y() + 10, float(pad.Length), camera.rotation(camera.node())
    T.mouseMove(gl, pt(x, y)); yield 60
    T.mousePress(gl, LB, NO, pt(x, y)); yield 40
    for i in range(1, 9):
        move(gl, x, y - 5 * i, LB); yield 15
    T.mouseRelease(gl, LB, NO, pt(x, y - 40)); yield 300
    check("where the left button turns the view the arrow is still pulled", float(pad.Length) > long + 3 and was.isSame(camera.rotation(camera.node()), 1e-6), long, pad.Length)
    c = pad.Shape.BoundBox.Center
    px, py = state.view().getPointOnViewport(c)
    px, py, long = px / camera_dpr(state.view()), gl.height() - py / camera_dpr(state.view()), float(pad.Length)
    check("the middle of the part is no arrow", not shell.hands.on_handle(QtCore.QPointF(px, py)) and not shell.hands._empty(QtCore.QPointF(px, py)), px, py)
    drag(gl, px, py, px + 60, py + 20); yield 60
    check("and the part beside it turns the view", not was.isSame(camera.rotation(camera.node()), 1e-3) and float(pad.Length) == long)
    layouts.choose("fusion")
    shell.card.reject(); yield 150
    near("Cancel brings the old measure back", pad.Length, before)
    camera.home(0); yield 60
    f = steps_with("Fillet")[0]
    f.ViewObject.doubleClicked(); yield 450
    was = float(f.Radius)
    yield from pulled(f, "Radius", far=24)
    log("radius", was, values)
    check("a radius follows the hand as well", len(set(values)) >= 4 and max(abs(s) for s in steps_()) < 2.5, was, values)
    shell.card.reject(); yield 150


test(job)
