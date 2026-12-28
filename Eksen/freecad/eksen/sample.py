"""The sample part: a bearing bracket in thirteen real steps, to look around in and to try things on."""
import math

import FreeCAD as App
import Part
import Sketcher

V = App.Vector


def _outline(s, p):
    """A closed line through the points."""
    n, first = len(p), s.GeometryCount
    for i in range(n):
        s.addGeometry(Part.LineSegment(p[i], p[(i + 1) % n]), False)
    for i in range(n):
        s.addConstraint(Sketcher.Constraint("Coincident", first + i, 2, first + (i + 1) % n, 1))


def build(label=None, finished=True, tr=lambda text: text):
    """Returns (document, body, {name: step}). finished=False leaves the last sketch open to be extruded."""
    d = App.newDocument("Baglanti_ayagi")
    d.Label = label or tr("Bağlantı ayağı")
    b = d.addObject("PartDesign::Body", "Ayak")
    b.Label = tr("Ayak")
    plane = {f.Role: f for f in b.Origin.OriginFeatures}
    r = {}

    def sketch(name, text, on, up=0.0):
        s = b.newObject("Sketcher::SketchObject", name)
        s.Label = tr(text)
        s.AttachmentSupport = (plane[on], [""])
        s.MapMode = "FlatFace"
        s.AttachmentOffset = App.Placement(V(0, 0, up), App.Rotation())
        return s

    def step(kind, name, text, before=None, **values):
        f = b.newObject("PartDesign::" + kind, name)
        f.Label = tr(text)
        for a, v in values.items():
            setattr(f, a, v)
        if before is not None:
            before.Visibility = False
        d.recompute()
        return f

    s = r["e1"] = sketch("TabanEskizi", "Taban eskizi", "XY_Plane")
    _outline(s, [V(-58, -36), V(58, -36), V(58, 36), V(-58, 36)])
    s.addConstraint(Sketcher.Constraint("DistanceX", 0, 1, 0, 2, 116))
    s.addConstraint(Sketcher.Constraint("DistanceY", 1, 1, 1, 2, 72))
    base = r["taban"] = step("Pad", "Taban", "Taban", Profile=s, Length=12)
    upright = [f"Edge{i}" for i, e in enumerate(base.Shape.Edges, 1) if abs(e.Vertexes[0].Z - e.Vertexes[-1].Z) > 5]
    corners = r["koseler"] = step("Fillet", "Koseler", "Köşeler", base, Base=(base, upright), Radius=12)

    s = r["e2"] = sketch("KulakEskizi", "Kulak eskizi", "XZ_Plane", -23)
    for a, c in ((V(-24, 46), V(-24, 12)), (V(-24, 12), V(24, 12)), (V(24, 12), V(24, 46))):
        s.addGeometry(Part.LineSegment(a, c))
    s.addGeometry(Part.ArcOfCircle(Part.Circle(V(0, 46), V(0, 0, 1), 24), 0, math.pi))
    for a in ((0, 2, 1, 1), (1, 2, 2, 1)):
        s.addConstraint(Sketcher.Constraint("Coincident", *a))
    s.addConstraint(Sketcher.Constraint("Tangent", 2, 2, 3, 1))
    s.addConstraint(Sketcher.Constraint("Tangent", 0, 1, 3, 2))
    s.addGeometry(Part.Circle(V(0, 46), V(0, 0, 1), 12))
    lug = r["kulak"] = step("Pad", "Kulak", "Kulak", corners, Profile=s, Length=13, Reversed=True)

    s = r["e3"] = sketch("KaburgaEskizi", "Kaburga eskizi", "XZ_Plane", -26)
    _outline(s, [V(24, 12), V(48, 12), V(24, 40)])
    rib = r["kaburga"] = step("Pad", "Kaburga", "Kaburga", lug, Profile=s, Length=7, Reversed=True)
    m = r["ayna"] = d.addObject("PartDesign::Mirrored", "Ayna")     # sources first, then into the body: otherwise it is put at the wrong place
    m.Label = tr("Ayna")
    m.Originals = [rib]
    m.MirrorPlane = (plane["YZ_Plane"], [""])
    b.addObject(m)
    b.Tip = m
    rib.Visibility = False
    d.recompute()

    s = r["e4"] = sketch("DelikEskizi", "Delik eskizi", "XY_Plane", 12)
    for x in (-42, 42):
        s.addGeometry(Part.Circle(V(x, -20), V(0, 0, 1), 4.5))
    holes = r["delik"] = step("Hole", "VidaDelikleri", "Vida delikleri", Profile=s)
    holes.Diameter = 9
    holes.DepthType = "ThroughAll"
    holes.HoleCutType = "Counterbore"
    holes.HoleCutCustomValues = True
    holes.HoleCutDiameter = 16
    holes.HoleCutDepth = 5
    m.Visibility = False
    d.recompute()
    front = [f"Edge{i}" for i, e in enumerate(holes.Shape.Edges, 1) if e.BoundBox.ZLength < 1e-6 and abs(e.BoundBox.ZMin - 12) < 1e-6 and e.BoundBox.YMin < -35.9]
    edge = r["kenar"] = step("Fillet", "TabanKenari", "Taban kenarı", holes, Base=(holes, front), Radius=2)

    s = r["e5"] = sketch("YuvaEskizi", "Yuva eskizi", "XY_Plane", 12)
    for q in (17, 9):
        s.addGeometry(Part.Circle(V(0, -12), V(0, 0, 1), q))
    s.addConstraint(Sketcher.Constraint("Coincident", 0, 3, 1, 3))
    s.addConstraint(Sketcher.Constraint("Diameter", 0, 34))
    s.addConstraint(Sketcher.Constraint("Diameter", 1, 18))
    d.recompute()
    if finished:
        r["yuva"] = step("Pad", "Yuva", "Yuva", edge, Profile=s, Length=24)
    for n in ("e1", "e2", "e3", "e4", "e5"):
        r[n].Visibility = not finished and n == "e5"
    d.clearUndos()
    return d, b, r
