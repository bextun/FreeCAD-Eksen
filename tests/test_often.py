"""Cards opened and closed many times over: every one opens, and closed ones do not pile up in memory.
FreeCAD's Python panels outlive their windows; a field left over from one of them is what made the next one fail or FreeCAD crash."""
from kit import *
import gc
import time

import shiboken6


def job():
    from freecad.eksen import flows
    from freecad.eksen.shell import shell
    import sample_part
    d, b, r = sample_part.build(); yield 300
    d.saveAs(C + "/Ayak.FCStd"); a = flows.jobs.assembly(); yield 300
    for i in (0, 1):
        l = a.newObject("App::Link", "Ayak"); l.LinkedObject = b; l.Placement.Base = App.Vector(200 * i, 0, 0)
    d.recompute(); yield 300
    joints = ["Assembly_CreateJoint" + x for x in ("Fixed", "Revolute", "Slider", "Ball", "Distance", "Gears", "Belt", "Screw", "RackPinion", "Angle")]
    n = missing = 0
    end = time.time() + 22
    while time.time() < end:                    # quicker than anyone clicks
        for id in joints:
            Gui.Selection.clearSelection(); flows.run(id); yield 60
            n += 1
            missing += not Gui.Control.activeDialog()
            shell.card.reject(); yield 40
    check(f"all of {n} cards opened", missing == 0, missing)
    left = []
    for id in joints[:4]:
        flows.run(id); yield 250
        shell.card.reject(); yield 400
        gc.collect()
        left.append(sum(isinstance(o, QtWidgets.QWidget) and not shiboken6.isValid(o) for o in gc.get_objects()))
    check("closed cards do not pile up in memory", left[-1] - left[0] <= 2 * len(left), left)       # FreeCAD itself keeps one field of each


test(job)
