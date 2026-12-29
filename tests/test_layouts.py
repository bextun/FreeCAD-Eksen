"""Every program people come from: its mouse, its keys, and what the left button does on empty space."""
import functools
import math

from kit import *

ALT = Qt.KeyboardModifier.AltModifier
# What FreeCAD 26.3 itself does in each of its mouse styles: measured without Eksen, one movement after the other. "M>L": first the one, then the other as well.
NATIVE = {
    "CAD": "M=pan Alt+M=pan Shift+R=orbit Ctrl+R=pan M>L=orbit M>R=orbit Ctrl+Shift+R=zoom",
    "Blender": "M=orbit Shift+M=pan Ctrl+M=zoom Alt+M=orbit M>L=orbit M>R=orbit L>R=pan Ctrl+Shift+R=zoom",
    "Gesture": "L=orbit Ctrl+L=orbit M=pan Shift+M=pan Ctrl+M=pan Alt+M=pan R=pan Shift+R=pan Ctrl+R=pan Alt+R=pan M>L=pan M>R=pan L>R=roll Ctrl+Shift+M=pan Ctrl+Shift+R=pan",
    "MayaGesture": "Alt+L=orbit M=pan Shift+M=pan Ctrl+M=pan Alt+M=pan Alt+R=zoom M>L=pan M>R=pan Ctrl+Shift+M=pan",
    "OpenCascade": "Ctrl+L=zoom M=pan Ctrl+M=pan Alt+M=pan Ctrl+R=orbit M>L=pan M>R=orbit",
    "Inventor": "L=orbit Alt+L=orbit M=pan Ctrl+M=zoom Alt+M=pan M>L=zoom M>R=pan Ctrl+Shift=pan Ctrl+Shift+R=zoom",
    "OpenSCAD": "L=orbit Alt+L=orbit M=zoom Shift+M=zoom Alt+M=zoom R=pan Shift+R=zoom Alt+R=pan M>L=zoom M>R=orbit L>R=orbit",
    "Revit": "M=pan Shift+M=orbit Ctrl+M=zoom Alt+M=pan M>L=orbit M>R=orbit L>R=pan Ctrl+Shift+R=zoom",
    "SiemensNX": "M=orbit Shift+M=pan Ctrl+M=orbit Alt+M=orbit M>L=zoom M>R=pan Ctrl+Shift+M=pan",
    "SolidWorks": "M=orbit Shift+M=zoom Ctrl+M=pan Alt+M=orbit M>L=orbit M>R=orbit",
    "TinkerCAD": "M=pan Alt+M=pan R=orbit Alt+R=orbit M>L=pan M>R=pan",
    "Touchpad": "Shift+M=pan Alt+M=orbit Shift=pan Alt=orbit Ctrl+Shift=zoom Ctrl+Shift+M=zoom",
}


