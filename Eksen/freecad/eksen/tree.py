"""The parts tree: sketches, bodies, variables … sorted the way one looks for them, not the way they are stored."""
import FreeCAD as App
import FreeCADGui as Gui
from PySide6 import QtCore, QtGui, QtWidgets
from PySide6.QtCore import QRectF, Qt

from . import objects, state
from .commands import trigger
from .core import Later, fold, guard, paints, pref, set_pref, tr
from .events import bus
from .theme import T, elide, font
from .widgets import Button, Label, Menu, TextField, draw_icon, draw_text, rounded

ROW, TOP = 29, 40
ORIGIN = {"XY_Plane": "Üst düzlem (XY)", "XZ_Plane": "Ön düzlem (XZ)", "YZ_Plane": "Sağ düzlem (YZ)", "X_Axis": "X ekseni", "Y_Axis": "Y ekseni", "Z_Axis": "Z ekseni", "Origin": "Başlangıç noktası"}
GROUPS = (("origin", "Başlangıç düzlemleri", "duzlem"), ("sketches", "Eskizler", "eskiz"), ("bodies", "Gövdeler", "govde"), ("parts", "Parçalar", "parca"),
          ("joints", "Bağlantılar", "mafsal"), ("helpers", "Yardımcılar", "eksen"), ("params", "Değişkenler", "degisken"), ("pages", "Teknik resimler", "cizim"),
          ("make", "Üretim", "uretim"), ("others", "Diğer", "parca"))
CLOSED = {"origin", "params", "helpers", "joints"}  # groups that start folded


class Node:
    __slots__ = ("key", "text", "icon", "obj", "kids", "eye", "bold", "group", "depth")

    def __init__(self, key, text, icon, obj=None, kids=(), eye=None, bold=False, group=""):
        self.key, self.text, self.icon, self.obj, self.kids, self.eye, self.bold, self.group = key, text, icon, obj, list(kids), eye, bold, group
        self.depth = 0


def _sort(children, prefix, active):
    """Children of the document, a part or an assembly as our groups."""
    box = {g: [] for g, _, _ in GROUPS}
    origin = None
    for o in children:
        t = o.TypeId.removesuffix("Python")
        if t == "App::Origin":
            origin = o
        elif t == "PartDesign::Body":
            box["bodies"].append(o)
            if origin is None or o is active:
                origin = o.Origin
            for f in o.Group:
                if state.is_sketch(f):
                    box["sketches"].append(f)
                elif f.TypeId.removesuffix("Python") in objects.HELPERS:
                    box["helpers"].append(f)
        elif state.is_sketch(o):
            box["sketches"].append(o)
        elif t in ("App::Part", "App::Link", "Assembly::AssemblyObject", "App::DocumentObjectGroup", "Assembly::AssemblyLink", "App::LinkGroup"):
            box["parts"].append(o)
        elif t == "Assembly::JointGroup":
            box["joints"] += [j for j in o.Group if j not in box["joints"]]
        elif hasattr(o, "JointType") or hasattr(o, "ObjectToGround"):
            if o not in box["joints"]:
                box["joints"].append(o)
        elif t in ("App::VarSet", "Spreadsheet::Sheet"):
            box["params"].append(o)
        elif t in objects.HELPERS or t in ("App::Plane", "App::Line", "App::Point", "App::LocalCoordinateSystem"):
            box["helpers"].append(o)
        elif t == "TechDraw::DrawPage":
            box["pages"].append(o)
        elif t.startswith("TechDraw::"):
            continue
        elif t.startswith("Path::"):
            box["make"].append(o)
        elif hasattr(o, "Shape") or t.startswith("Mesh::"):
            box["bodies"].append(o)
        else:
            box["others"].append(o)
    out = []
    for g, text, icon in GROUPS:
        if g == "origin":
            if origin is not None:
                kids = [Node(f"o:{f.Name}", tr(ORIGIN.get(getattr(f, "Role", ""), f.Label)), objects.icon(f), f, eye=f.Visibility) for f in origin.OriginFeatures]
                out.append(Node(f"{prefix}{g}", tr(text), icon, None, kids, any(k.eye for k in kids), group=g))
        elif box[g]:
            kids = [_node(o, prefix, active) for o in box[g]]
            eyes = [k.eye for k in kids if k.eye is not None]
            out.append(Node(f"{prefix}{g}", tr(text), icon, None, kids, any(eyes) if eyes else None, group=g))
    return out


