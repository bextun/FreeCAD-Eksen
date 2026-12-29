"""The handle that moves a whole part. FreeCAD puts its arrows, arcs and small plates on top of each other; here one sees either three arrows
(move) or three rings (turn), one colour and one letter for each axis. What the hand is over lights up, and while it pulls the others step back.
Every piece is still FreeCAD's own dragger: only its shape, its colour and whether it is seen are set here."""
import math

from pivy import coin
from PySide6 import QtCore
from PySide6.QtCore import Qt

import FreeCAD as App

from . import handles, measures, state
from .camera import camera, dpr
from .core import guard, tr
from .events import bus
from .place import Tag
from .theme import T

V, R = App.Vector, App.Rotation
AXES = "xyz"
PLANES = {"yz": "x", "zx": "y", "xy": "z"}      # each plate has the colour of the axis that stands on it
SIDES = {"yz": "zy", "zx": "xz", "xy": "xy"}    # the axes along its own two sides, as FreeCAD has turned it
SHAFT, HEAD, WIDE, THIN = 10.8, 2.6, .8, .12   # an arrow, in the units of FreeCAD's dragger; ten of them are about 100 pixels
PLATE, OUT = 2.5, 5.4                           # the size of a plate and how far it is from the middle
RING, LINE, FINE = 10.5, 2.6, 48                # a ring: how far out, how thick (pixels), out of how many pieces
AWAY = .955                                     # an arrow that points at the eye like this is only in the way
MOVE, TURN = "move", "turn"


def mix(a, b, k):
    """The colour a, k parts of it replaced by b."""
    a, b = handles.rgb(a), handles.rgb(b)
    return coin.SbColor(*(x + (y - x) * k for x, y in zip(a.getValue(), b.getValue())))


def letter(text):
    """One letter on a small plate in the colour that is in force."""
    n = coin.SoType.fromName("SoFrameLabel").createInstance()
    n.getField("string").setValue(text)
    n.getField("textColor").setValue(coin.SbColor(1, 1, 1))
    n.getField("horAlignment").setValue(coin.SoImage.CENTER)
    n.getField("vertAlignment").setValue(coin.SoImage.HALF)
    n.getField("border").setValue(False)
    n.getField("backgroundUseBaseColor").setValue(True)
    return n


