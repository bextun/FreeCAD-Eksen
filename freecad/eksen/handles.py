"""The arrows and arcs of FreeCAD on the model, with which a measure is pulled: a colour of their own that stands out from the part, the blue
preview and both backgrounds. They are slim, and all the same easy to take hold of: there is unseen room around them."""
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
# In units of ten pixels, on every screen: see `unit`. FreeCAD has .8, 2.5, 3.5, .2 and .7 for a ball in place of the arrow
ARROW = {"coneBottomRadius": .62, "coneHeight": 2.1, "cylinderHeight": 3.6, "cylinderRadius": .1, "sphereRadius": .6}
ARC = {"sphereRadius": .6, "arcThickness": 2.5}        # .8, 4 pixels
FOOT = .07              # the line from where the arrow started; .15
GRIP, ROOM, SHAFT = "EksenGrip", 1.35, .4       # how far from the middle of a head or a knob, and of a shaft, the hand may be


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
        out = [at(0, y + (ARROW["coneHeight"] + ARROW["cylinderHeight"]) * unit(v) * s), at(0, y)]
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


def unit(v):
    """How many of FreeCAD's units are ten pixels. One is worth 1.5 % of the height of the view, so that by itself an arrow is
    twice as thick on a large screen as in a small window."""
    return 10 / (.015 * max(200, v.getSize()[1] / dpr(v)))


def steady(node, v):
    """The same for the handle that moves a part: it is as large on every screen."""
    size, f = App.ParamGet("User parameter:BaseApp/Preferences/View").GetFloat("DraggerScale", .03) * unit(v), node.getField("draggerSize")
    if f is not None and abs(f.getValue() - size) > 1e-5:
        f.setValue(size)
        cam = v.getCameraNode()
        (cam.getField("height") or cam.position).touch()        # FreeCAD looks at it when the camera moves


def inside(kit):
    """The group in which a part of FreeCAD's keeps its shapes."""
    return kit.getChildren()[0]


def grip(shape, k=1):
    """Unseen room around an arrow or a knob, in which it is taken hold of as well."""
    group, size = inside(shape), lambda name: shape.getField(name) and shape.getField(name).getValue()
    g = next((group.getChild(i) for i in range(group.getNumChildren()) if group.getChild(i).getName().getString() == GRIP), None)
    if g is None:
        g, unseen, at = coin.SoSeparator(), coin.SoDrawStyle(), shape.getField("pivotPosition")
        g.setName(GRIP)
        unseen.style.setValue(coin.SoDrawStyle.INVISIBLE)
        g.addChild(unseen)
        for body in (coin.SoCylinder(), coin.SoCylinder()) if size("coneHeight") else (coin.SoSphere(),):
            move = coin.SoTranslation()
            if at is not None:          # the knob of an arc
                move.translation.connectFrom(at)
            g.addChild(move)
            g.addChild(body)
        first = next((i for i in range(group.getNumChildren()) if group.getChild(i).isOfType(coin.SoTranslation.getClassTypeId()) or group.getChild(i).isOfType(coin.SoShape.getClassTypeId())), group.getNumChildren())
        group.insertChild(g, first)     # before what is drawn: every piece of FreeCAD's arrow moves on the next one
    if not size("coneHeight"):
        g.getChild(2).radius.setValue(ROOM * k)
        return
    shaft, head = size("cylinderHeight"), size("coneHeight")
    for i, r, high, up in ((1, SHAFT, shaft, shaft / 2), (3, ROOM, head, (shaft + head) / 2)):
        g.getChild(i).translation.setValue(0, up, 0)
        g.getChild(i + 1).radius.setValue(r * k)
        g.getChild(i + 1).height.setValue(high)


def shape_of(shape, sizes, k):
    for name, size in sizes.items():
        f = shape.getField(name)
        if f is not None and abs(f.getValue() - size * k) > 1e-6:
            f.setValue(size * k)
    grip(shape, k)


def dress():
    v = state.view()
    if v is None:
        return
    k, thick = unit(v), ARC["arcThickness"] * dpr(v)        # this one is in pixels anyway
    arc = {**ARC, "arcThickness": thick / k}
    base, active = map(rgb, HANDLE[T.dark])
    for kind, part, sizes in ((LINEAR, "arrow", ARROW), (TURNING, "rotator", arc)):
        for p in paths(v.getSceneGraph(), kind):
            d = p.getTail().getPart("dragger", False)
            if d is not None:
                d.getField("color").setValue(base)
                d.getField("activeColor").setValue(active)
                foot = d.getPart("baseGeom", False)      # the thin line from where the arrow started
                if foot is not None and foot.getField("color") is not None:
                    foot.getField("color").setValue(base)
                    foot.getField("cylinderRadius").setValue(FOOT * k)
                shape = d.getPart(part, False)
                if shape is not None:
                    shape_of(shape, sizes, k)
            p.unref()
    for p in paths(v.getSceneGraph(), MOVING):
        steady(p.getTail(), v)
        if not busy(p.getTail()):
            cross(p.getTail(), {**ARC, "arcThickness": thick})
        p.unref()


def busy(node):
    """The card that moves a part takes care of its handle itself."""
    from .shell import shell
    m = shell.hands.mover
    return m is not None and m.there and m.node == node


def cross(node, arc):
    """The arrows and arcs that move a whole part: three axes in the colours the card has for them, thick enough to take hold of."""
    for axis, plane, color in (("x", "yz", T.ax), ("y", "zx", T.ay), ("z", "xy", T.az)):
        for kind, part, sizes in (("Translator", "arrow", {"coneBottomRadius": .8, "cylinderRadius": .12}), ("Rotator", "rotator", arc)):
            box = node.getPart(f"{axis}{kind}Dragger", False)
            d = box and box.getPart("dragger", False)
            if not d:
                continue
            d.getField("color").setValue(rgb(color.name()))
            shape = d.getPart(part, False)
            if shape:
                shape_of(shape, sizes, 1)
        flat = node.getPart(f"{plane}PlanarTranslatorColor", False)
        if flat:
            flat.rgb.setValue(rgb(color.name()))


def begin(shell):
    later = Later(dress, 0, shell)
    for s in (bus.task, bus.recomputed, bus.theme, bus.resized):      # some steps get their arrows only when something was chosen
        s.connect(later)
    return later