def _node(o, prefix, active):
    t, kids = o.TypeId.removesuffix("Python"), []
    if t in ("App::Part", "Assembly::AssemblyObject", "App::DocumentObjectGroup"):
        kids = _sort(o.Group, f"{prefix}{o.Name}/", active)
        if t == "App::DocumentObjectGroup":
            kids = [k for g in kids if g.group != "origin" for k in g.kids]
    elif t not in ("PartDesign::Body", "Sketcher::SketchObject", "App::Link", "App::VarSet", "Spreadsheet::Sheet") and o.ViewObject is not None:
        try:
            kids = [_node(k, prefix, active) for k in o.ViewObject.claimChildren() if k is not None]
        except Exception:
            kids = []
    plain = t in ("App::VarSet", "Spreadsheet::Sheet", "TechDraw::DrawPage", "App::DocumentObjectGroup") or t.startswith("Path::") and not hasattr(o, "Path")
    return Node(f"o:{o.Name}", objects.label(o), objects.icon(o), o, kids, None if plain else bool(o.Visibility), bold=o is active and t == "PartDesign::Body" and len(state.bodies(o.Document)) > 1)


def build(d):
    if d is None:
        return None
    v = state.view()
    active = v.getActiveObject("pdbody") if v is not None else None
    assembly = any(o.TypeId == "Assembly::AssemblyObject" for o in d.RootObjects)
    # RootObjects leaves out bodies that others refer to, so go by the group an object belongs to
    top = [o for o in d.Objects if o.getParentGroup() is None and o.getParentGeoFeatureGroup() is None and not _claimed(o)]
    return Node("doc", d.Label, "montaj" if assembly else "parca", None, _sort(top, "", active), bold=True)


def _claimed(o):
    """Is it shown under another object (for example the two halves of a cut)?"""
    if state.is_body(o):
        return state.is_tool(o)
    if state.is_sketch(o):
        return False
    for p in o.InList:
        if p.TypeId == "PartDesign::Body" and p.BaseFeature is o:     # an imported solid that lives on as the first step of a body
            return True
        if p.TypeId.startswith(("Part::", "Path::", "Mesh::", "TechDraw::", "App::Origin", "Assembly::", "Surface::")) and p.ViewObject is not None:
            try:
                if o in p.ViewObject.claimChildren():
                    return True
            except Exception:
                pass
    return o.TypeId in ("App::Plane", "App::Line", "App::Point") and any(p.TypeId == "App::Origin" for p in o.InList)


