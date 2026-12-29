"""What we add to the 3D view: the floor grid, the view cube, the navigation bar."""
import math

import FreeCAD as App
import FreeCADGui as Gui
from pivy import coin
from PySide6 import QtCore, QtGui, QtWidgets
from PySide6.QtCore import QPointF, QRectF, Qt

from . import commands, layouts, measures, state
from .camera import camera, dpr
from .commands import trigger
from .core import guard, paints, pref, set_pref, tr
from .events import bus
from .theme import T, font, text_width
from .widgets import Button, Card, Hinted, Menu, draw_icon, rounded

V = App.Vector


def signed(color):
    """0xRRGGBBAA for Coin's lists of colours: on Windows they take only what fits a signed number of 32 bits."""
    return color - (color >> 31 << 32)


# ---------------------------------------------------------------- grid
class Grid:
    """Fine lines on the floor. The step follows the zoom (1, 2, 5, 10, …); the lines fade out in the distance."""
    N, LEVELS = 90, 6

    def __init__(self):
        self.sheets, self.key, self.empty = {}, None, None
        camera.moved.connect(self.update)
        bus.theme.connect(self._theme)
        bus.editing.connect(lambda *_: self.update())
        for s in (bus.view, bus.structure, bus.document):
            s.connect(self._again)

    def _again(self, *_):
        """The objects may have changed: look once more whether the design is empty."""
        self.empty = None
        self.update()

    def _theme(self):
        self.sheets.clear()
        self.update()

    def _sheet(self, level):
        """The lines for one strength, as one block of points and colours."""
        s = self.sheets.get((level, T.dark))
        if s is None:
            n, base = self.N, (.075 if T.dark else .10) * level / self.LEVELS
            ink = 0xFFFFFF if T.dark else 0x101410
            pts, cols = [], []
            for i in range(-n, n + 1):
                a = base * max(0.0, 1 - (i / n) ** 2)
                full, none = (ink << 8) | round(a * 255), ink << 8
                m = n * .45
                for x, c in ((-n, none), (-m, full), (m, full), (n, none)):
                    pts += [(x, i, 0), (i, x, 0)]
                    cols += [c, c]
            order = [k for g in range(0, len(pts), 8) for k in (g, g + 2, g + 4, g + 6, g + 1, g + 3, g + 5, g + 7)]
            s = coin.SoVertexProperty()
            s.vertex.setValues(0, len(pts), [pts[k] for k in order])
            s.orderedRGBA.setValues(0, len(cols), [signed(cols[k]) for k in order])
            s.materialBinding = coin.SoVertexProperty.PER_VERTEX
            self.sheets[level, T.dark] = s
        return s

    def _nodes(self, v):
        """Our nodes in this view; they are put in when missing."""
        root = v.getSceneGraph()
        for i in range(root.getNumChildren()):
            g = root.getChild(i)
            if g.getName().getString() == "EksenGrid":
                return g
        g = coin.SoType.fromName("SoSkipBoundingGroup").createInstance()
        g.setName("EksenGrid")
        sw, sep = coin.SoSwitch(), coin.SoSeparator()
        pick, light, blend, depth, style = coin.SoPickStyle(), coin.SoLightModel(), coin.SoTransparencyType(), coin.SoDepthBuffer(), coin.SoDrawStyle()
        pick.style = coin.SoPickStyle.UNPICKABLE
        light.model = coin.SoLightModel.BASE_COLOR
        blend.value = coin.SoTransparencyType.BLEND
        depth.write = False
        style.lineWidth = 1
        lines = coin.SoLineSet()
        lines.numVertices.setValues(0, 4 * self.N + 2, [4] * (4 * self.N + 2))
        axes = coin.SoSwitch()
        ax = coin.SoSeparator()
        prop, two = coin.SoVertexProperty(), coin.SoLineSet()
        prop.vertex.setValues(0, 4, [(-1000, 0, 0), (1000, 0, 0), (0, -1000, 0), (0, 1000, 0)])
        prop.orderedRGBA.setValues(0, 4, [signed(c) for c in (0xFF6F6199, 0xFF6F6199, 0x35C9A399, 0x35C9A399)])
        prop.materialBinding = coin.SoVertexProperty.PER_VERTEX
        two.vertexProperty = prop
        two.numVertices.setValues(0, 2, [2, 2])
        ax.addChild(two)
        axes.addChild(ax)
        for n in (pick, light, blend, depth, style, axes, coin.SoTransform(), lines):
            sep.addChild(n)
        sw.addChild(sep)
        g.addChild(sw)
        root.insertChild(g, 0)
        self.key = None
        return g

    @guard
    def update(self, *_):
        v = state.view()
        if v is None:
            return
        g = self._nodes(v)
        sw = g.getChild(0)
        sep = sw.getChild(0)
        cam = v.getCameraNode()
        rot = camera.rotation(cam)
        z = rot.multVec(V(0, 0, 1))     # from the model to the eye
        tilt = abs(z.z)
        level = min(self.LEVELS, math.ceil((tilt - .04) / .3 * self.LEVELS)) if tilt > .04 else 0
        if z.z < 0:
            level = min(level, 2)
        if not pref("Grid", True) or state.in_sketch():
            level = 0
        height, target = camera.height(cam), camera.target(cam)
        each = measures.now().mm        # the lines stand at round numbers of the unit in use
        want = height / max(1, v.getSize()[1]) * dpr(v) * 40 / each
        e = 10 ** math.floor(math.log10(max(want, 1e-6)))
        step = next(m * e for m in (1, 2, 5, 10) if m * e >= want) * each
        t = target.z / z.z if tilt > .04 else 0
        t = max(-30 * step, min(30 * step, t))
        c = target - z * t
        spot = (round(c.x / step), round(c.y / step))
        if self.empty is None:
            self.empty = not any(state.is_body(o) and o.Tip is not None or o.TypeId.startswith(("Part::", "Mesh::", "Assembly::")) for o in state.doc().Objects)
        empty = self.empty
        key = (g.this, level, step, spot, T.dark, empty)
        if key == self.key:
            return
        self.key = key
        sw.whichChild = coin.SO_SWITCH_ALL if level else coin.SO_SWITCH_NONE
        if level:
            sep.getChild(5).whichChild = coin.SO_SWITCH_ALL if empty else coin.SO_SWITCH_NONE
            move, lines = sep.getChild(6), sep.getChild(7)
            move.translation.setValue(spot[0] * step, spot[1] * step, -.004 * step)
            move.scaleFactor.setValue(step, step, 1)
            lines.vertexProperty = self._sheet(level)


