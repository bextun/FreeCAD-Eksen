"""The card of a cutting operation opened and closed many times over. FreeCAD's own panel sometimes failed to open again, or crashed,
because Python handed out dead parts of the last one; see cards.sweep, cards.tidy and words._Closed."""
from kit import *
import time


def job():
    from freecad.eksen import flows, jobs
    from freecad.eksen.shell import shell
    import sample_part
    watch_modal("ok"); d, b, r = sample_part.build(); yield 300
    flows.run("CAM_Job"); yield 2500
    shell.card.accept(); yield 600
    flows.run("CAM_Profile"); yield 1000
    shell.card.accept(); yield 900
    op = jobs.job().Operations.Group[0]
    n = missing = 0
    end = time.time() + 26
    while time.time() < end:
        Gui.activeDocument().setEdit(op); yield 200
        junk = [QtCore.QObject() for _ in range(300)]; del junk     # moves things about in memory
        n += 1
        missing += shell.card.dialog is None
        shell.card.reject(); yield 90
    check(f"all of {n} cards opened", missing == 0, missing)
    check("without errors", not errors(), errors()[:3])


test(job)
