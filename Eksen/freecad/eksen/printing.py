"""3D printing: the plate of the printer on the floor, turning a part onto a face, a look at how it will print, and the way to the slicer.
Shapes are only read here. What changes is where a part lies, as one step that can be undone."""
import glob
import os
import re
import shlex
import shutil
import subprocess
import sys
from collections import namedtuple

import FreeCAD as App
import FreeCADGui as Gui
from pivy import coin
from PySide6 import QtCore, QtGui, QtWidgets
from PySide6.QtCore import QRectF, Qt

from . import measures, state
from .camera import camera
from .core import MAC, Later, complain, guard, outside, paints, pref, set_pref, soon, tr
from .events import bus
from .sheets import Sheet
from .theme import SEMANTIC, T, font, text_width
from .viewport import signed
from .widgets import Button, Combo, Menu, draw_icon, draw_text

V = App.Vector
Bed = namedtuple("Bed", "name x y z")
# Room of common printers in millimetres, as the slicers count it: width, depth, height
MAKERS = {
    "Bambu Lab": (("A1 mini", 180, 180, 180), ("A1", 256, 256, 256), ("P1S", 256, 256, 250), ("P2S", 256, 256, 256), ("X1 Carbon", 256, 256, 250), ("H2S", 340, 320, 340), ("H2D", 350, 320, 325)),
    "Prusa": (("MK4S", 250, 210, 220), ("CORE One", 250, 220, 270), ("MINI", 180, 180, 180), ("XL", 360, 360, 360)),
    "Creality": (("Ender-3 V3", 220, 220, 250), ("Ender-3 V2", 220, 220, 250), ("K1", 220, 220, 250), ("K1 Max", 300, 300, 300), ("K2 Plus", 350, 350, 350), ("Hi", 260, 260, 300)),
    "Anycubic": (("Kobra 3", 255, 255, 260), ("Kobra S1", 250, 250, 250), ("Kobra 2 Neo", 220, 220, 250)),
    "Elegoo": (("Centauri Carbon", 256, 256, 256), ("Neptune 4", 225, 225, 265)),
    "Sovol": (("SV06", 220, 220, 250), ("SV08", 350, 350, 345)),
    "Flashforge": (("Adventurer 5M", 220, 220, 220),),
    "Qidi": (("Q1 Pro", 245, 245, 240),),
}
BEDS = {f"{m} {n}": Bed(f"{m} {n}", x, y, z) for m, models in MAKERS.items() for n, x, y, z in models}
OWN = "own"
FILAMENT = (("PLA", 1.24), ("PETG", 1.27), ("ABS", 1.04), ("ASA", 1.07), ("TPU", 1.21), ("PA (naylon)", 1.14), ("Reçine", 1.15))
STEEP = .7072       # sine of 45°: faces that lean over further want support
THIN = .8           # two lines of a 0.4 mm nozzle


def shell():
    from .shell import shell as s
    return s


def say(*a, **k):
    shell().say(*a, **k)


# ---------------------------------------------------------------- the plate
def bed():
    name = pref("Bed", "")
    return Bed(tr("Kendi ölçüm"), pref("BedX", 220.0), pref("BedY", 220.0), pref("BedZ", 250.0)) if name == OWN else BEDS.get(name)


def size_text(b):
    return " × ".join(measures.length(x, 1, unit=False) for x in (b.x, b.y, b.z)) + f" {measures.now().name}"


def choose_bed(name):
    set_pref("Bed", name)
    show_bed(bool(name))


def show_bed(on):
    set_pref("BedOn", bool(on) and bed() is not None)
    shell().plate.update()


def bed_menu():
    """Shows the plate or not, and which printer it belongs to."""
    m = Menu(shell().box)
    m.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
    now, on = pref("Bed", ""), pref("BedOn", False)
    if bed() is not None:
        m.add(tr("Tablayı göster"), None, lambda: show_bed(not on), checked=on)
        m.addSeparator()
    for maker, models in MAKERS.items():
        sub = Menu(m, maker)
        for n, *_ in models:
            b = BEDS[f"{maker} {n}"]
            sub.add(n, None, lambda b=b: choose_bed(b.name), size_text(b), checked=b.name == now)
        m.addMenu(sub)
        if now in BEDS and now.startswith(maker + " "):
            sub.menuAction().setCheckable(True)
            sub.menuAction().setChecked(True)
    m.addSeparator()
    m.add(tr("Kendi ölçüm …"), None, own_size, checked=now == OWN if now == OWN else None)
    m.popup(QtGui.QCursor.pos())


