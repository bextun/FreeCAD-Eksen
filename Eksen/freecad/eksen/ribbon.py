"""The ribbon: tabs in the order of the work, tools with their names, groups that open to more."""
import FreeCADGui as Gui
from PySide6 import QtCore, QtGui, QtWidgets
from PySide6.QtCore import QRectF, QSize, Qt

from . import commands, purpose
from .commands import trigger
from .core import complain, guard, paints, pref, soon, tr
from .events import bus
from .theme import T, text_width
from .widgets import Button, Hinted, Menu, draw_icon, draw_text, rounded

TABS_H = 34
P = "PartDesign_CompPrimitiveAdditive:"
# (id, name, workbench, [(group, tools in sight, more under the arrow), …])
TABS = [
    ("sketch", "Eskiz", "SketcherWorkbench", [
        ("Çiz", "y.line Sketcher_CreateRectangle Sketcher_CreateCircle Sketcher_Create3PointArc Sketcher_CreateSlot Sketcher_CreateHexagon Sketcher_CreatePoint",
         "Sketcher_CreateLine Sketcher_CreateRectangle_Center Sketcher_CreateOblong Sketcher_Create3PointCircle Sketcher_CreateArc Sketcher_CreateArcSlot Sketcher_CreateRegularPolygon Sketcher_CreateTriangle Sketcher_CreateSquare Sketcher_CreateEllipseByCenter Sketcher_CreateBSpline Sketcher_CreateBSplineByInterpolation Sketcher_CreateText"),
        ("Düzenle", "Sketcher_CreateFillet Sketcher_Trimming Sketcher_Offset Sketcher_Symmetry Sketcher_Projection Sketcher_ToggleConstruction",
         "Sketcher_CreateChamfer Sketcher_Extend Sketcher_Split Sketcher_Translate Sketcher_Rotate Sketcher_Scale Sketcher_Intersection Sketcher_CarbonCopy"),
        ("Kısıtla", "Sketcher_Dimension Sketcher_ConstrainCoincidentUnified Sketcher_ConstrainHorVer Sketcher_ConstrainParallel Sketcher_ConstrainPerpendicular Sketcher_ConstrainTangent Sketcher_ConstrainEqual",
         "Sketcher_ConstrainSymmetric Sketcher_ConstrainBlock Sketcher_ConstrainHorizontal Sketcher_ConstrainVertical Sketcher_ConstrainDistanceX Sketcher_ConstrainDistanceY Sketcher_ConstrainRadius Sketcher_ConstrainDiameter Sketcher_ConstrainAngle Sketcher_ToggleDrivingConstraint"),
        ("Eskiz", "y.sketch", "Sketcher_EditSketch Sketcher_MapSketch Sketcher_ValidateSketch Sketcher_MirrorSketch Sketcher_MergeSketches Sketcher_ViewSection")]),
    ("solid", "Katı", "PartDesignWorkbench", [
        ("Oluştur", "y.sketch y.extrude y.revolve y.sweep y.loft PartDesign_Hole",
         f"y.cut y.groove y.sweepcut y.loftcut y.helix y.helixcut - {P}0 {P}1 {P}2 {P}3 {P}4 {P}5 {P}6 {P}7 - PartDesign_InvoluteGear PartDesign_Sprocket PartDesign_WizardShaft"),
        ("Değiştir", "PartDesign_Fillet PartDesign_Chamfer PartDesign_Thickness PartDesign_Draft y.combine y.move",
         "y.turn - PartDesign_Defeaturing PartDesign_Clone PartDesign_SubShapeBinder - Std_SetAppearance Std_SetMaterial"),
        ("Çoğalt", "PartDesign_Mirrored PartDesign_LinearPattern PartDesign_PolarPattern",
         "PartDesign_CircularPattern PartDesign_PathPattern PartDesign_PointPattern PartDesign_MultiTransform"),
        ("Yardımcı", "PartDesign_Plane y.params", "PartDesign_Line PartDesign_Point PartDesign_CoordinateSystem - PartDesign_Body Std_Part Std_Group Spreadsheet_CreateSheet"),
        ("İncele", "Std_Measure y.section", "Std_MassProperties Part_CheckGeometry")]),
    ("surface", "Yüzey", "SurfaceWorkbench", [
        ("Oluştur", "y.sketch Part_Extrude Part_Revolve Part_Sweep Part_Loft Surface_Filling Surface_GeomFillSurface", "Surface_Sections Part_RuledSurface Part_MakeFace"),
        ("Değiştir", "Part_Offset Part_Thickness Surface_ExtendFace Surface_BlendCurve Part_ProjectionOnSurface Part_MakeSolid", "Surface_CurveOnMesh"),
        ("Birleştir", "Part_Fuse Part_Cut Part_Common Part_SliceApart", "Part_Section Part_Scale"),
        ("İncele", "Std_Measure y.section", "Std_MassProperties Part_CheckGeometry")]),
    ("assembly", "Montaj", "AssemblyWorkbench", [
        ("Parçalar", "Assembly_CreateAssembly Assembly_Insert Assembly_ToggleGrounded", "Assembly_InsertNewPart"),
        ("Bağlantı", "Assembly_CreateJointFixed Assembly_CreateJointRevolute Assembly_CreateJointSlider Assembly_CreateJointCylindrical Assembly_CreateJointBall Assembly_CreateJointDistance",
         "Assembly_CreateJointParallel Assembly_CreateJointPerpendicular Assembly_CreateJointAngle Assembly_CreateJointRackPinion Assembly_CreateJointScrew Assembly_CreateJointGears Assembly_CreateJointBelt Assembly_CreateJointRigidGroup"),
        ("Çalıştır", "Assembly_SolveAssembly Assembly_CreateSimulation Assembly_CreateView", "Assembly_CreateSnapshot"),
        ("İncele", "Std_Measure y.section Assembly_CreateBom", "Std_MassProperties")]),
    ("drawing", "Teknik resim", "TechDrawWorkbench", [
        ("Sayfa", "TechDraw_PageDefault TechDraw_ProjectionGroup TechDraw_View TechDraw_SectionView TechDraw_DetailView", "TechDraw_PageTemplate TechDraw_BrokenView TechDraw_ActiveView"),
        ("Ölçü", "TechDraw_Dimension TechDraw_LengthDimension TechDraw_DiameterDimension TechDraw_AngleDimension", "TechDraw_RadiusDimension"),
        ("Not", "TechDraw_Annotation TechDraw_Balloon TechDraw_CenterLineGroup TechDraw_Hatch", "TechDraw_LeaderLine TechDraw_ExtensionCircleCenterLines TechDraw_WeldSymbol TechDraw_SurfaceFinishSymbols TechDraw_HoleShaftFit"),
        ("Çıktı", "TechDraw_ExportPagePDF TechDraw_ExportPageDXF", "TechDraw_ExportPageSVG TechDraw_PrintAll")]),
    ("make", "Üretim", "CAMWorkbench", [
        ("Hazırlık", "CAM_Job CAM_ToolBitDock", ""),
        ("İşle", "CAM_MillFacing CAM_Adaptive CAM_Pocket_Shape CAM_Profile CAM_Drilling CAM_Engrave", "CAM_Slot CAM_Helix CAM_Pocket3D CAM_Tapping CAM_ThreadMilling CAM_Deburr"),
        ("Yolu düzelt", "CAM_DressupTag CAM_DressupRampEntry CAM_DressupLeadInOut", "CAM_DressupDogbone CAM_OperationCopy"),
        ("Çıktı", "CAM_SimulatorGL CAM_Post", "CAM_Inspect"),
        ("Lazer", "y.facedxf y.facesvg", "")]),
    ("print", "3B baskı", "PartDesignWorkbench", [
        ("Tabla", "y.bed y.laydown y.seat", ""),
        ("Denetle", "y.printcheck Std_Measure y.section", "Std_MassProperties Part_CheckGeometry"),
        ("Hazırla", "PartDesign_Chamfer PartDesign_Fillet PartDesign_Thickness", "PartDesign_Draft y.combine y.move y.turn"),
        ("Gönder", "y.slicer y.3mf y.stl", "Std_Export")]),
]
# Workbenches that share a tab with another one.
SAME = {"PartWorkbench": "surface", **{wb: id for id, _, wb, _ in reversed(TABS)}}