class Rows(QtWidgets.QAbstractScrollArea):
    """The list itself: only the rows in sight are painted."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("eksenTree")
        self.setFrameShape(QtWidgets.QFrame.Shape.NoFrame)
        self.setStyleSheet("QAbstractScrollArea{background:transparent;border:0}")
        self.viewport().setAutoFillBackground(False)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setFocusPolicy(Qt.FocusPolicy.ClickFocus)
        self.viewport().setMouseTracking(True)
        self.root, self.rows, self.over, self.selected, self.filter, self.anchor = None, [], -1, set(), "", -1
        self.folds = dict(x.split("=") for x in pref("TreeFolds", "").split(";") if "=" in x)
        self.edit = None
        self.reload = Later(self._reload, 0, self)
        self.verticalScrollBar().setSingleStep(ROW)
        bus.structure.connect(self.reload)
        bus.gone.connect(guard(self._gone))
        bus.document.connect(self.reload)
        bus.title.connect(self.reload)
        bus.view.connect(self.reload)
        bus.faces.connect(self.reload)
        bus.selection.connect(self._selection)
        bus.theme.connect(self.viewport().update)

    # ---- content
    def is_open(self, n):
        return self.folds.get(n.key, "0" if n.group in CLOSED else "1") == "1"

    def _reload(self):
        self.root = build(App.ActiveDocument)
        self._flatten()
        self._selection()

    def _flatten(self):
        self.rows, q = [], fold(self.filter)

        def walk(n, depth):
            n.depth = depth
            if q:
                before = len(self.rows)
                self.rows.append(n)
                for k in n.kids:
                    walk(k, depth + 1)
                if len(self.rows) == before + 1 and q not in fold(n.text):
                    self.rows.pop()
            else:
                self.rows.append(n)
                if n.kids and self.is_open(n):
                    for k in n.kids:
                        walk(k, depth + 1)
        if self.root:
            walk(self.root, 0)
        self._bars()
        self.viewport().update()

    def _bars(self):
        page = self.viewport().height()
        self.verticalScrollBar().setPageStep(page)
        self.verticalScrollBar().setRange(0, max(0, len(self.rows) * ROW + 8 - page))

    def resizeEvent(self, _):
        self._bars()

    def _gone(self, o):
        """A picture may be drawn before the rows are made anew: it must not touch what is no longer there."""
        self.rows = [n for n in self.rows if n.obj is not o] if o is not None else []
        self.over = self.anchor = -1

    def _selection(self):
        d = App.ActiveDocument
        new = {o.Name for o in Gui.Selection.getSelection(d.Name)} if d else set()
        if new != self.selected:
            self.selected = new
            self.viewport().update()

    # ---- painting
    @paints
    def paintEvent(self, _):
        p = QtGui.QPainter(self.viewport())
        y0, w = -self.verticalScrollBar().value(), self.viewport().width()
        editing = state.open_object()
        for i in range(max(0, -y0 // ROW), min(len(self.rows), (self.viewport().height() - y0) // ROW + 1)):
            n, y = self.rows[i], y0 + i * ROW
            hot = i == self.over
            on = n.obj is not None and n.obj.Name in self.selected
            if on or hot:
                rounded(p, QRectF(6, y + 1, w - 12, ROW - 2), 7, T.sel if on else T.hov)
            x = 14 + 16 * n.depth
            if n.kids:
                draw_icon(p, "asagi" if self.is_open(n) or self.filter else "sag", x, y + 9, 12, self, T.mu)
            p.setOpacity(.5 if n.eye is False and not n.group else 1)
            draw_icon(p, n.icon, x + 18, y + 5.5, 18, self)
            right = 34 if n.eye is not None else 12
            weight = 600 if n.bold else 500 if on else 400
            color = T.focus if editing is not None and n.obj is editing else T.tx
            draw_text(p, QRectF(x + 41, y, w - x - 41 - right, ROW), elide(n.text, w - x - 43 - right, 13, weight), color, 13, weight)
            p.setOpacity(1)
            if n.obj is not None and objects.broken(n.obj):
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(T.bad)
                p.drawEllipse(QRectF(x + 30, y + 17, 7, 7))
            if n.eye is not None and (hot or n.eye or n.group or on):
                draw_icon(p, "goz" if n.eye else "gozyok", w - 30, y + 6.5, 16, self, T.tx if hot else T.mu)

    # ---- mouse and keys
    def _at(self, pos):
        i = int((pos.y() + self.verticalScrollBar().value()) // ROW)
        return i if 0 <= i < len(self.rows) else -1

    def _zone(self, i, x):
        n = self.rows[i]
        if n.eye is not None and x > self.viewport().width() - 38:
            return "eye"
        if n.kids and x < 32 + 16 * n.depth:
            return "fold"
        return "row"

    def viewportEvent(self, e):
        if e.type() == QtCore.QEvent.Type.Leave and self.over != -1:
            self.over = -1
            self.viewport().update()
        return super().viewportEvent(e)

    def mouseMoveEvent(self, e):
        i = self._at(e.position())
        if i != self.over:
            self.over = i
            self.viewport().update()

    @guard
    def mousePressEvent(self, e):
        i = self._at(e.position())
        if i < 0:
            Gui.Selection.clearSelection()
            return
        n, zone = self.rows[i], self._zone(i, e.position().x())
        if e.button() == Qt.MouseButton.LeftButton:
            if zone == "eye":
                self.toggle_eye(n)
            elif zone == "fold":
                self.toggle_fold(n)
            else:
                self.choose(i, e.modifiers())
        elif e.button() == Qt.MouseButton.RightButton:
            if n.obj is not None and n.obj.Name not in self.selected:
                self.choose(i, Qt.KeyboardModifier.NoModifier)
            self.menu(n, e.globalPosition().toPoint())

    @guard
    def mouseDoubleClickEvent(self, e):
        i = self._at(e.position())
        if i < 0 or e.button() != Qt.MouseButton.LeftButton:
            return
        n, zone = self.rows[i], self._zone(i, e.position().x())
        if zone != "row":
            self.mousePressEvent(e)
        elif n.obj is None:
            self.toggle_fold(n) if n.kids and n.key != "doc" else self.rename(n)
        else:
            open_object(n.obj)

    def choose(self, i, mods):
        n = self.rows[i]
        if n.obj is None:
            if n.key == "doc":
                Gui.Selection.clearSelection()
            return
        if mods & Qt.KeyboardModifier.ShiftModifier and self.anchor >= 0:
            a, b = sorted((self.anchor, i))
            Gui.Selection.clearSelection()
            for r in self.rows[a:b + 1]:
                if r.obj is not None:
                    Gui.Selection.addSelection(r.obj)
            return
        if mods & Qt.KeyboardModifier.ControlModifier:
            (Gui.Selection.removeSelection if n.obj.Name in self.selected else Gui.Selection.addSelection)(n.obj)
        else:
            Gui.Selection.clearSelection()
            Gui.Selection.addSelection(n.obj)
        self.anchor = i

    def toggle_fold(self, n):
        self.folds[n.key] = "0" if self.is_open(n) else "1"
        set_pref("TreeFolds", ";".join(f"{k}={v}" for k, v in list(self.folds.items())[-200:]))
        self._flatten()

    def toggle_eye(self, n):
        show = not n.eye
        for o in ([n.obj] if n.obj is not None else [k.obj for k in n.kids if k.obj is not None]):
            o.Visibility = show
        if n.group == "origin" and n.kids:
            n.kids[0].obj.InList[0].Visibility = show
        self.reload()

    def keyPressEvent(self, e):
        k = e.key()
        names = [i for i, n in enumerate(self.rows) if n.obj is not None and n.obj.Name in self.selected]
        if k in (Qt.Key.Key_Up, Qt.Key.Key_Down):
            step = -1 if k == Qt.Key.Key_Up else 1
            i = (names[0] if names else self.over if self.over >= 0 else 0) + step
            while 0 <= i < len(self.rows) and self.rows[i].obj is None:
                i += step
            if 0 <= i < len(self.rows):
                self.choose(i, Qt.KeyboardModifier.NoModifier)
                self.reveal(i)
        elif k == Qt.Key.Key_F2 and names:
            self.rename(self.rows[names[0]])
        elif k in (Qt.Key.Key_Return, Qt.Key.Key_Enter) and names:
            open_object(self.rows[names[0]].obj)
        elif k == Qt.Key.Key_Delete:
            trigger("Std_Delete")
        elif k == Qt.Key.Key_Escape:
            Gui.Selection.clearSelection()
        else:
            super().keyPressEvent(e)

    def reveal(self, i):
        bar, y = self.verticalScrollBar(), i * ROW
        if y < bar.value():
            bar.setValue(y)
        elif y + ROW > bar.value() + self.viewport().height():
            bar.setValue(y + ROW - self.viewport().height())

    def rename(self, n):
        i = next((i for i, r in enumerate(self.rows) if r.key == n.key), -1)
        if i < 0 or (n.obj is None and n.key != "doc"):
            return
        self.reveal(i)
        x = 14 + 16 * n.depth + 34
        f = self.edit = TextField(n.text, parent=self.viewport(), height=ROW - 1)
        f.setTextMargins(6, 0, 4, 0)
        f.setFont(font(13))
        f.setGeometry(x, i * ROW - self.verticalScrollBar().value(), self.viewport().width() - x - 8, ROW - 1)

        def done():
            if self.edit is not f:
                return
            self.edit = None
            text = f.text().strip()
            if text and text != n.text:
                (n.obj if n.obj is not None else App.ActiveDocument).Label = text
            f.deleteLater()
            self.reload()
        f.editingFinished.connect(guard(done))
        f.show()
        f.selectAll()
        f.setFocus()

    # ---- menus
    def menu(self, n, at):
        m = Menu(self)
        o = n.obj
        if o is None:
            if n.key == "doc":
                m.add(tr("Yeniden adlandır"), "kalem", lambda: self.rename(n), "F2")
            if n.eye is not None:
                m.add(tr("Hepsini gizle") if n.eye else tr("Hepsini göster"), "gozyok" if n.eye else "goz", lambda: self.toggle_eye(n))
            m.add(tr("Yeni gövde"), "yeni_govde", lambda: trigger("PartDesign_Body"))
            m.add(tr("Grup"), "grup", lambda: trigger("Std_Group"))
        else:
            object_menu(m, o, lambda: self.rename(n))
        m.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        m.popup(at)


def open_object(o):
    """Double click: a body becomes the active one, everything else opens for editing."""
    if state.is_body(o):
        state.activate(o)
        bus.structure.emit()
        return
    if o.TypeId in ("App::VarSet",):
        trigger("y.params")
        return
    from . import flows
    flows.edit(o)


def object_menu(m, o, rename=None, view=False):
    """What one can do with an object; the same in the tree, the time line and the 3D view (`view`: also how it is seen)."""
    body = state.is_body(o)
    if body:
        if len(state.bodies()) > 1:
            m.add(tr("Etkin gövde yap"), "govde", lambda: open_object(o))
    else:
        m.add(tr("Düzenle"), "kalem", lambda: open_object(o))
    if rename:
        m.add(tr("Yeniden adlandır"), "kalem", rename, "F2")
    m.add(tr("Gizle") if o.Visibility else tr("Göster"), "gozyok" if o.Visibility else "goz", lambda: setattr(o, "Visibility", not o.Visibility), "V")
    if body or hasattr(o, "Shape") and state.body_of(o) is None:
        m.add(tr("Yalnız bunu göster"), "goz", lambda: only(o))
        m.addSeparator()
        m.add(tr("Renk"), "gorunum_renk", lambda: trigger("Std_SetAppearance"))
        m.add(tr("Malzeme"), "malzeme", lambda: trigger("Std_SetMaterial"))
        m.add(tr("Kütle"), "kutle", lambda: trigger("Std_MassProperties"))
        m.add(tr("Dışa aktar"), "disari", lambda: trigger("Std_Export"))
    if hasattr(o, "Suppressed"):
        m.add(tr("Yeniden kat") if o.Suppressed else tr("Devre dışı bırak"), "oynat" if o.Suppressed else "dur", lambda: _suppress(o))
    if state.is_sketch(o):
        m.addSeparator()
        m.add(tr("Uzat"), "uzat", lambda: trigger("y.extrude"), "E")
        m.add(tr("Başka yüze taşı"), "bag", lambda: trigger("Sketcher_MapSketch"))
    if view:
        if not body:
            m.add(tr("Renk"), "gorunum_renk", lambda: trigger("Std_SetAppearance"))
        m.addSeparator()
        m.add(tr("Seçime yaklaş"), "sigdir", lambda: trigger("Std_ViewFitSelection"))
        m.add(tr("Seçime dik bak"), "cerceve", lambda: trigger("Std_AlignToSelection"))
        m.add(tr("Saydamlığı kapat") if getattr(o.ViewObject, "Transparency", 0) else tr("Saydam yap"), "goz", lambda: trigger("Std_ToggleTransparency"))
    m.addSeparator()
    m.add(tr("Sil"), "cop", lambda: trigger("Std_Delete"), "Del", tint=T.bad)


def _suppress(o):
    d = o.Document
    d.openTransaction(tr("Devre dışı bırak"))
    o.Suppressed = not o.Suppressed
    d.recompute()
    d.commitTransaction()
    bus.structure.emit()


def only(o):
    for b in state.doc().Objects:
        if (state.is_body(b) or hasattr(b, "Shape") and b.getParentGeoFeatureGroup() is None and not state.is_sketch(b)) and b.Visibility != (b is o):
            b.Visibility = b is o


class Tree(QtWidgets.QWidget):
    """Title, search and the list, with an edge that can be pulled."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(max(180, min(520, pref("TreeWidth", 248))))
        self.title = Label(tr("Parça ağacı"), "tx", 13, 600)
        self.find = Button(icon="ara", tip=tr("Ağaçta ara"), height=28, icon_size=15, clicked=self._find)
        self.more = Button(icon="uc_nokta", tip=tr("Diğer"), height=28, icon_size=15, clicked=self._more)
        self.rows = Rows()
        self.field = TextField(hint=tr("Ağaçta ara"), icon="ara", height=30)
        self.field.hide()
        self.field.textChanged.connect(self._filter)
        self.field.installEventFilter(self)
        head = QtWidgets.QHBoxLayout()
        head.setContentsMargins(14, 0, 8, 0)
        head.setSpacing(2)
        for w in (self.title, self.find, self.more):
            head.addWidget(w, 1 if w is self.title else 0)
        box = QtWidgets.QVBoxLayout(self)
        box.setContentsMargins(0, 6, 1, 6)
        box.setSpacing(4)
        box.addLayout(head)
        wrap = QtWidgets.QHBoxLayout()
        wrap.setContentsMargins(8, 0, 8, 2)
        wrap.addWidget(self.field)
        box.addLayout(wrap)
        box.addWidget(self.rows, 1)
        self.setMouseTracking(True)
        self._pull = None
        bus.theme.connect(self.update)

    @paints
    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        p.fillRect(self.rect(), T.bar)
        p.fillRect(self.width() - 1, 0, 1, self.height(), T.ln)

    def _find(self):
        self.field.setVisible(self.field.isHidden())
        self.field.setFocus() if self.field.isVisible() else self.field.clear()

    def _filter(self, text):
        self.rows.filter = text
        self.rows._flatten()

    def eventFilter(self, w, e):
        if e.type() == QtCore.QEvent.Type.KeyPress and e.key() == Qt.Key.Key_Escape:
            self.field.clear()
            self.field.hide()
            return True
        return False

    def _more(self):
        m = Menu(self)
        m.add(tr("Yeni gövde"), "yeni_govde", lambda: trigger("PartDesign_Body"))
        m.add(tr("Yeni parça"), "yeni_parca", lambda: trigger("Std_Part"))
        m.add(tr("Grup"), "grup", lambda: trigger("Std_Group"))
        m.addSeparator()
        m.add(tr("Bütün gövdeleri göster"), "goz", self._show_all)
        m.add(tr("Bütün eskizleri gizle"), "gozyok", lambda: [setattr(o, "Visibility", False) for o in state.doc().Objects if state.is_sketch(o)] if state.doc() else None)
        m.addSeparator()
        m.add(tr("Klasik ağaç ve özellikler"), "satirlar", lambda: trigger("y.classictree"))
        m.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        m.open_under(self.more, right=False)

    @staticmethod
    def _show_all():
        for o in state.doc().Objects if state.doc() else ():
            if state.is_body(o) or hasattr(o, "Shape") and o.getParentGeoFeatureGroup() is None and not state.is_sketch(o) and not _claimed(o):
                o.Visibility = True

    # ---- the edge
    def mouseMoveEvent(self, e):
        x = e.position().x()
        if self._pull is not None:
            self.setFixedWidth(max(180, min(520, round(self._pull + x))))
        else:
            self.setCursor(Qt.CursorShape.SplitHCursor if x > self.width() - 6 else Qt.CursorShape.ArrowCursor)

    def mousePressEvent(self, e):
        if e.position().x() > self.width() - 6:
            self._pull = self.width() - e.position().x()

    def mouseReleaseEvent(self, _):
        if self._pull is not None:
            self._pull = None
            set_pref("TreeWidth", self.width())