def job():
    from freecad.eksen import commands, core, layouts, state
    from freecad.eksen.camera import camera
    from freecad.eksen.shell import shell
    import sample_part
    d, b, r = sample_part.build(); yield 300
    v, gl, nav = shell.hands.viewer, shell.hands.gl, shell.nav
    done = []
    hook = commands._hook
    commands.set_hook(lambda id, value=None: done.append(id))

    def look():
        cam = camera.node()
        return camera.rotation(cam), camera.target(cam), camera.height(cam)

    def moved(button, mods=NO, a=(60, 60), z=(140, 110)):
        """What a drag does with the view."""
        r0, t0, h0 = look()
        drag(gl, *a, *z, button=button, mods=mods)
        r1, t1, h1 = look()
        inplane = abs((t1 - t0).dot(r1.multVec(App.Vector(0, 0, 1)))) < 1e-3
        what = "zoom" if abs(h1 / h0 - 1) > 1e-3 else "orbit" if r0.inverted().multiply(r1).Angle > 1e-3 else "pan" if (t1 - t0).Length > 1e-3 else ""
        if what == "orbit" and r0.multVec(App.Vector(0, 0, 1)).getAngle(r1.multVec(App.Vector(0, 0, 1))) < 1e-4:
            what = "roll"
        return what if what != "pan" or inplane else "odd pan"

    want = {
        "easy": {(MB, NO): "pan", (MB, SHIFT): "orbit", (LB, NO): "orbit"}, "fusion": {(MB, NO): "pan", (MB, SHIFT): "orbit", (LB, NO): ""},
        "solidworks": {(MB, NO): "orbit", (MB, CTRL): "pan", (MB, SHIFT): "zoom", (MB, ALT): "roll", (LB, NO): ""}, "inventor": {(MB, NO): "pan", (MB, SHIFT): "orbit"},
        "onshape": {(RB, NO): "orbit", (MB, NO): "pan", (RB, CTRL): "pan", (LB, NO): ""}, "blender": {(MB, NO): "orbit", (MB, SHIFT): "pan", (MB, CTRL): "zoom"},
        "sketchup": {(MB, NO): "orbit", (MB, SHIFT): "pan"}, "tinkercad": {(RB, NO): "orbit", (MB, NO): "pan", (RB, SHIFT): "pan", (LB, CTRL): "orbit"},
        "slicer": {(LB, NO): "orbit", (RB, NO): "pan", (MB, NO): "pan"}, "freecad": {(MB, NO): "pan", (RB, SHIFT): "orbit", (RB, CTRL): "pan", (LB, NO): ""}}
    check("all programs are tested", set(want) == set(layouts.LAYOUTS))
    for id, table in want.items():
        layouts.choose(id)
        camera.home(0); yield 60
        got = {k: moved(*k) for k in table}
        Gui.Selection.clearSelection()
        check(f"{id}: the mouse", got == table, {str(k): (got[k], table[k]) for k in table if got[k] != table[k]})
        # a right click brings the ring everywhere, also where the button moves the view
        T.mousePress(gl, RB, NO, pt(600, 300)); yield 30
        T.mouseRelease(gl, RB, NO, pt(600, 300)); yield 60
        check(f"{id}: a right click opens the ring", shell.ring.isVisible())
        shell.ring.close()
        T.mousePress(gl, RB, NO, pt(600, 300)); yield 330
        turns = layouts.mouse()["R"] != "ring"
        check(f"{id}: the button held still as well", shell.ring.isVisible() and shell.ring.pulling != turns)
        T.mouseRelease(gl, RB, NO, pt(600, 300)); yield 30
        check(f"{id}: let go in place it stays", shell.ring.isVisible())
        shell.ring.close()
        if turns:       # whoever thinks for a moment before pulling wants to move the view, and not to start a command
            r0, t0, h0 = look()
            T.mousePress(gl, RB, NO, pt(600, 300)); yield 330
            for i in range(1, 9):
                move(gl, 600 + 12 * i, 300 + 6 * i, RB)
            got = "orbit" if r0.inverted().multiply(look()[0]).Angle > .1 else "pan" if (look()[1] - t0).Length > 1 else ""
            hidden = not shell.ring.isVisible()
            T.mouseRelease(gl, RB, NO, pt(696, 348)); yield 60
            check(f"{id}: held still and then pulled it moves the view", got == layouts.mouse()["R"] and hidden and not shell.ring.isVisible() and not done, got, hidden, done)
            camera.home(0); yield 40
        # what is chosen by a click
        Gui.Selection.clearSelection()
        x, y = pixel(App.Vector(0, 0, 58))
        click(gl, x, y); yield 60
        check(f"{id}: a click chooses", bool(Gui.Selection.getSelection()))
        click(gl, 50, 50); yield 60
        check(f"{id}: a click on empty space lets go", not Gui.Selection.getSelection())

    # the left button turns the view wherever it takes hold; a click still chooses, and twice is twice
    for id, own in (("easy", None), ("slicer", None), ("freecad", "Gesture"), ("freecad", "Inventor")):
        layouts.choose(id, own); camera.home(0); Gui.Selection.clearSelection(); yield 60
        x, y = pixel(App.Vector(0, 0, 58))
        check(f"{own or id}: the left button on the part turns it", moved(LB, a=(x, y), z=(x + 80, y + 30)) == "orbit" and not Gui.Selection.getSelection())
        camera.home(0); yield 60
        click(gl, x, y); yield 60
        check(f"{own or id}: and a click chooses", bool(Gui.Selection.getSelection()))
        Gui.Selection.clearSelection()
    layouts.choose("freecad", "CAD")

    # FreeCAD's twelve styles do what they do in FreeCAD
    kinds, buttons, none = QtCore.QEvent.Type, {"L": LB, "M": MB, "R": RB}, Qt.MouseButton.NoButton
    held = {"Shift": SHIFT, "Ctrl": CTRL, "Alt": ALT}

    def send(kind, i, button, down, mods):
        p = QtCore.QPointF(60 + 9 * i, 420 - 7 * i)
        QtWidgets.QApplication.sendEvent(gl, QtGui.QMouseEvent(kind, p, QtCore.QPointF(gl.mapToGlobal(p.toPoint())), button, down, mods))

    def does(way):
        *mods, last = way.split("+")
        press = [buttons[b] for b in last.split(">")] if last[0] in buttons and last not in held else []
        mods = [held[m] for m in (mods if press else [*mods, last])]
        mods, down = functools.reduce(lambda a, b: a | b, mods, NO), none
        send(kinds.MouseMove, 0, none, none, mods if not press else NO)
        r0, t0, h0 = look()
        for b in press:
            down |= b; send(kinds.MouseButtonPress, 0, b, down, mods)
        for i in range(1, 9):
            send(kinds.MouseMove, i, none, down, mods)
        r1, t1, h1 = look()
        for b in reversed(press):
            down &= ~b; send(kinds.MouseButtonRelease, 8, b, down, mods)
        send(kinds.MouseMove, 8, none, none, NO)
        shell.ring.close()
        same = r0.multVec(App.Vector(0, 0, 1)).getAngle(r1.multVec(App.Vector(0, 0, 1))) < 1e-4
        return "zoom" if abs(h1 / h0 - 1) > 1e-3 else ("roll" if same else "orbit") if r0.inverted().multiply(r1).Angle > 1e-3 else "pan" if (t1 - t0).Length > 1e-3 else ""
    check("all of FreeCAD's styles are tested", set(NATIVE) == set(layouts.FREECAD) == set(layouts.ALSO))
    for style, text in NATIVE.items():
        layouts.choose("freecad", style); yield 20
        other = {}
        for way, want_ in (x.rsplit("=", 1) for x in text.split()):
            camera.home(0)
            got = does(way); yield 5
            if got != want_:
                other[way] = (got, want_)
        check(f"FreeCAD's {style}: every movement does what it does there", not other, other)
    Gui.Selection.clearSelection()
    # whoever only looks around finds the own mouse again
    layouts.choose("freecad", "Blender"); view = App.ParamGet("User parameter:BaseApp/Preferences/View"); view.SetBool("InvertZoom", False)
    layouts.choose("fusion"); near_ = view.GetBool("InvertZoom", False); layouts.choose("freecad")
    check("back at FreeCAD's mouse it is the one that was there", layouts.style() == "Blender" and near_ and not view.GetBool("InvertZoom", True), layouts.style(), near_)
    view.SetBool("InvertZoom", True)

    # like a ball in the hand, as in FreeCAD; or with the bottom at the bottom
    horizon = lambda: abs(look()[0].multVec(App.Vector(1, 0, 0)).z)        # noqa: E731
    camera.home(0); drag(gl, 60, 60, 460, 60, button=MB, n=10)
    check("FreeCAD's mouse turns to every side", layouts.free() and horizon() > .1, horizon())
    camera.home(0); drag(gl, 60, 60, 60, 560, button=MB, n=10)
    check("and over the pole", look()[0].multVec(App.Vector(0, 1, 0)).z < -.02, look()[0])
    core.set_pref("Orbit", "level"); camera.home(0); drag(gl, 60, 60, 460, 60, button=MB, n=10)
    check("unless one says otherwise", horizon() < 1e-4)
    layouts.choose("blender"); camera.home(0); drag(gl, 60, 60, 460, 60, button=MB, n=10)
    check("in the other programs the model stays upright", not layouts.free() and horizon() < 1e-4)
    core.set_pref("Orbit", "free"); camera.home(0); drag(gl, 60, 60, 460, 60, button=MB, n=10)
    check("where one can have it free as well", horizon() > .1)
    core.params().RemString("Orbit"); camera.home(0)

    # how fast it turns
    def degrees(px=100):
        r0 = look()[0]
        drag(gl, 60, 60, 60 + px, 60, button=MB, mods=SHIFT, n=10)
        return math.degrees(r0.inverted().multiply(look()[0]).Angle)
    layouts.choose("fusion"); camera.home(0); yield 60
    got = []
    for way in ("slow", "even", "fast"):
        core.set_pref("TurnSpeed", way); got.append(degrees())
    core.params().RemString("TurnSpeed")
    check("three speeds of turning", all(abs(a - b) < .5 for a, b in zip(got, (24, 40, 60))), got)
    layouts.choose("freecad", "Revit"); camera.home(0); yield 60
    check("with FreeCAD's mouse about as fast as FreeCAD", abs(degrees() - 25) < .5)
    layouts.choose("freecad", "CAD")

    # keys
    KEY = Qt.Key
    keys = {"fusion": ((KEY.Key_E, NO, "y.extrude"), (KEY.Key_Q, NO, "y.extrude"), (KEY.Key_L, NO, "y.line"), (KEY.Key_C, NO, "Sketcher_CreateCircle"), (KEY.Key_F6, NO, "Std_ViewFitAll")),
            "solidworks": ((KEY.Key_F, NO, "Std_ViewFitAll"), (KEY.Key_1, CTRL, "Std_ViewFront"), (KEY.Key_7, CTRL, "y.home"), (KEY.Key_Space, NO, "y.views"), (KEY.Key_Return, NO, "y.repeat")),
            "inventor": ((KEY.Key_S, NO, "y.sketch"), (KEY.Key_R, NO, "y.revolve"), (KEY.Key_F4, NO, "y.orbit"), (KEY.Key_Home, NO, "Std_ViewFitAll")),
            "onshape": ((KEY.Key_E, SHIFT, "y.extrude"), (KEY.Key_S, SHIFT, "y.sketch"), (KEY.Key_F, NO, "Std_ViewFitAll"), (KEY.Key_N, NO, "Std_AlignToSelection"), (KEY.Key_BracketLeft, NO, "Std_Measure")),
            "blender": ((KEY.Key_G, NO, "y.move"), (KEY.Key_1, Qt.KeyboardModifier.KeypadModifier, "Std_ViewFront"), (KEY.Key_1, CTRL | Qt.KeyboardModifier.KeypadModifier, "Std_ViewRear"), (KEY.Key_Tab, NO, "y.edit"), (KEY.Key_A, SHIFT, "y.shapes")),
            "sketchup": ((KEY.Key_P, NO, "y.extrude"), (KEY.Key_Z, SHIFT, "Std_ViewFitAll"), (KEY.Key_T, NO, "Std_Measure")),
            "tinkercad": ((KEY.Key_F, NO, "Std_ViewFitAll"), (KEY.Key_A, NO, "y.shapes"), (KEY.Key_M, NO, "PartDesign_Mirrored")),
            "slicer": ((KEY.Key_0, NO, "y.home"), (KEY.Key_E, NO, "y.extrude")), "easy": ((KEY.Key_C, NO, "PartDesign_Chamfer"), (KEY.Key_K, NO, "y.sketch")),
            "freecad": ((KEY.Key_E, NO, "y.extrude"), (KEY.Key_Space, NO, "y.visible"))}
    for id, table in keys.items():
        layouts.choose(id)
        for k, mods, wanted in table:
            done.clear()
            key(v, k, mods); yield 30
            check(f"{id}: {layouts.shown(wanted)} starts {wanted}", done == [wanted], done)
    # the buttons under the model have keys as well, where the program leaves them free
    bar = {"fusion": ((KEY.Key_O, NO, "y.orbit"), (KEY.Key_P, NO, "y.pan"), (KEY.Key_G, NO, "y.grid"), (KEY.Key_W, NO, "y.look")),
           "blender": ((KEY.Key_Z, NO, "y.look"), (KEY.Key_O, NO, "y.orbit"), (KEY.Key_P, NO, "y.pan"), (KEY.Key_G, NO, "y.move")),
           "freecad": ((KEY.Key_O, SHIFT, "y.orbit"), (KEY.Key_P, SHIFT, "y.pan"), (KEY.Key_G, SHIFT, "y.grid"), (KEY.Key_W, SHIFT, "y.look"))}
    for id, table in bar.items():
        layouts.choose(id); yield 60
        for k, mods, wanted in table:
            done.clear(); key(v, k, mods); yield 30
            check(f"{id}: {layouts.shown(wanted)} starts {wanted}", done == [wanted], done)
        check(f"{id}: the bar tells its keys", all(b.tip[2] == commands.get(c).key for b, c in nav.keys) and nav.orbit.tip[2], [b.tip[2] for b, _ in nav.keys])
    layouts.choose("onshape")
    # the numbers of the keys 1 and E on this system
    one, letter = ((0, 18), (0, 14)) if sys.platform == "darwin" else ((2, 0), (18, 0)) if sys.platform == "win32" else ((10, 0), (26, 0))
    e = QtGui.QKeyEvent(QtCore.QEvent.Type.KeyPress, KEY.Key_Exclam, SHIFT, *one, 0, "!")
    check("Shift and a digit are known by their place", layouts.pressed(e) == "Shift+1", layouts.pressed(e))
    e = QtGui.QKeyEvent(QtCore.QEvent.Type.KeyPress, 0x0423, NO, *letter, 0, "у")
    check("a Russian keyboard as well", layouts.pressed(e) == "E", layouts.pressed(e))

    # own choices on top
    layouts.choose("fusion")
    layouts.set_left("orbit"); camera.home(0); yield 40
    check("the left button turns the view when one says so", moved(LB) == "orbit")
    x, y = pixel(App.Vector(0, 0, 58))
    check("from a face as well, and nothing is chosen by it", moved(LB, a=(x, y), z=(x + 60, y + 40)) == "orbit" and not Gui.Selection.getSelection())
    layouts.set_left("pan")
    check("or moves it", moved(LB) == "pan")
    layouts.set_key("y.extrude", "Z")
    done.clear(); key(v, KEY.Key_Z); yield 30
    check("an own key", done == ["y.extrude"] and commands.get("y.extrude").key == "Z", done)
    done.clear(); key(v, KEY.Key_E); yield 30
    check("the old one is free then", "y.extrude" not in done, done)
    layouts.set_key("y.move", "Z")
    check("a key has one owner", commands.get("y.extrude").key == "" and commands.get("y.move").key == "Z")
    layouts.reset_keys()
    check("back again", commands.get("y.extrude").key == "E")
    check("the ribbon says it", next(t for t in shell.ribbon.page.tools() if t.cmd.id == "y.extrude").tip[2] == "E")

    # a mouse of one's own: one thing changes, all the rest stays
    layouts.choose("solidworks")
    before = layouts.mouse()
    layouts.change("L", "pan"); camera.home(0); yield 40
    check("one thing is different", layouts.current().id == "solidworks" and layouts.changed() and layouts.mouse() == {**before, "L": "pan"}, layouts.mouse())
    check("it does what was chosen", moved(LB) == "pan" and moved(MB) == "orbit" and moved(MB, CTRL) == "pan")
    done.clear(); key(v, KEY.Key_F); yield 30
    check("the keys stay", done == ["Std_ViewFitAll"], done)
    layouts.change("M", "none"); layouts.change("Shift+M", "orbit"); camera.home(0); yield 40
    check("a button may do nothing", moved(MB) == "" and moved(MB, SHIFT) == "orbit")
    layouts.set_left("box")
    check("the switch for the left button changes it, too", layouts.changed() and layouts.mouse()["L"] == "box" and moved(LB) == "")
    layouts.choose("own")
    own = layouts.mouse()
    layouts.choose("fusion"); layouts.begin_again()
    check("another program", moved(MB) == "pan" and layouts.mouse() != own)
    layouts.choose("own")
    check("one's own is kept", layouts.mouse() == own and moved(MB, SHIFT) == "orbit" and layouts.current().base == "solidworks")

    # someone chooses a style in FreeCAD's own settings
    App.ParamGet("User parameter:BaseApp/Preferences/View").SetString("NavigationStyle", "Gui::GestureNavigationStyle"); yield 80
    check("FreeCAD's own settings count", layouts.current().id == "freecad" and layouts.style() == "Gesture" and moved(LB) == "orbit" and moved(RB) == "pan")
    layouts.choose("freecad", "Touchpad"); camera.home(0); yield 40
    r0 = look()
    for i in range(6):
        QtWidgets.QApplication.sendEvent(gl, QtGui.QMouseEvent(QtCore.QEvent.Type.MouseMove, QtCore.QPointF(100 + 9 * i, 100), QtCore.QPointF(gl.mapToGlobal(pt(100 + 9 * i, 100))), Qt.MouseButton.NoButton, Qt.MouseButton.NoButton, ALT))
    check("the touch pad style turns with Alt alone", r0[0].inverted().multiply(look()[0]).Angle > .01)

    # in a sketch the sheet stays flat, and points can still be pulled
    commands.set_hook(hook)
    layouts.choose("easy")
    shell.flows.edit(r["e1"]); yield 700
    check("in a sketch an empty drag moves the sheet", moved(LB, a=(40, 40), z=(120, 90)) == "pan")
    x, y = pixel(r["e1"].getGlobalPlacement().multVec(r["e1"].Geometry[0].EndPoint))
    check("on a point it does not", moved(LB, a=(x, y), z=(x, y)) == "")
    shell.flows.finish(); yield 300


test(job)
