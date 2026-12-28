"""The second start of the same settings, and everything else that brings FreeCAD's own panels and bars back:
our interface always fills the window, and FreeCAD's task panel stays in our card.
The first start ends like a person ends it; the runner then starts FreeCAD once more (TWICE)."""
from kit import *

TWICE = True
SECOND = os.environ.get("EKSEN_START") == "2"


def job():
    from freecad.eksen import flows, layouts, sample, sheets
    from freecad.eksen.camera import camera
    from freecad.eksen.core import tr
    from freecad.eksen.shell import shell
    mw = Gui.getMainWindow()
    direct = Qt.FindChildOption.FindDirectChildrenOnly

    def ours(when, but=()):
        """Nothing beside our interface, and the task panel at its place."""
        dock = shell.card.host.dock
        yield from until(lambda: shell.box.width() == mw.width() and (but or shell.box.height() == mw.height()))
        parts = [w.objectName() for c in (QtWidgets.QDockWidget, QtWidgets.QToolBar) for w in mw.findChildren(c, options=direct) if w.isVisible() and w.objectName() not in but]
        check(f"{when}: the window is ours", shell.box.width() == mw.width() and (but or shell.box.height() == mw.height()) and not parts, shell.box.size(), mw.size(), parts)
        check(f"{when}: the task panel is in the card", dock.parentWidget() is shell.card.native and not dock.isHidden(), dock.parentWidget())

    name = "second start" if SECOND else "first start"
    yield from ours(name)
    sample.build(tr=tr); yield 300
    camera.home(0); yield 100
    flows.run("PartDesign_Fillet"); yield 300
    yield from ours(f"{name}, a step is open")
    shell.card.toggle_more() if shell.card.isVisible() else shell.card.toggle_card() or shell.card.toggle_more(); yield 200
    yield from ours(f"{name}, all options")
    page = shell.card.host.view.currentWidget()
    check(f"{name}: FreeCAD's fields can be seen in the card", page.isVisible() and page.window() is mw and shell.card.native.height() > 80 and shell.card.isAncestorOf(page), shell.card.native.size())
    shell.card.reject(); yield 200
    if not SECOND:
        for n in list(App.listDocuments()):
            App.closeDocument(n)
        yield 200
        log("---- closed like a person does it")
        mw.close(); yield 5000
        check("FreeCAD ended", False)
        return

    # whatever else puts the classic parts back
    old = mw.saveState()
    for d in mw.findChildren(QtWidgets.QDockWidget):
        if d.objectName() == "Tasks":
            mw.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, d); d.show()
    yield 100
    yield from ours("moved to the edge")
    mw.restoreState(old); yield 100
    yield from ours("a saved window")
    asked = watch_modal("ok")
    Gui.runCommand("Std_DlgPreferences"); yield 700
    yield from ours("OK in FreeCAD's settings")
    for id in ("DraftWorkbench", "PartWorkbench", "PartDesignWorkbench"):
        Gui.activateWorkbench(id); yield 150
        yield from ours(id)
    Gui.runCommand("Std_DockOverlayAll"); yield 200
    Gui.runCommand("Std_DockOverlayAll"); yield 200
    yield from ours("FreeCAD's overlay")
    # the view stays in our window: F11 makes the whole window large, "V, U" does nothing
    v = shell.hands.viewer
    size = mw.size()
    back = lambda: not mw.isFullScreen() and abs(mw.width() - size.width()) < 4 and abs(mw.height() - size.height()) < 4      # noqa: E731   macOS: 2 px
    for layout in ("fusion", "solidworks", "freecad"):
        layouts.choose(layout); yield 50
        key(shell.hands.viewer, Qt.Key.Key_F11); yield 400
        yield from until(lambda: mw.isFullScreen(), 9000)      # macOS lets the window glide there and back
        check(f"{layout}: F11 makes the whole window large", mw.isFullScreen() and len(shell.mdi.subWindowList()) == 1 and shell.stage.isVisible())
        yield from ours(f"{layout}: large")
        key(shell.hands.viewer, Qt.Key.Key_F11); yield 400
        yield from until(back, 9000)
        check(f"{layout}: F11 again: as before", back(), mw.size(), size)
        key(shell.hands.viewer, Qt.Key.Key_V); key(shell.hands.viewer, Qt.Key.Key_U); yield 200
        check(f"{layout}: the view stays", len(shell.mdi.subWindowList()) == 1)
    if sys.platform == "darwin":
        yield 4000
    check("the window has its size back, and keeps it", back(), mw.geometry(), size)
    # what a person asks for is shown, and stays when the workbench changes
    layouts.choose("fusion")
    mw.activateWindow()
    calm = 0
    for i in range(140):     # a key of FreeCAD's own works only in Qt's active window, and after the full screen that takes a moment (mw.isActiveWindow() says yes too early)
        calm = calm + 1 if QtWidgets.QApplication.activeWindow() is not None else 0
        if calm > 4:
            break
        if not calm and i % 20 == 19:       # on a busy computer the window manager may have passed over the first request
            mw.showMinimized() if i % 60 == 59 else None
            mw.showNormal() if mw.isMinimized() else None
            mw.raise_(); mw.activateWindow()
        yield 50
    log(f"the window is active after {i * 50} ms")
    key(shell.hands.viewer, Qt.Key.Key_0, CTRL); yield 300
    report = mw.findChild(QtWidgets.QDockWidget, "Report view")
    app = QtWidgets.QApplication
    check("Ctrl+0 shows the report", report.isVisible(), "window active:", mw.isActiveWindow(), "keyboard:", app.focusWidget(), "in front:", app.activeWindow(), app.activePopupWidget(), app.activeModalWidget(),
          "view:", shell.hands.viewer.isVisible(), "key held:", shell.hands.key, [(x.isEnabled(), x.isVisible(), x.shortcut().toString()) for x in Gui.Command.get("Std_ToggleBottomPanels").getAction() or ()])
    Gui.activateWorkbench("PartWorkbench"); yield 200
    check("it stays with another workbench", report.isVisible())
    yield from ours("with the report", ("Report view", "Python console"))
    key(shell.hands.viewer, Qt.Key.Key_0, CTRL); yield 300
    yield from ours("without it")
    tree = mw.findChild(QtWidgets.QDockWidget, "Model")
    def choose_in_menu(part):
        """View > Panels in FreeCAD's menus, as they open under our own."""
        sheets.main_menu(shell.header); yield 100
        m = popup()
        for name in ("FreeCAD menüleri", "Görünüm", "Paneller"):
            a = next(a for a in m.actions() if a.menu() is not None and a.text().replace("&", "") == name)
            m.setActiveAction(a); yield 60
            T.keyClick(m, Qt.Key.Key_Right); yield 200
            if m.objectName() == "":
                check(f"{name}: no empty menus in it", all(not b.isVisible() or b.menu() is None or not b.menu().actions() or any(c.isVisible() for c in b.menu().actions()) for b in m.actions()))
            m = a.menu()
        m.setActiveAction(next(a for a in m.actions() if a == part.toggleViewAction())); yield 60
        T.keyClick(m, Qt.Key.Key_Return); yield 200
    yield from choose_in_menu(tree)
    check("FreeCAD's tree comes when it is asked for", tree.isVisible())
    yield from choose_in_menu(tree)
    yield from ours("and goes")
    task = mw.findChild(QtWidgets.QDockWidget, "Tasks")
    task.toggleViewAction().trigger(); yield 200
    yield from ours("its task panel switched off in a menu")


test(job)
