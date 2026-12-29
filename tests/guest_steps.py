"""What a person does in the cases of guest.py: one function for every start of FreeCAD. It runs in any FreeCAD, with Eksen or without."""
import shutil

from kit import *

main = Gui.getMainWindow()
with open(C + "/log.txt", encoding="utf-8") as f:
    _steps, _n = os.environ["EKSEN_STEPS"].split(), f.read().count("CLOSED\n")
step = _steps[min(_n, len(_steps) - 1)]
_forgive = []        # whose errors are not ours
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
    bar, menus = main.menuBar(), sum(a.isVisible() and a.menu() is not None for a in main.menuBar().actions())
    check("FreeCAD's menus are here", menus > 5 and (bar.isNativeMenuBar() or bar.isVisible() and bar.height() > 10), menus, bar.isNativeMenuBar(), bar.height())     # macOS shows them at the top of the screen
    check("FreeCAD's own style", "eksen" not in str(main.property("fc_currentStyleSheet")).lower(), main.property("fc_currentStyleSheet"))
    proxy = QtWidgets.QProxyStyle()      # without a style of its own it takes that of the desktop
    now, usual = QtWidgets.QApplication.style(), proxy.baseStyle().name()
    kind = now.metaObject().className()     # with a style sheet of theirs it has no name
    check("the buttons and bars of this desktop", now.name() == usual or kind == "QStyleSheetStyle", now.name(), usual, kind)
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
    from freecad.eksen import guest
    was = guest._theirs
    turns = [layouts.free()]
    guest._theirs = {"Preferences/View": [["OrbitStyle", "Int", 0]]}; turns.append(layouts.free())
    guest._theirs = {}; turns.append(layouts.free())
    guest._theirs = was
    check("and the view turns as it did for them: freely, unless they had chosen the turntable", guest.had("Preferences/View", "OrbitStyle") == 1 and turns == [True, False, True], turns)
    check("their workbench is open", Gui.activeWorkbench().name() == "PartWorkbench", Gui.activeWorkbench().name())
    yield from welcome_away()
    sample_part.build(); yield 900
    yield from all_of_it()
    corner = main.grab().toImage().pixelColor(s.box.mapTo(main, QtCore.QPoint(20, s.box.height() - 120)))
    dark = settings("Preferences/Mod/Eksen", "Bool", "Dark", True)      # the first time like the desktop: light on a new Windows
    check("a design can be shown, on our ground", s.hands.gl is not None and s.hands.gl.isVisible() and (corner.lightness() < 60 if dark else corner.lightness() > 200), corner.name(), dark)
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


ADDRESS, BRANCH = "https://github.com/bextun/FreeCAD-Eksen", os.environ.get("EKSEN_BRANCH", "dev")


def ask(name, kind=QtWidgets.QWidget, ms=8000):
    """The box of this name, when it has come."""
    box = [None]

    def there():
        box[0] = next((w for w in QtWidgets.QApplication.topLevelWidgets() if w.isVisible() and w.objectName() == name), None)
        return box[0] is not None
    yield from until(there, ms)
    check(f"{name} is here", box[0] is not None, [(w.objectName(), w.metaObject().className()) for w in QtWidgets.QApplication.topLevelWidgets() if w.isVisible()])
    return box[0]


def manager():
    """Opens the Addon Manager and finds Eksen in it, with the mouse."""
    QtCore.QTimer.singleShot(0, lambda: Gui.runCommand("Std_AddonMgr"))
    yield from until(lambda: QtWidgets.QApplication.activeModalWidget() is not None, 5000)
    box = QtWidgets.QApplication.activeModalWidget()
    if box.objectName() == "AddonManager_FirstRunDialog":
        box.grab().save(C + "/first-run.png")
        box.findChild(QtWidgets.QPushButton, "buttonContinue").click()
    box = yield from ask("AddonManager_Main_Window", ms=20000)
    m = sys.modules["AddonManager"].INSTANCE
    yield from until(lambda: m.composite_view.package_list.isEnabled(), 30000)
    line = next(e for e in box.findChildren(QtWidgets.QLineEdit) if e.isVisible())
    T.keyClicks(line, "Eksen"); yield 900
    view = m.composite_view.package_list.ui.listPackages
    names = [view.model().index(i, 0).data(Qt.ItemDataRole.UserRole + 2) or view.model().index(i, 0).data() for i in range(view.model().rowCount())]
    box.grab().save(C + "/found.png")
    check("the search finds it", view.model().rowCount() >= 1, names, [r.name for r in m.item_model.repos][-5:])
    T.mouseClick(view.viewport(), LB, NO, view.visualRect(view.model().index(0, 0)).center()); yield 2500
    box.grab().save(C + "/details.png")
    return m, box


