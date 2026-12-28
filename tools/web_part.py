"""Writes the sample part for the web page: every step of its history as a small mesh.
    FREECAD/AppRun freecadcmd tools/web_part.py --pass FOLDER       makes FOLDER/part.bin and FOLDER/part.json

part.bin holds for each solid   vertices (3 int16 position in 1/100 mm, uint8 face, uint8 new, 3 int8 normal, pad: 12 bytes),
triangles (3 uint16 each) and edge lines (2 points of 3 int16, uint8 new, pad: 14 bytes); sketches are lines only."""
import json
import math
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import FreeCAD as App
import sample_part

V, OUT = App.Vector, sys.argv[-1]
FINE, ROUND = .06, math.radians(9)
# step, icon, what it does to the material, how it comes in: "grow" from its sketch along a direction, or "show"
STEPS = [("e1", "eskiz", "sketch"), ("taban", "uzat", "add", V(0, 0, 0), V(0, 0, 1)), ("koseler", "yuvarla", "mod"),
         ("e2", "eskiz", "sketch"), ("kulak", "uzat", "add", V(0, 23, 0), V(0, -1, 0)), ("e3", "eskiz", "sketch"), ("kaburga", "uzat", "add", V(0, 26, 0), V(0, -1, 0)),
         ("ayna", "ayna", "add"), ("e4", "eskiz", "sketch"), ("delik", "delik", "cut", V(0, 0, 12), V(0, 0, -1)), ("kenar", "yuvarla", "mod"),
         ("e5", "eskiz", "sketch"), ("yuva", "uzat", "add", V(0, 0, 12), V(0, 0, 1))]


def surface(face):
    """What makes two faces lie on the same surface."""
    s, r = face.Surface, lambda x: round(x, 3) + 0.0
    kind = s.TypeId.split("::")[-1]
    if kind == "GeomPlane":
        n = face.normalAt(0, 0)
        return kind, r(n.x), r(n.y), r(n.z), r(n.dot(face.CenterOfMass))
    if kind == "GeomCylinder":
        a = s.Axis if s.Axis.x + s.Axis.y + s.Axis.z > 0 else s.Axis * -1
        c = s.Center - a * s.Center.dot(a)
        return kind, r(s.Radius), *map(r, a), *map(r, c)
    m = face.CenterOfMass
    return kind, r(face.Area), r(m.x), r(m.y), r(m.z)


def points(edge):
    return edge.discretize(Angular=ROUND, Curvature=.02, Minimum=2) if edge.Curve.TypeId != "Part::GeomLine" else [v.Point for v in edge.Vertexes]


def lines(edges, new=lambda e: 0):
    out = b""
    for e in edges:
        p = points(e)
        for a, b in zip(p, p[1:]):
            out += struct.pack("<6hBx", *(round(c * 100) for q in (a, b) for c in q), new(e))
    return out


def solid(shape, before):
    known = {surface(f) for f in before.Faces} if before else set()
    fresh = [surface(f) not in known for f in shape.Faces]
    verts, tris, n = b"", b"", 0
    for i, f in enumerate(shape.Faces):
        p, t = f.tessellate(FINE)
        for q in p:
            k = f.normalAt(*f.Surface.parameter(q))
            verts += struct.pack("<3hBB3bx", *(round(c * 100) for c in q), i, fresh[i], *(round(c * 127) for c in k))
        for a, b, c in t:
            # the triangle goes round the same way as the normal of its face
            m = f.normalAt(*f.Surface.parameter((p[a] + p[b] + p[c]) / 3))
            tris += struct.pack("<3H", *((a + n, b + n, c + n) if (p[b] - p[a]).cross(p[c] - p[a]).dot(m) > 0 else (a + n, c + n, b + n)))
        n += len(p)
    of = {}
    for f, x in zip(shape.Faces, fresh):
        for e in f.Edges:
            of[e.hashCode()] = of.get(e.hashCode(), 0) or x
    return verts, tris, lines(shape.Edges, lambda e: int(of.get(e.hashCode(), 0)))


def main():
    d, body, r = sample_part.build()
    blob, about, before = b"", [], None
    for key, icon, kind, *grow in STEPS:
        o, step = r[key], {"icon": icon, "kind": kind}
        parts = ("edges",)
        if kind == "sketch":
            data = (lines(o.Shape.Edges),)
        else:
            parts, data = ("verts", "tris", "edges"), solid(o.Shape, before)
            before = o.Shape
        if grow:
            step["from"], step["along"] = ([round(c, 3) for c in v] for v in grow)
        for name, part in zip(parts, data):
            blob += bytes(-len(blob) % 4)
            step[name] = [len(blob), len(part)]
            blob += part
        about.append(step)
    with open(os.path.join(OUT, "part.bin"), "wb") as f:
        f.write(blob)
    with open(os.path.join(OUT, "part.json"), "w", encoding="utf-8") as f:
        json.dump(about, f, separators=(",", ":"))
    print("part.bin", len(blob), [(s["icon"], s.get("verts", [0, 0])[1] // 12, s.get("tris", [0, 0])[1] // 6, s["edges"][1] // 14) for s in about])


main()
