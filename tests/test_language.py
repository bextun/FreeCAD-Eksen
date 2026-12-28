"""FreeCAD's own panels in Turkish: our file answers first in every workbench, and words FreeCAD reads back keep their value."""
from kit import *


def job():
    from freecad.eksen import flows, jobs, words
    from freecad.eksen.shell import shell
    import sample_part
    ask = QtCore.QCoreApplication.translate
    watch_modal("ok")
    d, b, r = sample_part.build(); yield 200
    flows.run("CAM_Job"); yield 2600
    shell.card.accept(); yield 700
    check("fills what FreeCAD left in English", ask("CAM_Operation", "Clearance Height") == "Güvenli yükseklik", ask("CAM_Operation", "Clearance Height"))
    check("and replaces its wrong terms", ask("CAM_Profile", "Profile") == "Kontur", ask("CAM_Profile", "Profile"))
    flows.run("CAM_Profile"); yield 1200
    find = shell.card.dialog.find
    labels = {find(n).text() for n in ("cutSideLabel", "directionLabel") if find(n) is not None}
    check("labels of the card", not labels & {"Cut Side", "Direction"}, labels)
    cool = find("coolantController")
    check("the coolant list is there", cool is not None)
    show = cool.itemDelegate().displayText
    check("its entries are drawn in Turkish", [show(cool.itemText(i), cool.locale()) for i in range(3)] == ["Yok", "Bol sıvı", "Sis"], [cool.itemText(i) for i in range(3)])
    check("but keep FreeCAD's words", [cool.itemText(i) for i in range(3)] == ["None", "Flood", "Mist"])
    cool.setCurrentIndex(1); yield 200
    cool.window().grab(); yield 100         # draws the closed list as well
    shell.card.accept(); yield 900
    op = jobs.job().Operations.Group[0]
    check("FreeCAD gets the word it knows", op.CoolantMode == "Flood", op.CoolantMode)
    shell.ribbon.pick("assembly"); yield 900
    check("still first after another workbench", ask("Assembly", "Revolute") == "Döner" and ask("Assembly", "Transparent") == "Saydam", ask("Assembly", "Revolute"))
    d2, b2, r2 = sample_part.build(); yield 200
    d2.saveAs(C + "/Ayak.FCStd"); a = jobs.assembly(); yield 300
    for i in (0, 1):
        l = a.newObject("App::Link", "Ayak"); l.LinkedObject = b2; l.Placement.Base = App.Vector(200 * i, 0, 0)
    d2.recompute(); yield 300
    flows.run("Assembly_CreateJointRevolute"); yield 700
    kind = shell.card.dialog.find("jointType")
    check("the list of joints says what the card says", kind.itemDelegate().displayText(kind.currentText(), kind.locale()) == shell.card.title.text() == "Döner", shell.card.title.text())
    grab("doner")
    shell.card.reject(); yield 400
    was = words.turkish
    words.turkish, words._raw = (lambda: False), None
    try:
        t = words.Words(Gui.getMainWindow())
        check("nothing of this in another language", words.raw() == {} and t.isEmpty() and not t.seen)
    finally:
        words.turkish, words._raw = was, None


test(job)
