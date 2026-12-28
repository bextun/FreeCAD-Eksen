"""Helpers for the tests: real mouse and key events, and checks that are counted."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
from probe import *     # noqa
import probe

Qt = QtCore.Qt
LB, RB, MB, NO = Qt.MouseButton.LeftButton, Qt.MouseButton.RightButton, Qt.MouseButton.MiddleButton, Qt.KeyboardModifier.NoModifier
SHIFT, CTRL = Qt.KeyboardModifier.ShiftModifier, Qt.KeyboardModifier.ControlModifier
T = QtTest.QTest
bad = []


def check(name, ok, *more):
    log(("ok    " if ok else "FAIL  ") + name, *(more if not ok else ()))
    if not ok:
        bad.append(name)


def near(name, a, b, eps=1e-3):
    check(name, abs(float(a) - float(b)) <= eps, a, "instead of", b)


def pt(x, y):
    return QtCore.QPoint(round(x), round(y))


def click(w, x=None, y=None, button=LB, mods=NO):
    p = w.rect().center() if x is None else pt(x, y)
    T.mouseClick(w, button, mods, p)


def double(w, x, y):
    T.mouseClick(w, LB, NO, pt(x, y))
    T.mouseDClick(w, LB, NO, pt(x, y))


def drag(w, x0, y0, x1, y1, button=LB, mods=NO, n=6):
    T.mousePress(w, button, mods, pt(x0, y0))
    for i in range(1, n + 1):
        p = QtCore.QPointF(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n)
        QtWidgets.QApplication.sendEvent(w, QtGui.QMouseEvent(QtCore.QEvent.Type.MouseMove, p, QtCore.QPointF(w.mapToGlobal(p.toPoint())), Qt.MouseButton.NoButton, button, mods))
    T.mouseRelease(w, button, mods, pt(x1, y1))


def key(w, k, mods=NO):
    w.setFocus()
    T.keyClick(w, k, mods)


def popup():
    return QtWidgets.QApplication.activePopupWidget()


def pixel(p):
    """Where a point of the model is in the view (points of the widget)."""
    v = Gui.ActiveDocument.ActiveView
    from freecad.eksen.camera import dpr
    x, y = v.getPointOnViewport(p)
    return x / dpr(v), (v.getSize()[1] - y) / dpr(v)


def errors():
    """What our own code complained about, and Python errors of FreeCAD."""
    text = report()
    return [l for l in text.splitlines() if "Eksen," in l or "Traceback" in l]


def until(what, ms=3000):
    """yield from until(…): goes on as soon as it is true, on a slow computer later. The check after it says what is wrong if it never is."""
    while ms > 0 and not what():
        ms -= 50
        yield 50


def test(job, ms=600, layout="fusion"):
    """Most tests were written for the mouse and keys of Fusion."""
    def end():
        from freecad.eksen import layouts
        layouts.choose(layout)
        yield from job()
        e = errors()
        check("no errors in the report", not e, report()[-1500:])
        from freecad.eksen import core
        check("every text has its English", not core.misses, sorted(core.misses))
        log("RESULT", "FAILED " + ", ".join(bad) if bad else "PASSED")
    probe.steps(end, ms)