class Mover(QtCore.QObject):
    """One for the card that is open. `mode` says what is seen. FreeCAD turns its whole handle together with the part; here the other pieces keep still
    while one is pulled, and afterwards the card brings the handle back to the axes of the design. `rest` is how it is turned while nobody pulls."""

    def __init__(self, view, parent, stage):
        super().__init__(parent)
        self.view, self.path, self.mode, self.over, self.held, self.seen, self.rest, self.light = view, None, MOVE, None, None, None, None, None
        found = handles.paths(view.getSceneGraph(), handles.MOVING)
        for p in found[1:]:
            p.unref()
        if found:
            self.path, self.node = found[0], found[0].getTail()
            self.tag = Tag(stage, "ln")
            self._build()
            self.settle()
            camera.moved.connect(self.face)
            bus.theme.connect(self.dress)

    @property
    def there(self):
        return self.path is not None and handles.alive(self.path, handles.MOVING)

    def close(self):
        if self.path is None:
            return
        if self.held:
            self.grab(None)
        camera.moved.disconnect(self.face)
        bus.theme.disconnect(self.dress)
        self.hover(None)
        self.tag.hide()
        self.tag.deleteLater()
        self.path.unref()
        self.path = None

    def _build(self):
        get = lambda n: self.node.getPart(n, False)      # noqa: E731
        self.arrows = {a: get(f"{a}TranslatorDragger") for a in AXES}
        self.rings = {a: get(f"{a}RotatorDragger") for a in AXES}
        self.plates = {p: (get(f"{p}PlanarTranslatorDragger"), get(f"{p}PlanarTranslatorColor")) for p in PLANES}
        self.marks, self.panes, self.corner = {}, {p: [] for p in PLANES}, {}
        shapes = {**{a: n.getPart("dragger", False).getPart("arrow", False) for a, n in self.arrows.items()}, **{"@" + a: n.getPart("dragger", False).getPart("rotator", False) for a, n in self.rings.items()}}
        self.picks = {**{n: [c for c in handles.inside(s).getChildren() if c.isOfType(coin.SoPickStyle.getClassTypeId())] for n, s in shapes.items()}, **{p: [] for p in PLANES}}
        turned = lambda n: R(*n.getField("rotation").getValue().getValue())      # noqa: E731
        self.bases = [(n, turned(n)) for n in (*self.arrows.values(), *self.rings.values(), *(get(f"{p}PlanarTranslatorRotation") for p in PLANES))]
        for a, box in self.arrows.items():
            s = box.getPart("dragger", False).getPart("arrow", False)
            for f, x in (("cylinderHeight", SHAFT), ("coneHeight", HEAD)):
                s.getField(f).setValue(x)
            handles.grip(s)
        for a, box in self.rings.items():
            s = box.getPart("dragger", False).getPart("rotator", False)
            s.getField("sphereRadius").setValue(.01)        # instead of the knob: the letter
            s.getField("arcAngle").setValue(math.pi / 2)
            s.getField("arcRadius").setValue(RING)
            g, at = coin.SoSeparator(), coin.SoTranslation()
            g.addChild(at)
            g.addChild(letter(a.upper()))
            handles.inside(s).addChild(g)
            self.marks[a] = at
            if a == "x":
                self._edge(handles.inside(s))
        for p, (box, _) in self.plates.items():
            for part in ("planarTranslator", "planarTranslatorActive"):
                box.setPart(part, self._plate(p))

    def _edge(self, group):
        """A thin circle at which the front halves of the three rings end: together they look like a ball."""
        g, pick, self.edge_color, thin, self.edge, line = coin.SoSeparator(), coin.SoPickStyle(), coin.SoBaseColor(), coin.SoDrawStyle(), coin.SoCoordinate3(), coin.SoLineSet()
        pick.style.setValue(coin.SoPickStyle.UNPICKABLE)
        thin.lineWidth.setValue(1.2 * dpr(self.view))
        line.numVertices.setValue(FINE + 1)
        for n in (pick, self.edge_color, thin, self.edge, line):
            g.addChild(n)
        group.addChild(g)

    def _plate(self, p):
        """A pane with an edge around it, between the two arrows it moves along."""
        g, there, h = coin.SoSeparator(), coin.SoSwitch(), PLATE / 2
        g.addChild(there)
        at, pick, flat, glass, cube = coin.SoTranslation(), coin.SoPickStyle(), coin.SoLightModel(), coin.SoMaterial(), coin.SoCube()
        pick.style.setValue(coin.SoPickStyle.SHAPE_ON_TOP)
        flat.model.setValue(coin.SoLightModel.BASE_COLOR)
        glass.diffuseColor.setIgnored(True)
        glass.transparency.setValue(.55)
        cube.width.setValue(PLATE)
        cube.height.setValue(PLATE)
        cube.depth.setValue(.06)
        solid, wide, points, edge = coin.SoMaterial(), coin.SoDrawStyle(), coin.SoCoordinate3(), coin.SoLineSet()
        solid.diffuseColor.setIgnored(True)
        solid.transparency.setValue(0)
        wide.lineWidth.setValue(1.4 * dpr(self.view))
        points.point.setValues(0, 5, [(-h, -h, 0), (h, -h, 0), (h, h, 0), (-h, h, 0), (-h, -h, 0)])
        edge.numVertices.setValue(5)
        for n in (at, pick, flat, glass, cube, solid, wide, points, edge):
            there.addChild(n)
        self.panes[p].append((there, glass, at))
        self.picks[p].append(pick)
        return g

    # ---- how it looks
    def _turned(self):
        return R(*self.node.getField("rotation").getValue().getValue())

    @property
    def where(self):
        """The point it stands at, around which the part turns."""
        return V(*self.node.getField("translation").getValue().getValue())

    @property
    def turn(self):
        """How far the part has been turned since the hand took hold."""
        return self._turned().multiply(self.rest.inverted())

    def settle(self):
        """The way the handle is turned now is how it stands from now on."""
        quiet(self.view)
        self.rest = self._turned()
        self._keep()
        self.dress()

    def _keep(self, but=None):
        """Turns every piece back by as much as the handle was turned; not the one in the hand."""
        back = self._turned().inverted().multiply(self.rest)
        for n, base in self.bases:
            q, f = back.multiply(base), n.getField("rotation")
            if n is not but and not R(*f.getValue().getValue()).isSame(q, 1e-6):
                f.setValue(coin.SbRotation(*q.Q))

    def show(self, mode):
        self.mode = mode
        self.hover(None)
        self.dress()

    @guard
    def dress(self):
        """The colours, and what is large because the hand is there."""
        if not self.there:
            return
        if not self.held:
            handles.steady(self.node, self.view)
        k, front = dpr(self.view), self.held or self.over
        far = "#565E68" if T.dark else "#A3ABB5"

        def tone(name, axis):
            c = color(axis)
            if self.held and self.held != name:
                return mix(c, far, .8)
            return mix(c, "#FFFFFF" if T.dark else "#000000", .22 if name == front else 0)
        for a, box in self.arrows.items():
            d, on = box.getPart("dragger", False), a == front
            d.getField("color").setValue(tone(a, a))
            d.getField("activeColor").setValue(tone(a, a))
            s = d.getPart("arrow", False)
            s.getField("coneBottomRadius").setValue(WIDE * (1.25 if on else 1))
            s.getField("cylinderRadius").setValue(THIN * (1.6 if on else 1))
        for a, box in self.rings.items():
            d, on = box.getPart("dragger", False), "@" + a == front
            d.getField("color").setValue(tone("@" + a, a))
            d.getField("activeColor").setValue(tone("@" + a, a))
            d.getPart("rotator", False).getField("arcThickness").setValue(LINE * k * (1.7 if on else 1))
        for p, (_, paint) in self.plates.items():
            paint.rgb.setValue(tone(p, PLANES[p]))
            for _, glass, _ in self.panes[p]:
                glass.transparency.setValue(.2 if p == front else .55)
        self.edge_color.rgb.setValue(handles.rgb("#7C858F" if T.dark else "#8B939C"))
        self.seen = None
        self.face()

    @guard
    def face(self, *_):
        """What points at the eye cannot be pulled and only hides the rest; of a ring one sees the half that is in front."""
        if self.held or not self.there:
            return
        eye = self._eye()
        now = tuple(round(x, 3) for x in eye), self.mode
        if now == self.seen:
            return
        self.seen = now
        move, along = self.mode == MOVE, {a: eye["xyz".index(a)] for a in AXES}
        for a, box in self.arrows.items():
            box.getField("visible").setValue(move and abs(along[a]) < AWAY)
        for p, panes in self.panes.items():
            seen = move and abs(along[PLANES[p]]) > .25
            if seen:
                self.corner[p] = self._corner(p, eye)
            for there, _, at in panes:
                there.whichChild.setValue(coin.SO_SWITCH_ALL if seen else coin.SO_SWITCH_NONE)
                if seen:
                    at.translation.setValue(self.corner[p][0] * OUT, self.corner[p][1] * OUT, 0)
        for a, box in self.rings.items():
            box.getField("visible").setValue(not move)
            if not move:
                self._ring(a, box, eye)
        if not move:
            u = eye.cross(V(0, 0, 1) if abs(eye.z) < .9 else V(1, 0, 0)).normalize()
            w, turn = eye.cross(u), R(*self.rings["x"].getField("rotation").getValue().getValue()).inverted()
            self.edge.point.setValues(0, FINE + 1, [tuple(turn.multVec((u * math.cos(t) + w * math.sin(t)) * RING)) for t in (i * math.tau / FINE for i in range(FINE + 1))])

    def _corner(self, p, eye):
        """Between which arrows the plate is. In some views the arrow behind lies right across the usual corner; then it goes to the next one."""
        u = eye.cross(V(0, 0, 1) if abs(eye.z) < .9 else V(1, 0, 0)).normalize()
        w = eye.cross(u)
        flat = lambda q: (q.dot(u), q.dot(w))       # noqa: E731
        axis = {a: V(*(float(x == a) for x in AXES)) for a in AXES}

        def room(corner):
            x, y = flat(axis[SIDES[p][0]] * (corner[0] * OUT) + axis[SIDES[p][1]] * (corner[1] * OUT))
            free = []
            for a in AXES:
                ax, ay = flat(axis[a] * (SHAFT + HEAD))
                n = ax * ax + ay * ay
                k = max(0, min(1, (x * ax + y * ay) / n)) if n > 1e-6 else 0
                free.append(math.hypot(x - k * ax, y - k * ay))
            return min(3, *free) + .8 * sum(c > 0 for c in corner) + (.5 if self.corner.get(p) == corner else 0)
        return max(((i, j) for i in (1, -1) for j in (1, -1)), key=room)

    def _eye(self):
        """The direction from the handle to the eye, along the axes of the handle."""
        m = coin.SoGetMatrixAction(coin.SbViewportRegion(*self.view.getSize()))
        m.apply(self.path)
        _, turn, _, _ = m.getMatrix().getTransform()
        cam = camera.node()
        r = R(*turn.getValue()).multiply(self._turned())
        if cam.isOfType(coin.SoPerspectiveCamera.getClassTypeId()):
            at = m.getMatrix().multVecMatrix(self.node.getField("translation").getValue())
            d = V(*cam.position.getValue().getValue()) - V(*at.getValue())
        else:
            d = camera.rotation(cam).multVec(V(0, 0, 1))
        return r.inverted().multVec(d.normalize() if d.Length else V(0, 0, 1))

    def _ring(self, a, box, eye, whole=False):
        """The front half, and all of it when it faces the eye."""
        turn = R(*box.getField("rotation").getValue().getValue())
        e = turn.inverted().multVec(eye)
        flat, mid = math.hypot(e.x, e.y), math.atan2(e.y, e.x)
        half = math.pi if whole else math.pi / 2 * (1 + max(0, min(1, (.35 - flat) / .2)))
        s = box.getPart("dragger", False).getPart("rotator", False)
        step = 2 * half / FINE
        s.getPart("arcCoords", False).point.setValues(0, FINE + 1, [(RING * math.cos(mid - half + i * step), RING * math.sin(mid - half + i * step), 0) for i in range(FINE + 1)])
        s.getPart("arc", False).numVertices.setValue(FINE + 1)
        # the letter sits between the two other axes, on the side that is nearest to the eye
        others = [V(*(float(x == b) for x in AXES)) for b in AXES if b != a]
        best = max(((i, j) for i in (1, -1) for j in (1, -1)), key=lambda w: round((others[0] * w[0] + others[1] * w[1]).dot(eye), 2) + .001 * (w[0] + w[1]))
        at = turn.inverted().multVec((others[0] * best[0] + others[1] * best[1]).normalize() * RING + eye * 2)     # a little nearer: no line runs across it
        self.marks[a].translation.setValue(at.x, at.y, at.z)

    # ---- the hand
    def under(self, pos):
        """What the pointer is over: "x" an arrow, "@x" a ring, "xy" a plate, or None."""
        if not self.there:
            return None
        v = self.view
        w, h = v.getSize()
        a = coin.SoRayPickAction(coin.SbViewportRegion(w, h))
        a.setPoint(coin.SbVec2s(round(pos.x() * dpr(v)), round(h - 1 - pos.y() * dpr(v))))
        a.setRadius(.85 * v.getViewer().getPickRadius())        # a little less than FreeCAD reaches: what lights up it surely takes
        a.apply(v.getViewer().getSoRenderManager().getSceneGraph())
        p = a.getPickedPoint()
        if p is None:
            return None
        way = coin.cast(p.getPath(), "SoFullPath")
        for name, n in self._pieces():
            if way.containsNode(n):
                return name
        return None

    def _pieces(self):
        return [(a, n) for a, n in self.arrows.items()] + [("@" + a, n) for a, n in self.rings.items()] + [(p, n[0]) for p, n in self.plates.items()]

    @property
    def picking(self):
        """FreeCAD's own options are waiting for a click on the model."""
        return self.node.getPart("pickStyle", False).style.getValue() == coin.SoPickStyle.UNPICKABLE

    def hover(self, name):
        if name == self.over:
            return
        self.over = name
        from .shell import shell
        gl = shell.hands.gl
        if gl is not None:
            gl.setCursor(Qt.CursorShape.PointingHandCursor) if name else gl.unsetCursor()
        if self.path is not None:
            self.dress()

    def grab(self, name):
        """The hand has taken hold: a ring is seen whole now, and everything else steps back. None: it has let go."""
        self._light(not name)
        for piece, styles in self.picks.items():        # where two of them are close FreeCAD has to take the one that is lit, too
            for s in styles:
                s.style.setValue(coin.SoPickStyle.SHAPE_ON_TOP if name in (None, piece) else coin.SoPickStyle.UNPICKABLE)
        if name and name[0] == "@":
            self._ring(name[1], self.rings[name[1]], self._eye(), whole=True)
        self.held = name
        self.dress()
        if not name:
            self.tag.hide()

    def _light(self, on):
        """FreeCAD lights up the faces the pointer crosses, also on the way with an arrow in the hand."""
        for p in handles.paths(self.view.getSceneGraph(), "SoFCUnifiedSelection", first=True):
            f = p.getTail().getField("preselectionMode")
            if not on and self.light is None:
                self.light = f.get()
                f.set("OFF")
            elif on and self.light is not None:
                f.set(str(self.light))
                self.light = None
            p.unref()

    def pulled(self, pos):
        """How far it is by now, beside the hand."""
        name, f = self.held, self.node.getField
        if name is None or not self.there:
            return
        if name[0] == "@":
            self._keep(but=self.rings[name[1]])
        if name[0] == "@":
            n = f(f"rotationIncrementCount{name[1].upper()}").getValue()
            text = f"{name[1].upper()}  {measures.number(math.degrees(n * f('rotationIncrement').getValue()), 1)}°"
        else:
            each = f("translationIncrement").getValue()
            text = "   ".join(f"{a.upper()}  {measures.length(f(f'translationIncrementCount{a.upper()}').getValue() * each)}" for a in sorted(name))
        self.tag.tone = {**{a: f"a{a}" for a in AXES}, **{p: f"a{a}" for p, a in PLANES.items()}}[name.lstrip("@")]
        self.tag.put(text, QtCore.QPointF(pos.x(), pos.y() - 34))
        self.tag.raise_()


def color(axis):
    return getattr(T, f"a{axis}").name()


def quiet(view):
    """FreeCAD also draws a small cross at the origin of the design. Next to the handle it only raises the question which one is meant."""
    for p in handles.paths(view.getSceneGraph(), "SoFCPlacementIndicatorKit"):
        parent = coin.cast(p, "SoFullPath").getNodeFromTail(1)
        parent.removeChild(p.getTail())
        p.unref()
