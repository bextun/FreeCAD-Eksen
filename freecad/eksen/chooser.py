"""Asking the user to click something in the model: a plane for a sketch, a flat face, regions of a sketch."""
import FreeCAD as App
import FreeCADGui as Gui
from pivy import coin
from PySide6 import QtCore, QtGui, QtWidgets
from PySide6.QtCore import QRectF, Qt

from . import state
from .camera import camera, dpr
from .core import guard, paints, tr
from .events import bus
from .theme import SEMANTIC, T, font, text_width
from .widgets import Card, draw_icon, draw_keycap, draw_text, keycap_width

V = App.Vector


class Prompt(Card):
    """One line at the top of the view: what the program is waiting for."""

    def __init__(self, stage):
        super().__init__(stage, 18)
        self.setObjectName("eksenPrompt")
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.owner, self.text, self.icon, self.key, self.after = None, "", "fare", "Esc", tr("vazgeç")
        bus.theme.connect(self.update)

    def say(self, owner, text, icon="fare", key="Esc", after=None):
        self.owner, self.text, self.icon, self.key, self.after = owner, text, icon, key, after or tr("vazgeç")
        w = 42 + text_width(text, 13, 500) + (28 + keycap_width(key) + text_width(self.after, 12) if key else 14)
        self.resize(round(w), 36)
        self.place()
        self.show()
        self.lift()
        self.update()

    def clear(self, owner=None):
        if owner is None or owner is self.owner:
            self.owner = None
            self.hide()

    def place(self):
        self.move((self.parentWidget().width() - self.width()) // 2, 14)

    @paints
    def paintEvent(self, e):
        super().paintEvent(e)
        p = QtGui.QPainter(self)
        draw_icon(p, self.icon, 14, 10, 16, self, T.focus)
        w = text_width(self.text, 13, 500)
        draw_text(p, QRectF(38, 0, w + 4, 36), self.text, T.tx, 13, 500)
        if self.key:
            x = 38 + w + 14 + keycap_width(self.key)
            draw_keycap(p, x, 18, self.key)
            draw_text(p, QRectF(x + 6, 0, 120, 36), self.after, T.mu, 12)


class Hint(Card):
    """What the mouse buttons and keys do while a tool is drawing: FreeCAD's own hints, at the top of the view."""

    def __init__(self, stage):
        super().__init__(stage, 18)
        self.setObjectName("eksenHint")
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.label = QtWidgets.QLabel(self)
        self.label.setFont(font(13))
        self.text = ""

    def show_text(self, html):
        if html == self.text and self.isVisible() == bool(html):
            return
        self.text = html
        if not html:
            self.hide()
            return
        self.label.setStyleSheet(f"color:{T.tx.name()};background:transparent;font-size:13px")
        self.label.setText(html)
        s = self.label.sizeHint()
        self.label.setGeometry(14, (40 - s.height()) // 2, s.width(), s.height())
        self.resize(s.width() + 28, 40)
        self.place()
        self.show()
        self.lift()

    def place(self):
        self.move((self.parentWidget().width() - self.width()) // 2, 12)


# (role of the plane, name, normal, right, up, colour)
PLANES = (("XY_Plane", "ÜST", V(0, 0, 1), V(1, 0, 0), V(0, 1, 0), "add"), ("XZ_Plane", "ÖN", V(0, -1, 0), V(1, 0, 0), V(0, 0, 1), "ref"),
          ("YZ_Plane", "SAĞ", V(1, 0, 0), V(0, 1, 0), V(0, 0, 1), "cut"))


def ray(v, pos):
    """Where the eye looks through this pixel of the view: a point and a direction."""
    k = dpr(v)
    w, h = v.getSize()
    x, y = pos.x() * k, h - pos.y() * k
    cam = v.getCameraNode()
    r, hh = camera.rotation(cam), camera.height(cam)
    look = r.multVec(V(0, 0, -1))
    t = camera.target(cam)
    p = t + r.multVec(V((x - w / 2) / h * hh, (y - h / 2) / h * hh, 0))
    if cam.isOfType(coin.SoPerspectiveCamera.getClassTypeId()):
        eye = V(*cam.position.getValue().getValue())
        return eye, (p - eye).normalize()
    return p - look * 1e5, look


class PlaneChooser(QtCore.QObject):
    """Three coloured sheets at the origin and every flat face of the model wait for a click."""

    def __init__(self, stage):
        super().__init__(stage)
        self.done, self.root, self.sheets, self.over, self.view = None, None, [], None, None

    @property
    def active(self):
        return self.done is not None

    def start(self, done, text=None):
        """Calls done(object, subname) with the origin plane or the face that was clicked."""
        self.stop()
        v = state.view()
        if v is None:
            return
        self.done, self.view = done, v
        Gui.Selection.clearSelection()
        self._build(v)
        from .shell import shell
        shell.prompt.say(self, text or tr("Eskizin düzlemini seç: renkli bir düzleme ya da modelin düz bir yüzüne tıkla"), "eskiz")

    def stop(self):
        if self.root is not None:
            try:
                self.view.getSceneGraph().removeChild(self.root)
            except (RuntimeError, ReferenceError, ValueError):
                pass
        self.done, self.root, self.sheets, self.over, self.view = None, None, [], None, None
        from .shell import shell
        shell.prompt.clear(self)

    # ---- the sheets
    def _build(self, v):
        cam = v.getCameraNode()
        e = camera.rotation(cam).multVec(V(0, 0, 1))
        sx, sy, sz = (1 if e.x >= -.02 else -1), (1 if e.y > .02 else -1), (1 if e.z >= -.02 else -1)
        size = camera.height(cam) * .27
        gap = size * .05
        spots = {"XY_Plane": (sx, sy), "XZ_Plane": (-sx, sz), "YZ_Plane": (-sy, sz)}     # an open corner, seen from the eye
        if abs(e.z) > .98 or abs(e.x) > .98 or abs(e.y) > .98:      # looking straight on: the one sheet lies in the middle
            camera.home()
            sx, sy, sz = 1, -1, 1
            spots = {"XY_Plane": (1, -1), "XZ_Plane": (-1, 1), "YZ_Plane": (1, 1)}
        self.root = coin.SoType.fromName("SoSkipBoundingGroup").createInstance()
        top = coin.SoSeparator()
        for n, field, value in ((coin.SoPickStyle(), "style", coin.SoPickStyle.UNPICKABLE), (coin.SoLightModel(), "model", coin.SoLightModel.BASE_COLOR),
                                (coin.SoTransparencyType(), "value", coin.SoTransparencyType.BLEND)):
            setattr(n, field, value)
            top.addChild(n)
        depth = coin.SoDepthBuffer()
        depth.test = False
        depth.write = False
        top.addChild(depth)
        for role, name, normal, r, u, tone in PLANES:
            a, b = spots[role]
            c = [r * (a * (gap + x * size)) + u * (b * (gap + y * size)) for x, y in ((0, 0), (1, 0), (1, 1), (0, 1))]
            uv = [((x if a > 0 else 1 - x), (y if b > 0 else 1 - y)) for x, y in ((0, 0), (1, 0), (1, 1), (0, 1))]
            sep, tex, prop, face = coin.SoSeparator(), coin.SoTexture2(), coin.SoVertexProperty(), coin.SoFaceSet()
            prop.vertex.setValues(0, 4, [(p.x, p.y, p.z) for p in c])
            prop.texCoord.setValues(0, 4, uv)
            prop.orderedRGBA.setValue(0xFFFFFFFE)
            tex.model = coin.SoTexture2.MODULATE
            face.vertexProperty = prop
            hint = coin.SoShapeHints()
            hint.vertexOrdering = coin.SoShapeHints.UNKNOWN_ORDERING
            for n in (hint, tex, face):
                sep.addChild(n)
            top.addChild(sep)
            sheet = dict(role=role, name=name, normal=normal, r=r, u=u, a=a, b=b, gap=gap, size=size, tex=tex, tone=tone)
            self._paint(sheet, False)
            self.sheets.append(sheet)
        self.root.addChild(top)
        v.getSceneGraph().addChild(self.root)

    @staticmethod
    def _paint(sheet, hot):
        n = 256
        im = QtGui.QImage(n, n, QtGui.QImage.Format.Format_RGBA8888)
        im.fill(Qt.GlobalColor.transparent)
        c = QtGui.QColor(SEMANTIC[T.dark][sheet["tone"]][1])
        p = QtGui.QPainter(im)
        p.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)
        fill = QtGui.QColor(c)
        fill.setAlphaF(.50 if hot else .20)
        p.setBrush(fill)
        p.setPen(QtGui.QPen(c, 7 if hot else 4))
        p.drawRoundedRect(QRectF(4, 4, n - 8, n - 8), 18, 18)
        p.setFont(font(46, 700))
        p.setPen(QtGui.QColor("#FFFFFF") if hot or T.dark else c.darker(135))
        p.drawText(QRectF(0, 0, n, n), int(Qt.AlignmentFlag.AlignCenter), tr(sheet["name"]))
        p.end()
        im = im.mirrored(False, True)
        sheet["tex"].image.setValue(coin.SbVec2s(n, n), 4, bytes(im.constBits()))

    # ---- mouse; called by hands.py, positions in the pixels of the view
    def _sheet_at(self, pos):
        o, d = ray(self.view, pos)
        best = None
        for s in self.sheets:
            k = d.dot(s["normal"])
            if abs(k) < 1e-6:
                continue
            t = -o.dot(s["normal"]) / k
            q = o + d * t
            x, y = q.dot(s["r"]) * s["a"], q.dot(s["u"]) * s["b"]
            if s["gap"] <= x <= s["gap"] + s["size"] and s["gap"] <= y <= s["gap"] + s["size"] and (best is None or t < best[0]):
                best = t, s, q
        return best

    def _face_at(self, pos):
        v = self.view
        k = dpr(v)
        i = v.getObjectInfo((round(pos.x() * k), round(v.getSize()[1] - pos.y() * k)))
        return i if i and i.get("Component", "").startswith("Face") else None

    def _nearest(self, pos):
        s, f = self._sheet_at(pos), self._face_at(pos)
        if s and f:
            o, d = ray(self.view, pos)
            if (V(f["x"], f["y"], f["z"]) - o).dot(d) < s[0] - 1e-3:
                return None, f
            return s, None
        return s, f

    def move(self, pos):
        s = self._sheet_at(pos)
        if s is not None:
            s, _ = self._nearest(pos)
        new = s[1] if s else None
        if new is not self.over:
            for x in (self.over, new):
                if x is not None:
                    self._paint(x, x is new)
            self.over = new
        return new is not None

    def click(self, pos):
        s, f = self._nearest(pos)
        if s:
            done, role = self.done, s[1]["role"]
            self.stop()
            b = state.body(create=True)
            plane = next(p for p in b.Origin.OriginFeatures if p.Role == role)
            done(plane, "")
        elif f:
            d = App.getDocument(f["Document"])
            o = d.getObject(f["Object"])
            if state.flat(o, f["Component"]):
                done = self.done
                self.stop()
                done(o, f["Component"])
            else:
                from .shell import shell
                shell.say(tr("Eskiz yalnız düz bir yüze çizilir. Başka bir yüz seç."), "uyari")
        return True


class FaceChooser(QtCore.QObject):
    """Waits for a click on a flat face and keeps the point; or, if `any_`, for a click on any part."""

    def __init__(self, stage):
        super().__init__(stage)
        self.done, self.any_ = None, False
        bus.selection.connect(self._picked)

    @property
    def active(self):
        return self.done is not None

    def start(self, done, text, any_=False):
        self.done, self.any_ = done, any_
        Gui.Selection.clearSelection()
        from .shell import shell
        shell.prompt.say(self, text)

    def stop(self):
        if self.done is not None:
            self.done = None
            from .shell import shell
            shell.prompt.clear(self)

    @guard
    def _picked(self):
        if self.done is None:
            return
        p = state.Picked()
        if self.any_:
            o = next(iter(p.objects + [x for x, _ in p.faces + p.edges + p.points]), None)
            if o is not None:
                done = self.done
                self.stop()
                done()
            return
        if len(p.flat_faces) == 1:
            o, n = p.flat_faces[0]
            at = next((q for i in p.items if i.Object is o for q in i.PickedPoints), None)
            done = self.done
            self.stop()
            Gui.Selection.clearSelection()
            done(o, n, at)
        elif p.faces:
            Gui.Selection.clearSelection()
            from .shell import shell
            shell.say(tr("Düz bir yüz seç."), "uyari")
