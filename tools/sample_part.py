"""Builds the bracket of the approved drafts with real PartDesign steps. Returns (document, body, dict of steps)."""
import FreeCAD as App, Part, Sketcher
V = App.Vector
def _poli(s, p, yatay=()):
    n = len(p); ilk = s.GeometryCount
    for i in range(n): s.addGeometry(Part.LineSegment(p[i], p[(i + 1) % n]), False)
    for i in range(n): s.addConstraint(Sketcher.Constraint("Coincident", ilk + i, 2, ilk + (i + 1) % n, 1))
def build(label="Bağlantı ayağı", finished=True):
    d = App.newDocument("Baglanti_ayagi"); d.Label = label
    b = d.addObject("PartDesign::Body", "Ayak"); b.Label = "Ayak"; o = {f.Role: f for f in b.Origin.OriginFeatures}
    def esk(ad, etiket, duzlem, ote=App.Placement()):
        s = b.newObject("Sketcher::SketchObject", ad); s.Label = etiket
        s.AttachmentSupport = (o[duzlem], [""]); s.MapMode = "FlatFace"; s.AttachmentOffset = ote; return s
    def oz(tur, ad, etiket, **k):
        f = b.newObject("PartDesign::" + tur, ad); f.Label = etiket
        for a, v in k.items(): setattr(f, a, v)
        return f
    r = {}
    s = r["e1"] = esk("TabanEskizi", "Taban eskizi", "XY_Plane"); _poli(s, [V(-58, -36), V(58, -36), V(58, 36), V(-58, 36)])
    s.addConstraint(Sketcher.Constraint("DistanceX", 0, 1, 0, 2, 116)); s.addConstraint(Sketcher.Constraint("DistanceY", 1, 1, 1, 2, 72))
    f = r["taban"] = oz("Pad", "Taban", "Taban", Profile=s, Length=12); d.recompute()
    dik = [f"Edge{i+1}" for i, e in enumerate(f.Shape.Edges) if abs(e.Vertexes[0].Z - e.Vertexes[-1].Z) > 5]
    k = r["koseler"] = oz("Fillet", "Koseler", "Köşeler", Base=(f, dik), Radius=12); f.Visibility = False; d.recompute()
    s = r["e2"] = esk("KulakEskizi", "Kulak eskizi", "XZ_Plane", App.Placement(V(0, 0, -23), App.Rotation()))
    s.addGeometry(Part.LineSegment(V(-24, 46), V(-24, 12))); s.addGeometry(Part.LineSegment(V(-24, 12), V(24, 12))); s.addGeometry(Part.LineSegment(V(24, 12), V(24, 46)))
    s.addGeometry(Part.ArcOfCircle(Part.Circle(V(0, 46), V(0, 0, 1), 24), 0, 3.141592653589793))
    for a in ((0, 2, 1, 1), (1, 2, 2, 1)): s.addConstraint(Sketcher.Constraint("Coincident", *a))
    s.addConstraint(Sketcher.Constraint("Tangent", 2, 2, 3, 1)); s.addConstraint(Sketcher.Constraint("Tangent", 0, 1, 3, 2))
    s.addGeometry(Part.Circle(V(0, 46), V(0, 0, 1), 12))
    f = r["kulak"] = oz("Pad", "Kulak", "Kulak", Profile=s, Length=13, Reversed=True); k.Visibility = False; d.recompute()
    s = r["e3"] = esk("KaburgaEskizi", "Kaburga eskizi", "XZ_Plane", App.Placement(V(0, 0, -26), App.Rotation())); _poli(s, [V(24, 12), V(48, 12), V(24, 40)])
    g = r["kaburga"] = oz("Pad", "Kaburga", "Kaburga", Profile=s, Length=7, Reversed=True); f.Visibility = False; d.recompute()
    m = r["ayna"] = d.addObject("PartDesign::Mirrored", "Ayna"); m.Label = "Ayna"  # sources first, then into the body: otherwise it is put at the wrong place
    m.Originals = [g]; m.MirrorPlane = (o["YZ_Plane"], [""]); b.addObject(m); b.Tip = m; g.Visibility = False; d.recompute()
    s = r["e4"] = esk("DelikEskizi", "Delik eskizi", "XY_Plane", App.Placement(V(0, 0, 12), App.Rotation()))
    for x in (-42, 42): s.addGeometry(Part.Circle(V(x, -20), V(0, 0, 1), 4.5))
    h = r["delik"] = oz("Hole", "VidaDelikleri", "Vida delikleri", Profile=s)
    h.Diameter = 9; h.DepthType = "ThroughAll"; h.HoleCutType = "Counterbore"; h.HoleCutCustomValues = True; h.HoleCutDiameter = 16; h.HoleCutDepth = 5
    m.Visibility = False; d.recompute()
    ust = [f"Edge{i+1}" for i, e in enumerate(h.Shape.Edges) if e.BoundBox.ZLength < 1e-6 and abs(e.BoundBox.ZMin - 12) < 1e-6 and e.BoundBox.YMin < -35.9]
    k = r["kenar"] = oz("Fillet", "TabanKenari", "Taban kenarı", Base=(h, ust), Radius=2); h.Visibility = False; d.recompute()
    s = r["e5"] = esk("YuvaEskizi", "Yuva eskizi", "XY_Plane", App.Placement(V(0, 0, 12), App.Rotation()))
    s.addGeometry(Part.Circle(V(0, -12), V(0, 0, 1), 17)); s.addGeometry(Part.Circle(V(0, -12), V(0, 0, 1), 9))
    s.addConstraint(Sketcher.Constraint("Coincident", 0, 3, 1, 3)); s.addConstraint(Sketcher.Constraint("Diameter", 0, 34)); s.addConstraint(Sketcher.Constraint("Diameter", 1, 18)); d.recompute()
    if finished: r["yuva"] = oz("Pad", "Yuva", "Yuva", Profile=s, Length=24); k.Visibility = False; d.recompute()
    for x in ("e1", "e2", "e3", "e4", "e5"): r[x].Visibility = not finished and x == "e5"
    d.clearUndos(); return d, b, r