def restart(m, box):
    """Closes the Addon Manager, which then offers the new start."""
    QtCore.QTimer.singleShot(0, m.button_bar.close.click); yield 300     # this click ends only when the question is answered
    q = yield from ask("AddonManager_RestartRequired")
    q.grab().save(C + "/restart.png")
    b = q.button(QtWidgets.QMessageBox.StandardButton.Ok)
    check("the button has the name of the guide", b.text().replace("&", "") == "Restart Now", b.text())
    QtCore.QTimer.singleShot(0, b.click)
    yield 20000
    check("it has closed", False)


def gets():
    """The three steps of the README."""
    yield 600
    QtCore.QTimer.singleShot(0, lambda: Gui.runCommand("Std_DlgPreferences"))
    yield from until(lambda: QtWidgets.QApplication.activeModalWidget() is not None, 5000)
    prefs = QtWidgets.QApplication.activeModalWidget(); yield 300
    tree = prefs.findChild(QtWidgets.QTreeView)
    row = next(tree.model().index(i, 0) for i in range(tree.model().rowCount()) if tree.model().index(i, 0).data() == "Addon Manager")
    T.mouseClick(tree.viewport(), LB, NO, tree.visualRect(row).center()); yield 500
    plus = prefs.findChild(QtWidgets.QWidget, "addCustomRepositoryButton")
    check("the page with the green +", plus is not None and plus.isVisible())
    QtCore.QTimer.singleShot(0, plus.click); yield 600
    box = QtWidgets.QApplication.activeModalWidget()
    T.keyClicks(box.findChild(QtWidgets.QLineEdit, "urlLineEdit"), ADDRESS)
    if BRANCH != "main":
        T.keyClicks(box.findChild(QtWidgets.QLineEdit, "branchLineEdit"), BRANCH)
    box.grab().save(C + "/address.png")
    box.accept(); yield 300
    prefs.grab().save(C + "/preferences.png")
    prefs.findChild(QtWidgets.QDialogButtonBox).button(QtWidgets.QDialogButtonBox.StandardButton.Ok).click(); yield 400
    m, box = yield from manager()
    b = m.composite_view.package_details_controller.ui.button_bar.install
    check("the button has the name of the guide", b.isVisible() and b.text().replace("&", "") == "Install", b.text())
    b.click()
    done = [None]

    def said():
        done[0] = next((w for w in QtWidgets.QApplication.topLevelWidgets() if w.isVisible() and isinstance(w, QtWidgets.QMessageBox) and w.objectName() != "AddonManager_InstallingDialog"), None)
        return done[0] is not None
    yield from until(said, 40000)
    check("installed", done[0] is not None and os.path.exists(os.path.join(App.getUserAppDataDir(), "Mod", "FreeCAD-Eksen", "package.xml")), done[0] and done[0].text())
    if done[0]:
        log("      it says:", done[0].text())
        # The Addon Manager notes that a new start is needed a moment after this box has come, and forgets it if the box is closed sooner. Nobody is that quick.
        addon, since = m.composite_view.package_details_controller.addon, elapsed()
        first = addon.status().name
        yield from until(lambda: "RESTART" in addon.status().name, 5000)
        log(f"      first {first}, noted after {elapsed() - since:.2f} s")
        done[0].grab().save(C + "/installed.png"); done[0].accept()
    yield 500
    yield from restart(m, box)


