"""3D printing and flat outlines: the plate, lying on a face, what the check finds, files that hold the same part, and the way to a slicer."""
import math
import stat
import time

from kit import *


def job():
    from freecad.eksen import commands, core, flat, measures, printing, purpose, settings, state
    from freecad.eksen.camera import camera
    from freecad.eksen.shell import shell
    import Part
    import sample_part
    V = App.Vector
    d, b, r = sample_part.build(); yield 250
    camera.home(0); yield 200
    shell.ribbon.pick("print"); yield 250
    check("the tab is there", shell.ribbon.current == "print" and [t.cmd.id for t in shell.ribbon.page.tools()][:3] == ["y.bed", "y.laydown", "y.seat"])
    grab("sekme")

    # ---- the plate
    commands.trigger("y.bed"); yield 150
    m = popup()
    check("the printers", m is not None and [a.text() for a in m.actions()][0] == "Bambu Lab", m and [a.text() for a in m.actions()])
    if m:
        m.close()
    root = state.view().getSceneGraph()
    plate = lambda: [n for n in map(root.getChild, range(root.getNumChildren())) if n.getName().getString() == "EksenPlate"]     # noqa: E731
    size = camera.bounds(state.view()).DiagonalLength
    printing.choose_bed("Bambu Lab A1 mini"); yield 150
    check("the plate lies on the floor", len(plate()) == 1 and core.pref("BedOn", False))
    near("and does not count as part of the design", camera.bounds(state.view()).DiagonalLength, size, 1e-3)
    camera.fit(App.BoundBox(-95, -110, 0, 95, 95, 60)); yield 200
    grab("tabla")
    ink = printing.QtGui.QColor
    check("it fits", shell.plate.key[2] is True)
    r["taban"].Length = 200; d.recompute(); yield 200
    check("a part that is too high is told by the plate", shell.plate.key[2] is False, shell.plate.key)
    grab("buyuk")
    r["taban"].Length = 12; d.recompute(); yield 200
    check("and all is well again", shell.plate.key[2] is True and len(plate()) == 1)

    # ---- lying on a face, wherever it is
    vol = b.Shape.Volume
    b.Placement = App.Placement(V(40, -20, 15), App.Rotation(V(1, 2, 3), 40)); d.recompute(); yield 100
    commands.trigger("y.seat"); yield 150
    q = printing.room([b])
    check("it stands in the middle, on the floor", abs(q.ZMin) < .01 and abs(q.Center.x) < .01 and abs(q.Center.y) < .01, q)
    side = max((i for i, f in enumerate(b.Shape.Faces, 1) if f.Surface.TypeId == "Part::GeomPlane"), key=lambda i: b.Shape.Faces[i - 1].Area)
    for turn in (App.Rotation(), App.Rotation(V(1, 2, 3), 40), App.Rotation(V(1, 0, 0), 180), App.Rotation(V(0, 1, 0), 90)):
        b.Placement = App.Placement(V(5, 6, 7), turn); d.recompute()
        Gui.Selection.clearSelection(); Gui.Selection.addSelection(d.Name, b.Name, f"Face{side}")
        commands.trigger("y.laydown"); yield 120
        f = b.Shape.Faces[side - 1]
        n = f.normalAt(0, 0)
        check(f"the face looks down {turn.Angle:.1f}", n.z < -.9999 and abs(f.CenterOfMass.z) < .01 and abs(printing.room([b]).ZMin) < .01, n, f.CenterOfMass, printing.room([b]))
    near("the part itself stays the same", b.Shape.Volume, vol, 1e-3)
    d.undo(); yield 60
    check("one step back", abs(b.Placement.Rotation.Angle - math.pi / 2) < 1e-6, b.Placement)
    b.Placement = App.Placement(); d.recompute(); yield 60
    Gui.Selection.clearSelection()
    commands.trigger("y.laydown"); yield 60
    check("without a face it asks for one", shell.faces.active and shell.prompt.isVisible())
    Gui.Selection.addSelection(d.Name, b.Name, f"Face{side}"); yield 150
    check("and takes the one that is clicked", not shell.faces.active and b.Shape.Faces[side - 1].normalAt(0, 0).z < -.9999)
    b.Placement = App.Placement(); d.recompute(); yield 60

    # ---- the check
    Gui.Selection.clearSelection()
    t = time.perf_counter()
    commands.trigger("y.printcheck")
    log("open in", round((time.perf_counter() - t) * 1000), "ms")
    card = shell.sheets["printcheck"]
    line = lambda n: (card.lines[n].sign, card.lines[n].title, card.lines[n].detail)      # noqa: E731
    longest = 0
    while card.lines["Wall"].sign == "busy" and time.perf_counter() - t < 12:
        a = time.perf_counter(); yield 1; longest = max(longest, time.perf_counter() - a)
    log("ready after", round((time.perf_counter() - t) * 1000), "ms, longest pause", round(longest * 1000))
    yield 100
    grab("denetim")
    log([line(n) for n in card.lines])
    check("a sound solid that fits and stands well", [line(n)[0] for n in ("Sound", "Size", "Contact")] == ["ok", "ok", "ok"])
    under = sum(f.Area for f in b.Shape.Faces if f.Surface.TypeId == "Part::GeomPlane" and f.normalAt(0, 0).z < -.99 and f.CenterOfMass.z > .1)
    check("faces that hang over are found", line("Support")[0] == "warn" and card.solid.leaning > under * .98, card.solid.leaning, under)
    near("the weight", float(card.lines["Weight"].detail.split()[-2].replace(",", ".")), vol / 1000 * 1.24, 1)
    overlay = [n for n in map(root.getChild, range(root.getNumChildren())) if n.getName().getString() == "EksenPrintCheck"]
    check("they are painted on the model", len(overlay) == 1 and overlay[0].getNumChildren() >= 1)
    eye = card.solid.lookout()
    facing = (card.solid.normal[card.solid.leans] @ [eye.x, eye.y, eye.z] > .2)
    check("there is a side from which they are seen", (card.solid.area[card.solid.leans] * facing).sum() > card.solid.leaning * .3, eye, facing.sum(), len(facing))
    click(card.lines["Support"].button); yield 500
    grab("alttan")
    commands.trigger("y.printcheck"); yield 60
    check("the colours go with the card", not [n for n in map(root.getChild, range(root.getNumChildren())) if n.getName().getString() == "EksenPrintCheck"])

    # ---- thin walls: a plate 0.6 mm thick beside a thick one, and a wedge that is no wall
    e = App.newDocument("Ince"); yield 200
    o = e.addObject("Part::Feature", "Kutu")
    o.Shape = Part.makeBox(40, 30, 5).fuse(Part.makeBox(.6, 30, 25, V(20, 0, 5))).removeSplitter()
    e.recompute(); camera.home(0); yield 150
    commands.trigger("y.printcheck"); yield 60
    card = shell.sheets["printcheck"]
    t = time.perf_counter()
    while card.lines["Wall"].sign == "busy" and time.perf_counter() - t < 8:
        yield 10
    check("the thin wall is found", line("Wall")[0] == "warn" and abs(card.solid.thinnest()[0] - .6) < 1e-3, line("Wall"))
    spots = card.solid.thinnest()[1]
    check("exactly there", len(spots) and 19.9 < spots[:, :, 0].min() and spots[:, :, 0].max() < 20.7 and spots[:, :, 2].min() > 4.9, len(spots))
    grab("ince")
    o.Shape = Part.makeCone(10, 0.5, 15); e.recompute()
    yield from until(lambda: line("Wall")[0] == "ok" and line("Support")[0] == "ok", 12000)
    check("the card follows the design", line("Wall")[0] == "ok" and line("Support")[0] == "ok", line("Wall"), line("Support"))
    o.Shape = Part.makeSphere(10); o.Placement.Base = V(0, 0, 10); e.recompute()
    yield from until(lambda: line("Contact")[0] == "warn", 12000)
    check("a ball hardly touches the plate", line("Contact")[0] == "warn", line("Contact"))
    commands.trigger("y.printcheck"); yield 60

    # ---- files
    import Mesh
    was = printing.ask_file
    for kind in ("stl", "3mf"):
        f = f"{C}/top.{kind}"
        printing.ask_file = lambda k, n, f=f: f
        commands.trigger("y." + kind); yield 100
        q = Mesh.Mesh(f)
        near(f"{kind} holds the part", q.Volume, o.Shape.Volume, o.Shape.Volume * .01)
        near(f"{kind} where it stands", q.BoundBox.ZMin, 0, .02)

    # ---- an outline: a plate with a round hole, a slot and rounded corners
    s = Part.makeBox(100, 60, 3)
    s = s.makeFillet(8, [x for x in s.Edges if abs(x.tangentAt(0).z) > .9])
    s = s.cut(Part.makeCylinder(10, 10, V(25, 30, -1))).cut(Part.makeBox(30, 6, 10, V(55, 27, -1)).fuse(Part.makeCylinder(3, 10, V(55, 30, -1))).fuse(Part.makeCylinder(3, 10, V(85, 30, -1)))).removeSplitter()
    want = max(s.Faces, key=lambda f: f.Area)
    length, area = sum(x.Length for x in want.Edges), want.Area
    import importDXF, importSVG       # noqa: F401
    for turn in (App.Rotation(), App.Rotation(V(1, 1, 0), 73)):
        o.Shape = s; o.Placement = App.Placement(V(3, 4, 5), turn); e.recompute(); yield 60
        Gui.Selection.clearSelection()
        for kind in ("dxf", "svg"):
            f = f"{C}/yuz{round(math.degrees(turn.Angle))}.{kind}"
            printing.ask_file = lambda k, n, f=f: f
            commands.trigger("y.face" + kind); yield 60
            text = open(f).read()
            if kind == "dxf":
                check("lines, arcs and a circle", text.count("\nLINE\n") == 6 and text.count("\nARC\n") in (6, 7) and text.count("\nCIRCLE\n") == 1, text.count("\nLINE\n"), text.count("\nARC\n"), text.count("\nCIRCLE\n"))
                a = numbers(text)
                near("the whole path", a[0], length, 1e-2)
                check("within its size", a[1] == (100.0, 60.0) or a[1] == (60.0, 100.0), a[1])
            else:
                import xml.etree.ElementTree as ET
                x = ET.fromstring(text)
                check("the SVG has its size in millimetres", sorted((float(x.get("width")[:-2]), float(x.get("height")[:-2]))) == [60, 100] and len(x.findall(".//{*}path")) == 3, x.attrib)
                near("and the same area", abs(svg_area(x)), area, area * .002)
    printing.ask_file = was
    o.Placement = App.Placement(); e.recompute()

    # ---- a slicer, started free of FreeCAD's own surroundings
    if sys.platform.startswith("linux"):
        bin_ = C + "/bin"; os.makedirs(bin_, exist_ok=True)
        fake = bin_ + "/orca-slicer"
        open(fake, "w").write(f'#!/bin/sh\necho "$1" > {C}/got.txt\nenv > {C}/env.txt\n')
        os.chmod(fake, os.stat(fake).st_mode | stat.S_IXUSR)
        before = {k: os.environ.get(k) for k in ("PATH", "XDG_DATA_HOME")}
        os.environ["PATH"], os.environ["XDG_DATA_HOME"] = bin_ + ":" + before["PATH"], C + "/data"
        apps = f'{os.environ["XDG_DATA_HOME"]}/applications'; os.makedirs(apps, exist_ok=True)
        open(apps + "/com.bambulab.BambuStudio.desktop", "w").write(f"[Desktop Entry]\nName=Bambu Studio\nExec={bin_}/orca-slicer --file-forwarding x @@ %F @@\n")
        found = printing.slicers()
        check("the slicers of this computer", found.get("OrcaSlicer") == [fake, "%f"] and found.get("Bambu Studio", [])[-3:] == ["@@", "%f", "@@"], found)
        core.set_pref("Slicer", "OrcaSlicer")
        if os.path.exists(C + "/got.txt"):
            os.remove(C + "/got.txt")
        commands.trigger("y.slicer")
        for _ in range(40):
            yield 50
            if os.path.exists(C + "/env.txt") and os.path.getsize(C + "/env.txt"):
                break
        got = open(C + "/got.txt").read().strip()
        near("gets the part", Mesh.Mesh(got).Volume, o.Shape.Volume, 30)
        env = open(C + "/env.txt").read()
        check("and nothing of FreeCAD's own", "PYTHONHOME" not in env and "squashfs" not in env.replace("FC=", "").replace(os.environ.get("FC", "?"), "") and "FREECAD_USER_HOME" not in env and "PATH=" in env, [x for x in env.splitlines() if "squashfs" in x])
        for k, v in before.items():
            os.environ.pop(k) if v is None else os.environ.update({k: v})

    # ---- what one makes: tabs and tools change places, none goes away
    every = lambda: sorted(c.id for t in ("solid", "make") for g in (shell.ribbon.show_page(t), shell.ribbon.page.groups)[1] for c in g.seen + [x for x in g.more if x != "-"])      # noqa: E731
    all_ = every()
    for id, p in purpose.PURPOSES.items():
        purpose.choose(id); yield 40
        tabs = [i for i, _ in shell.ribbon.row.items]
        check(f"{id}: the tabs", tabs == p.tabs.split(), tabs)
        check(f"{id}: every tool is still there", every() == all_)
        shell.ribbon.show_page("solid"); yield 30
        grab("is_" + id)
    purpose.choose("metal"); shell.ribbon.show_page("solid"); yield 40
    check("revolve stands beside the sketch", [t.cmd.id for t in shell.ribbon.page.tools()][:3] == ["y.sketch", "y.revolve", "y.extrude"], [t.cmd.id for t in shell.ribbon.page.tools()][:6])
    near("100 cm³ of steel weigh 785 g", float(purpose.weight(100000).split()[0].replace(",", ".")), 785)
    purpose.choose("flat"); shell.ribbon.show_page("make"); yield 40
    check("the laser comes first", shell.ribbon.page.groups[0].tools[0].cmd.id == "y.facedxf")
    # ---- the plate belongs to the printing
    purpose.choose("print"); printing.choose_bed("Bambu Lab A1 mini"); yield 150
    root = state.view().getSceneGraph()
    plate = lambda: [n for n in map(root.getChild, range(root.getNumChildren())) if n.getName().getString() == "EksenPlate"]     # noqa: E731
    s = settings.Settings(shell.box); s.open("purpose"); yield 150
    rows = lambda: s.findChild(QtWidgets.QWidget, "setPrinter").isVisible()      # noqa: E731
    check("3D printing: the plate and the choice of the printer", len(plate()) == 1 and rows())
    purpose.choose("metal"); yield 150
    check("turning and milling: neither", not plate() and not rows() and not core.pref("BedOn", True), len(plate()), rows())
    grab("ayar_torna")
    s.find.setText("yazıcı" if core.turkish() else "printer"); yield 100
    check("the search still finds the printer", rows())
    s.find.clear(); yield 50
    purpose.choose("print"); yield 150
    check("back to printing: the plate is back", len(plate()) == 1 and rows())
    was = state.doc().Name
    s.shut(); yield 50
    check("the same design is in front after the settings", state.doc().Name == was and state.view().getSceneGraph() == root, state.doc().Name, was)
    printing.show_bed(False); purpose.choose("metal"); purpose.choose("print"); yield 100
    yield from until(lambda: not plate())
    check("a plate that was put away stays away", not plate(), core.pref("BedOn", False), core.pref("BedBack", False), purpose.current().id, state.view() is None, printing.shell().plate.key)
    purpose.choose("metal"); printing.choose_bed("Prusa MINI"); yield 100
    check("who wants the plate all the same gets it", len(plate()) == 1)
    core.set_pref("Stuff", "Bakır"); purpose.choose("all")
    check("a material of one's own stays", core.pref("Stuff", "") == "Bakır")