def own_size():
    if pref("Bed", "") != OWN:
        choose_bed(OWN)
    from .settings import Settings
    Settings(shell().box).open("purpose")


def parts():
    """What is to be printed: the chosen parts, or else all that are in sight."""
    from . import jobs
    return [o for o in jobs.shown_solids() if getattr(o, "Shape", None) is not None and not o.Shape.isNull()] if state.doc() else []


def whole(o):
    """The shape where it lies in the design, whatever it is part of."""
    s = o.Shape.copy()
    s.Placement = o.getGlobalPlacement()
    return s


def room(objs):
    b = App.BoundBox()
    for o in objs:
        b.add(whole(o).BoundBox)
    return b


def fits(b, x, y, z):
    """Into the room of the printer, also turned by a quarter."""
    e = .01
    return (x <= b.x + e and y <= b.y + e or x <= b.y + e and y <= b.x + e) and z <= b.z + e


class Plate:
    """The plate lies on the floor with its name at the front; thin lines show how high the printer reaches. Red: the design is too large."""
    NAME = "EksenPlate"

    def __init__(self):
        self.key = None
        self.later = Later(self.update)
        for s in (bus.view, bus.document, bus.theme, bus.recomputed, bus.editing):
            s.connect(self.later)

    @guard
    def update(self, *_):
        v, b = state.view(), bed() if pref("BedOn", False) else None
        shell().ribbon.hold("y.bed", b is not None)
        if v is None:
            return
        root = v.getSceneGraph()
        old = next((n for n in map(root.getChild, range(root.getNumChildren())) if n.getName().getString() == self.NAME), None)
        if state.in_sketch():
            b = None
        good = True
        if b is not None:
            r = room([o for o in state.bodies() if o.Visibility and o.Tip is not None and not o.Shape.isNull()])
            good = not r.isValid() or fits(b, r.XLength, r.YLength, r.ZLength)
        key = (state.doc().Name, b, good, T.dark, measures.now().name)
        if old is not None and key == self.key:
            return
        if old is not None:
            root.removeChild(old)
        self.key = key
        if b is not None:
            root.insertChild(self._draw(b, good), 0)

    def _draw(self, b, good):
        ink = QtGui.QColor(T.focus) if good else QtGui.QColor(SEMANTIC[T.dark]["cut"][1])
        rgb = (ink.red() << 24) | (ink.green() << 16) | (ink.blue() << 8)
        g = coin.SoType.fromName("SoSkipBoundingGroup").createInstance()
        g.setName(self.NAME)
        sep = coin.SoSeparator()
        for n, field, value in ((coin.SoPickStyle(), "style", coin.SoPickStyle.UNPICKABLE), (coin.SoLightModel(), "model", coin.SoLightModel.BASE_COLOR),
                                (coin.SoTransparencyType(), "value", coin.SoTransparencyType.BLEND), (coin.SoDepthBuffer(), "write", False)):
            setattr(n, field, value)
            sep.addChild(n)
        x, y, h, low = b.x / 2, b.y / 2, b.z, -.05
        floor = [(-x, -y, low), (x, -y, low), (x, y, low), (-x, y, low)]
        top = [(a, c, h) for a, c, _ in floor]
        self._faces(sep, floor, rgb | (22 if good else 34))
        line = lambda p, alpha, wide: self._lines(sep, p, rgb | alpha, wide)      # noqa: E731
        line([p for i in range(4) for p in (floor[i], floor[(i + 1) % 4])], 170, 2)
        line([p for i in range(4) for p in (floor[i], top[i])] + [p for i in range(4) for p in (top[i], top[(i + 1) % 4])], 52, 1)
        self._name(sep, b, ink, -x, -y, low)
        g.addChild(sep)
        return g

    @staticmethod
    def _faces(sep, corners, color):
        p, f = coin.SoVertexProperty(), coin.SoFaceSet()
        p.vertex.setValues(0, len(corners), corners)
        p.orderedRGBA.setValues(0, 1, [signed(color)])
        f.vertexProperty = p
        f.numVertices.setValue(len(corners))
        sep.addChild(f)

    @staticmethod
    def _lines(sep, ends, color, wide):
        s, p, f = coin.SoDrawStyle(), coin.SoVertexProperty(), coin.SoLineSet()
        s.lineWidth = wide
        p.vertex.setValues(0, len(ends), ends)
        p.orderedRGBA.setValues(0, 1, [signed(color)])
        f.vertexProperty = p
        f.numVertices.setValues(0, len(ends) // 2, [2] * (len(ends) // 2))
        sep.addChild(s)
        sep.addChild(f)

    @staticmethod
    def _name(sep, b, ink, x, y, z):
        """The name of the printer, painted on the floor in front of the plate."""
        text = f"{b.name}   {size_text(b)}"
        w, h = round(text_width(text, 40, 600)) + 8, 60
        im = QtGui.QImage(w, h, QtGui.QImage.Format.Format_RGBA8888)
        im.fill(0)
        p = QtGui.QPainter(im)
        p.setFont(font(40, 600))
        p.setPen(ink)
        p.drawText(QRectF(2, 0, w, h), int(Qt.AlignmentFlag.AlignVCenter), text)
        p.end()
        tex, at, quad, prop = coin.SoTexture2(), coin.SoTextureCoordinate2(), coin.SoFaceSet(), coin.SoVertexProperty()
        tex.image.setValue(coin.SbVec2s(w, h), 4, bytes(im.constBits()))
        tex.model = coin.SoTexture2.MODULATE
        at.point.setValues(0, 4, [(0, 1), (1, 1), (1, 0), (0, 0)])
        high = min(b.x * .045, b.x * .8 * h / w)
        wide, gap = high * w / h, b.x * .012
        prop.vertex.setValues(0, 4, [(x, y - gap - high, z), (x + wide, y - gap - high, z), (x + wide, y - gap, z), (x, y - gap, z)])
        prop.orderedRGBA.setValues(0, 1, [signed(0xFFFFFFFF)])
        quad.vertexProperty = prop
        quad.numVertices.setValue(4)
        for n in (tex, at, quad):
            sep.addChild(n)


# ---------------------------------------------------------------- lying on the plate
def shift(objs, move, name):
    """Moves parts in the design by `move`, each within whatever holds it."""
    d = state.doc()
    d.openTransaction(name)
    for o in objs:
        now = o.getGlobalPlacement()
        holder = now.multiply(o.Placement.inverse())
        o.Placement = holder.inverse().multiply(move).multiply(now)
    d.recompute()
    d.commitTransaction()


def nothing():
    say(tr("Önce bir gövde yap ya da göster."), "ipucu")


def lay_down():
    p = state.Picked() if state.doc() else None
    if not parts():
        nothing()
    elif len(p.flat_faces) == 1:
        lay_on(*p.flat_faces[0])
    else:
        shell().faces.start(lay_on, tr("Tablaya basacak düz yüze tıkla"))


def lay_on(o, sub, at=None):
    """Turns the part so that this face looks down and lies on the floor."""
    face, b = state.shape_of(o, sub), state.body_of(o) or o
    out = o.getGlobalPlacement().multiply(o.Placement.inverse())        # from the face as it is given to the design
    turn = App.Placement(V(), App.Rotation(out.Rotation.multVec(face.normalAt(0, 0)), V(0, 0, -1)))
    s = whole(b)
    was = s.BoundBox.Center
    s.Placement = turn.multiply(s.Placement)
    r = s.BoundBox
    low = turn.multVec(out.multVec(face.CenterOfMass)).z
    to = V(0, 0, 0) if pref("BedOn", False) else V(was.x, was.y, 0)
    Gui.Selection.clearSelection()
    shift([b], App.Placement(V(to.x - r.Center.x, to.y - r.Center.y, -low), App.Rotation()).multiply(turn), tr("Yüzü yere yatır"))
    camera.fit()
    say(tr("Parça bu yüzün üstüne yattı."), "tamam", action=tr("Geri al"), run=undo)


def undo():
    from .commands import trigger
    trigger("Std_Undo")


def seat():
    """To the middle of the plate and down to the floor, without turning."""
    objs = parts()
    if not objs:
        return nothing()
    r = room(objs)
    shift(objs, App.Placement(V(-r.Center.x, -r.Center.y, -r.ZMin), App.Rotation()), tr("Tablaya oturt"))
    camera.fit()
    say(tr("Tablanın ortasında, yerde duruyor."), "tamam", action=tr("Geri al"), run=undo)


# ---------------------------------------------------------------- how will it print?
class Solid:
    """The parts as triangles, and what can be read from them."""

    def __init__(self, objs):
        import MeshPart
        import numpy as np
        self.np, self.objs = np, objs
        shapes = [whole(o) for o in objs]
        self.sound = all(s.isValid() and s.Solids and all(x.isClosed() for x in s.Shells) for s in shapes)
        self.pieces = sum(len(s.Solids) for s in shapes)
        self.volume, self.skin = sum(s.Volume for s in shapes), sum(s.Area for s in shapes)
        tris = []
        for s in shapes:
            m = MeshPart.meshFromShape(Shape=s, LinearDeflection=max(.08, s.BoundBox.DiagonalLength / 1500), AngularDeflection=.35, Relative=False)
            p, f = m.Topology
            if f:
                tris.append(np.array([(q.x, q.y, q.z) for q in p])[np.array(f)])
        self.tri = np.concatenate(tris) if tris else np.zeros((0, 3, 3))
        n = np.cross(self.tri[:, 1] - self.tri[:, 0], self.tri[:, 2] - self.tri[:, 0])
        size = np.linalg.norm(n, axis=1)
        keep = size > 1e-9
        self.tri, n, size = self.tri[keep], n[keep], size[keep]
        self.normal, self.area = n / size[:, None], size / 2
        self.low, self.high = (self.tri.min(axis=(0, 1)), self.tri.max(axis=(0, 1))) if len(self.tri) else (np.zeros(3), np.zeros(3))
        flat = self.tri[:, :, 2].max(axis=1) < self.low[2] + .06
        self.contact = float(self.area[flat & (self.normal[:, 2] < -.999)].sum())
        leans = ~flat & (self.normal[:, 2] < -STEEP)
        self.leaning, self.under = float(self.area[leans].sum()), self.tri[leans]

    # Walls: from many points a line goes straight inwards; where it comes out again on a wall that runs alongside, that is the thickness.
    def start(self):
        np = self.np
        t, n, longest = self.tri, self.normal, max(float((self.high - self.low).max()) / 14, .5)
        for _ in range(6):
            edge = np.linalg.norm(t - np.roll(t, 1, axis=1), axis=2).max(axis=1)
            big = edge > longest
            if not big.any() or len(t) + 3 * big.sum() > 2600:
                break
            a, b, c = t[big, 0], t[big, 1], t[big, 2]
            ab, bc, ca = (a + b) / 2, (b + c) / 2, (c + a) / 2
            t = np.concatenate([t[~big], np.stack([a, ab, ca], 1), np.stack([ab, b, bc], 1), np.stack([ca, bc, c], 1), np.stack([ab, bc, ca], 1)])
            n = np.concatenate([n[~big], n[big], n[big], n[big], n[big]])
        if len(t) > 2600:       # a very fine model: a good sample of it
            pick = np.random.default_rng(1).choice(len(t), 2600, replace=False)
            t, n = t[pick], n[pick]
        self.spots, self.inward, self.middle = t, -n, t.mean(axis=1)
        self.wall = np.full(len(t), np.inf)
        self.a, self.e1, self.e2 = self.tri[:, 0], self.tri[:, 1] - self.tri[:, 0], self.tri[:, 2] - self.tri[:, 0]
        self.at, self.many = 0, max(4, 220_000 // max(1, len(self.tri)))

    def step(self):
        """A few points more; False when all are done. One step takes some hundredths of a second."""
        np, i = self.np, slice(self.at, self.at + self.many)
        d = self.inward[i]
        if not len(d):
            return False
        s = (self.middle[i] + d * 1e-4)[:, None] - self.a[None]
        h = np.cross(d[:, None], self.e2[None])
        det = (self.e1[None] * h).sum(-1)
        with np.errstate(divide="ignore", invalid="ignore"):
            f = 1 / det
            u = f * (s * h).sum(-1)
            q = np.cross(s, self.e1[None])
            v = f * (d[:, None] * q).sum(-1)
            t = f * (self.e2[None] * q).sum(-1)
            t = np.where((abs(det) > 1e-12) & (u >= -1e-7) & (v >= -1e-7) & (u + v <= 1 + 1e-7) & (t > 1e-3), t, np.inf)
        k = t.argmin(axis=1)
        far = t[np.arange(len(k)), k]
        beside = (self.normal[k] * d).sum(-1) > .85
        self.wall[i] = np.where(beside, far, np.inf)
        self.at += self.many
        return self.at < len(self.spots)

    def thinnest(self):
        w = float(self.wall.min()) if len(self.wall) else float("inf")
        return w, self.spots[self.wall < THIN - 1e-3]


class Line(QtWidgets.QWidget):
    """One finding: a sign, a sentence, a smaller one below it, and perhaps a button that helps."""
    SIGNS = {"ok": ("tamam", "ref"), "warn": ("uyari", "mod"), "bad": ("carpi", "cut"), "info": ("bilgi", None), "busy": ("saat", None)}

    def __init__(self, name):
        super().__init__()
        self.setObjectName(name)
        self.sign, self.title, self.detail, self.run = "busy", "", "", None
        self.button = Button("", None, "plain", 26, px=12, radius=7, parent=self, clicked=lambda: self.run and self.run(), name=name + "Do")
        self.button.hide()
        self.setFixedHeight(42)

    def put(self, sign, title, detail="", action=None, run=None):
        self.sign, self.title, self.detail, self.run = sign, title, detail, run
        self.button.setVisible(bool(action))
        if action:
            self.button.setText(action)
            self.button.resize(self.button.sizeHint())
        self.setAccessibleName(f"{title}. {detail}" if detail else title)
        self.place()
        self.update()

    def place(self):
        self.button.move(self.width() - self.button.width(), (self.height() - self.button.height()) // 2)

    def resizeEvent(self, _):
        self.place()

    @paints
    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        icon, tone = self.SIGNS[self.sign]
        draw_icon(p, icon, 1, 12, 18, self, QtGui.QColor(SEMANTIC[T.dark][tone][1]) if tone else T.mu)
        w = self.width() - 30 - (self.button.width() + 8 if not self.button.isHidden() else 0)
        from .theme import elide
        draw_text(p, QRectF(30, 3 if self.detail else 0, w, 19 if self.detail else self.height()), elide(self.title, w, 13, 600), T.tx, 13, 600)
        if self.detail:
            draw_text(p, QRectF(30, 22, w, 16), elide(self.detail, w, 12), T.mu, 12)


class Check(Sheet):
    title, icon, width_ = "Baskı denetimi", "baski_denet", 392
    NAME = "EksenPrintCheck"

    def build(self):
        self.lines = {n: Line("print" + n) for n in ("Sound", "Size", "Contact", "Support", "Wall", "Weight")}
        for w in self.lines.values():
            self.inner.addWidget(w)
        self.inner.setSpacing(6)
        self.stuff = Combo(name="printStuff")
        self.stuff.addItems([tr(n) for n, _ in FILAMENT])
        self.stuff.setCurrentIndex(max(0, next((i for i, (n, _) in enumerate(FILAMENT) if n == pref("Filament", "PLA")), 0)))
        self.stuff.activated.connect(guard(lambda i: (set_pref("Filament", FILAMENT[i][0]), self._weight())))
        self.inner.addSpacing(4)
        self.row(tr("Malzeme"), self.stuff, 150)
        foot = QtWidgets.QHBoxLayout()
        foot.setSpacing(8)
        foot.addWidget(Button(tr("Dilimleyicide aç"), "disari", "primary", 34, 16, radius=9, clicked=to_slicer, name="printSlicer"), 1)
        foot.addWidget(Button("3MF", None, "plain", 34, radius=9, clicked=lambda: save("3mf"), name="print3mf"))
        foot.addWidget(Button("STL", None, "plain", 34, radius=9, clicked=lambda: save("stl"), name="printStl"))
        self.inner.addSpacing(2)
        self.inner.addLayout(foot)
        self.solid, self.view, self.key = None, None, None
        self.again, self.next = Later(self._start, 200, self), Later(self._step, 0, self)
        bus.recomputed.connect(self._changed)
        bus.document.connect(self._other)

    def _changed(self):
        if self.isVisible():
            self.again.again()

    def _other(self):
        if self.isVisible() and state.view() is not self.view:
            self.shut()

    def open(self):
        self.view = state.view()
        if self.view is None or not parts():
            self.view = None
            return nothing()
        self._start()
        super().open()

    def gone(self):
        self.next.stop()
        self.again.stop()
        self._clear()
        self.solid, self.view = None, None

    # ---- reading
    def _start(self):
        objs = parts()
        if self.view is None or not objs:
            return self.shut()
        self.solid = s = Solid(objs)
        put = lambda n, *a: self.lines[n].put(*a)      # noqa: E731
        if s.sound:
            put("Sound", "ok", tr("Kapalı, sağlam katı"), tr("{} ayrı parça").format(s.pieces) if s.pieces > 1 else "")
        else:
            put("Sound", "bad", tr("Katıda açık ya da bozuk yer var"), tr("Dilimleyici yanlış anlayabilir."), tr("Denetle"), self._geometry)
        x, y, z = (float(v) for v in s.high - s.low)
        now, b = " × ".join(measures.length(v, 1, unit=False) for v in (x, y, z)) + f" {measures.now().name}", bed()
        if b is None:
            put("Size", "info", now, tr("Yazıcını seç, sığıyor mu bakayım."), tr("Yazıcı"), bed_menu)
        elif fits(b, x, y, z):
            put("Size", "ok", tr("Tablaya sığıyor"), f"{now}  /  {b.name}")
        else:
            put("Size", "bad", tr("Tablaya sığmıyor"), f"{now}  /  {size_text(b)}", tr("Yazıcı"), bed_menu)
        area = measures.area(s.contact, 1) if s.contact < 100 or measures.now() is not measures.MM else f"{measures.number(s.contact / 100, 1)} cm²"
        if abs(s.low[2]) > .05:
            put("Contact", "warn", tr("Tablanın üstünde durmuyor"), "", tr("Oturt"), seat)
        elif s.contact >= max(20.0, .02 * x * y) and z < 12 * s.contact ** .5:
            put("Contact", "ok", tr("Tablaya iyi basıyor"), tr("{} değiyor").format(area))
        else:
            put("Contact", "warn", tr("Tablaya az basıyor"), tr("{} değiyor").format(area), tr("Yüz seç"), lay_down)
        if s.leaning < max(8.0, .002 * s.skin):
            put("Support", "ok", tr("Destek gerekmiyor"), "")
        else:
            lean = f"{measures.number(s.leaning / 100, 1)} cm²" if measures.now() is measures.MM else measures.area(s.leaning)
            put("Support", "warn", tr("Destek isteyebilir"), tr("Sarı yerler 45°'den yatık: {}").format(lean), tr("Alttan bak"), lambda: camera.face(V(-.35, -.6, -.72)))
        put("Wall", "busy", tr("İnce yer aranıyor …"))
        self._weight()
        s.start()
        self._paint(s.under, s.tri[:0])
        self.next()

    def _step(self):
        if self.solid is None:
            return
        if self.solid.step():
            self.next()
            return
        s = self.solid
        w, spots = s.thinnest()
        if not len(spots):
            self.lines["Wall"].put("ok", tr("İnce yer yok"), tr("En ince yer {}").format(measures.length(w, 2)) if w < 1e6 else "")
        else:
            c = spots.reshape(-1, 3)
            lo, hi = c.min(axis=0), c.max(axis=0)
            box = App.BoundBox(*map(float, lo), *map(float, hi))
            self.lines["Wall"].put("warn", tr("İnce yer var: {}").format(measures.length(w, 2)), tr("Kırmızı yerler {} altında").format(measures.length(THIN, 2)), tr("Yaklaş"), lambda: camera.fit(box, margin=2.2))
        self._paint(s.under, spots)

    def _weight(self):
        s = self.solid
        if s is None:
            return
        name, dense = FILAMENT[self.stuff.currentIndex()]
        full = s.volume / 1000 * dense
        walls = min(s.volume, s.skin * .84)
        part = (walls + (s.volume - walls) * .15) / 1000 * dense
        self.lines["Weight"].put("info", tr("Yaklaşık {} g {}").format(measures.number(part, 0 if part >= 10 else 1), tr(name)), tr("İki duvar ve %15 dolguyla; tam dolusu {} g").format(measures.number(full, 0 if full >= 10 else 1)))

    def _geometry(self):
        from .commands import trigger
        self.shut()
        soon(lambda: trigger("Part_CheckGeometry"))

    # ---- colours on the model
    def _clear(self):
        try:
            root = self.view.getSceneGraph()
            for i in reversed(range(root.getNumChildren())):
                if root.getChild(i).getName().getString() == self.NAME:
                    root.removeChild(i)
        except (RuntimeError, ReferenceError, AttributeError):
            pass

    def _paint(self, under, thin):
        self._clear()
        g = coin.SoType.fromName("SoSkipBoundingGroup").createInstance()
        g.setName(self.NAME)
        for tris, tone in ((under, "mod"), (thin, "cut")):
            if not len(tris):
                continue
            c = QtGui.QColor(SEMANTIC[T.dark][tone][1])
            sep = coin.SoSeparator()
            for n, field, value in ((coin.SoPickStyle(), "style", coin.SoPickStyle.UNPICKABLE), (coin.SoLightModel(), "model", coin.SoLightModel.BASE_COLOR)):
                setattr(n, field, value)
                sep.addChild(n)
            off, prop, faces = coin.SoPolygonOffset(), coin.SoVertexProperty(), coin.SoFaceSet()
            off.factor, off.units = -.5, -1
            points = tris.reshape(-1, 3)
            prop.vertex.setValues(0, len(points), points.tolist())
            prop.orderedRGBA.setValues(0, 1, [signed((c.red() << 24) | (c.green() << 16) | (c.blue() << 8) | 0xFF)])
            faces.vertexProperty = prop
            faces.numVertices.setValues(0, len(tris), [3] * len(tris))
            sep.addChild(off)
            sep.addChild(faces)
            g.addChild(sep)
        self.view.getSceneGraph().addChild(g)

    def _theme(self):
        super()._theme()
        if self.solid is not None and self.isVisible():
            self.again()


# ---------------------------------------------------------------- files
def file_name(objs):
    """A name for the file: that of the only part, else that of the design."""
    d = state.doc()
    name = objs[0].Label if len(objs) == 1 and len(state.bodies()) != 1 else d.Label or d.Name
    return re.sub(r'[\\/:*?"<>|\x00-\x1f]+', "-", name).strip(" .-") or "Eksen"


def write(objs, file):
    import Mesh
    Mesh.export(objs, file)
    if not os.path.exists(file) or os.path.getsize(file) < 100:
        raise OSError(f"nothing was written to {file}")


def ask_file(kind, name):
    """Where to? Begins beside the design, or where the last one went."""
    d = state.doc()
    folder = pref("ExportFolder", "")
    if not os.path.isdir(folder):
        folder = os.path.dirname(d.FileName) if d.FileName else QtCore.QStandardPaths.writableLocation(QtCore.QStandardPaths.StandardLocation.DocumentsLocation)
    file, _ = QtWidgets.QFileDialog.getSaveFileName(Gui.getMainWindow(), tr("{} olarak kaydet").format(kind.upper()), os.path.join(folder, f"{name}.{kind}"), f"{kind.upper()} (*.{kind})")
    if not file:
        return ""
    if not file.lower().endswith("." + kind):
        file += "." + kind
    set_pref("ExportFolder", os.path.dirname(file))
    return file


def saved(file, more=""):
    say(tr("“{}” kaydedildi.").format(os.path.basename(file)) + (f"  {more}" if more else ""), "tamam", action=tr("Klasörü aç"),
        run=lambda: QtGui.QDesktopServices.openUrl(QtCore.QUrl.fromLocalFile(os.path.dirname(file))), ms=7000)


def save(kind):
    objs = parts()
    if not objs:
        return nothing()
    file = ask_file(kind, file_name(objs))
    if file:
        try:
            write(objs, file)
        except Exception:
            complain("writing a file for printing")
            return say(tr("Dosya yazılamadı. Başka bir klasör dene."), "uyari")
        saved(file)


# ---------------------------------------------------------------- slicers
KNOWN = (("OrcaSlicer", r"orca[ _-]?slicer"), ("Bambu Studio", r"bambu[ _-]?studio"), ("PrusaSlicer", r"prusa[ _-]?slicer"), ("UltiMaker Cura", r"(ultimaker[ _-]?|^|/)cura\b(?!engine)"),
         ("Creality Print", r"creality[ _-]?print"), ("AnycubicSlicer", r"anycubic[ _-]?slicer"), ("ElegooSlicer", r"elegoo[ _-]?slicer"), ("QIDIStudio", r"qidi[ _-]?(studio|slicer)"),
         ("Orca-Flashforge", r"orca[ _-]?flashforge"), ("SuperSlicer", r"super[ _-]?slicer"), ("Lychee Slicer", r"lychee[ _-]?slicer"), ("CHITUBOX", r"chitubox"))


def known(text):
    text = text.lower()
    if re.search(r"uninst|unins0|console|engine|crash", text):
        return None
    return next((n for n, r in KNOWN if re.search(r, text)), None)


def slicers():
    """{name: how to start it}; "%f" stands for the file."""
    return _windows() if sys.platform == "win32" else _mac() if MAC else _linux()


def _linux():
    out, home = {}, os.path.expanduser("~")
    folders = [os.environ.get("XDG_DATA_HOME") or home + "/.local/share", *(os.environ.get("XDG_DATA_DIRS") or "/usr/local/share:/usr/share").split(":"),
               home + "/.local/share/flatpak/exports/share", "/var/lib/flatpak/exports/share", "/var/lib/snapd/desktop"]
    for f in (f for d in dict.fromkeys(folders) for f in sorted(glob.glob(d + "/applications/*.desktop"))):
        name = known(os.path.basename(f))
        if name is None or name in out:
            continue
        try:
            with open(f, encoding="utf-8", errors="replace") as t:
                line = next((x[5:].strip() for x in t if x.startswith("Exec=")), "")
            words = shlex.split(line)
        except (OSError, ValueError):
            continue
        if words and (shutil.which(words[0]) or os.path.exists(words[0])):
            words = ["%f" if w in ("%f", "%F", "%u", "%U") else w for w in words if w not in ("%i", "%c", "%k")]
            out[name] = words if "%f" in words else words + ["%f"]
    for d in dict.fromkeys((home + "/Applications", home + "/AppImages", home + "/.local/bin", home + "/bin", home + "/Downloads", QtCore.QStandardPaths.writableLocation(QtCore.QStandardPaths.StandardLocation.DownloadLocation), "/opt")):
        for f in sorted(glob.glob(d + "/*.[aA]pp[iI]mage"), reverse=True):
            name = known(os.path.basename(f))
            if name and name not in out and os.access(f, os.X_OK):
                out[name] = [f, "%f"]
    for d in os.environ.get("PATH", "").split(":"):
        for n in ("orca-slicer", "OrcaSlicer", "bambu-studio", "BambuStudio", "prusa-slicer", "PrusaSlicer", "cura", "superslicer"):
            f = os.path.join(d, n)
            if (name := known(n)) not in out and os.access(f, os.X_OK) and os.path.isfile(f):
                out[name] = [f, "%f"]
    return out


def _mac():
    out = {}
    for d in ("/Applications", os.path.expanduser("~/Applications")):
        for f in sorted(glob.glob(d + "/*.app") + glob.glob(d + "/*/*.app")):
            name = known(os.path.basename(f)[:-4])
            if name:
                out.setdefault(name, ["/usr/bin/open", "-a", f, "%f"])
    return out


def _windows():
    out = {}
    for d in dict.fromkeys(filter(None, (os.environ.get("ProgramFiles"), os.environ.get("ProgramW6432"), os.environ.get("ProgramFiles(x86)"), os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs")))):
        for f in sorted(glob.glob(d + r"\*\*.exe") + glob.glob(d + r"\Prusa3D\*\*.exe"), reverse=True):
            name = known(os.path.basename(f)[:-4])
            if name:
                out.setdefault(name, [f, "%f"])
    return out


def to_slicer(name=None):
    objs = parts()
    if not objs:
        return nothing()
    found = slicers()
    name = name or pref("Slicer", "")
    if not found:
        say(tr("Bu bilgisayarda dilimleyici bulamadım."), "bilgi", action=tr("3MF kaydet"), run=lambda: save("3mf"), ms=8000)
        return
    if name not in found:
        if len(found) > 1:
            return slicer_menu(found)
        name = next(iter(found))
    try:
        folder = os.path.join(QtCore.QStandardPaths.writableLocation(QtCore.QStandardPaths.StandardLocation.GenericCacheLocation), "FreeCAD-Eksen", "print")
        os.makedirs(folder, exist_ok=True)
        file = os.path.join(folder, f"{file_name(objs)}.{'stl' if len(objs) == 1 else '3mf'}")
        write(objs, file)
        launch([file if w == "%f" else w for w in found[name]])
    except Exception:
        complain("opening a slicer")
        return say(tr("{} açılamadı.").format(name), "uyari", action=tr("3MF kaydet"), run=lambda: save("3mf"))
    say(tr("{} açılıyor …").format(name), "disari", action=tr("Başkası") if len(found) > 1 else None, run=lambda: slicer_menu(found))


def slicer_menu(found):
    m = Menu(shell().box)
    m.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
    m.head(tr("Hangisiyle açılsın?"))
    for n in found:
        m.add(n, None, lambda n=n: (set_pref("Slicer", n), to_slicer(n)), checked=n == pref("Slicer", ""))
    m.popup(QtGui.QCursor.pos())


def launch(words):
    """Starts another program, free of what belongs to FreeCAD, and lets go of it."""
    more = {"creationflags": subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP} if sys.platform == "win32" else {"start_new_session": True}
    null = subprocess.DEVNULL
    subprocess.Popen(words, env=outside(), stdin=null, stdout=null, stderr=null, cwd=os.path.expanduser("~"), **more)
