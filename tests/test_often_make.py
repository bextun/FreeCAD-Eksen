"""The card of a cutting operation opened and closed many times over. FreeCAD's own panel sometimes failed to open again, or crashed,
because Python handed out dead parts of the last one; see cards.sweep, cards.tidy and words._Closed."""
from kit import *
import shiboken6, time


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

    def dead():
        return [type(w).__name__ for w in shiboken6.getAllValidWrappers() if not shiboken6.isValid(w)]
    left = []
    for _ in range(4):      # as on a slow computer: the next one opens before we had a quiet moment
        Gui.activeDocument().setEdit(op); yield 200
        shell.card.host.check.blockSignals(True)
        shell.card.reject()
        QtCore.QCoreApplication.sendPostedEvents(None, QtCore.QEvent.Type.DeferredDelete); yield 30
        left += dead()
        shell.card.host.check.blockSignals(False); shell.card.host.check(); yield 60
    check("Python gives out no dead part of a closed card", not left, left)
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
