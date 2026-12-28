"""What FreeCAD complains about is said in our own words place: no black box, no red dot on a step that is still open."""
from kit import *


def job():
    from freecad.eksen import flows, objects
    from freecad.eksen.shell import shell
    import sample_part
    d, b, r = sample_part.build(); yield 300
    p = App.ParamGet("User parameter:BaseApp/Preferences/NotificationArea")
    check("FreeCAD's own box is off", not p.GetBool("NonIntrusiveNotificationsEnabled", True) and not p.GetBool("NotificationAreaEnabled", True))
    Gui.Selection.clearSelection()
    flows.run("PartDesign_Chamfer"); yield 700
    o = shell.card.panel.o
    check("a chamfer without edges asks for them", shell.card.isVisible() and shell.prompt.isVisible())
    check("and has no red dot while it is open", "Invalid" in o.State and not objects.broken(o), o.State)
    loose = [w for w in QtWidgets.QApplication.topLevelWidgets() if w.isVisible() and w is not Gui.getMainWindow()]
    check("nothing else opened", not loose, [w.metaObject().className() for w in loose])
    grab("pah")
    shell.card.reject(); yield 400
    check("no message about it", not shell.toast.isVisible(), shell.toast.label.text())
    shell.voice.expect()
    App.Console.PrintError("Document#Box: Something is wrong here\n"); yield 250
    check("an error after a command is told", shell.toast.isVisible() and "Something is wrong here" in shell.toast.label.text() and "#" not in shell.toast.label.text(), shell.toast.label.text())
    grab("soz")
    shell.toast.hide()
    shell.voice.asked -= 10
    App.Console.PrintError("Later: not asked for\n"); yield 250
    check("one that nobody asked for is not", not shell.toast.isVisible(), shell.toast.label.text())


test(job)