def named():
    """Whether the names stand below the icons. Without them the ribbon is lower, and the name comes with the pointer."""
    return pref("ToolNames", True)


def tool_height():
    return 54 if named() else 36


def height():
    return TABS_H + tool_height() + 28


class Tool(Hinted, QtWidgets.QAbstractButton):
    """A tool of the ribbon: icon above, name below."""

    def __init__(self, cmd, parent=None):
        super().__init__(parent)
        self.cmd, self.on = cmd, False
        self.setObjectName(cmd.id)
        self.setAttribute(Qt.WidgetAttribute.WA_Hover)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.key()
        self.named = named()
        self.setFixedSize(max(58, round(text_width(cmd.name, 11.5, 500)) + 12) if self.named else 42, tool_height())
        self.clicked.connect(guard(lambda *_: trigger(cmd.id)))

    def key(self):
        self.set_tip(self.cmd.name, self.cmd.help, self.cmd.key)

    def set_on(self, on):
        if on != self.on:
            self.on = on
            self.update()

    @paints
    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        if self.on or self.isDown() or self.underMouse():
            rounded(p, self.rect(), 8, T.sel if self.on else T.press if self.isDown() else T.hov)
        x, y, name = (self.width() - 28) / 2, 4, self.cmd.icon
        if commands.icons.has(name):
            draw_icon(p, name, x, y, 28, self)
        else:
            p.drawPixmap(QtCore.QPointF(x + 2, y + 2), self.cmd.pixmap(24, self.devicePixelRatioF()))
        if self.named:
            draw_text(p, QRectF(0, 34, self.width(), 16), self.cmd.name, T.tx, 11.5, 500, Qt.AlignmentFlag.AlignHCenter)


