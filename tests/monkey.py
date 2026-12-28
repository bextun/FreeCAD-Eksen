"""Uses the program without a plan: random clicks, keys, drags, tools, undo. After every step the window must still be whole.
    MONKEY=seed ADDON=1 tools/hidden.sh monkey-1 tests/monkey.py 60 1600x900
The log ends with what was done before something went wrong."""
from kit import *
import faulthandler
import random


def job():
    from freecad.eksen import commands, flows, layouts, ribbon, sample, settings, state
    from freecad.eksen.camera import camera
    from freecad.eksen.core import tr
    from freecad.eksen.events import bus
    from freecad.eksen.shell import shell
    seed = int(os.environ.get("MONKEY", "1"))
    dice, mw = random.Random(seed), Gui.getMainWindow()
    asked = watch_modal()
    layout = dice.choice(sorted(layouts.LAYOUTS))
    layouts.choose(layout)
    d, b, r = sample.build(tr=tr); yield 200
    camera.home(0); yield 100
    log("seed", seed, layout)
    direct = Qt.FindChildOption.FindDirectChildrenOnly

    class Trail(list):
        """Also on disk, for the day FreeCAD falls over."""
        def append(self, x):
            super().append(x)
            with open(C + "/trail.txt", "a", encoding="utf-8") as f:
                f.write(x + "\n")
    done = Trail()
    open(C + "/trail.txt", "w").close()

    def opened(vp):
        """What FreeCAD opens and closes, between the steps."""
        views = [str(v.getActiveObject("assembly")) for v in Gui.ActiveDocument.mdiViewsOfType("Gui::MDIView") if hasattr(v, "getActiveObject")] if Gui.ActiveDocument else []
        with open(C + "/trail.txt", "a", encoding="utf-8") as f:
            f.write(f"      {'open ' + vp.TypeId if vp is not None else 'closed'}  assembly {views}\n")
    bus.editing.connect(opened)
    ids = [i for _, _, _, groups in ribbon.TABS for g in groups for i in (g[1] + " " + g[2]).split() if i != "-" and not i.startswith(("CAM_", "y.slicer", "y.stl", "y.3mf", "y.face"))]
    LETTERS = [getattr(Qt.Key, f"Key_{c}") for c in "ABCDEFGHIKLMNPRSTUVXYZ01234567"] + [Qt.Key.Key_Escape, Qt.Key.Key_Tab, Qt.Key.Key_Space, Qt.Key.Key_Return, Qt.Key.Key_F6, Qt.Key.Key_Home, Qt.Key.Key_Delete]

    def spot():
        gl = shell.hands.gl
        return gl, dice.randint(20, max(21, gl.width() - 20)), dice.randint(20, max(21, gl.height() - 20))

    def on_part():
        gl = shell.hands.gl
        return gl, dice.randint(gl.width() // 3, 2 * gl.width() // 3), dice.randint(gl.height() // 4, 3 * gl.height() // 4)

    def act():
        have = shell.hands.gl is not None
        n = dice.random()
        if n < .3 and have:
            at = on_part() if dice.random() < .8 else spot()
            done.append(f"click {at[1:]}"); click(*at, mods=CTRL if dice.random() < .2 else NO)
        elif n < .36 and have:
            at = on_part(); done.append(f"right click {at[1:]}"); click(*at, button=RB)
            if shell.ring.isVisible():
                click(shell.stage.window(), *(shell.ring.pos() + QtCore.QPoint(dice.randint(0, 300), dice.randint(0, 300))).toTuple())
        elif n < .45 and have:
            a, c, button, mods = spot(), spot(), dice.choice((LB, RB, MB)), dice.choice((NO, NO, SHIFT, CTRL))
            done.append(f"drag {button.name} {mods} {a[1:]} {c[1:]}"); drag(a[0], *a[1:], *c[1:], button=button, mods=mods)
        elif n < .62 and shell.hands.viewer is not None:
            k, mods = dice.choice(LETTERS), dice.choice((NO, NO, NO, NO, SHIFT))
            done.append(f"key {mods} {k.name}"); key(QtWidgets.QApplication.focusWidget() or shell.hands.viewer, k, mods)
        elif n < .82:
            i = dice.choice(ids); done.append(f"tool {i}"); commands.trigger(i)
        elif n < .86:
            t = dice.choice(ribbon.TABS)[0]; done.append(f"tab {t}"); shell.ribbon.pick(t)
        elif n < .91:
            i = dice.choice(("Std_Undo", "Std_Undo", "Std_Redo")); done.append(i); commands.trigger(i)
        elif n < .94:
            done.append("theme"); commands.trigger("y.theme")
        elif n < .97:
            done.append("card"); (shell.card.accept if dice.random() < .5 else shell.card.reject)()
        else:
            layouts.choose(dice.choice(sorted(layouts.LAYOUTS))); done.append(f"layout {layouts.current().id}")

    def whole():
        """What must be true whatever was done."""
        wrong = []
        parts = [w.objectName() for c in (QtWidgets.QDockWidget, QtWidgets.QToolBar) for w in mw.findChildren(c, options=direct) if w.isVisible() and not w.isFloating() and not w.property("eksenKeep")]
        if parts or shell.box.width() != mw.width():
            wrong.append(f"FreeCAD's parts in the window: {parts} {shell.box.width()} of {mw.width()}")
        dock = shell.card.host.dock
        if dock.parentWidget() is not shell.card.native or dock.isHidden():
            wrong.append("the task panel is not in the card")
        open_ = bool(Gui.Control.activeDialog())
        if open_ != (shell.card.dialog is not None):
            wrong.append(f"a step is open: {open_}, the card knows: {shell.card.dialog is not None}; {state.open_object()}, host {shell.card.host.current} {shell.card.host.key} {shell.card.host.busy}, buttons {shell.card.host._buttons(shell.card.host.view.currentWidget())}, pages {shell.card.host.view.currentIndex()} of {shell.card.host.view.count()}")
        if shell.value.isVisible() and shell.card.dialog is None:
            wrong.append("a value box without a step")
        if open_ and shell.card.dialog is not None and not shell.card.isVisible() and not shell.value.isVisible() and not (shell.card.folded and shell.card.panel is not None):
            wrong.append("an open step that nobody can see")
        if shell.card.isVisible() and not shell.stage.rect().contains(shell.card.geometry()):
            wrong.append(f"the card is outside: {shell.card.geometry()} {shell.stage.rect()}")
        if shell.mdi.geometry() != shell.stage.rect():
            wrong.append("the view does not fill its room")
        if QtWidgets.QApplication.overrideCursor() is not None and shell.hands.hold is None:
            wrong.append(f"the mouse pointer is stuck: {QtWidgets.QApplication.overrideCursor().shape()}")
        return wrong

    stuck = open(C + "/stuck.txt", "w")
    seen, end, steps_, faults = len(errors()), time.time() + float(os.environ.get("MONKEY_S", "38")), 0, 0
    slow = []
    while time.time() < end and faults < 3:
        t = time.perf_counter()
        faulthandler.dump_traceback_later(6, file=stuck)       # a step that takes longer than this is written down with its place
        act()
        t = time.perf_counter() - t
        if t > .7:
            slow.append((round(t * 1000), done[-1]))
        steps_ += 1
        yield dice.choice((10, 40, 120))
        p = popup()
        if p is not None:
            p.close()
        shell.palette.close(); settings.close()
        if not App.listDocuments():
            sample.build(tr=tr); yield 200
        bad_ = whole()
        if bad_:
            yield 350; yield 60     # the second one comes after everything that was due meanwhile
            bad_ = whole()       # some things take a moment
            if bad_:
                yield 2500
                bad_ = [x + " (for 3 s)" for x in whole()]
        e = errors()
        if len(e) > seen:
            bad_.append("errors: " + " | ".join(x.strip() for x in report().splitlines()[-8:])[:900]); seen = len(e)
        if bad_:
            faults += 1
            check(f"after {steps_} steps", False, *bad_, "\n      before that:", "; ".join(done[-7:]))
            grab(f"fault{faults}")
            if shell.card.dialog is not None:
                shell.card.reject(); yield 200
    log(steps_, "steps; slow ones:", *sorted(slow, reverse=True)[:6])


test(job, layout="fusion")
