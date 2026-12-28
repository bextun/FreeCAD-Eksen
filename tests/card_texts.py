"""Opens every card of a tab and writes down all its texts, to find what is still English.
ADDON=1 tools/hidden.sh texts-make tests/card_texts.py 90 1600x900"""
from kit import *
import json


def job():
    from freecad.eksen import commands, flows, ribbon, state
    from freecad.eksen.shell import shell
    import sample_part
    tab, out = os.environ["OUTDIR"].rsplit("-", 1)[-1], {}
    mw = Gui.getMainWindow()

    def read(root, name):
        # Walks through every field, which the add-on itself must never do (see cards.Dialog): now and then a joint card will not open here.
        for w in [root] + root.findChildren(QtWidgets.QWidget):
            try:
                t = [w.toolTip(), w.placeholderText() if hasattr(w, "placeholderText") else ""]
                if isinstance(w, QtWidgets.QComboBox):
                    t += [w.itemDelegate().displayText(w.itemText(i), w.locale()) if w.property("eksenWords") else w.itemText(i) for i in range(w.count())]
                elif isinstance(w, QtWidgets.QTabWidget):
                    t += [w.tabText(i) for i in range(w.count())] + [w.tabToolTip(i) for i in range(w.count())]
                elif isinstance(w, QtWidgets.QToolBox):
                    t += [w.itemText(i) for i in range(w.count())]
                elif isinstance(w, QtWidgets.QGroupBox):
                    t += [w.title()]
                elif isinstance(w, (QtWidgets.QLabel, QtWidgets.QAbstractButton)):
                    t += [w.text()]
                elif isinstance(w, (QtWidgets.QTableView, QtWidgets.QTreeView)) and w.model():
                    m = w.model()
                    t += [str(m.headerData(i, Qt.Orientation.Horizontal) or "") for i in range(m.columnCount())]
            except RuntimeError:
                continue
            for x in t:
                if x and any(c.isalpha() for c in x):
                    out.setdefault(x, name + " " + w.metaObject().className())

    asked = set()

    class Asked(QtCore.QTranslator):
        """Notes what FreeCAD asks for and under which heading, and leaves the answer to the others."""
        def translate(self, context, source, comment=None, n=-1):
            asked.add((context, source, comment or ""))
            return None
    asks = Asked(mw)

    def listen():
        QtCore.QCoreApplication.removeTranslator(asks)
        QtCore.QCoreApplication.installTranslator(asks)
    listen()

    class Modals(QtCore.QTimer):
        def __init__(self):
            super().__init__(QtWidgets.QApplication.instance())
            self.setInterval(700)
            self.timeout.connect(self.look)
            self.start()

        def look(self):
            w = QtWidgets.QApplication.activeModalWidget()
            if w is not None:
                out.setdefault(w.windowTitle(), "window")
                read(w, "window " + w.windowTitle())
                w.accept() if w.windowTitle() == "Yeni iş" else w.reject()
    m = Modals()     # noqa
    d, b, r = sample_part.build(); yield 300
    if tab == "assembly":
        d.saveAs(C + "/Ayak.FCStd"); a = flows.jobs.assembly(); yield 300
        for i in (0, 1):
            l = a.newObject("App::Link", "Ayak"); l.LinkedObject = b; l.Placement.Base = App.Vector(200 * i, 0, 0)
        d.recompute(); yield 300
    if tab == "drawing":
        flows.run("TechDraw_ProjectionGroup"); yield 1500
    if tab == "make":
        flows.run("CAM_Job"); yield 2500
        read(shell.card.dialog.page, "CAM_Job")
        shell.card.accept(); yield 600
    groups = next(t for t in ribbon.TABS if t[0] == tab)[3]
    for id in [i for g in groups for i in (g[1] + " " + g[2]).split() if i != "-"]:
        if id == "CAM_Job":
            continue
        Gui.Selection.clearSelection()
        if tab == "drawing":
            v = next(o for o in d.Objects if o.TypeId == "TechDraw::DrawProjGroupItem"); Gui.Selection.addSelection(d.Name, v.Name, "Edge0" if "Dimension" in id else "")
        if "Dressup" in id or id in ("CAM_OperationCopy", "CAM_SimulatorGL", "CAM_Post", "CAM_Inspect"):
            j = flows.jobs.job()
            if j.Operations.Group:
                Gui.Selection.addSelection(j.Operations.Group[0])
        listen(); flows.run(id); yield 1000
        if shell.card.dialog is not None:
            read(shell.card.dialog.page, id); out.setdefault(shell.card.title.text(), id)
            grab(id)
            (shell.card.accept if id == "CAM_Profile" else shell.card.reject)(); yield 300
        for p in mw.findChildren(QtWidgets.QDockWidget):
            if p.isVisible():
                read(p, "dock " + p.objectName())
    json.dump(out, open(C + "/texts.json", "w"), ensure_ascii=False, indent=0)
    QtCore.QCoreApplication.removeTranslator(asks)
    import re
    left = sorted(a for a in asked if a[0] not in ("Notifications", "QShortcut") and re.search("[A-Za-z]{3}", a[1]) and not re.fullmatch(r"[A-Za-z0-9]+_\w+", a[1])
                  and QtCore.QCoreApplication.translate(a[0], a[1], a[2] or None) == a[1])
    json.dump(left, open(C + "/left.json", "w"), ensure_ascii=False, indent=0)
    log(len(out), "texts", len(asked), "asked", len(left), "without a translation", errors()[:3])


steps(job, 600)
