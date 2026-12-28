"""What a person does in the cases of guest.py: one function for every start of FreeCAD. It runs in any FreeCAD, with Eksen or without."""
import shutil

from kit import *

main = Gui.getMainWindow()
with open(C + "/log.txt", encoding="utf-8") as f:
    _steps, _n = os.environ["EKSEN_STEPS"].split(), f.read().count("CLOSED\n")
step = _steps[min(_n, len(_steps) - 1)]
QtWidgets.QApplication.instance().aboutToQuit.connect(lambda: log("\nCLOSED"))


def shell():
    s = getattr(sys.modules.get("freecad.eksen.shell"), "shell", None)
    return s if s is not None and s.ready else None


def bars():
    return sorted(b.objectName() for b in main.findChildren(QtWidgets.QToolBar) if b.isVisible())


def close():
    for name in list(App.listDocuments()):
        App.closeDocument(name)
    main.close()


def settings(group, kind, name, default):
    return getattr(App.ParamGet("User parameter:BaseApp/" + group), "Get" + kind)(name, default)


def classic():
    """This is FreeCAD as the person knows it."""
    check("Eksen is not here", shell() is None and "Eksen" not in main.windowTitle(), main.windowTitle())
    check("FreeCAD's bars are here", len(bars()) > 5, bars())
    check("the bars that were put away are not", not {"Macro", "Clipboard"} & set(bars()) or not theirs(), bars())
    check("FreeCAD's menus are here", main.menuBar().isVisible() and main.menuBar().height() > 10, main.menuBar().height())
    check("FreeCAD's own style", "eksen" not in str(main.property("fc_currentStyleSheet")).lower(), main.property("fc_currentStyleSheet"))
    check("the panels are here", any(d.isVisible() for d in main.findChildren(QtWidgets.QDockWidget)))
    check("FreeCAD's area is here", main.centralWidget() is not None and main.centralWidget().inherits("QMdiArea"))


def theirs():
    """Is this the person of guest.py, and not a new FreeCAD?"""
    return settings("Preferences/Shortcut", "String", "Std_New", "") != ""


def ours():
    from freecad.eksen.theme import T
    s = shell()
    check("Eksen is here", s is not None and s.header.isVisible() and s.ribbon.isVisible() and "FreeCAD Eksen" in main.windowTitle(), main.windowTitle())
    check("no bar and no menu of FreeCAD", not bars() and main.menuBar().height() < 2, bars(), main.menuBar().height())
    check("our style", str(main.property("fc_currentStyleSheet")).endswith("eksen.qss"), main.property("fc_currentStyleSheet"))
    check("our colours", QtWidgets.QApplication.palette().window().color().name() == T.bar.name(), QtWidgets.QApplication.palette().window().color().name(), T.bar.name())
    check("no start page of FreeCAD", not any("start" in type(w.widget()).__name__.lower() or w.widget().inherits("StartGui::StartView") for w in s.mdi.subWindowList()), [w.widget().metaObject().className() for w in s.mdi.subWindowList()])


def welcome_away():
    from freecad.eksen import welcome
    yield from until(lambda: welcome._open)
    check("the welcome page, once", bool(welcome._open))
    grab("welcome")
    if welcome._open:
        welcome._open[0].shut()
    yield 400


def all_of_it():
    """The design as one likes to look at it."""
    Gui.ActiveDocument.ActiveView.viewIsometric()
    Gui.SendMsgToActiveView("ViewFit")
    yield 700


# ---------------------------------------------------------------- the steps
def plain():
    yield 600
    grab("plain")
    classic()


PART = os.path.join(App.getUserAppDataDir(), "part.FCStd")


def makes():
    import sample_part
    yield 300
    sample_part.build(); yield 300
    yield from all_of_it()
    App.ActiveDocument.saveAs(PART)


def saves():
    yield 500
    yield from makes()


def opens():
    yield 300
    App.openDocument(PART); yield 900
    grab("opens")
    classic()
    main.close()


def work():
    from freecad.eksen import layouts, settings as pages, theme
    from freecad.eksen.shell import shell as s
    import sample_part
    yield 700
    grab("start")
    ours()
    check("the mouse they are used to", layouts.current().id == "freecad" and layouts.style() == "Blender", layouts.current().id, layouts.style())
    check("their workbench is open", Gui.activeWorkbench().name() == "PartWorkbench", Gui.activeWorkbench().name())
    yield from welcome_away()
    sample_part.build(); yield 900
    yield from all_of_it()
    corner = main.grab().toImage().pixelColor(s.box.mapTo(main, QtCore.QPoint(20, s.box.height() - 120)))
    check("a design can be shown, on our ground", s.hands.gl is not None and s.hands.gl.isVisible() and corner.lightness() < 60, corner.name())
    check("the drawings of Eksen in FreeCAD's tree", not Gui.getIcon("PartDesign_Pad").isNull() if hasattr(Gui, "getIcon") else True)
    grab("design")
    for page in ("look", "mouse", "keys", "units", "model", "files", "update", "more"):
        pages.close(); pages.Settings(s.box).open(page); yield 120
    pages.close()
    layouts.choose("fusion"); yield 150
    theme.choose("light"); yield 500
    grab("light")
    check("light now", main.palette().window().color().lightness() > 200, main.palette().window().color().name())
    App.Console.PrintWarning("a warning\n"); yield 200