def numbers(text):
    """The length of all entities of a DXF, and its size."""
    t = [x.strip() for x in text.split("\n")]
    out, i, size = 0.0, t.index("ENTITIES") + 1, []
    pairs = [(t[j], t[j + 1]) for j in range(i, len(t) - 1, 2)]
    items, now = [], None
    for c, v in pairs:
        if c == "0":
            now = {"kind": v}
            items.append(now)
        else:
            now[c] = v
    for x in items:
        g = lambda k: float(x[k])       # noqa: B023,E731
        if x["kind"] == "LINE":
            out += math.dist((g("10"), g("20")), (g("11"), g("21")))
        elif x["kind"] == "CIRCLE":
            out += 2 * math.pi * g("40")
        elif x["kind"] == "ARC":
            out += math.radians((g("51") - g("50")) % 360) * g("40")
    k = t.index("$EXTMAX")
    return out, (round(float(t[k + 2]), 3), round(float(t[k + 4]), 3))


def svg_area(x):
    """What the paths enclose, holes taken off; drawn by Qt's own reader of nothing but M, L, A and Z."""
    total = 0.0
    for i, p in enumerate(x.findall(".//{*}path")):
        pts, d = [], re.findall(r"([MLAZ])([^MLAZ]*)", p.get("d"))
        for c, v in d:
            n = [float(q) for q in v.split()]
            if c in "ML":
                pts.append((n[0], n[1]))
            elif c == "A":
                r, large, sweep, bx, by = n[0], n[3], n[4], n[5], n[6]
                ax, ay = pts[-1]
                q = math.dist((ax, ay), (bx, by))
                h = math.sqrt(max(r * r - q * q / 4, 0)) * (1 if large == sweep else -1)
                cx, cy = (ax + bx) / 2 + h * (by - ay) / q * -1 * -1, (ay + by) / 2 - h * (bx - ax) / q
                if large == sweep:
                    cx, cy = (ax + bx) / 2 + h * (by - ay) / q, (ay + by) / 2 - h * (bx - ax) / q
                a0, a1 = math.atan2(ay - cy, ax - cx), math.atan2(by - cy, bx - cx)
                da = (a1 - a0) % (2 * math.pi) if sweep else -((a0 - a1) % (2 * math.pi))
                pts += [(cx + r * math.cos(a0 + da * k / 90), cy + r * math.sin(a0 + da * k / 90)) for k in range(1, 91)]
        s = abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1])) / 2)
        total += s if i == len(x.findall(".//{*}path")) - 1 else -s
    return total


import re  # noqa: E402

test(job)
