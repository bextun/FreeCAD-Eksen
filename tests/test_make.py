"""A milling job: set up, one operation, and the cutter does not count as a part."""
from kit import *


def job():
    from freecad.eksen import flows, jobs, state
    from freecad.eksen.camera import camera
    from freecad.eksen.shell import shell
    import sample_part
    watch_modal("ok")
    d, b, r = sample_part.build(); yield 200
    camera.home(0); yield 100
    shell.ribbon.pick("make"); yield 1300
    flows.run("CAM_Profile"); yield 400
    check("without a job we offer one", shell.toast.isVisible() and jobs.job() is None)
    flows.run("CAM_Job"); yield 2600
    check("job card", shell.card.dialog is not None and shell.card.title.text() == "Yeni iş", shell.card.title.text())
    shell.card.accept(); yield 700
    check("job is made", jobs.job() is not None)
    check("the cutter is not a part", [x.Label for x in state.bodies()] == ["Ayak"], [x.Label for x in state.bodies()])
    under = next(n for n in shell.tree.rows.rows if n.text == "Gövdeler").kids
    check("nor in the tree", [n.text for n in under] == ["Ayak"], [n.text for n in under])
    check("steps are those of the part", len(shell.timeline.strip.items) == 13, len(shell.timeline.strip.items))
    flows.run("CAM_Profile"); yield 1500
    check("operation card", shell.card.dialog is not None and shell.card.title.text() == "Kontur", shell.card.title.text())
    grab("kontur")
    shell.card.accept(); yield 900
    ops = jobs.job().Operations.Group
    check("operation is made", len(ops) == 1 and len(ops[0].Path.Commands) > 5, len(ops))
    grab("yol")
    for id, title in (("CAM_Pocket_Shape", "Cep"), ("CAM_Drilling", "Delme"), ("CAM_Helix", None), ("CAM_Slot", None)):
        Gui.Selection.clearSelection(); flows.run(id); yield 1000
        name = shell.card.title.text()
        check(f"{id} opens its card", shell.card.dialog is not None and name and name in (title, name) and (title is None or name == title), name)
        shell.card.reject(); yield 600
        check(f"{id} closes with Vazgeç", shell.card.dialog is None and not Gui.Control.activeDialog())
    drill = jobs.job().Operations.Group[0]
    Gui.activeDocument().setEdit(drill); yield 900
    check("an operation opens again for changes", shell.card.dialog is not None, None)
    shell.card.reject(); yield 600
    check("and closes", shell.card.dialog is None)


test(job)