def takes():
    """Uninstall, from inside Eksen."""
    yield 2500
    ours()
    m, box = yield from manager()
    b = m.composite_view.package_details_controller.ui.button_bar.uninstall
    check("the button has the name of the guide", b.isVisible() and b.text().replace("&", "") == "Uninstall", b.text())
    QtCore.QTimer.singleShot(0, b.click); yield 700
    q = QtWidgets.QApplication.activeModalWidget()
    if isinstance(q, QtWidgets.QMessageBox):
        log("      it asks:", q.text()); q.grab().save(C + "/sure.png")
        q.button(QtWidgets.QMessageBox.StandardButton.Yes).click()
    yield 2500
    q = QtWidgets.QApplication.activeModalWidget()
    if isinstance(q, QtWidgets.QMessageBox):
        log("      it says:", q.text()); q.accept()
    yield 800
    QtCore.QTimer.singleShot(0, m.button_bar.close.click); yield 1500       # no question here: Eksen goes on until FreeCAD is closed
    ours()
    _forgive.append("addonmanager_")     # it was still looking for updates in the folder that it has just removed, and says so


def _aside(status):
    """The Addon Manager was fetching our folder anew, and did not get to the end."""
    from types import SimpleNamespace as N
    mod = os.path.join(App.getUserAppDataDir(), "Mod")
    yield 6000
    os.rename(os.path.join(mod, "FreeCAD-Eksen"), os.path.join(mod, "FreeCAD-Eksen.backup1735430400.25"))
    sys.modules["AddonManager"] = N(INSTANCE=N(item_model=N(repos=[N(name="Other", status=lambda: N(name="NOT_INSTALLED")), N(name="FreeCAD-Eksen", status=lambda: N(name=status))])))
    ours()


def _half():
    """What git has fetched when it is stopped."""
    root = os.path.join(App.getUserAppDataDir(), "Mod", "FreeCAD-Eksen")
    for d in (".git", "docs", "freecad"):
        os.makedirs(os.path.join(root, d))
    file = os.path.join(root, ".git", "pack")
    open(file, "w").close()
    os.chmod(file, 0o444)                               # as git does; Windows does not delete such a file
    os.chmod(os.path.join(root, "freecad"), 0o200)      # as the Addon Manager leaves it when it could not delete it


def stopped():
    """Slow network: the Addon Manager stops git after ten seconds."""
    yield from _aside("CANNOT_CHECK")
    _half()


def stuck():
    """And FreeCAD was gone before anybody could tidy up."""
    yield 3000
    from freecad.eksen import guest
    check("it runs from the folder that was put aside", ".backup" in guest.__file__, guest.__file__)
    ours()


def refused():
    """Uninstall while git is writing: the Addon Manager says that it could not remove everything. Its own code but for the folder."""
    from types import SimpleNamespace as N
    import AddonManager, addonmanager_utilities
    from Addon import Addon
    yield 6000
    mod, m = os.path.join(App.getUserAppDataDir(), "Mod"), AddonManager.INSTANCE
    os.rename(os.path.join(mod, "FreeCAD-Eksen"), os.path.join(mod, "FreeCAD-Eksen.backup1735430400.25")); _half()
    addon = Addon("FreeCAD-Eksen", "https://example.org/x", Addon.Status.CANNOT_CHECK, "main")
    m.item_model = N(repos=[addon], reload_item=lambda r: None)
    m.composite_view = N(package_details_controller=N(show_addon=lambda r: None))
    addonmanager_utilities.rmdir = lambda p: False
    QtCore.QTimer.singleShot(0, lambda: m.remove(addon))
    q = yield from ask("AddonManager_ConfirmUninstallDialog")
    q.button(QtWidgets.QMessageBox.StandardButton.Yes).click()
    q = yield from ask("AddonManager_UninstallFailedDialog")
    q.accept(); yield 800
    ours()


def breaks():
    yield from _aside("UNCHECKED")


def halfway():
    yield from _aside("NOT_INSTALLED")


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
                blocks = [b for b in report().split("Traceback")[1:] if len(b) > 60]        # FreeCAD writes the first line of one on its own, too
                known = _forgive and all(any(x in b[:1500] for x in _forgive) for b in blocks) and not any("Eksen," in x for x in errors())
                check("no errors in the report", not errors() or known, errors(), [b[:300] for b in blocks if not any(x in b[:1500] for x in _forgive)], report()[-1500:])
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