# ---------------------------------------------------------------- cube
SIDES = [(V(0, -1, 0), V(0, 0, 1), "ÖN", 1), (V(0, 1, 0), V(0, 0, 1), "ARKA", 1), (V(1, 0, 0), V(0, 0, 1), "SAĞ", 2),
         (V(-1, 0, 0), V(0, 0, 1), "SOL", 2), (V(0, 0, 1), V(0, 1, 0), "ÜST", 0), (V(0, 0, -1), V(0, -1, 0), "ALT", 0)]
TONES = {True: (("#4A535F", "#39414B", "#2D343D"), "#5F6B79", "#DDE3EA", "#161A1F"), False: (("#FFFFFF", "#EDF0F4", "#DDE2E9"), "#C6CED8", "#36404C", "#98A4B1")}
FLAT = .70      # how much of a side is flat; the rest is cut off for the edges and corners


def _facets():
    """The cube with its edges and corners cut off: [(direction, corners, name, tone)]. Every facet is a place to look from."""
    out = []
    for n, up, text, tone in SIDES:
        r = up.cross(n)
        out.append((n, [n + (r * a + up * b) * FLAT for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], text, tone))
    normals = [s[0] for s in SIDES]
    for i, n in enumerate(normals):
        for m in normals[i + 1:]:
            if abs(n.dot(m)) < .5:
                t = n.cross(m) * FLAT
                out.append((n + m, [n + m * FLAT + t, n + m * FLAT - t, m + n * FLAT - t, m + n * FLAT + t], "", 3))
    for x in (-1, 1):
        for y in (-1, 1):
            for z in (-1, 1):
                out.append((V(x, y, z), [V(x, y * FLAT, z * FLAT), V(x * FLAT, y, z * FLAT), V(x * FLAT, y * FLAT, z)], "", 3))
    return out


