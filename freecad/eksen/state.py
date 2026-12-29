"""What is going on right now: document, view, active body, selection. Short questions with short answers."""
import FreeCAD as App
import FreeCADGui as Gui
import shiboken6

from .core import several, soon, tr
from .events import bus
from .measures import area, length, volume


def doc():
    return App.ActiveDocument


def view():
    """The active 3D view, or None (start page, drawing page, table)."""
    g = Gui.ActiveDocument
    v = g.ActiveView if g else None
    return v if v is not None and hasattr(v, "getSceneGraph") else None


def page(v):
    """The widget of a 3D view, or None while FreeCAD cannot give it. When a design has closed a moment ago and the new view lies at the same place
    in memory, FreeCAD hands out the dead entry of the old one: PySide has to drop it first."""
    for _ in range(3):
        w = v.graphicsView() if v is not None else None
        if w is None or shiboken6.isValid(w):
            return w
        shiboken6.invalidate(w)
    return None


def is_a(o, *types):
    try:
        return o is not None and any(o.isDerivedFrom(t) for t in types)
    except ReferenceError:      # it was deleted a moment ago
        return False


def is_sketch(o):
    return is_a(o, "Sketcher::SketchObject")


def is_body(o):
    return is_a(o, "PartDesign::Body")


def open_object():
    vp = bus.open
    if vp is None:
        return None
    try:
        return vp.Object
    except AttributeError:      # an assembly does not say which object it shows
        return next((o for o in doc().Objects if o.ViewObject == vp), None) if doc() else None
    except (ReferenceError, RuntimeError):
        return None


_leaving = [False]


def leave_assembly():
    """Ends the work on the assembly that is open. FreeCAD marks an assembly as "to be opened again" when one leaves it. It would then come back
    after the next step; and if it is gone by then, FreeCAD crashes (26.3). Taking away its place as the active assembly ends it without the mark."""
    o = open_object()
    if not is_a(o, "Assembly::AssemblyObject"):
        return False
    _leaving[0] = True
    try:
        for v in Gui.getDocument(o.Document.Name).mdiViewsOfType("Gui::MDIView"):      # it is noted in the view that was in front, which may be a drawing
            if hasattr(v, "getActiveObject") and v.getActiveObject("assembly") is not None:
                v.setActiveObject("assembly", None)
    finally:
        _leaving[0] = False
    return bus.open is None


def assembly_left(o):
    """An assembly was closed. If FreeCAD did it (Esc in the view), the mark is still there; opened and left once more, it is not."""
    if not _leaving[0]:
        soon(lambda: _unmark(o))


def _unmark(o):
    try:
        if bus.open is None and o.Document is doc() and Gui.ActiveDocument is not None and Gui.ActiveDocument.ActiveView is not None:
            Gui.ActiveDocument.setEdit(o)
            leave_assembly()
    except ReferenceError:      # it is gone
        pass


def in_sketch():
    return is_sketch(open_object())


def in_assembly():
    return is_a(open_object(), "Assembly::AssemblyObject")


def body_of(o):
    while o is not None:
        if is_body(o):
            return o
        o = o.getParentGeoFeatureGroup() if hasattr(o, "getParentGeoFeatureGroup") else None
    return None


def bodies(d=None):
    """The bodies of the design; not those that only show a milling cutter."""
    d = d or doc()
    return [o for o in d.Objects if is_body(o) and not is_tool(o)] if d else []


def is_tool(o):
    return any(getattr(p, "BitBody", None) is o for p in o.InList)


def tools(d):
    return [o for o in d.Objects if is_body(o) and is_tool(o)]


def body(create=False):
    """The body new steps go into. Chosen by itself: the active one, that of the selection, the only or the newest one."""
    d, v = doc(), view()
    if d is None or v is None:
        return None
    b = v.getActiveObject("pdbody")
    for s in Gui.Selection.getSelection(d.Name):
        own = body_of(s)
        if own is not None:
            if b is not own:
                activate(own)
            return own
    if b is not None:
        return b
    every = bodies(d)
    if every:
        activate(every[-1])
        return every[-1]
    if create:
        b = d.addObject("PartDesign::Body", "Body")
        from . import objects
        b.Label = objects.next_label(d, tr("Gövde"))
        part = v.getActiveObject("part")
        if part is not None:
            part.addObject(b)
        activate(b)
        d.recompute()
        return b
    return None


def activate(b):
    v = view()
    if v is not None:
        v.setActiveObject("pdbody", b)


def users(sketch):
    """Steps that are made from this sketch."""
    return [o for o in sketch.InList if hasattr(o, "Profile") and o.Profile and sketch in (o.Profile if isinstance(o.Profile, list) else [o.Profile[0]])
            or sketch in (getattr(o, "Sections", None) or []) or _first(getattr(o, "Spine", None)) is sketch]