def again():
    from freecad.eksen import layouts, theme, welcome
    yield 700
    grab("again")
    ours()
    check("Eksen knows what was chosen in it", layouts.current().id == "fusion" and theme.choice() == "light", layouts.current().id, theme.choice())
    check("no second welcome", not welcome._open)


def first():
    yield 700
    ours()
    yield from welcome_away()


def look():
    yield 700
    ours()


def falls():
    yield 700
    ours()
    App.saveParameter()
    log("\nDIES")
    finish(9)


def after():
    yield 600
    classic()
    box = None
    for _ in range(40):
        box = QtWidgets.QApplication.activeModalWidget()
        if box is not None:
            break
        yield 100
    grab("after")
    check("it says why, and asks", box is not None and "Eksen" in box.text(), box and box.text())
    if box is not None:
        box.button(QtWidgets.QMessageBox.StandardButton.Cancel).click()
    yield 200
    classic()


def yes():
    """The question after the add-on has come again; the answer is yes."""
    yield 600
    classic()
    yield from until(lambda: QtWidgets.QApplication.activeModalWidget() is not None, 5000)
    box = QtWidgets.QApplication.activeModalWidget()
    check("it asks", box is not None and "Eksen" in box.text(), box and box.text())
    grab("asks")
    box.button(QtWidgets.QMessageBox.StandardButton.Ok).click()
    yield 20000
    check("it has closed", False)


def stays():
    """Whoever said no is not asked again."""
    yield 2600
    check("no question", QtWidgets.QApplication.activeModalWidget() is None)
    classic()


def dies():
    yield 5000
    ours()
    App.saveParameter()
    log("\nDIES")
    finish(9)


def deletes():
    from freecad.eksen import settings as pages
    from freecad.eksen.shell import shell as s
    import sample_part
    yield 6000      # what is needed later has been read by now
    shutil.rmtree(os.path.join(App.getUserAppDataDir(), "Mod", "FreeCAD-Eksen"))
    yield from welcome_away()
    sample_part.build(); yield 900
    pages.Settings(s.box).open("more"); yield 200
    pages.close()
    from freecad.eksen.commands import trigger
    trigger("Std_New"); yield 500
    grab("without its folder")
    ours()


def off():
    from freecad.eksen.commands import trigger
    from freecad.eksen.core import pref
    if not pref("Welcomed", False):
        yield from welcome_away()
    yield 300
    App.openDocument(PART); yield 600
    trigger("y.normal"); yield 500
    box = QtWidgets.QApplication.activeModalWidget()
    check("it says how to come back", box is not None, box)
    grab("question")
    if box is not None:
        box.grab().save(C + "/box.png")
        box.button(QtWidgets.QMessageBox.StandardButton.Ok).click()
    yield 20000
    check("it has closed", False)


def normal():
    yield from until(lambda: App.ActiveDocument is not None, 6000)
    yield 600
    grab("normal")
    classic()
    check("the design is open again", App.ActiveDocument is not None and App.ActiveDocument.FileName.endswith("part.FCStd"), App.ActiveDocument)
    texts = [a.text().replace("&", "") for m in main.menuBar().actions() if m.menu() for a in m.menu().actions()]
    check("the way back is in the menu", any("Eksen" in t for t in texts), texts)
    Gui.runCommand("Eksen_Open"); yield 500
    box = QtWidgets.QApplication.activeModalWidget()
    if box is not None:
        box.button(QtWidgets.QMessageBox.StandardButton.Ok).click()
    yield 20000
    check("it has closed", False)


def on():
    yield from until(lambda: App.ActiveDocument is not None, 6000)
    yield 600
    grab("on")
    ours()
    check("the design is open again", App.ActiveDocument is not None and App.ActiveDocument.FileName.endswith("part.FCStd"), App.ActiveDocument)


def helpless():
    yield 700
    grab("helpless")
    classic()
    check("it is said", "FreeCAD Eksen could not start" in report(), report()[-800:])


def run():
    it, ready = globals()[step](), [False]

    def go():
        try:
            if not ready[0]:        # Eksen, or FreeCAD without it, has come up
                ready[0] = True
                log("TIME", step, f"{elapsed():.2f}")
            QtCore.QTimer.singleShot(int(next(it) or 0), go)
        except StopIteration:
            if step not in ("helpless",):
                check("no errors in the report", not errors(), report()[-1500:])
            close()
        except Exception:
            log("ERROR", traceback.format_exc()); log("REPORT", report()[-3000:])
            finish(1)
    QtCore.QTimer.singleShot(0, go)


class _Shown(QtCore.QObject):
    """The window is there: from here on the step runs."""
    def eventFilter(self, w, e):
        if e.type() == QtCore.QEvent.Type.Show and not e.spontaneous():
            w.removeEventFilter(self)
            QtCore.QTimer.singleShot(300, run)
        return False


_shown = _Shown()
main.installEventFilter(_shown)