FACETS = _facets()
HOUSE = QRectF(0, 0, 26, 26)
TURNS = ((-1, 0), (1, 0), (0, -1), (0, 1))      # the small arrows around the cube


class Cube(Hinted, QtWidgets.QWidget):
    """Shows from where one looks. A click on a side, an edge or a corner looks from there; the arrows turn it on, dragging turns the model, the house is the way home."""
    SIZE, HALF = 122, 29.0

    def __init__(self, stage):
        super().__init__(stage)
        self.setObjectName("eksenCube")
        self.setFixedSize(self.SIZE, self.SIZE)
        self.setMouseTracking(True)
        self.set_tip(tr("Görünüm küpü"), tr("Bir yüze, kenara ya da köşeye tıkla: oradan bakar. Sürükle: model döner."))
        self.rot, self.over, self.press, self.dragged = App.Rotation(), None, None, False
        camera.moved.connect(self.follow)
        bus.theme.connect(self.update)
        self.hide()

    def place(self):
        self.move(self.parentWidget().width() - self.SIZE - 8, 6)

    def follow(self):
        cam = camera.node()
        self.setVisible(cam is not None and pref("Cube", True))
        if cam is not None:
            r = camera.rotation(cam)
            if not r.isSame(self.rot, 1e-5):
                self.rot = r
                self.update()

    def _seen(self):
        """What of the cube is in sight: (number, shape on the widget, how much it looks at us)."""
        inv, c, h = self.rot.inverted(), self.SIZE / 2, self.HALF
        for i, (n, corners, *_) in enumerate(FACETS):
            z = inv.multVec(n).z / n.Length
            if z > .02:
                yield i, QtGui.QPolygonF([QPointF(c + q.x * h, c - q.y * h) for q in map(inv.multVec, corners)]), z

    def _arrow(self, x, y):
        c, far, w = self.SIZE / 2, 50, 6.5
        tip = QPointF(c + x * (far + 7), c + y * (far + 7))
        return QtGui.QPolygonF([tip, QPointF(c + x * far - y * w, c + y * far + x * w), QPointF(c + x * far + y * w, c + y * far - x * w)])

    def _hit(self, pos):
        """What lies under the mouse: the number of a facet, "home", one of the arrows, or None."""
        if HOUSE.contains(pos):
            return "home"
        for t in TURNS:
            if self._arrow(*t).boundingRect().adjusted(-5, -5, 5, 5).contains(pos):
                return t
        return next((i for i, shape, _ in self._seen() if shape.containsPoint(pos, Qt.FillRule.WindingFill)), None)

    @paints
    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        p.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)
        tones, cut, ink, edge = TONES[T.dark]
        inv = self.rot.inverted()
        for i, shape, z in self._seen():
            n, _, text, tone = FACETS[i]
            on = self.over == i
            p.setPen(QtGui.QPen(QtGui.QColor(edge), 1, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
            p.setBrush(T.focus if on else QtGui.QColor(cut if tone == 3 else tones[tone]))
            p.drawPolygon(shape)
            if text:
                up = SIDES[i][1]
                r, u, m = inv.multVec(up.cross(n)), inv.multVec(up), inv.multVec(n) * self.HALF
                word, room = tr(text), 2 * FLAT * self.HALF - 5
                px = max(7.5, min(12, 12 * room / max(1, text_width(word, 12, 600))))
                p.save()
                p.setTransform(QtGui.QTransform(r.x, -r.y, -u.x, u.y, self.SIZE / 2 + m.x, self.SIZE / 2 - m.y), True)
                p.setFont(font(px, 600))
                p.setPen(QtGui.QColor("#FFFFFF" if on else ink))
                p.setOpacity(min(1, z * 2.4))
                p.drawText(QRectF(-40, -10, 80, 20), int(Qt.AlignmentFlag.AlignCenter), word)
                p.restore()
        p.setPen(Qt.PenStyle.NoPen)
        if self.underMouse():
            for t in TURNS:
                p.setBrush(T.focus if self.over == t else T.mu)
                p.drawPolygon(self._arrow(*t))
        if self.over == "home":
            rounded(p, HOUSE, 7, T.hov)
        draw_icon(p, "ev", 5, 5, 16, self, T.tx if self.over == "home" else T.mu)

    @guard
    def mouseMoveEvent(self, e):
        if self.press is not None:
            d = e.position() - self.press
            if self.dragged or d.manhattanLength() > 4:
                self.dragged = True
                self.press = e.position()
                camera.orbit(d.x() * .9, d.y() * .9, free=layouts.free())
            return
        over = self._hit(e.position())
        if over != self.over:
            self.over = over
            self.update()

    def leaveEvent(self, _):
        self.over = None
        self.update()

    @guard
    def mousePressEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton:
            self.press, self.dragged = e.position(), False

    @guard
    def mouseReleaseEvent(self, e):
        press, self.press = self.press, None
        if press is None or self.dragged or e.button() != Qt.MouseButton.LeftButton:
            return
        hit = self._hit(e.position())
        if hit == "home":
            camera.home()
        elif isinstance(hit, tuple):
            camera.turn(-90 * hit[0], -45 * hit[1], 240)
        elif hit is not None:
            camera.face(FACETS[hit][0])


# ---------------------------------------------------------------- bar at the bottom
STYLES = (("Std_DrawStyle:0", "Gövde ve kenarlar", "kup"), ("Std_DrawStyle:5", "Yalnız gövde", "kupdolu"), ("Std_DrawStyle:2", "Tel kafes", "telkafes"), ("Std_DrawStyle:3", "Gizli kenarlar silinmiş", "kesit_ince"))


class NavBar(Card):
    """Orbit, pan, fit, display and grid: the way around for a mouse without a middle button. The way home is at the cube, or here when there is no cube."""

    def __init__(self, stage):
        super().__init__(stage, 12)
        self.setObjectName("eksenNav")
        row = QtWidgets.QHBoxLayout(self)
        row.setContentsMargins(4, 3, 4, 3)
        row.setSpacing(2)
        def b(icon, tip, body, run, key="", name=None):
            x = Button(icon=icon, tip=tip, body=body, key=key, clicked=run, icon_size=17, height=30, name=name)
            x.tip_side = "above"
            x.setCheckable(name in ("navOrbit", "navPan", "navGrid"))
            row.addWidget(x)
            return x
        self.home = b("ev", tr("Ana görünüm"), tr("Modeli köşeden bakışa çevirir ve ekrana sığdırır."), lambda: camera.home(), name="navHome")
        self.orbit = b("orbit", tr("Döndür|bakış"), "", lambda: self.mode("orbit"), name="navOrbit")
        self.pan = b("pan", tr("Kaydır"), "", lambda: self.mode("pan"), name="navPan")
        self.fit = b("sigdir", tr("Sığdır"), tr("Bakış açısı değişmez; bütün model ekrana sığar."), lambda: camera.fit(), name="navFit")
        self.eye = b("goz", tr("Görünüm biçimi"), tr("Kenarlar, tel kafes, perspektif, göster ve gizle."), self.menu, name="navStyle")
        self.grid = b("izgara", tr("Yer ızgarası"), "", self.toggle_grid, name="navGrid")
        self.grid.setChecked(pref("Grid", True))
        self.keys = ((self.home, "y.home"), (self.orbit, "y.orbit"), (self.pan, "y.pan"), (self.fit, "Std_ViewFitAll"), (self.eye, "y.look"), (self.grid, "y.grid"))
        self.active = None      # "orbit", "pan" or None: what the left mouse button does
        self.adjustSize()
        bus.theme.connect(self._theme)
        bus.keys.connect(self._ways)
        camera.moved.connect(self._show)
        self._ways()

    def _ways(self):
        """The hints name the shorter way of the chosen program."""
        from . import layouts, mice
        table = layouts.mouse()
        for b, what, text in ((self.orbit, "orbit", tr("Sol tuşla sürükleyerek döndür.")), (self.pan, "pan", tr("Sol tuşla sürükleyerek kaydır."))):
            way = next((mice.spoken(k) for k, x in table.items() if x == what), "")
            b.set_tip(b.tip[0], f"{text} {tr('Kısa yol: {}.').format(way)}" if way else text, "", "above")
        for b, id in self.keys:
            b.set_tip(b.tip[0], b.tip[1], commands.get(id).key, "above")

    def _theme(self):
        for w in self.findChildren(QtWidgets.QWidget):
            w.update()
        self.update()

    def _show(self):
        on, cube = camera.node() is not None, pref("Cube", True)
        if self.home.isHidden() != cube:
            self.home.setVisible(not cube)
            self.adjustSize()
            self.place()
        if on != self.isVisible():
            self.setVisible(on)

    def place(self):
        r = self.parentWidget().rect()
        self.move((r.width() - self.width()) // 2, r.height() - self.height() - 14)

    def mode(self, name):
        self.active = None if self.active == name else name
        self.orbit.setChecked(self.active == "orbit")
        self.pan.setChecked(self.active == "pan")

    def toggle_grid(self):
        set_pref("Grid", self.grid.isChecked())
        grid.update()

    def menu(self):
        m = Menu(self)
        for id, text, icon in STYLES:
            n = int(id.split(":")[1])
            m.add(tr(text), icon, lambda n=n: self.set_style(n), checked=self.style() == n)
        m.addSeparator()
        flat = state.view().getCameraType() == "Orthographic"
        m.add(tr("Paralel"), "paralelbak", lambda: set_projection(False), checked=flat)
        m.add(tr("Perspektif"), "perspektif", lambda: set_projection(True), checked=not flat)
        m.addSeparator()
        m.add(tr("Başlangıç düzlemleri"), "duzlem", toggle_origin, checked=origin_shown())
        m.add(tr("Eskizler"), "eskiz", toggle_sketches, checked=sketches_shown())
        m.add(tr("Yer ızgarası"), "izgara", self.grid.click, checked=self.grid.isChecked())
        m.addSeparator()
        m.add(tr("Resim kaydet"), "enstantane", lambda: trigger("Std_ViewScreenShot"))
        m.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        m.ensurePolished()
        m.popup(self.eye.mapToGlobal(QtCore.QPoint(-60, -m.sizeHint().height() - 8)))

    @staticmethod
    def style():
        """How the view in front shows the model. FreeCAD does not say it, so it stands on the view itself."""
        w = state.page(state.view())
        return (w.property("eksenStyle") if w is not None else None) or 0

    @staticmethod
    def set_style(n):
        Gui.runCommand("Std_DrawStyle", n)
        w = state.page(state.view())
        if w is not None:
            w.setProperty("eksenStyle", n)


def set_projection(perspective):
    v = state.view()
    if v is not None:
        cam = v.getCameraNode()
        r, t, h = camera.rotation(cam), camera.target(cam), camera.height(cam)
        v.setCameraType("Perspective" if perspective else "Orthographic")
        camera.put(v.getCameraNode(), r, t, h)
        camera.follow()


def origin_shown():
    b = state.body()
    return b is not None and b.Origin.Visibility and any(f.Visibility for f in b.Origin.OriginFeatures)


def toggle_origin():
    b = state.body()
    if b is not None:
        o, on = b.Origin, not origin_shown()
        for f in o.OriginFeatures:
            if f.TypeId == "App::Plane":
                f.Visibility = on
        o.Visibility = on
        bus.structure.emit()


def sketches_shown():
    return any(o.Visibility for o in state.doc().Objects if state.is_sketch(o))


def toggle_sketches():
    on = not sketches_shown()
    for o in state.doc().Objects:
        if state.is_sketch(o):
            o.Visibility = on


grid = None


def begin(stage):
    """Creates the parts of the view; called once by the shell."""
    global grid
    grid = Grid()
    return stage.add(Cube(stage)), stage.add(NavBar(stage))
