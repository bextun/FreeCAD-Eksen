"""Numbers for speed; runs in plain FreeCAD as well (without ADDON)."""
from probe import *
import resource


def job():
    t0 = float(os.environ["STARTED"]); log("start_s %.2f" % (time.time() - t0))
    import sample_part
    t = time.perf_counter(); d, b, r = sample_part.build(); log("part_ms %.0f" % ((time.perf_counter() - t) * 1000)); yield 500
    v = Gui.ActiveDocument.ActiveView; v.viewIsometric(); v.fitAll(); yield 400
    from pivy import coin
    cam = v.getCameraNode(); q = QtWidgets.QApplication
    gl = v.graphicsView().viewport()
    base = cam.orientation.getValue(); best = []
    for _ in range(3):
        t = time.perf_counter()
        for i in range(60):
            cam.orientation.setValue(coin.SbRotation(coin.SbVec3f(0, 0, 1), i * .05) * base); gl.repaint(); q.processEvents()
        best.append((time.perf_counter() - t) / 60 * 1000); yield 50
    log("turn_ms_per_frame %.2f" % min(best))
    t = time.perf_counter()
    for i in range(5): d.getObject("Taban").Length = 12 + i % 2; d.recompute(); q.processEvents()
    log("change_ms %.0f" % ((time.perf_counter() - t) / 5 * 1000)); yield 200
    log("memory_mb %.0f" % (int(open("/proc/self/statm").read().split()[1]) * 4096 / 1e6))
    if "freecad.eksen" in __import__("sys").modules:
        from freecad.eksen import flows
        from freecad.eksen.shell import shell
        t = time.perf_counter(); shell.palette.open(); q.processEvents(); log("search_open_ms %.0f" % ((time.perf_counter() - t) * 1000))
        t = time.perf_counter()
        for w in ("yu", "yuv", "yuva", "yuvar", "yuvarl"): shell.palette.line.setText(w); shell.palette.fill()
        log("search_ms %.1f" % ((time.perf_counter() - t) / 5 * 1000)); shell.palette.close(); yield 50
        for _ in range(2):
            t = time.perf_counter(); flows.run("y.theme"); q.processEvents(); log("theme_ms %.0f" % ((time.perf_counter() - t) * 1000)); yield 300


steps(job, 0)
