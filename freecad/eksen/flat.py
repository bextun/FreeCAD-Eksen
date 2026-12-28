"""For laser cutters and the like: the outline of a flat face as DXF or SVG, in millimetres, with true lines and arcs."""
import math

import FreeCAD as App

from . import measures, state
from .core import complain, tr

V = App.Vector


def shell():
    from .shell import shell as s
    return s


class Outline:
    """The edges of a face laid flat: each contour a list of ("line", a, b), ("arc", centre, radius, from, to, a, b, counterclockwise), ("circle", centre, radius) or ("curve", points)."""

    def __init__(self, face):
        n = face.normalAt(0, 0)
        flat = App.Placement(V(), App.Rotation(n, V(0, 0, 1)) if n.z < .9999 else App.Rotation())
        straight = max((e for e in face.Edges if type(e.Curve).__name__ == "Line"), key=lambda e: e.Length, default=None)
        if straight is not None:        # the longest straight edge lies level or upright, however the part stands
            d = flat.Rotation.multVec(straight.tangentAt(straight.FirstParameter))
            a = math.degrees(math.atan2(d.y, d.x)) % 90
            flat = App.Placement(V(), App.Rotation(V(0, 0, 1), -a if a <= 45 else 90 - a)).multiply(flat)
        s = face.copy()
        s.Placement = flat.multiply(s.Placement)
        low = V(s.BoundBox.XMin, s.BoundBox.YMin, s.BoundBox.ZMin)
        s.translate(low * -1)
        outer = s.OuterWire
        self.width, self.height, self.length = s.BoundBox.XLength, s.BoundBox.YLength, sum(e.Length for e in s.Edges)
        inner = [w for w in s.Wires if not w.isSame(outer)]
        self.contours = [("INNER", self._contour(w)) for w in inner] + [("OUTER", self._contour(outer))]       # holes are cut first

    @staticmethod
    def _contour(wire):
        out = []
        for e in wire.OrderedEdges:
            a, b = e.firstVertex(True).Point, e.lastVertex(True).Point
            kind = type(e.Curve).__name__
            if kind == "Line":
                out.append(("line", a, b))
            elif kind == "Circle" and e.isClosed():
                out.append(("circle", e.Curve.Center, e.Curve.Radius))
            elif kind == "Circle":
                c, m = e.Curve.Center, e.valueAt((e.FirstParameter + e.LastParameter) / 2)
                turn = (m - a).cross(b - m).z > 0
                angle = lambda p: math.degrees(math.atan2(p.y - c.y, p.x - c.x)) % 360      # noqa: B023,E731
                out.append(("arc", c, e.Curve.Radius, *((angle(a), angle(b)) if turn else (angle(b), angle(a))), a, b, turn))
            else:
                p = e.discretize(Deflection=.01)
                if (p[0] - a).Length > (p[-1] - a).Length:
                    p.reverse()
                out.append(("curve", p))
        return out

    def dxf(self):
        """The oldest wide-spread form (R12): every program for cutting reads it."""
        o = ["0", "SECTION", "2", "HEADER", "9", "$ACADVER", "1", "AC1009", "9", "$INSUNITS", "70", "4", "9", "$EXTMIN", "10", "0.0", "20", "0.0", "9", "$EXTMAX", "10", f"{self.width:.6f}",
             "20", f"{self.height:.6f}", "0", "ENDSEC", "0", "SECTION", "2", "TABLES", "0", "TABLE", "2", "LAYER", "70", "2"]
        for name, color in (("INNER", 1), ("OUTER", 7)):
            o += ["0", "LAYER", "2", name, "70", "0", "62", str(color), "6", "CONTINUOUS"]
        o += ["0", "ENDTAB", "0", "ENDSEC", "0", "SECTION", "2", "ENTITIES"]
        xy = lambda p, a="10", b="20": [a, f"{p.x:.6f}", b, f"{p.y:.6f}"]       # noqa: E731
        for layer, items in self.contours:
            for kind, *x in items:
                if kind == "line":
                    o += ["0", "LINE", "8", layer, *xy(x[0]), *xy(x[1], "11", "21")]
                elif kind == "circle":
                    o += ["0", "CIRCLE", "8", layer, *xy(x[0]), "40", f"{x[1]:.6f}"]
                elif kind == "arc":
                    o += ["0", "ARC", "8", layer, *xy(x[0]), "40", f"{x[1]:.6f}", "50", f"{x[2]:.6f}", "51", f"{x[3]:.6f}"]
                else:
                    o += ["0", "POLYLINE", "8", layer, "66", "1", "70", "0"]
                    for p in x[0]:
                        o += ["0", "VERTEX", "8", layer, *xy(p)]
                    o += ["0", "SEQEND", "8", layer]
        return "\n".join(o + ["0", "ENDSEC", "0", "EOF", ""])

    def svg(self):
        at = lambda p: f"{p.x:.4f} {self.height - p.y:.4f}"      # noqa: E731  (SVG counts downwards)
        paths = []
        for _, items in self.contours:
            d = ""
            for kind, *x in items:
                if kind == "circle":
                    c, r = x
                    d += f"M{at(c + V(r, 0, 0))}A{r:.4f} {r:.4f} 0 1 0 {at(c - V(r, 0, 0))}A{r:.4f} {r:.4f} 0 1 0 {at(c + V(r, 0, 0))}"
                    continue
                first = x[0][0] if kind == "curve" else x[4] if kind == "arc" else x[0]
                d += "" if d else f"M{at(first)}"
                if kind == "line":
                    d += f"L{at(x[1])}"
                elif kind == "arc":
                    c, r, a, b, _, end, turn = x
                    d += f"A{r:.4f} {r:.4f} 0 {int((b - a) % 360 > 180)} {int(not turn)} {at(end)}"
                else:
                    d += "".join(f"L{at(p)}" for p in x[0][1:])
            paths.append(f'<path d="{d}Z"/>')
        w, h = f"{self.width:.4f}", f"{self.height:.4f}"
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}mm" height="{h}mm" viewBox="0 0 {w} {h}">\n'
                f'<g fill="none" stroke="#000" stroke-width="0.1">\n' + "\n".join(paths) + "\n</g>\n</svg>\n")


