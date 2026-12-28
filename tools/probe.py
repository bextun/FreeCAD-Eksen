"""Helpers for hidden runs: log, wait, shot, tree, start."""
import os, time, traceback
import FreeCAD as App, FreeCADGui as Gui
from PySide6 import QtCore, QtGui, QtWidgets, QtTest
C = os.environ["OUTDIR"]; T0 = float(os.environ["STARTED"])
import faulthandler
_crash = open(C + "/python.txt", "w")      # where Python was when FreeCAD fell over
try:
    faulthandler.enable(_crash)
except OSError:     # macOS does not let every program do this; the test itself needs nothing of it
    pass
_f = open(C + "/log.txt", "a" if os.environ.get("EKSEN_START") == "2" or os.environ.get("EKSEN_STEPS") else "w", buffering=1, encoding="utf-8")
def log(*a): _f.write(" ".join(str(x) for x in a) + "\n")
def elapsed(): return time.time() - T0
def wait(ms=50):
    l = QtCore.QEventLoop(); QtCore.QTimer.singleShot(ms, l.quit); l.exec()
def shot(name, w=None): wait(120); (w or Gui.getMainWindow()).grab().save(f"{C}/{name}.png")
def tree(w, d=0, depth=6, hidden=True):
    r = w.geometry(); t = ""
    for f in ("text", "title", "currentText", "value"):
        if hasattr(w, f):
            try: t += f" {f}={getattr(w, f)()!r}"[:60]
            except Exception: pass
    if hidden or w.isVisible():
        log("  " * d + f"{w.metaObject().className()} '{w.objectName()}' {r.width()}x{r.height()} {'G' if w.isVisible() else '-'}{t}")
        if d < depth:
            for c in w.children():
                if isinstance(c, QtWidgets.QWidget): tree(c, d + 1, depth, hidden)
def finish(k=0):
    _f.flush()
    if os.name == "nt":     # there os._exit still lets every library say goodbye, and the graphics driver of the tests crashes at it
        import ctypes
        ctypes.windll.kernel32.TerminateProcess(ctypes.c_void_p(-1), k)
    os._exit(k)
def start(job, ms=0):
    def g():
        try: job()
        except SystemExit: pass
        except Exception: log("ERROR", traceback.format_exc())
        finish()
    QtCore.QTimer.singleShot(ms, g)
def steps(gen, ms=700):
    """Like start, but for a generator that yields pauses in ms: every step runs from the main loop, as real input does."""
    it = [None]
    def go():
        try:
            if it[0] is None: it[0] = gen()
            QtCore.QTimer.singleShot(int(next(it[0]) or 0), go)
        except StopIteration: finish()
        except Exception: log("ERROR", traceback.format_exc()); log("REPORT", report()[-3000:]); finish(1)
    QtCore.QTimer.singleShot(ms, go)
def grab(name, w=None): (w or Gui.getMainWindow()).grab().save(f"{C}/{name}.png")
def report():
    r = Gui.getMainWindow().findChild(QtWidgets.QTextEdit, "Report view")
    return "\n".join(l for l in r.toPlainText().splitlines() if "portal" not in l and "Migrating" not in l) if r else ""
def move(gl, x, y, buttons=QtCore.Qt.MouseButton.NoButton):
    p = QtCore.QPointF(x, y)
    QtWidgets.QApplication.sendEvent(gl, QtGui.QMouseEvent(QtCore.QEvent.Type.MouseMove, p, QtCore.QPointF(gl.mapToGlobal(p.toPoint())), QtCore.Qt.MouseButton.NoButton, buttons, QtCore.Qt.KeyboardModifier.NoModifier))
def watch_modal(press=None):
    """Writes down every window that asks something, photographs it and closes it, so that a hidden run never hangs."""
    n = [0]
    def look():
        w = QtWidgets.QApplication.activeModalWidget()
        if w is None: return
        n[0] += 1
        text = [l.text() for l in w.findChildren(QtWidgets.QLabel) if l.text()][:4]
        log("MODAL", type(w).__name__, w.metaObject().className(), repr(w.windowTitle()), text, [b.text() for b in w.findChildren(QtWidgets.QPushButton)])
        w.grab().save(f"{C}/modal{n[0]}.png")
        (w.accept if press == "ok" else w.reject)()
    t = QtCore.QTimer(QtWidgets.QApplication.instance()); t.setInterval(900); t.timeout.connect(look); t.start()
    return t
