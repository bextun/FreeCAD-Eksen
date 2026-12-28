"""What we draw into the 3D view beside the model: the plate of the printer, the coloured places of the print check, the face of a section.
None of it can be clicked, and none of it counts when the view is fitted."""
import time

import FreeCAD as App
from pivy import coin
from PySide6 import QtGui

from .theme import SEMANTIC, T
from .viewport import signed

V = App.Vector


def rgba(color, alpha=255):
    c = QtGui.QColor(color)
    return signed((c.red() << 24) | (c.green() << 16) | (c.blue() << 8) | alpha)


def _dressed(node, points, color):
    p = coin.SoVertexProperty()
    p.vertex.setValues(0, len(points), points)
    p.orderedRGBA.setValues(0, 1, [color])
    node.vertexProperty = p
    return node


def faces(points, color, corners=3):
    """Triangles, or other flat pieces with so many corners each."""
    f = _dressed(coin.SoFaceSet(), points, color)
    n = len(points) // corners
    f.numVertices.setValues(0, n, [corners] * n)
    return [f]


def lines(ends, color, wide=1.0):
    """Pieces of line; every two points are one."""
    s, f = coin.SoDrawStyle(), _dressed(coin.SoLineSet(), ends, color)
    s.lineWidth = wide
    f.numVertices.setValues(0, len(ends) // 2, [2] * (len(ends) // 2))
    return [s, f]


def nearer(steps=1):
    """What follows lies on top of what is at the same place; with a negative number, behind it."""
    o = coin.SoPolygonOffset()
    o.factor, o.units = -.5 * steps, -steps
    return [o]


def group(name, *nodes):
    g = coin.SoType.fromName("SoSkipBoundingGroup").createInstance()
    g.setName(name)
    sep = coin.SoSeparator()
    for n, field, value in ((coin.SoPickStyle(), "style", coin.SoPickStyle.UNPICKABLE), (coin.SoLightModel(), "model", coin.SoLightModel.BASE_COLOR),
                            (coin.SoTransparencyType(), "value", coin.SoTransparencyType.BLEND)):
        setattr(n, field, value)
        sep.addChild(n)
    for n in nodes:
        sep.addChild(n)
    g.addChild(sep)
    return g


def has(view, name):
    root = view.getSceneGraph()
    return any(root.getChild(i).getName().getString() == name for i in range(root.getNumChildren()))


def drop(view, name):
    try:
        root = view.getSceneGraph()
        for i in reversed(range(root.getNumChildren())):
            if root.getChild(i).getName().getString() == name:
                root.removeChild(i)
    except (RuntimeError, ReferenceError, AttributeError):      # the view is gone
        pass


# ---------------------------------------------------------------- the face of a section
class Cut:
    """Where a section goes through material: red with hatching, as on its icon. FreeCAD itself shows hollow shells there."""
    NAME = "EksenCut"

    def __init__(self):
        self.shapes, self.cost = [], 0.0       # seconds that the last one took

    def read(self):
        import Part
        from . import jobs
        self.shapes = []
        for o in jobs.solids():
            s = Part.getShape(o)
            self.shapes += s.Solids if s is not None else []

    def show(self, view, axis, x):
        """`axis` is 0, 1 or 2; the plane lies at `x` on it."""
        start = time.perf_counter()
        drop(view, self.NAME)
        tris, edges = self._faces(axis, x)
        if tris:
            red = QtGui.QColor(SEMANTIC[T.dark]["cut"][1])
            view.getSceneGraph().insertChild(group(      # before the plane that cuts, or it would be cut as well
                self.NAME, *nearer(-3), *faces(tris, rgba(red)), *lines(self._hatch(axis, x, edges), rgba("#FFFFFF", 190), 1.4), *lines(edges, rgba("#14181B"), 1.6)), 0)
        self.cost = time.perf_counter() - start

    def _faces(self, axis, x):
        import Part
        tris, edges = [], []
        for s in self.shapes:
            b = s.BoundBox
            low, high = (b.XMin, b.YMin, b.ZMin), (b.XMax, b.YMax, b.ZMax)
            if not low[axis] + 1e-6 < x < high[axis] - 1e-6:
                continue
            u, v = [i for i in range(3) if i != axis]
            corners = []
            for a, c in ((low[u] - 1, low[v] - 1), (high[u] + 1, low[v] - 1), (high[u] + 1, high[v] + 1), (low[u] - 1, high[v] + 1), (low[u] - 1, low[v] - 1)):
                p = [0, 0, 0]
                p[axis], p[u], p[v] = x, a, c
                corners.append(V(*p))
            fine = max(.02, b.DiagonalLength / 900)
            try:
                found = s.common(Part.Face(Part.makePolygon(corners))).Faces
            except Exception:       # a shape that cannot be reckoned with stays hollow
                continue
            for f in found:
                p, t = f.tessellate(fine)
                tris += [tuple(p[i]) for one in t for i in one]
                for e in f.Edges:
                    q = [tuple(k) for k in (e.discretize(Deflection=fine) if e.Curve.TypeId != "Part::GeomLine" else [k.Point for k in e.Vertexes])]
                    edges += [k for pair in zip(q, q[1:]) for k in pair]
        return tris, edges

    @staticmethod
    def _hatch(axis, x, edges):
        """Lines at 45° that begin and end at the outline."""
        import numpy as np
        u, v = [i for i in range(3) if i != axis]
        e = np.array(edges).reshape(-1, 2, 3)
        along, across = e[:, :, u] - e[:, :, v], e[:, :, u] + e[:, :, v]
        step = max(.4, float(np.ptp(e.reshape(-1, 3), axis=0).max()) / 34)
        out = []
        for k in np.arange(np.floor(across.min() / step) + .5, across.max() / step) * step:
            a, b = across[:, 0] - k, across[:, 1] - k
            on = (a < 0) != (b < 0)
            at = np.sort(along[on, 0] + (along[on, 1] - along[on, 0]) * a[on] / (a[on] - b[on]))
            for w0, w1 in zip(at[::2], at[1::2]):
                if w1 - w0 > step / 3:
                    for w in (w0 + step / 8, w1 - step / 8):        # the outline stays free
                        p = [x, x, x]
                        p[u], p[v] = float(k + w) / 2, float(k - w) / 2
                        out.append(tuple(p))
        return out
