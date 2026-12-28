"""A drawing sheet with three views in one click, a measure, and no silent buttons."""
from kit import *


def job():
    from freecad.eksen import flows, jobs
    from freecad.eksen.camera import camera
    from freecad.eksen.shell import shell
    import sample_part
    asked = watch_modal()
    d, b, r = sample_part.build(); yield 250
    camera.home(0); yield 150
    shell.ribbon.pick("drawing"); yield 400
    flows.run("TechDraw_LengthDimension"); yield 300
    check("without a sheet we say what is missing", shell.toast.isVisible() and not jobs.pages())
    flows.run("TechDraw_ProjectionGroup"); yield 2500
    p = jobs.pages()
    check("one sheet", len(p) == 1 and jobs.open_page() is not None and jobs.open_page().Name == p[0].Name)
    p = p[0]
    g = next(o for o in d.Objects if o.TypeId == "TechDraw::DrawProjGroup")
    check("three views", sorted(v.Type for v in g.Views) == ["Front", "Left", "Top"], [v.Type for v in g.Views])
    check("usual scale", g.Scale in jobs.STEPS, g.Scale)
    k, s = g.Scale, b.Shape.BoundBox
    x0, x1 = float(g.X) - s.XLength * k / 2, float(g.X) + (s.XLength / 2 + s.YLength) * k + 14
    y0, y1 = float(g.Y) - (s.ZLength / 2 + s.YLength) * k - 14, float(g.Y) + s.ZLength * k / 2
    check("everything is on the paper", x0 > 5 and y0 > 5 and x1 < float(p.PageWidth) - 5 and y1 < float(p.PageHeight) - 5, x0, y0, x1, y1)
    n = [x for x in shell.mdi.subWindowList() if "MDIViewPage" in x.widget().metaObject().className()]
    check("sheet is open once", len(n) == 1)
    view = n[0].widget().findChild(QtWidgets.QGraphicsView)
    paper = next((i.sceneBoundingRect() for i in view.scene().items() if i.sceneBoundingRect().width() > 2000), None) if view else None
    seen = view.mapToScene(view.viewport().rect()).boundingRect()
    check("whole sheet is in sight", paper is not None and seen.adjusted(-20, -20, 20, 20).contains(paper), paper, seen)
    grab("sayfa")
    v = next(v for v in g.Views if v.Type == "Front")
    Gui.Selection.clearSelection()
    flows.run("TechDraw_LengthDimension"); yield 300
    check("says what to click", shell.toast.isVisible())
    edges = v.getVisibleEdges()
    i = max((i for i, e in enumerate(edges) if e.Curve.TypeId == "Part::GeomLine"), key=lambda i: edges[i].Length)
    Gui.Selection.addSelection(d.Name, v.Name, f"Edge{i}"); flows.run("TechDraw_LengthDimension"); yield 900
    m = [o for o in d.Objects if o.TypeId == "TechDraw::DrawViewDimension"]
    check("the hint is gone", not shell.toast.isVisible())
    check("title block filled in", p.Template.EditableTexts["title"] == "Bağlantı ayağı" and p.Template.EditableTexts["scale"] == "1 : 2" and p.Template.EditableTexts["sheet_number"] == "1 / 1", p.Template.EditableTexts)
    check("measure is there", len(m) == 1 and m[0].getRawValue() > 10, [o.TypeId for o in d.Objects][-3:])
    if shell.card.dialog is not None:
        shell.card.accept(); yield 300
    grab("olcu")
    n = sum("Dimension" in o.TypeId for o in d.Objects)
    Gui.Selection.clearSelection(); Gui.Selection.addSelection(d.Name, v.Name, f"Edge{i}"); T.keyClick(view.viewport(), Qt.Key.Key_D); yield 300
    yield from until(lambda: sum("Dimension" in o.TypeId for o in d.Objects) > n)
    check("D gives a measure on the sheet", sum("Dimension" in o.TypeId for o in d.Objects) == n + 1)
    T.keyClick(view.viewport(), Qt.Key.Key_S); yield 400
    check("S opens the search on the sheet", shell.palette.isVisible())


test(job)
