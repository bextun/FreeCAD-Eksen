"""The first start: a welcome in four pages that works at once and can be skipped, the sample part, and starting again with the same designs."""
import json

from kit import *


def job():
    from freecad.eksen import core, layouts, measures, purpose, settings, theme, updates, welcome
    from freecad.eksen.camera import camera
    from freecad.eksen.shell import shell
    from freecad.eksen.theme import T as Th
    from freecad.eksen.widgets import Combo
    W = QtWidgets
    check("it is known already in the tests", core.pref("Welcomed", False) and not welcome._open)
    core.params().RemBool("Welcomed")
    welcome.first(); yield 200
    w = welcome._open[0]
    find = lambda name, kind=W.QWidget: w.findChild(kind, name)      # noqa: E731
    check("the page is there", w.isVisible() and w.at == 0)
    grab("1_" + ("dark" if Th.dark else "light"))
    dark = Th.dark
    click(find("look_light" if dark else "look_dark")); yield 150
    check("the look changes at once", Th.dark is not dark and core.pref("Dark", dark) is not dark)
    grab("1_other")
    click(find("look_dark" if dark else "look_light")); yield 150
    check("and back", Th.dark is dark)
    was = App.Units.getSchema()
    c = find("welcomeUnit", Combo)
    c.setCurrentIndex(1); c.activated.emit(1); yield 50
    check("the unit", App.Units.getSchema() == measures.COMMON[1][0], App.Units.getSchema())
    measures.choose(was)
    lang = find("welcomeLanguage", Combo)
    again = find("welcomeRestart")
    check("no restart while the language stays", again.isHidden())
    n = [lang.itemText(i) for i in range(lang.count())]
    before = core.params("General").GetString("Language", "")
    other = next(i for i, t in enumerate(n) if t.startswith("English" if core.turkish() else "Türkçe"))
    lang.setCurrentIndex(other); lang.activated.emit(other); yield 60
    check("another language asks for one", not again.isHidden())
    core.params("General").SetString("Language", before)
    click(w, 5, 5); yield 60
    check("a click beside does not close it", w.isVisible())

    key(w, Qt.Key.Key_Return); yield 200
    check("Enter leads on", w.at == 1)
    grab("2")
    names = find("programNames")
    p = names.spot("solidworks")
    click(names, p.x(), p.y()); yield 150
    check("another program, other hands", layouts.current().id == "solidworks" and layouts.mouse()["M"] == "orbit", layouts.mouse())
    grab("2_sw")
    layouts.choose("fusion")
    key(w, Qt.Key.Key_Right); yield 200
    check("the third page", w.at == 2)
    grab("3")
    click(find("purpose_print")); yield 150
    check("the purpose counts at once", purpose.current().id == "print" and [i for i, _ in shell.ribbon.row.items][2] == "print")
    grab("3_print")
    click(find("welcomeBack")); yield 60
    check("back", w.at == 1)
    key(w, Qt.Key.Key_Right); key(w, Qt.Key.Key_Right); yield 200
    check("the last page", w.at == 3 and find("welcomeNext").isHidden() and not find("welcomeSample").isHidden())
    grab("4")
    told = lambda: {c.text() for c in w.stack.currentWidget().findChildren(QtWidgets.QLabel)}        # noqa: E731
    hold, press = core.tr("En çok gerekenler imlecin çevresinde açılır; istediğine doğru kaydırıp bırak."), core.tr("En çok gerekenler imlecin çevresinde açılır; istediğine tıkla.")
    check("the tip speaks of the right button that one holds", hold in told() and press not in told(), told())
    layouts.choose("onshape"); w.go(2); w.go(3); yield 60
    check("or clicks, where it turns the view", press in told() and hold not in told(), told())
    grab("4_onshape")
    layouts.choose("fusion"); w.go(2); w.go(3); yield 60
    sw = find("welcomeUpdates")
    click(sw); yield 40
    check("the question about new versions", core.pref("UpdateCheck", True) is False)
    click(sw); yield 40
    click(find("welcomeSample")); yield 900
    yield from until(lambda: App.ActiveDocument is not None and App.ActiveDocument.getObject("Ayak") is not None and len(App.ActiveDocument.getObject("Ayak").Group) == 13, 9000)
    d = App.ActiveDocument
    check("the sample part is open", d is not None and d.Label == core.tr("Bağlantı ayağı") and not welcome._open and core.pref("Welcomed", False), d and d.Label)
    check("sound, in thirteen steps", d.getObject("Ayak").Shape.isValid() and len(d.getObject("Ayak").Group) == 13, len(d.getObject("Ayak").Group))
    grab("5_sample")
    welcome.first(); yield 60
    check("it comes only once", not welcome._open)
    core.params().RemBool("Welcomed")
    from freecad.eksen import commands
    commands.trigger("y.welcome"); yield 100
    w = welcome._open[0]
    T.keyClick(w, Qt.Key.Key_Escape); yield 60
    check("Esc skips it for good", not welcome._open and core.pref("Welcomed", False))
    purpose.choose("all")

    # ---- closing and starting again: what is written down, and how it is read
    f = C + "/ornek.FCStd"
    d.saveAs(f)
    v = Gui.activeDocument().activeView()
    v.viewRear(); yield 400
    cam = v.getCamera()
    ran = []
    updates.launch, was = ran.append, updates.launch
    start = os.environ.get("EKSEN_START")
    os.environ.pop("EKSEN_START", None)
    check("without a start script nothing happens", updates.restart() is False and not ran)
    os.environ["EKSEN_START"] = f
    mw = Gui.getMainWindow()

    class No(QtCore.QObject):
        def eventFilter(self, w, e):
            if e.type() == QtCore.QEvent.Type.Close:
                self.asked = True
                e.setAccepted(self.answer)
                return True
            return False
    no = No(); no.asked = False; no.answer = False
    mw.installEventFilter(no)
    check("who stays, stays", updates.restart() is False and no.asked and not ran and not core.pref("Reopen", ""))
    no.answer = True
    check("the helper gets our number", updates.restart() is True and len(ran) == 1 and (str(os.getpid()) in ran[0] or f"/wait={os.getpid()}" in ran[0]), ran)
    mw.removeEventFilter(no)
    mw.show()
    updates.launch = was
    saved = json.loads(core.pref("Reopen", "{}"))
    check("the design is written down", [x["file"] for x in saved["files"]] == [f] and saved["files"][0]["active"], saved)
    App.closeDocument(d.Name); yield 200
    updates.reopen(); yield 300
    d = App.ActiveDocument
    check("and opened again", d is not None and os.path.samefile(d.FileName, f) and core.pref("Reopen", "") == "", d and d.FileName, f)
    direction = lambda s: [round(float(x), 3) for x in s.split("orientation")[1].split()[:4]]      # noqa: E731
    check("seen from the same side", direction(Gui.activeDocument().activeView().getCamera()) == direction(cam), direction(cam))
    if start:
        os.environ["EKSEN_START"] = start
    else:
        os.environ.pop("EKSEN_START")


test(job)