class GroupName(Button):
    """The name under a group, with a small arrow."""

    @paints
    def paintEvent(self, _):
        p, hot = QtGui.QPainter(self), self.underMouse()
        if hot:
            rounded(p, self.rect(), 6, T.hov)
        ink = T.tx if hot else T.mu
        draw_text(p, QRectF(5, 0, self.width() - 22, self.height()), self.text(), ink, 11.5)
        draw_icon(p, "asagi", self.width() - 18, 4.5, 11, self, ink)


class Group(QtWidgets.QWidget):
    """Tools with a name below. The name opens the whole list; in a narrow window the group folds to one button."""

    def __init__(self, title, seen, more, parent=None):
        super().__init__(parent)
        self.title, self.seen, self.more, self.folded = title, seen, more, False
        self.tools = [Tool(c, self) for c in seen]
        self.name = GroupName(title, None, "ghost", 20, px=11.5, weight=400, radius=6, parent=self, name=f"group-{title}", clicked=self.open)
        self.fold = Button(title, seen[0].icon if seen and commands.icons.has(seen[0].icon) else "izgara", "ghost", tool_height(), 26, radius=8, parent=self, clicked=self.open)
        self.fold.hide()
        self.full = 12 + sum(t.width() + 2 for t in self.tools)
        self.set_folded(False)

    def set_folded(self, folded):
        self.folded, h = folded, tool_height()
        for t in self.tools:
            t.setVisible(not folded)
        self.fold.setVisible(folded)
        if folded:
            w = max(80, self.fold.sizeHint().width())
            self.fold.setGeometry(6, 0, w, h)
            self.setFixedSize(w + 13, h + 24)
        else:
            wide = 11 + sum(t.width() + 2 for t in self.tools)
            self.setFixedSize(max(wide, round(text_width(self.title, 11.5)) + 40), h + 24)
            x = 6 + (self.width() - wide) // 2
            for t in self.tools:
                t.move(x, 0)
                x += t.width() + 2
        w = round(text_width(self.title, 11.5)) + 28
        self.name.setGeometry((self.width() - w) // 2, h + 1, w, 20)

    @paints
    def paintEvent(self, _):
        QtGui.QPainter(self).fillRect(self.width() - 1, 2, 1, self.height() - 5, T.ln)

    def open(self):
        m = Menu(self)
        m.head(self.title)
        for i, c in enumerate(self.seen + ["-"] + self.more if self.more else self.seen):
            if c == "-":
                m.addSeparator()
            else:
                a = m.add(c.name, c.qicon(), lambda c=c: trigger(c.id), c.key)
                a.setObjectName(c.id)
        m.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        m.open_under(self.fold if self.folded else self.name)


class Page(QtWidgets.QWidget):
    def __init__(self, groups, parent=None):
        super().__init__(parent)
        self.groups = [Group(t, a, b, self) for t, a, b in groups]
        self.reserve = 0

    def tools(self):
        return [t for g in self.groups for t in g.tools]

    def lay(self):
        """Folds groups from the right until everything fits."""
        room = self.width() - 6 - self.reserve
        for g in self.groups:
            if g.folded:
                g.set_folded(False)
        for g in reversed(self.groups):
            if sum(x.width() for x in self.groups) <= room:
                break
            if len(g.tools) > 1:
                g.set_folded(True)
        x = 6
        for g in self.groups:
            g.move(x, 2)
            x += g.width()

    def resizeEvent(self, _):
        self.lay()


class TabRow(QtWidgets.QWidget):
    picked = QtCore.Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(TABS_H)
        self.setMouseTracking(True)
        self.items, self.current, self.over, self.slide = [(i, tr(n)) for i, n, _, _ in purpose.order(TABS)], "solid", None, None
        self.extra = (None, None)
        self.move_line = QtCore.QVariantAnimation(self)
        self.move_line.setDuration(130)
        self.move_line.setEasingCurve(QtCore.QEasingCurve.Type.OutCubic)
        self.move_line.valueChanged.connect(self._slide)
        self.place()

    def place(self):
        x, self.rects = 14, {}
        for i, n in self.items:
            w = text_width(n, 13, 600) + 26
            self.rects[i] = QRectF(x, 0, w, TABS_H)
            x += w

    def set_extra(self, id, name):
        self.extra = (id, name)
        self.items = [(i, tr(n)) for i, n, _, _ in purpose.order(TABS)] + ([(id, name)] if id else [])
        self.place()
        self.update()

    def select(self, id):
        if id == self.current or id not in self.rects:
            return
        old, self.current = self.rects.get(self.current), id
        new = self.rects[id]
        if old is not None and self.isVisible():
            self.move_line.stop()
            self.move_line.setStartValue(QtCore.QPointF(old.left(), old.width()))
            self.move_line.setEndValue(QtCore.QPointF(new.left(), new.width()))
            self.move_line.start()
        self.update()

    def _slide(self, v):
        self.slide = v
        self.update()

    def mouseMoveEvent(self, e):
        over = next((i for i, r in self.rects.items() if r.contains(e.position())), None)
        if over != self.over:
            self.over = over
            self.update()

    def leaveEvent(self, _):
        self.over = None
        self.update()

    @guard
    def mousePressEvent(self, e):
        i = next((i for i, r in self.rects.items() if r.contains(e.position())), None)
        if i:
            self.picked.emit(i)

    def wheelEvent(self, e):
        ids = [i for i, _ in self.items]
        n = ids.index(self.current) + (-1 if e.angleDelta().y() > 0 else 1)
        if 0 <= n < len(ids):
            self.picked.emit(ids[n])

    @paints
    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        for i, n in self.items:
            r, on = self.rects[i], i == self.current
            if i == self.over and not on:
                rounded(p, r.adjusted(2, 4, -2, -4), 7, T.hov)
            draw_text(p, r, n, T.tx if on or i == self.over else T.mu, 13, 600 if on else 500, Qt.AlignmentFlag.AlignHCenter)
        r = self.rects.get(self.current)
        if r is not None:
            running = self.move_line.state() == QtCore.QAbstractAnimation.State.Running and self.slide is not None
            x, w = (self.slide.x(), self.slide.y()) if running else (r.left(), r.width())
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(T.acc)
            p.drawRoundedRect(QRectF(x + 12, TABS_H - 2, w - 24, 2), 1, 1)


class Finish(Button):
    """"Eskizi bitir": always in the same place, always in sight while a sketch is open."""

    def sizeHint(self):
        return QSize(132, tool_height())


class Ribbon(QtWidgets.QWidget):
    changed = QtCore.Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(height())
        self.row = TabRow(self)
        self.row.picked.connect(self.pick)
        self.pages, self.page, self.current, self.before_sketch, self.quiet, self.active, self.held = {}, None, "", None, False, "", set()
        self.finish = Finish(tr("Eskizi bitir"), "tamam", "primary", 54, 18, parent=self, name="eksenFinish", clicked=lambda: trigger("y.finish"), weight=600, radius=10)
        self.finish.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.finish.hide()
        bus.theme.connect(self._theme)
        bus.workbench.connect(self._workbench)
        bus.editing.connect(self._editing)
        bus.keys.connect(self._keys)
        bus.purpose.connect(self._purpose)
        self.show_page("solid")

    def _keys(self):
        for page in self.pages.values():
            for t in page.tools():
                t.key()

    def _purpose(self):
        """Another kind of work: the tabs change places and the pages are made anew."""
        now = self.current
        for page in self.pages.values():
            page.hide()
            page.deleteLater()
        self.pages, self.page, self.current = {}, None, ""
        self.row.set_extra(*self.row.extra)
        self.show_page(now)

    def names(self):
        """The names below the icons come or go."""
        self.setFixedHeight(height())
        self._purpose()

    def _theme(self):
        for w in self.findChildren(QtWidgets.QWidget):
            w.update()
        self.update()

    def resizeEvent(self, _):
        self.row.setGeometry(0, 0, self.width(), TABS_H)
        self.finish.setGeometry(self.width() - 146, TABS_H + 4 if named() else TABS_H + 2, 132, tool_height())
        if self.page:
            self.page.setGeometry(0, TABS_H, self.width(), height() - TABS_H - 1)

    @paints
    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        p.fillRect(self.rect(), T.bar)
        p.fillRect(0, self.height() - 1, self.width(), 1, T.ln)

    # ---- pages
    def _build(self, id):
        for i, _, _, groups in TABS:
            if i == id:
                out = []
                for title, seen, more in purpose.groups(id, groups):
                    out.append((tr(title), [c for c in map(commands.get, seen.split()) if c],
                                [c if c == "-" else commands.get(c) for c in more.split() if c == "-" or commands.get(c)]))
                return Page(out, self)
        return Page(self._foreign(id), self)

    @staticmethod
    def _foreign(name):
        """Any other workbench: its own tool bars as groups, so that nothing is out of reach."""
        out = []
        known = {"File", "Edit", "Clipboard", "Workbench", "Macro", "View", "Individual views", "Individual Views", "Structure", "Help"}
        try:
            bars = Gui.getWorkbench(name).getToolbarItems()
        except Exception:
            bars = {}
        for title, ids in bars.items():
            if title in known:
                continue
            cs = [c for c in (commands.get(i) for i in ids if i != "Separator") if c]
            if cs:
                out.append((QtCore.QCoreApplication.translate("Workbench", title), cs[:6], cs[6:]))
        return out

    def show_page(self, id):
        if id == self.current:
            return
        page = self.pages.get(id)
        if page is None:
            page = self.pages[id] = self._build(id)
        if self.page:
            self.page.hide()
        self.page, self.current = page, id
        page.reserve = 150 if not self.finish.isHidden() else 0
        page.setGeometry(0, TABS_H, self.width(), height() - TABS_H - 1)
        page.lay()
        page.show()
        self.finish.raise_()
        self.row.select(id)
        self.mark(self.active)
        self.changed.emit(id)

    def tools(self):
        """The ids of the tools in sight."""
        return {id for i, _, _, groups in TABS if i == self.current for _, seen, _ in groups for id in seen.split()}

    def pick(self, id):
        """A tab was clicked: the page comes at once, FreeCAD's workbench right after."""
        self.show_page(id)
        self.before_sketch = None if not self.finish.isVisible() else self.before_sketch
        soon(lambda: self._activate(id))

    def _activate(self, id):
        wb = next((w for i, _, w, _ in TABS if i == id), id)
        if self.current == id and Gui.activeWorkbench().name() != wb and not self.finish.isVisible():
            self.quiet = True
            try:
                Gui.activateWorkbench(wb)
            except Exception:
                complain("workbench")
            finally:
                self.quiet = False

    def _workbench(self, name):
        if self.quiet:
            return
        id = SAME.get(name)
        if any(i == self.current and wb == name for i, _, wb, _ in TABS):       # two tabs may share a workbench
            id = self.current
        if id is None and name not in ("NoneWorkbench", "StartWorkbench", ""):
            try:
                text = Gui.getWorkbench(name).MenuText
            except Exception:
                text = name.replace("Workbench", "")
            self.row.set_extra(name, QtCore.QCoreApplication.translate("Workbench", text))
            id = name
        elif id:
            self.row.set_extra(None, None)
        if id and not self.finish.isVisible() and not (id == "solid" and self.before_sketch):
            self.show_page(id)

    def _editing(self, vp):
        """A sketch brings its tools with it and takes them away again."""
        from .state import in_sketch
        if in_sketch():
            if self.finish.isHidden():
                self.before_sketch = self.current
                self.finish.show()
                self.show_page("sketch")
                self.page.reserve = 150
                self.page.lay()
        elif not self.finish.isHidden():
            self.finish.hide()
            back, self.before_sketch = self.before_sketch, None
            if self.current == "sketch":
                self.page.reserve = 0
                self.page.lay()
                self.show_page("solid" if back in (None, "sketch") else back)
            self.mark("")

    def mark(self, what):
        """Shows which command is running: its id, or the icon of the step that is open."""
        self.active = what
        if self.page:
            for t in self.page.tools():
                t.set_on(t.cmd.id in self.held or bool(what) and what in (t.cmd.id, t.cmd.icon))

    def hold(self, id, on):
        """A switch, like "construction line", stays marked as long as it is on."""
        (self.held.add if on else self.held.discard)(id)
        self.mark(self.active)