def _first(x):
    return x[0] if isinstance(x, (tuple, list)) and x else x


def free_sketch(b=None):
    """The newest sketch nothing is made from yet: what "Uzat" means when nothing is selected."""
    d = doc()
    if d is None:
        return None
    b = b or body()
    found = [o for o in d.Objects if is_sketch(o) and o.GeometryCount and not users(o) and not o.isDerivedFrom("App::Link")]
    own = [o for o in found if body_of(o) is b]
    return (own or [o for o in found if body_of(o) is None] or [None])[-1]


class Picked:
    """The selection, sorted: objects and the names of their parts."""

    def __init__(self):
        d = doc()
        self.items = Gui.Selection.getSelectionEx(d.Name) if d else []
        self.edges, self.faces, self.points, self.objects, self.regions = [], [], [], [], []
        for s in self.items:
            names = [n.rsplit(".", 1)[-1] for n in s.SubElementNames]
            o = s.Object
            if any(names) and is_body(o) and o.Tip is not None:
                o = o.Tip       # the same face, but of the last step: a sketch on the body itself would go round in circles
            for n in names:
                kind = (self.edges if n.startswith("Edge") else self.faces if n.startswith("Face") else self.points if n.startswith("Vertex")
                        else self.regions if n.startswith("InternalFace") else None)
                if kind is not None:
                    kind.append((o, n))
            if not any(names):
                self.objects.append(s.Object)

    @property
    def sketches(self):
        out = [o for o in self.objects if is_sketch(o)]
        for o, _ in self.edges + self.points + self.faces + self.regions:
            if is_sketch(o) and o not in out:
                out.append(o)
        return out

    @property
    def flat_faces(self):
        return [(o, n) for o, n in self.faces if flat(o, n)]

    def __bool__(self):
        return bool(self.items)


def shape_of(o, name):
    try:
        return o.getSubObject(name) if name else o.Shape
    except Exception:
        return None


def region(o, name):
    """The area behind "InternalFace3" of a sketch."""
    try:
        return o.InternalShape.Faces[int(name[12:]) - 1]
    except Exception:
        return None


def flat(o, name):
    s = shape_of(o, name)
    return s is not None and s.ShapeType == "Face" and s.Surface.TypeId == "Part::GeomPlane"


def describe():
    """One line about the selection for the right end of the time line."""
    p = Picked()
    if not p:
        return ""
    e, f, v = p.edges, p.faces, p.points
    if len(e) == 1 and not f and not v:
        s = shape_of(*e[0])
        if s is None:
            return ""
        c = getattr(s, "Curve", None)
        if c is not None and c.TypeId == "Part::GeomCircle":
            whole = s.isClosed()
            return f"{tr('Daire') if whole else tr('Yay')} · {tr('çap') if whole else tr('yarıçap')} {length(c.Radius * (2 if whole else 1))} · {tr('uzunluk')} {length(s.Length, 1)}"
        return f"{tr('Kenar')} · {length(s.Length)}"
    if len(f) == 1 and not e and not v:
        s = shape_of(*f[0])
        if s is None:
            return ""
        if s.Surface.TypeId == "Part::GeomCylinder":
            return f"{tr('Silindir yüz')} · {tr('çap')} {length(s.Surface.Radius * 2)}"
        return f"{tr('Yüz')} · {area(s.Area)}"
    if len(v) == 1 and not e and not f:
        q = shape_of(*v[0])
        return f"{tr('Nokta')} · {length(q.X, unit=False)}, {length(q.Y, unit=False)}, {length(q.Z)}" if q is not None else ""
    parts = []
    if p.regions:
        parts.append(f"{several(len(p.regions), 'bölge')} · {area(sum(getattr(region(*x), 'Area', 0) for x in p.regions))}")
    if e:
        parts.append(f"{several(len(e), 'kenar')} · {tr('toplam')} {length(sum(getattr(shape_of(*x), 'Length', 0) for x in e), 1)}")
    if f:
        parts.append(f"{several(len(f), 'yüz')} · {tr('toplam')} {area(sum(getattr(shape_of(*x), 'Area', 0) for x in f))}")
    if v:
        parts.append(several(len(v), "nokta"))
    if not parts and len(p.objects) == 1:
        from .objects import label
        o = p.objects[0]
        s, name = getattr(o, "Shape", None), label(o)
        if is_sketch(o):
            n = o.GeometryCount
            return f"{name} · {several(n, 'çizgi')}"
        if s is not None and not s.isNull() and 1e-6 < s.Volume < 1e30:      # a plane has no end
            from .purpose import weight
            return " · ".join(x for x in (name, volume(s.Volume), weight(s.Volume)) if x)
        return name
    if not parts:
        parts.append(f"{len(p.objects)} {tr('öğe seçili')}")
    return " · ".join(parts)


def parallel(v):
    """Does this view show things without perspective?"""
    return v.getCameraType() == "Orthographic"
