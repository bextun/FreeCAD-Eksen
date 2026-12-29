"""The arrows and arcs of FreeCAD on the model, with which a measure is pulled: a colour of their own that stands out from the part, the blue
preview and both backgrounds, and a head that is easy to see and to take hold of."""
import math

import FreeCAD as App
from pivy import coin

from . import measures, state
from .camera import camera, dpr
from .core import Later, guard
from .events import bus
from .presets import HANDLE
from .theme import T

V = App.Vector
LINEAR, TURNING, MOVING = "SoLinearDraggerContainer", "SoRotationDraggerContainer", "SoTransformDragger"
ARROW = {"coneBottomRadius": 1.35, "coneHeight": 3.4, "cylinderHeight": 3.1, "cylinderRadius": .3}      # FreeCAD has .8, 2.5, 3.5, .2
ARC = {"sphereRadius": 1.25, "arcThickness": 5.0}      # .8, 4


def rgb(color):
    return coin.SbColor(*(int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)))


def paths(root, kind, first=False):
    """Paths to the handles that are in the view now."""
    coin.SoBaseKit.setSearchingChildren(True)
    try:
        a = coin.SoSearchAction()
        a.setType(coin.SoType.fromName(kind))
        a.setInterest(coin.SoSearchAction.FIRST if first else coin.SoSearchAction.ALL)
        a.setSearchingAll(False)
        a.apply(root)
        if first:
            found = [a.getPath()] if a.getPath() is not None else []
        else:
            all_ = a.getPaths()
            found = [all_[i] for i in range(all_.getLength())]
        out = []
        for p in found:
            if p.getTail().getTypeId().getName().getString() != kind:       # one of the six inside the cross that moves a whole part
                continue
            p = p.copy()
            p.ref()
            out.append(p)
        return out
    finally:
        coin.SoBaseKit.setSearchingChildren(False)


def alive(path, kind):
    """Is the handle still there? A path ends earlier when what it led to was taken away."""
    return path.getTail().getTypeId().getName().getString() == kind


def points(v, path, kind):
    """What of a handle has to stay free, in the model: foot and tip of an arrow, or the knob of an arc and its two sides. The tip or knob comes first.
    Nothing for a handle that is switched off."""
    node = path.getTail()
    f = node.getField("visible")
    if f is not None and not f.getValue():
        return []
    d = node.getPart("dragger", False)
    w, h = v.getSize()
    m = coin.SoGetMatrixAction(coin.SbViewportRegion(w, h))
    head = path.copy(0, path.getLength() - 1)
    head.ref()
    m.apply(head)
    foot, turn, s = coin.SbVec3f(node.getField("translation").getValue()), node.getField("rotation").getValue(), d.getField("geometryScale").getValue().getValue()[1]

    def at(x, y, z=0):
        p = coin.SbVec3f(*[a + b for a, b in zip(foot.getValue(), turn.multVec(coin.SbVec3f(x, y, z)).getValue())])
        return V(*m.getMatrix().multVecMatrix(p).getValue())
    if kind == LINEAR:
        y = d.getField("translation").getValue().getValue()[1]
        out = [at(0, y + (ARROW["coneHeight"] + ARROW["cylinderHeight"]) * s), at(0, y)]
    else:
        r = d.getPart("rotator", False)
        turned = d.getField("rotation").getValue()
        x, y, z = r.getField("pivotPosition").getValue().getValue()
        wide = r.getField("arcAngle")      # some have a shape of another kind
        half, far = wide.getValue() / 2 if wide is not None else math.pi / 6, math.hypot(x, y)
        mid = math.atan2(y, x)
        out = [at(*turned.multVec(coin.SbVec3f(far * s * math.cos(a), far * s * math.sin(a), z * s)).getValue()) for a in (mid, mid - half, mid + half)]
    head.unref()
    return out


ROUND, FIVE = (.1, .5, 1, 2, 5, 10, 20, 50, 100, 200, 500, 1000), 5      # steps worth stopping at; FreeCAD goes on by five of its increments at a time


def fine(v, least=2):
    """Takes hold of an arrow: the measure goes on in the smallest round steps that the hand can tell apart, `least` pixels long. Left alone, FreeCAD
    takes 0.5 or 5 mm, by how near one is. It writes its own value again whenever the view changes, so this is done for every pull."""
    unit, seen, high = measures.now(), v.getPointOnViewport, camera.height(v.getCameraNode())
    flat = v.getSize()[1] / dpr(v) / high       # pixels for a millimetre
    for p in paths(v.getSceneGraph(), LINEAR):
        ends = points(v, p, LINEAR)
        if ends and (ends[0] - ends[1]).Length > 1e-6:
            along = (ends[0] - ends[1]).normalize() * high * .2
            (x0, y0), (x1, y1) = seen(ends[1]), seen(ends[1] + along)
            pixels = max(flat / 4, math.hypot(x1 - x0, y1 - y0) / dpr(v) / along.Length)      # the same as the arrow lies in the picture
            each = unit.mm * unit.step
            step = next((s for s in ROUND if s * each * pixels >= least), ROUND[-1]) * each
            p.getTail().getPart("dragger", False).getField("translationIncrement").setValue(step / FIVE)
        p.unref()


def dress():
    v = state.view()
    if v is None:
        return
    base, active = map(rgb, HANDLE[T.dark])
    for kind, part, sizes in ((LINEAR, "arrow", ARROW), (TURNING, "rotator", ARC)):
        for p in paths(v.getSceneGraph(), kind):
            d = p.getTail().getPart("dragger", False)
            if d is not None:
                d.getField("color").setValue(base)
                d.getField("activeColor").setValue(active)
                foot = d.getPart("baseGeom", False)      # the thin line from where the arrow started
                if foot is not None and foot.getField("color") is not None:
                    foot.getField("color").setValue(base)
                shape = d.getPart(part, False)
                for name, size in sizes.items() if shape is not None else ():
                    f = shape.getField(name)
                    if f is not None and abs(f.getValue() - size) > 1e-6:
                        f.setValue(size)
            p.unref()
    for p in paths(v.getSceneGraph(), MOVING):
        if not busy(p.getTail()):
            cross(p.getTail())
        p.unref()


def busy(node):
    """The card that moves a part takes care of its handle itself."""
    from .shell import shell
    m = shell.hands.mover
    return m is not None and m.there and m.node == node


def cross(node):
    """The arrows and arcs that move a whole part: three axes in the colours the card has for them, thick enough to take hold of."""
    for axis, plane, color in (("x", "yz", T.ax), ("y", "zx", T.ay), ("z", "xy", T.az)):
        for kind, part, sizes in (("Translator", "arrow", {"coneBottomRadius": 1.2, "cylinderRadius": .3}), ("Rotator", "rotator", ARC)):
            box = node.getPart(f"{axis}{kind}Dragger", False)
            d = box and box.getPart("dragger", False)
            if not d:
                continue
            d.getField("color").setValue(rgb(color.name()))
            shape = d.getPart(part, False)
            for name, size in sizes.items() if shape else ():
                f = shape.getField(name)
                if f is not None and abs(f.getValue() - size) > 1e-6:
                    f.setValue(size)
        flat = node.getPart(f"{plane}PlanarTranslatorColor", False)
        if flat:
            flat.rgb.setValue(rgb(color.name()))


def begin(shell):
    later = Later(dress, 0, shell)
    for s in (bus.task, bus.recomputed, bus.theme):      # some steps get their arrows only when something was chosen
        s.connect(later)
    return later
