"""The camera of the active 3D view: who looks where, smooth flights, fitting, orbiting."""
import math

import FreeCAD as App
import FreeCADGui as Gui
from pivy import coin
from PySide6 import QtCore
from PySide6.QtCore import Signal

from . import state
from .core import Later, guard, pref
from .events import bus

V, R = App.Vector, App.Rotation
HOME = V(1, -1, 1)
CORNER = 35.264      # how high the eye stands when it looks at a cube from its corner


class Camera(QtCore.QObject):
    moved = Signal()    # the active view looks different; at most once per turn of the event loop

    def __init__(self):
        super().__init__()
        self._sensor, self._node, self._flight, self._goal, self._end = None, None, None, None, None
        self._moved = Later(self.moved.emit, 0, self)
        self._follow = Later(self.follow, 0, self)
        bus.view.connect(self._follow)
        bus.document.connect(self._follow)

    def follow(self):
        """Watches the camera of the active view. Called again when the kind of camera changes."""
        v = state.view()
        node = v.getCameraNode() if v is not None else None
        if self._sensor is not None:
            self._sensor.detach()
            self._sensor = None
        self._node = node
        if node is not None:
            self._sensor = coin.SoNodeSensor(self._changed, None)
            self._sensor.setPriority(0)
            self._sensor.attach(node)
        self.moved.emit()

    @guard
    def _changed(self, *_):
        self._moved()

    # ---- reading
    @staticmethod
    def node(v=None):
        v = v or state.view()
        return v.getCameraNode() if v is not None else None

    @staticmethod
    def rotation(cam):
        return R(*cam.orientation.getValue().getValue())

    @staticmethod
    def height(cam):
        """Height of what is seen at the distance of the model, in mm."""
        if cam.isOfType(coin.SoOrthographicCamera.getClassTypeId()):
            return cam.height.getValue()
        return 2 * cam.focalDistance.getValue() * math.tan(cam.heightAngle.getValue() / 2)

    @classmethod
    def target(cls, cam):
        """The point in the middle of the picture."""
        return V(*cam.position.getValue().getValue()) - cls.rotation(cam).multVec(V(0, 0, 1)) * cam.focalDistance.getValue()

    # ---- moving
    @classmethod
    def put(cls, cam, rot, target, height, reach=0):
        if cam.isOfType(coin.SoOrthographicCamera.getClassTypeId()):
            far = max(cam.focalDistance.getValue(), reach, height)
            cam.height.setValue(height)
        else:
            far = height / 2 / math.tan(cam.heightAngle.getValue() / 2)
        p = target + rot.multVec(V(0, 0, 1)) * far
        cam.enableNotify(False)     # one redraw for all four values
        cam.orientation.setValue(*rot.Q)
        cam.focalDistance.setValue(far)
        cam.enableNotify(True)
        cam.position.setValue(p.x, p.y, p.z)

    def fly(self, rot=None, target=None, height=None, ms=260, reach=0):
        """A short, smooth flight to a new place. Whatever is not given stays."""
        cam = self.node()
        if cam is None:
            return
        self.stop()
        r0, t0, h0 = self.rotation(cam), self.target(cam), self.height(cam)
        r1, t1, h1 = rot or r0, target or t0, height or h0
        if not pref("Smooth", True):
            ms = 0
        if r0.inverted().multiply(r1).Angle < 1e-4 and (t1 - t0).Length < h1 * 1e-4 and abs(h1 - h0) < h1 * 1e-4 or ms == 0:
            self.put(cam, r1, t1, h1, reach)
            return

        def step(k):
            if k >= 1:
                self.put(cam, r1, t1, h1, reach)
            else:
                self.put(cam, r0.slerp(r1, k), t0 + (t1 - t0) * k, h0 * (h1 / h0) ** k, reach)
        self._end = r1, t1, h1, reach
        a = self._flight = QtCore.QVariantAnimation(self)
        a.setStartValue(0.0)
        a.setEndValue(1.0)
        a.setDuration(ms)
        a.setEasingCurve(QtCore.QEasingCurve.Type.InOutCubic)
        a.valueChanged.connect(guard(step))
        a.finished.connect(guard(lambda: self._landed(a)))
        a.start()

    def _landed(self, a):
        if self._flight is a:
            self._flight = self._goal = self._end = None
        a.deleteLater()

    def stop(self):
        a, self._flight, self._goal, self._end = self._flight, None, None, None
        try:
            if a is not None and a.state() != QtCore.QAbstractAnimation.State.Stopped:
                a.stop()
        except RuntimeError:    # already gone
            pass

    def land(self):
        """Whoever zooms or moves the picture during a flight means the view it leads to: we are there at once. Stopped on the way, the picture
        would stand askew; flown on, it would forget what the hand did."""
        end = self._end
        self.stop()
        if end is not None and self.node() is not None:
            self.put(self.node(), *end)

    def orbit(self, dx, dy, around=None, free=False):
        """Turns like a globe on a table: sideways about the vertical, up and down over the pole at most. `free`: like a ball in the hand, to every side."""
        cam = self.node()
        if cam is not None:
            self.stop()
            self.put(cam, *self._orbited(self.rotation(cam), self.target(cam), dx, dy, around, free), self.height(cam))

    def turn(self, dx, dy, ms=140):
        """The same as a small flight, for the arrow keys. A key pressed in the middle of one goes on from its end."""
        cam = self.node()
        if cam is None:
            return
        r, t = self._goal if self._flight is not None and self._goal is not None else (self.rotation(cam), self.target(cam))
        goal = self._orbited(r, t, dx, dy)
        self.fly(*goal, ms=ms)
        self._goal = goal

    @staticmethod
    def angles(r):
        """(yaw, pitch) of the eye in degrees; from straight above or below the side that is up in the picture decides."""
        look, up = r.multVec(V(0, 0, 1)), r.multVec(V(0, 1, 0))
        side = look if abs(look.z) < .999 else up * (-1 if look.z > 0 else 1)
        return math.degrees(math.atan2(side.y, side.x)), math.degrees(math.asin(max(-1, min(1, look.z))))

    def straight(self, yaw, pitch):
        """The orientation of an eye at these angles, with the vertical upright."""
        a, b = math.radians(yaw), math.radians(pitch)
        level = V(math.cos(a), math.sin(a), 0)
        if abs(pitch) > 89.9:
            return self.look(V(0, 0, math.copysign(1, pitch)), level * (-1 if pitch > 0 else 1))
        return self.look(V(level.x * math.cos(b), level.y * math.cos(b), math.sin(b)))

    def snap(self, free, around):
        """Of a free turn (orientation, target) the nearest straight view: the six sides and the views from edges and corners between them."""
        r, t = free
        yaw, pitch = self.angles(r)
        pitch = min((-90, -CORNER, 0, CORNER, 90), key=lambda p: abs(p - pitch))
        to = self.straight(round(yaw / 45) * 45, pitch)
        c = around or t
        return to, c + to.multiply(r.inverted()).multVec(t - c)

    def step(self, right, up):
        """The next straight view to this side: 1 or -1 to the right or up, as the hand moves the model."""
        cam = self.node()
        if cam is None:
            return
        r, t = self._goal if self._flight is not None and self._goal is not None else (self.rotation(cam), self.target(cam))
        yaw, pitch = self.angles(r)
        if right:
            yaw, pitch = round((yaw - 60 * right) / 90) * 90, 0 if abs(pitch) < 89 else pitch
        else:
            yaw, pitch = round(yaw / 90) * 90, max(-90, min(90, round((pitch + 60 * up) / 90) * 90))
        goal = self.straight(yaw, pitch), t
        self.fly(*goal, ms=200)
        self._goal = goal

    def roll(self, angle):
        """Turns the picture about its middle, by degrees."""
        cam = self.node()
        if cam is not None:
            self.stop()
            r = self.rotation(cam)
            self.put(cam, R(r.multVec(V(0, 0, 1)), angle).multiply(r), self.target(cam), self.height(cam))

    @staticmethod
    def _orbited(r, t, dx, dy, around=None, free=False):
        c = around or t
        right = r.multVec(V(1, 0, 0))
        up = r.multVec(V(0, 1, 0))
        if free:
            q = R(up, -dx).multiply(R(right, -dy))
            return q.multiply(r), c + q.multVec(t - c)
        turn = R(V(0, 0, 1), -dx * (1 if up.z >= -1e-6 else -1))
        look = r.multVec(V(0, 0, 1))
        now = math.degrees(math.asin(max(-1, min(1, look.z))))
        tilt = max(-90 - now, min(90 - now, dy)) if up.z >= -1e-6 else 0
        q = turn.multiply(R(right, -tilt))
        return q.multiply(r), c + q.multVec(t - c)

    def pan(self, dx, dy):
        """Moves the picture by pixels."""
        cam, v = self.node(), state.view()
        if cam is None:
            return
        self.land()
        px = self.height(cam) / max(1, v.getSize()[1]) * dpr(v)
        m = self.rotation(cam).multVec(V(-dx * px, dy * px, 0))
        p = cam.position.getValue().getValue()
        cam.position.setValue(p[0] + m.x, p[1] + m.y, p[2] + m.z)

    def zoom(self, factor, at=None):
        """factor < 1 comes closer. `at` = QPoint in the view that stays where it is."""
        cam, v = self.node(), state.view()
        if cam is None:
            return
        self.land()
        r, t, h = self.rotation(cam), self.target(cam), self.height(cam)
        if at is not None:
            w, hh = v.getSize()
            k = h / hh * dpr(v)
            t = t + r.multVec(V((at.x() - w / dpr(v) / 2) * k, -(at.y() - hh / dpr(v) / 2) * k, 0)) * (1 - factor)
        self.put(cam, r, t, h * factor)

    # ---- where to look
    def look(self, direction, up=None):
        """The orientation for looking at the model from `direction` (from the model to the eye)."""
        z = V(direction).normalize()
        if up is None:
            if abs(z.z) < .999:
                up = V(0, 0, 1)
            else:   # from straight above or below: keep the side that is up now
                cam = self.node()
                u = self.rotation(cam).multVec(V(0, 1, 0)) if cam is not None else V(0, 1, 0)
                flat = V(u.x, u.y, 0)
                up = max((V(0, 1, 0), V(0, -1, 0), V(1, 0, 0), V(-1, 0, 0)), key=lambda a: a.dot(flat) + (.01 if a.y > 0 else 0))
        x = up.cross(z).normalize()
        return R(x, z.cross(x), z, "ZXY")

    @staticmethod
    def bounds(v, node=None):
        """Bounding box of everything visible, or None."""
        w, h = v.getSize()
        find = coin.SoSearchAction()    # our grid and other helpers do not count
        find.setType(coin.SoType.fromName("SoSkipBoundingGroup"))
        find.setInterest(coin.SoSearchAction.ALL)
        find.apply(v.getSceneGraph())
        skip = [find.getPaths()[i].getTail().getField("mode") for i in range(find.getPaths().getLength())]
        for f in skip:
            f.set("EXCLUDE_BBOX")
        a = coin.SoGetBoundingBoxAction(coin.SbViewportRegion(w, h))
        a.apply(node or v.getSceneGraph())
        b = a.getBoundingBox()
        for f in skip:
            f.set("INCLUDE_BBOX")
        if b.isEmpty():
            return None
        lo, hi = b.getMin().getValue(), b.getMax().getValue()
        return App.BoundBox(*lo, *hi)

    @staticmethod
    def _tight(inv, box):
        """The corners of the box around the turned solids: closer than turning the box, as a part seldom fills its box.
        None when something else is in sight as well."""
        shapes = []
        for o in state.doc().Objects:
            if o.Visibility and (state.is_body(o) or o.TypeId.startswith("Part::") and not o.InList):
                shapes.append(o.Shape)
        shapes = [s for s in shapes if s.Vertexes]
        if not shapes or len(shapes) > 40:
            return None
        world, turned = App.BoundBox(), App.BoundBox()
        for s in shapes:
            world.add(s.BoundBox)
            t = s.copy(False, False)
            t.Placement = App.Placement(V(), inv).multiply(s.Placement)
            turned.add(t.BoundBox)
        if (world.Center - box.Center).Length > box.DiagonalLength * .02 or abs(world.DiagonalLength - box.DiagonalLength) > box.DiagonalLength * .03:
            return None
        return [V(x, y, z) for x in (turned.XMin, turned.XMax) for y in (turned.YMin, turned.YMax) for z in (turned.ZMin, turned.ZMax)]

    def frame(self, rot, box=None, margin=1.18):
        """(target, height, reach) that show the box as large as possible when looking with `rot`."""
        v, whole = state.view(), box is None
        box = box or self.bounds(v)
        if box is None or box.DiagonalLength < 1e-6:
            return V(0, 0, 0), 160.0, 320.0
        inv = rot.inverted()
        c = (self._tight(inv, box) if whole else None) or [inv.multVec(V(x, y, z)) for x in (box.XMin, box.XMax) for y in (box.YMin, box.YMax) for z in (box.ZMin, box.ZMax)]
        x0, x1, y0, y1 = min(p.x for p in c), max(p.x for p in c), min(p.y for p in c), max(p.y for p in c)
        z = sum(p.z for p in c) / len(c)
        w, h = v.getSize()
        low = min(64 * dpr(v), h * .15)     # the bar with the view buttons stays free
        height = max((y1 - y0) * h / (h - low), (x1 - x0) * h / max(1, w), box.DiagonalLength * .02) * margin
        return rot.multVec(V((x0 + x1) / 2, (y0 + y1) / 2 - height * low / h / 2, z)), height, box.DiagonalLength * 1.6

    def home(self, ms=320):
        r = self.look(HOME)
        t, h, reach = self.frame(r)
        self.fly(r, t, h, ms, reach)

    def fit(self, box=None, ms=260, margin=1.18):
        cam = self.node()
        if cam is not None:
            r = self._end[0] if self._end is not None else self.rotation(cam)      # in the middle of a flight: the view it leads to
            t, h, reach = self.frame(r, box, margin)
            self.fly(r, t, h, ms, reach)

    def face(self, direction, up=None, box=None, ms=300):
        """Looks from `direction` and keeps the model in the middle."""
        if self.node() is not None:
            r = self.look(direction, up)
            t, h, reach = self.frame(r, box)
            self.fly(r, t, h, ms, reach)


def dpr(v):
    """Device pixels per pixel of the view."""
    return (state.page(v) or Gui.getMainWindow()).devicePixelRatioF()


camera = Camera()
