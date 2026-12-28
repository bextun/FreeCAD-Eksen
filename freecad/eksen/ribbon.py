"""The ribbon: tabs in the order of the work, tools with their names, groups that open to more."""
import FreeCADGui as Gui
from PySide6 import QtCore, QtGui, QtWidgets
from PySide6.QtCore import QRectF, QSize, Qt

from . import benches, commands, purpose
from .commands import trigger
from .core import complain, guard, paints, soon, tr
from .events import bus
from .theme import T, text_width
from .toolbox import TABS_H, GroupName, Page, height, named, tool_height
from .widgets import Button, draw_icon, draw_text, rounded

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
OURS = {id for id, _, _, _ in TABS}
SAME = {wb: (id, name) for id, name, wb, _ in reversed(TABS)}       # the tab for a workbench


class TabRow(QtWidgets.QWidget):
    """Our tabs, then those of other workbenches that were opened, then the button that lists every workbench."""
    picked = QtCore.Signal(str)
    closed = QtCore.Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(TABS_H)
        self.setMouseTracking(True)
        self.items, self.more, self.shuts, self.current, self.over, self.slide = [], [], {}, "solid", None, None
        self.used, self.end = [], 0     # other workbenches, the last one first; where our own tabs end
        self.every = GroupName(tr("Tezgâhlar"), None, "ghost", 26, px=13, weight=500, radius=7, parent=self, name="eksenBenches", clicked=self.list)
        self.move_line = QtCore.QVariantAnimation(self)
        self.move_line.setDuration(130)
        self.move_line.setEasingCurve(QtCore.QEasingCurve.Type.OutCubic)
        self.move_line.valueChanged.connect(self._slide)
        self.fill()

    def fill(self):
        self.items = [(i, tr(n)) for i, n, _, _ in purpose.order(TABS)]
        self.more = [(n, benches.name(n)) for n in benches.opened()]
        self.place()
        self.update()

    def place(self):
        x, self.rects, self.shuts = 14, {}, {}
        for i, n in self.items:
            w = text_width(n, 13, 600) + 26
            self.rects[i] = QRectF(x, 0, w, TABS_H)
            x += w
        self.end, x = x + 6, x + 13
        # Too many for the window: those that were used last stay. The others are in the list, with a tick.
        wide, last = {i: text_width(n, 13, 600) + 44 for i, n in self.more}, self.every.sizeHint().width() + 10
        room, seen = self.width() - x - last, set()
        for i in sorted(wide, key=lambda i: self.used.index(i) if i in self.used else len(self.used)):
            if i == self.current or wide[i] <= room:
                seen.add(i)
                room -= wide[i]
        for i, n in self.more:
            if i in seen:
                self.rects[i] = QRectF(x, 0, wide[i], TABS_H)
                self.shuts[i] = QRectF(x + wide[i] - 27, 7, 20, 20)
                x += wide[i]
        self.every.setGeometry(round(x), 4, self.every.sizeHint().width(), 26)

    def resizeEvent(self, _):
        self.place()

    def list(self):
        benches.menu(self, {wb: tr(n) for wb, (_, n) in SAME.items()}, self.bench).open_under(self.every)

    def bench(self, name):
        """A workbench was chosen from a list. Some are behind one of our own tabs."""
        self.picked.emit(SAME[name][0] if name in SAME else name)

    def select(self, id):
        if id in dict(self.more):
            self.used = [id] + [i for i in self.used if i != id]
        if id == self.current or id not in self.rects and id not in dict(self.more):
            return
        old, self.current = self.rects.get(self.current), id
        self.place()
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
            (self.closed if i in self.shuts and self.shuts[i].contains(e.position()) else self.picked).emit(i)

    def wheelEvent(self, e):
        ids = [i for i, _ in self.items]
        n = (ids.index(self.current) if self.current in ids else len(ids)) + (-1 if e.angleDelta().y() > 0 else 1)
        if 0 <= n < len(ids):
            self.picked.emit(ids[n])

    @paints
    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        p.fillRect(QRectF(self.end, 10, 1, TABS_H - 20), T.ln)
        for i, n in self.items + self.more:
            r, on = self.rects.get(i), i == self.current
            if r is None:
                continue
            if i == self.over and not on:
                rounded(p, r.adjusted(2, 4, -2, -4), 7, T.hov)
            ink = T.tx if on or i == self.over else T.mu
            if i in self.shuts:
                draw_icon(p, "kapat", self.shuts[i].x() + 3, self.shuts[i].y() + 3, 14, self, ink)
                r = r.adjusted(0, 0, -18, 0)
            draw_text(p, r, n, ink, 13, 600 if on else 500, Qt.AlignmentFlag.AlignHCenter)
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
        self.row.picked.connect(guard(self.pick))
        self.row.closed.connect(guard(self.shut))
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
        self.row.fill()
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
        return benches.BenchPage(id, self)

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
        if id not in OURS and id not in self.pages:
            from .shell import shell
            shell.say(tr("{name} açılıyor…").format(name=benches.name(id)), "bilgi")
            soon(lambda: self._load(id), 60)
            return
        self.show_page(id)
        self.before_sketch = None if not self.finish.isVisible() else self.before_sketch
        soon(lambda: self._activate(id))

    def _load(self, bench):
        """A workbench that was not open yet. Its tools are known only now, and FreeCAD needs up to two seconds for some."""
        from .shell import shell
        QtWidgets.QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            Gui.activateWorkbench(bench)
        except Exception:
            complain("workbench " + bench)
            self.shut(bench)
            shell.say(tr("Bu tezgâh açılamadı."), "uyari")
            return
        finally:
            QtWidgets.QApplication.restoreOverrideCursor()
        benches.keep(bench)
        self.row.fill()
        self.show_page(bench)
        shell.toast.hide()

    def shut(self, bench):
        """Takes the tab of a workbench away. It stays in the list."""
        benches.drop(bench)
        page = self.pages.pop(bench, None)
        if self.current == bench:
            self.pick("solid")
        if page is not None:
            page.deleteLater()
        self.row.fill()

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
        id = SAME.get(name, (None,))[0]
        if any(i == self.current and wb == name for i, _, wb, _ in TABS):       # two tabs may share a workbench
            id = self.current
        if id is None and name not in benches.EMPTY and not (commands.waking and name == "PartWorkbench"):       # its tools are in our tabs, too
            benches.keep(name)
            id = name
        self.row.fill()
        if id in OURS or id in self.pages:
            self._came(id)
        elif id:        # FreeCAD tells us a moment before the tools of the workbench can be asked for
            soon(lambda: Gui.activeWorkbench().name() == id and self._came(id))

    def _came(self, id):
        if not self.finish.isVisible() and not (id == "solid" and self.before_sketch):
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