def flattest():
    """The largest flat face of what is in sight: for a plate that is the one to cut."""
    from .printing import parts
    best = max(((f.Area, o, i) for o in parts() for i, f in enumerate(o.Shape.Faces, 1) if f.Surface.TypeId == "Part::GeomPlane"), key=lambda x: x[0], default=None)
    return (best[1], f"Face{best[2]}") if best else None


def save(kind):
    p = state.Picked() if state.doc() else None
    chosen = p.flat_faces if p else []
    if len(chosen) > 1:
        return shell().say(tr("Bir tek düz yüz seç."), "ipucu")
    if not chosen and p and p.faces:
        return shell().say(tr("Düz bir yüz seç."), "ipucu")
    what = chosen[0] if chosen else flattest() if state.doc() else None
    if what is None:
        return shell().say(tr("Önce bir gövde yap ya da göster."), "ipucu")
    from . import printing
    o = state.body_of(what[0]) or what[0]
    try:
        line = Outline(state.shape_of(*what))
    except Exception:
        complain("the outline of a face")
        return shell().say(tr("Bu yüzün çizgileri okunamadı."), "uyari")
    file = printing.ask_file(kind, printing.file_name([o]))
    if not file:
        return
    try:
        with open(file, "w", encoding="ascii", newline="\r\n" if kind == "dxf" else "\n") as f:
            f.write(getattr(line, kind)())
    except OSError:
        return shell().say(tr("Dosya yazılamadı. Başka bir klasör dene."), "uyari")
    printing.saved(file, tr("{} × {}, kesim yolu {}").format(measures.length(line.width, 1, unit=False), measures.length(line.height, 1), measures.length(line.length, 0)))
