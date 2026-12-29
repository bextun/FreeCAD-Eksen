"""Ways of looking at the part: the cube with its corners and arrows, straight views while turning, the desktop that makes a wheel of the middle
button, and the value box that leaves the part in sight."""
import time

from kit import *


def job():
    from freecad.eksen import core, flows, layouts, sample, state, viewport
    from freecad.eksen.camera import V as Vec, camera
    from freecad.eksen.shell import shell
    core.set_pref("Smooth", True)
    d, b, r = sample.build(finished=False, tr=core.tr); yield 300
    camera.home(0); yield 200
    gl, cube = shell.hands.gl, shell.cube
    look = lambda: camera.rotation(camera.node()).multVec(Vec(0, 0, 1))        # noqa: E731
    is_ = lambda *v: look().getAngle(Vec(*v)) < .01        # noqa: E731

    # ---- the cube
    grab("cube")
    check("26 places to look from", len(viewport.FACETS) == 26 and len({tuple(round(x) for x in f[0]) for f in viewport.FACETS}) == 26)
    middle = lambda i: next(s for k, s, _ in cube._seen() if k == i).boundingRect().center().toPoint()      # noqa: E731
    seen = [i for i, *_ in cube._seen()]
    check("from the corner: three sides, three edges between them and more", len(seen) >= 7, len(seen))
    for want in ((1, -1, 1), (0, -1, 0), (1, -1, 0), (1, 0, 0), (1, 0, 1)):
        camera.home(0); yield 60
        i = next(k for k, f in enumerate(viewport.FACETS) if tuple(map(round, f[0])) == want)
        p = middle(i)
        click(cube, p.x(), p.y()); yield 420
        check(f"a click there looks from {want}", is_(*want), look())
    camera.home(0); yield 60
    click(cube, 111, 61); yield 380
    check("the right arrow goes on to the next corner", is_(1, 1, 1), look())
    click(cube, 13, 13); yield 450
    check("the house leads home", is_(1, -1, 1), look())
    check("and there is only one of it", not shell.nav.home.isVisible() and shell.nav.fit.isVisible())
    core.set_pref("Cube", False); cube.follow(); shell.nav._show(); yield 60
    check("without the cube it stands in the bar", shell.nav.home.isVisible())
    core.set_pref("Cube", True); cube.follow(); shell.nav._show(); yield 60

    # ---- straight views with a held key, as in Blender
    def slide(x, y, mods):
        p = QtCore.QPointF(x, y)
        QtWidgets.QApplication.sendEvent(gl, QtGui.QMouseEvent(QtCore.QEvent.Type.MouseMove, p, QtCore.QPointF(gl.mapToGlobal(p.toPoint())), Qt.MouseButton.NoButton, MB, mods))
    layouts.choose("blender")
    for mod, name in ((CTRL, "Ctrl"), (Qt.KeyboardModifier.AltModifier, "Alt")):
        camera.home(0); yield 60
        T.mousePress(gl, MB, NO, pt(500, 400)); yield 20
        for i in range(1, 9):
            slide(500 + i * 10, 400 - i * 6, mod if i > 2 else NO); yield 15
        yield 200
        h = look()
        yaw, pitch = camera.angles(camera.rotation(camera.node()))
        check(f"{name} while turning keeps to the straight views", abs(yaw / 45 - round(yaw / 45)) < .01 and min(abs(pitch - q) for q in (-90, -35.264, 0, 35.264, 90)) < .1, (yaw, pitch))
        T.mouseRelease(gl, MB, mod, pt(580, 352)); yield 60
        check(f"{name}: and it stays there", look().getAngle(h) < .01)
    camera.home(0); yield 60
    drag(gl, 500, 400, 440, 402, button=MB, mods=Qt.KeyboardModifier.AltModifier); yield 320
    check("Alt and a pull to the left: the side", is_(1, 0, 0), look())
    drag(gl, 500, 400, 502, 460, button=MB, mods=Qt.KeyboardModifier.AltModifier); yield 320
    check("Alt and a pull down: from above", is_(0, 0, 1), look())
    drag(gl, 500, 400, 502, 340, button=MB, mods=Qt.KeyboardModifier.AltModifier); yield 320
    check("Alt and back up: the side again", abs(look().z) < .01, look())

    # ---- a desktop that turns the middle button into a wheel
    def roll(x, y, t, mods=NO):
        e = QtGui.QWheelEvent(QtCore.QPointF(500, 400), QtCore.QPointF(gl.mapToGlobal(pt(500, 400))), QtCore.QPoint(), QtCore.QPoint(x, y), NO_BUTTON, mods, Qt.ScrollPhase.NoScrollPhase, False)
        e.setTimestamp(t)
        QtWidgets.QApplication.sendEvent(gl if y % 120 or x else shell.hands.viewer, e)      # a wheel goes on to the frame around the view

    def fine(x, y, t):
        """As it comes from a touch pad on Windows; what we leave goes on to the frame around the view."""
        e = QtGui.QWheelEvent(QtCore.QPointF(500, 400), QtCore.QPointF(gl.mapToGlobal(pt(500, 400))), QtCore.QPoint(), QtCore.QPoint(x, y), NO_BUTTON, NO, Qt.ScrollPhase.NoScrollPhase, False)
        e.setTimestamp(t)
        QtWidgets.QApplication.sendEvent(shell.hands.viewer, e)

    def state_():
        c = camera.node()
        return camera.rotation(c), camera.target(c), camera.height(c)
    NO_BUTTON = Qt.MouseButton.NoButton
    layouts.choose("fusion")
    for mine in (True, False):
        layouts._wheels[:] = [mine]
        camera.home(0); yield 60
        r0, t0, h0 = state_()
        roll(0, 120, 1000); yield 400
        check("a real wheel zooms", abs(state_()[2] / h0 - 1) > .01, state_()[2] / h0)
        camera.home(0); yield 60
        for i, (x, y) in enumerate(((0, 12), (24, 12), (60, 0), (60, -12))):
            roll(x, y, 5000 + i * 10)
        yield 60
        r1, t1, h1 = state_()
        check("the pushed button moves the picture" if mine else "two fingers move the picture", abs(h1 / h0 - 1) < 1e-4 and (t1 - t0).Length > .5 and r0.isSame(r1, 1e-5), (h1 / h0, (t1 - t0).Length))
        right = r1.multVec(Vec(1, 0, 0))
        check("in the direction of the hand" if mine else "in the direction of a page", (t1 - t0).dot(right) * (1 if mine else -1) > 0, (t1 - t0).dot(right))
    # two fingers: up and down stays a wheel until they rest, also when they stray a little
    camera.home(0); yield 60
    seen = [state_()[2]]
    for i, (x, y) in enumerate([(0, 24)] * 6 + [(3, 0), (0, 24), (-14, 20), (0, 24), (30, 0), (0, 24)]):
        roll(x, y, 20000 + i * 12) if not y else fine(x, y, 20000 + i * 12)
        seen.append(state_()[2])
    check("two fingers up come nearer all the way, without a leap back", all(b <= a + 1e-6 for a, b in zip(seen, seen[1:])) and seen[-1] < seen[0] * .75, [round(x / seen[0], 2) for x in seen])
    # a wheel that turns while the view is still flying
    for name, go in (("fit", camera.fit), ("home", camera.home), ("front", lambda: camera.face(Vec(0, -1, 0)))):
        camera.home(0); camera.zoom(3); yield 60
        go(); yield 600
        r0, t0, h0 = state_()
        camera.home(0); camera.zoom(3); yield 60
        go(); yield 60
        for i in range(3):
            roll(0, -120, 30000 + i * 400); yield 20
        yield 450
        r1, t1, h1 = state_()
        check(f"{name}: a wheel in the middle of the flight counts, and the view is the one it leads to", abs(h1 / h0 - 1.2 ** 3) < .15 and r0.isSame(r1, 1e-4), h1 / h0)
    camera.home(0); yield 60
    camera.face(Vec(0, -1, 0)); yield 60
    drag(gl, 500, 400, 540, 430, button=MB); yield 400
    check("moving the picture during a flight leaves nothing askew", is_(0, -1, 0), look())
    camera.home(); yield 60
    camera.fit(); yield 600
    r0 = state_()[0]
    camera.home(0)
    check("fitting it, too", r0.isSame(state_()[0], 1e-4))
    layouts._wheels[:] = [True]
    layouts.choose("blender"); camera.home(0); yield 60
    r0, t0, h0 = state_()
    for i in range(4):
        roll(40, 0, 9000 + i * 10)
    yield 60
    check("in Blender's way it turns", r0.inverted().multiply(state_()[0]).Angle > .05 and abs(state_()[2] / h0 - 1) < 1e-4)
    layouts._wheels.clear()
    layouts.choose("fusion")

    # ---- the value box leaves the part in sight
    box = shell.value
    clear = lambda: not box._silhouette(state.view()).meets(box.x(), box.y(), box.x() + box.width(), box.y() + box.height())     # noqa: E731
    body = b
    tip = body.Tip
    edge = next(f"Edge{i}" for i, e in enumerate(tip.Shape.Edges, 1) if type(e.Curve).__name__ == "Line" and e.Length > 30)
    for name, zoom in (("home", 1), ("nearer", .75), ("filled", .3)):
        camera.home(0); yield 60
        Gui.Selection.clearSelection(); Gui.Selection.addSelection(d.Name, body.Name, f"{tip.Name}.{edge}")
        flows.run("PartDesign_Fillet"); yield 900
        camera.zoom(zoom); yield 200
        grab("fillet-" + name)
        g = box.geometry()
        if name == "home":
            check("the box is beside the part", box.isVisible() and clear(), g)
        if name == "filled":
            check("no room beside it: the box is at the bottom", g.bottom() < shell.nav.y() and g.bottom() > shell.nav.y() - 30, (g, shell.nav.geometry()))
        t0 = time.perf_counter()
        for _ in range(20):
            box.place()
        log("place ms", (time.perf_counter() - t0) * 50)
        check("found quickly", (time.perf_counter() - t0) * 50 < 12)
        shell.card.reject(); yield 500
    camera.home(0); yield 60
    Gui.Selection.clearSelection(); Gui.Selection.addSelection(d.Name, r["e5"].Name)
    flows.run("y.extrude"); yield 900
    grab("extrude")
    check("so it is for a new step", box.isVisible() and (clear() or shell.stage.width() < 900), box.geometry())      # a small window may have no free place
    shell.card.reject(); yield 400


test(job)
